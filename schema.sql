-- =============================================================
--  Smart Tourism Analytics — schema.sql
--  Database: smart_tourism
--  Run: psql -U postgres -d smart_tourism -f schema.sql
-- =============================================================

-- Drop tables if they exist (clean slate)
DROP TABLE IF EXISTS fact_reviews CASCADE;
DROP TABLE IF EXISTS fact_visits CASCADE;
DROP TABLE IF EXISTS dim_hotels CASCADE;
DROP TABLE IF EXISTS dim_destination CASCADE;
DROP TABLE IF EXISTS dim_time CASCADE;

-- =============================================================
-- DIMENSION TABLES
-- =============================================================

CREATE TABLE dim_time (
    time_id         VARCHAR(10) PRIMARY KEY,
    year            INTEGER NOT NULL,
    month           INTEGER NOT NULL,
    quarter         INTEGER NOT NULL,
    season          VARCHAR(10) NOT NULL,
    is_peak_travel  SMALLINT DEFAULT 0
);

CREATE TABLE dim_destination (
    destination_id      VARCHAR(20) PRIMARY KEY,
    country             VARCHAR(100),
    iso_code            VARCHAR(10),
    continent           VARCHAR(50),
    destination_type    VARCHAR(20),
    city                VARCHAR(100),
    state               VARCHAR(100),
    hotel_country       VARCHAR(100)
);

CREATE TABLE dim_hotels (
    offering_id     BIGINT PRIMARY KEY,
    hotel_name      VARCHAR(255),
    hotel_class     FLOAT,
    region_id       BIGINT,
    type            VARCHAR(50),
    city            VARCHAR(100),
    state           VARCHAR(100),
    hotel_country   VARCHAR(100),
    street          VARCHAR(255),
    details         TEXT
);

-- =============================================================
-- FACT TABLES
-- =============================================================

CREATE TABLE fact_visits (
    id              SERIAL PRIMARY KEY,
    country         VARCHAR(100) NOT NULL,
    iso_code        VARCHAR(10),
    year            INTEGER NOT NULL,
    arrivals        FLOAT,
    data_status     VARCHAR(20),
    continent       VARCHAR(50)
);

CREATE TABLE fact_reviews (
    review_id           BIGINT PRIMARY KEY,
    hotel_id            BIGINT REFERENCES dim_hotels(offering_id) ON DELETE SET NULL,
    title               TEXT,
    text                TEXT,
    date_stayed         DATE,
    num_helpful_votes   INTEGER,
    date                DATE,
    via_mobile          BOOLEAN,
    review_year         INTEGER,
    review_month        INTEGER,
    review_quarter      INTEGER,
    rating_overall      FLOAT,
    rating_service      FLOAT,
    rating_cleanliness  FLOAT,
    rating_value        FLOAT,
    rating_location     FLOAT,
    rating_sleep        FLOAT,
    rating_rooms        FLOAT
);

-- =============================================================
-- INDEXES (for faster queries in Power BI / Streamlit)
-- =============================================================

CREATE INDEX idx_fact_visits_country   ON fact_visits(country);
CREATE INDEX idx_fact_visits_year      ON fact_visits(year);
CREATE INDEX idx_fact_visits_continent ON fact_visits(continent);

CREATE INDEX idx_fact_reviews_hotel    ON fact_reviews(hotel_id);
CREATE INDEX idx_fact_reviews_year     ON fact_reviews(review_year);
CREATE INDEX idx_fact_reviews_rating   ON fact_reviews(rating_overall);

CREATE INDEX idx_dim_hotels_city       ON dim_hotels(city);
CREATE INDEX idx_dim_hotels_class      ON dim_hotels(hotel_class);

-- =============================================================
-- APPLICATION TABLES (used by the Streamlit dashboard)
-- =============================================================

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trips (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    destination VARCHAR(150) NOT NULL,
    start_date DATE,
    end_date DATE,
    travellers INTEGER,
    budget VARCHAR(80),
    group_type VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trip_activities (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    day_number INTEGER NOT NULL,
    activity_name TEXT NOT NULL,
    location VARCHAR(150),
    start_time TIME,
    end_time TIME,
    estimated_cost NUMERIC,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saved_destinations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    destination VARCHAR(150) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saved_hotels (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    hotel_name VARCHAR(255) NOT NULL,
    location VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    trip_id INTEGER REFERENCES trips(id) ON DELETE SET NULL,
    booking_type VARCHAR(50),
    reference VARCHAR(100),
    amount NUMERIC,
    status VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_trips_user ON trips(user_id);
CREATE INDEX IF NOT EXISTS idx_trip_activities_trip ON trip_activities(trip_id);
CREATE INDEX IF NOT EXISTS idx_saved_destinations_user ON saved_destinations(user_id);
CREATE INDEX IF NOT EXISTS idx_saved_hotels_user ON saved_hotels(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id);

-- =============================================================
-- VERIFY
-- =============================================================
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
