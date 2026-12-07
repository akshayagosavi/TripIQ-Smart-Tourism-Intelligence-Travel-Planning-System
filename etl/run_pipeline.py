"""Append the five processed CSV datasets to PostgreSQL analytics tables."""

import os
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data_processed"
REQUIRED_FILES = [
    "dim_time.csv",
    "dim_destination.csv",
    "dim_hotels.csv",
    "fact_visits.csv",
    "fact_reviews.csv",
]

# Environment variables set outside the process take precedence over .env values.
load_dotenv(PROJECT_ROOT / ".env")


def validate_input_files():
    """Check that all ETL input files exist before configuring a DB connection."""
    if not PROCESSED.is_dir():
        raise FileNotFoundError(f"Processed data directory not found: {PROCESSED}")

    missing = [name for name in REQUIRED_FILES if not (PROCESSED / name).is_file()]
    if missing:
        names = ", ".join(missing)
        raise FileNotFoundError(f"Missing required CSV file(s) in {PROCESSED}: {names}")


def create_database_engine():
    """Build a PostgreSQL engine from environment settings without printing secrets."""
    required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        names = ", ".join(missing)
        raise RuntimeError(f"Missing required database environment variable(s): {names}")

    try:
        port = int(os.environ["DB_PORT"])
    except ValueError as error:
        raise ValueError("DB_PORT must be a whole number, such as 5432.") from error

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=port,
        database=os.environ["DB_NAME"],
    )
    return create_engine(database_url)


def parse_boolean(value):
    """Convert common CSV boolean values to Python bool or None for missing data."""
    if pd.isna(value):
        return None
    if value == 1:
        return True
    if value == 0:
        return False

    normalized = str(value).strip().casefold()
    if normalized in {"true", "1"}:
        return True
    if normalized in {"false", "0"}:
        return False
    if not normalized:
        return None
    raise ValueError("Invalid via_mobile value; expected True, False, 1, 0, or a missing value.")


def load_table(filename, table_name, engine, chunksize=None):
    path = PROCESSED / filename
    print(f"\nLoading {filename} -> {table_name}...")
    start = time.time()

    if chunksize:
        # Chunked load for large files (fact_reviews).
        chunks = pd.read_csv(path, chunksize=chunksize)
        total = 0
        for i, chunk in enumerate(chunks):
            chunk = clean_chunk(chunk, table_name)
            chunk.to_sql(
                table_name,
                engine,
                if_exists="append",
                index=False,
                method="multi",
                chunksize=1000,
            )
            total += len(chunk)
            print(f"  chunk {i + 1}: {total:,} rows loaded...", end="\r")
        print(f"  {total:,} rows loaded in {time.time() - start:.1f}s")
    else:
        df = pd.read_csv(path)
        df = clean_chunk(df, table_name)
        df.to_sql(
            table_name,
            engine,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=1000,
        )
        print(f"  {len(df):,} rows loaded in {time.time() - start:.1f}s")


def clean_chunk(df, table_name):
    # Convert date columns.
    if table_name == "fact_reviews":
        for col in ["date", "date_stayed"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce").dt.date

        # Convert booleans without treating non-empty strings like "False" as True.
        if "via_mobile" in df.columns:
            df["via_mobile"] = df["via_mobile"].map(parse_boolean)

        # Fix integer columns.
        for col in ["review_year", "review_month", "review_quarter", "num_helpful_votes"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

        # Drop rows with null review_id (primary key).
        df = df.dropna(subset=["review_id"])
        df["review_id"] = df["review_id"].astype("int64")

    if table_name == "dim_hotels":
        df = df.dropna(subset=["offering_id"])
        df["offering_id"] = df["offering_id"].astype("int64")

    if table_name == "fact_visits":
        df["arrivals"] = pd.to_numeric(df["arrivals"], errors="coerce")

    return df


def main():
    # Validate every input before creating the engine or opening a DB connection.
    validate_input_files()
    engine = create_database_engine()

    print("Starting ETL pipeline (append mode).")
    print("Warning: use an empty or appropriately prepared analytics database.")
    total_start = time.time()

    try:
        # Dimension tables first (small, fast).
        load_table("dim_time.csv", "dim_time", engine)
        load_table("dim_destination.csv", "dim_destination", engine)
        load_table("dim_hotels.csv", "dim_hotels", engine)

        # Fact tables (larger).
        load_table("fact_visits.csv", "fact_visits", engine)

        # fact_reviews is large; load in chunks of 50k rows.
        load_table("fact_reviews.csv", "fact_reviews", engine, chunksize=50000)

        print("\nVerifying row counts in PostgreSQL...")
        tables = ["dim_time", "dim_destination", "dim_hotels", "fact_visits", "fact_reviews"]
        with engine.connect() as conn:
            for table in tables:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()
                print(f"  {table:25s} -> {count:>8,} rows")

        print(f"\nETL complete in {time.time() - total_start:.1f}s")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
