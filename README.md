# TripIQ — Smart Tourism Intelligence

TripIQ is a tourism analytics platform that helps travellers plan smarter trips using hotel reviews, tourist-arrival records, weather data, and machine-learning forecasts.

## Features

- Day-by-day trip planner with automatic end dates
- Hotel finder with star-rating, review-count, and value-for-money filters
- City crowd insights and weather advisories
- 2025 tourism demand forecasts
- Secure signup/login with PostgreSQL and bcrypt
- Saved trips and activities in PostgreSQL

## Technology

Python · PySpark · PostgreSQL · Machine Learning · VADER · FastAPI · Streamlit · Open-Meteo API · Render

## Run locally

1. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

2. Create the PostgreSQL database and set the connection string in PowerShell:

   ```powershell
   $env:DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/smart_tourism"
   ```

3. Start the dashboard:

   ```powershell
   streamlit run app.py
   ```

The application creates its required user and trip tables automatically. Never commit your real database password; use `.env.example` as a template.

## Project data

The dashboard uses the small deployment-ready files in `data_processed/`. Large raw datasets and temporary Spark files are excluded from Git.
