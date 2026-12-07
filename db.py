"""Small PostgreSQL helper layer for TripIQ application data."""

from contextlib import contextmanager

import bcrypt
import psycopg2
from psycopg2.extras import RealDictCursor
from settings import get_env


def database_url():
    """Read the database URL from the environment."""
    return get_env("DATABASE_URL")


@contextmanager
def connection():
    """Open a database connection and close it safely after use."""
    url = database_url()
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    conn = psycopg2.connect(url)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def setup_tables():
    """Create application tables if they do not already exist."""
    statements = [
        """CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY, name VARCHAR(150) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'user', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS trips (
            id SERIAL PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            destination VARCHAR(150) NOT NULL, start_date DATE, end_date DATE,
            travellers INTEGER, budget VARCHAR(80), group_type VARCHAR(30), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS trip_activities (
            id SERIAL PRIMARY KEY, trip_id INTEGER REFERENCES trips(id) ON DELETE CASCADE,
            day_number INTEGER NOT NULL, activity_name TEXT NOT NULL, location VARCHAR(150),
            start_time TIME, end_time TIME, estimated_cost NUMERIC, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS saved_destinations (
            id SERIAL PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            destination VARCHAR(150) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS saved_hotels (
            id SERIAL PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            hotel_name VARCHAR(255) NOT NULL, location VARCHAR(150), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS bookings (
            id SERIAL PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            trip_id INTEGER REFERENCES trips(id) ON DELETE SET NULL, booking_type VARCHAR(50),
            reference VARCHAR(100), amount NUMERIC, status VARCHAR(30), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
    ]
    with connection() as conn:
        with conn.cursor() as cursor:
            for statement in statements:
                cursor.execute(statement)


def create_user(name, email, password):
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("INSERT INTO users (name,email,password_hash) VALUES (%s,%s,%s) RETURNING id,name,email,role", (name, email.lower(), password_hash))
            return cursor.fetchone()


def authenticate(email, password):
    with connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT id,name,email,password_hash,role FROM users WHERE email=%s", (email.lower(),))
            user = cursor.fetchone()
    if user and bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        user.pop("password_hash", None)
        return user
    return None


def save_trip(user_id, destination, start_date, end_date, travellers, budget, group_type, activities):
    with connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO trips (user_id,destination,start_date,end_date,travellers,budget,group_type) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id", (user_id, destination, start_date, end_date, travellers, budget, group_type))
            trip_id = cursor.fetchone()[0]
            for day_number, activity in enumerate(activities, 1):
                cursor.execute("INSERT INTO trip_activities (trip_id,day_number,activity_name) VALUES (%s,%s,%s)", (trip_id, day_number, activity))
    return trip_id


def user_trips(user_id):
    with connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT id,destination,start_date,end_date,travellers,budget,group_type,created_at FROM trips WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
            return cursor.fetchall()


def admin_counts():
    with connection() as conn:
        with conn.cursor() as cursor:
            result = {}
            for table in ["users", "trips", "saved_hotels", "saved_destinations", "bookings"]:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                result[table] = cursor.fetchone()[0]
            return result
