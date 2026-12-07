-- INTENTIONAL, DESTRUCTIVE ANALYTICS RESET
-- This removes rows and definitions from the five analytical tables only.
-- Application tables (users, trips, trip_activities, saved_destinations,
-- saved_hotels, bookings) are not listed here and are not reset.
-- Back up the database before running this script.
-- Afterward, run schema.sql and then the ETL pipeline to recreate/reload analytics.

BEGIN;

-- Drop the fact table first because it references dim_hotels.
-- No CASCADE: unexpected dependencies make the reset fail safely.
DROP TABLE IF EXISTS fact_reviews;
DROP TABLE IF EXISTS fact_visits;
DROP TABLE IF EXISTS dim_hotels;
DROP TABLE IF EXISTS dim_destination;
DROP TABLE IF EXISTS dim_time;

COMMIT;
