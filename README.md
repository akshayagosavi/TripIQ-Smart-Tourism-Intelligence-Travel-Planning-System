# 🌍 TripIQ — Smart Tourism Intelligence & Travel Planning System

> An intelligent tourism analytics and travel-planning platform that transforms tourism, hotel-review, and weather data into actionable travel insights and personalized trip plans.

---
### 🚀 Live Demo

The TripIQ Streamlit application is deployed on Render.

**Live Application:**  
https://tripiq-smart-tourism-intelligence-travel.onrender.com
> Note: The application is hosted on Render's free tier, so the first load may take a short time if the service has been inactive.

## 📌 Overview

**TripIQ** is a smart tourism intelligence and travel-planning system designed to help travellers make better travel decisions using data-driven insights.

The platform combines:

- Historical tourism arrival data
- Hotel review and rating information
- Machine Learning
- Large-scale data processing using PySpark
- VADER-based sentiment analysis
- Tourist demand forecasting
- Hotel recommendation
- Weather forecasting through Open-Meteo
- PostgreSQL for persistent application data
- Interactive Streamlit dashboard

Instead of presenting tourism data as isolated statistics, TripIQ brings these components together in an interactive application where users can explore destinations, plan trips, receive hotel recommendations, view tourism demand insights, and check weather suitability for their travel dates.

---

# 🎯 Problem Statement

Travel planning often requires users to gather information from multiple sources:

- Which destination should I visit?
- How crowded will the destination be?
- Which hotel fits my budget and travel group?
- What are other travellers saying about the hotel?
- Is the weather suitable for my planned activities?

TripIQ addresses these challenges by combining tourism analytics, recommendation systems, sentiment analysis, demand forecasting, and weather information into a single platform.

---

# 💡 Solution

TripIQ follows a data-driven travel planning approach:

```text
                    Raw / Historical Data
                            │
                            ▼
                    Data Cleaning & EDA
                            │
                            ▼
                    PySpark Processing
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
        Hotel Analysis   Sentiment    Tourism Analysis
              │          Analysis          │
              ▼             │              ▼
      Hotel Recommendation  │       Demand Forecasting
              │             │              │
              └─────────────┼──────────────┘
                            │
                            ▼
                    TripIQ Intelligence
                            │
                 ┌──────────┴──────────┐
                 │                     │
                 ▼                     ▼
          Open-Meteo API          PostgreSQL
          Weather Forecast       User / Trip Data
                 │                     │
                 └──────────┬──────────┘
                            ▼
                   Interactive Dashboard
                            │
                            ▼
                    Personalized Trip
                         Planning
````

---

# ✨ Key Features

## 1. 🗺️ Smart Trip Planner

Users can enter their travel preferences and generate a structured trip plan.

The planner considers:

* Destination
* Travel dates
* Number of travellers
* Budget
* Group type
* Activities and preferences

The generated result is presented as a day-by-day itinerary.

---

## 2. 🏨 Hotel Recommendation

TripIQ analyzes hotel information and provides recommendations based on factors such as:

* Hotel rating
* Review count
* Value for money
* Budget
* Traveller/group requirements

The system helps users narrow down suitable accommodation instead of manually comparing large numbers of hotels.

> Budget bands use hotel star class as a proxy; the source data does not include actual nightly hotel prices.

---

## 3. 📊 Tourism Demand Forecasting

Historical tourism-arrival data is processed to identify destination and seasonal patterns.

TripIQ uses these patterns to generate tourism-demand forecasts.

The dashboard provides insights into expected destination demand and tourism trends.

---

## 4. 😊 Hotel Review Sentiment Analysis

Hotel reviews are analyzed using **VADER sentiment analysis**.

Reviews are classified into sentiment categories such as:

* Positive
* Neutral
* Negative

This helps travellers understand the overall perception of a hotel from traveller reviews.

---

## 5. 🌦️ Weather Advisory

TripIQ integrates the **Open-Meteo API** to obtain weather forecast information.

The weather component evaluates conditions such as:

* Temperature
* Precipitation
* Weather conditions
* Wind
* Rain probability

The system converts weather information into travel-oriented advisories to help users determine whether conditions are suitable for planned travel activities.

> Weather information is obtained from the Open-Meteo API rather than being generated from the historical tourism dataset.

---

## 6. 🏙️ City & Tourism Insights

The dashboard provides tourism-related insights including:

* Tourist arrival trends
* Destination demand
* Seasonal patterns
* City-level tourism information
* Crowd/demand indicators

These insights help users understand tourism patterns before planning their trip.

---

## 7. 👤 User Authentication

TripIQ uses PostgreSQL for persistent application data.

Users can:

* Create an account
* Log in securely
* Maintain their profile
* Save trips
* Save itinerary activities

Passwords are stored using secure password hashing rather than plain-text storage.

---

## 8. 💾 Persistent Trip Storage

Generated trips and itinerary activities are stored in PostgreSQL.

This allows a user to:

1. Generate a trip
2. Save the trip
3. Leave the application
4. Log in again
5. Retrieve previously saved trips

This provides persistent user-specific travel data.

---

## 9. 👨‍💼 Admin Panel

The application includes an administrative interface for viewing application-level information and tourism analytics.

The admin functionality can be used to inspect:

* Users
* Trips
* Tourism information
* Demand insights
* Application statistics

---

# 🧠 Machine Learning & Analytics

TripIQ combines multiple analytical components.

### Hotel Recommendation

Uses hotel-related information to identify suitable hotels based on traveller requirements and value-for-money factors.

### Demand Forecasting

Uses historical tourism-arrival information to identify demand patterns and produce tourism-demand forecasts.

### Sentiment Analysis

Uses **VADER** to determine sentiment from hotel reviews.

### Tourism Analytics

Uses processed tourism data to identify patterns across destinations and seasons.

---

# 🔄 Data Processing Pipeline

```text
Tourism Arrival Data
        │
        ▼
Data Cleaning
        │
        ▼
Exploratory Data Analysis
        │
        ▼
PySpark Processing
        │
        ▼
Processed Tourism Data
        │
        ├──────────────► Demand Forecasting
        │
        └──────────────► Tourism Insights


Hotel Reviews
        │
        ▼
Review Cleaning
        │
        ▼
Sentiment Analysis
        │
        ▼
VADER
        │
        ▼
Positive / Neutral / Negative


Hotel Data
        │
        ▼
Hotel Processing
        │
        ▼
Value-for-Money Analysis
        │
        ▼
Hotel Recommendation


Destination
        │
        ▼
Open-Meteo API
        │
        ▼
Weather Forecast
        │
        ▼
Travel Weather Advisory
```

---

# 🏗️ System Architecture

```text
                         ┌───────────────────────┐
                         │      User             │
                         └───────────┬───────────┘
                                     │
                                     ▼
                         ┌───────────────────────┐
                         │ Streamlit Dashboard   │
                         └───────────┬───────────┘
                                     │
              ┌──────────────────────┼──────────────────────┐
              │                      │                      │
              ▼                      ▼                      ▼
       Trip Planner          Hotel Recommendation     Tourism Insights
              │                      │                      │
              │                      │                      │
              ▼                      ▼                      ▼
       Itinerary Engine        Hotel Analytics       Demand Forecasting
              │                      │                      │
              └──────────────┬───────┴──────────────┬───────┘
                             │                      │
                             ▼                      ▼
                       PostgreSQL             Open-Meteo API
                       Application Data       Weather Forecast
                             │                      │
                             └──────────┬───────────┘
                                        ▼
                               TripIQ Dashboard
```

---

# 🗄️ Database Architecture

PostgreSQL is used for persistent application-level data.

### Main entities

```text
users
  │
  ├───────────────┐
  │               │
  ▼               ▼
trips        saved destinations
  │
  ▼
trip activities
  │
  ▼
bookings
```

### PostgreSQL responsibilities

PostgreSQL stores structured application data such as:

* User accounts
* Authentication information
* User roles
* Trips
* Itinerary activities
* Saved travel information
* Booking/trip records

The processed tourism and ML datasets remain separate from transactional application data.

---

# 📂 Project Structure

```text
TripIQ-Smart-Tourism-Intelligence-Travel-Planning-System/
│
├── app.py
│
├── api.py
├── db.py
├── schema.sql
│
├── demand_forecasting.py
├── hotel_recommender.py
├── sentiment_analysis.py
├── weather_advisory.py
│
├── pyspark_processing.py
├── clean_reviews.py
├── tourism_eda.py
├── restore_reviews.py
├── trip_type_classifier.py
├── csv_to_parquet.py
│
├── etl/
│
├── data_processed/
│
├── international-tourist-trips/
│
├── requirements.txt
├── .env.example
├── .gitignore
│
└── README.md
```

---

# 🛠️ Technology Stack

| Technology           | Purpose                                  |
| -------------------- | ---------------------------------------- |
| **Python**           | Core application and analytics           |
| **PySpark**          | Large-scale data processing              |
| **PostgreSQL**       | Persistent relational application data   |
| **Machine Learning** | Demand forecasting and recommendation    |
| **VADER**            | Hotel review sentiment analysis          |
| **FastAPI**          | Backend/API services                     |
| **Streamlit**        | Interactive dashboard and user interface |
| **Open-Meteo API**   | Weather forecast and travel advisory     |
| **Render**           | Application deployment                   |

---

# 📊 Dashboard Modules

The Streamlit dashboard provides multiple modules:

### 🏠 Home

Overview of TripIQ and available tourism intelligence.

### 🔐 Login / Signup

Secure user authentication backed by PostgreSQL.

### 🧳 Trip Planner

Generate a personalized day-by-day trip itinerary.

### 🏨 Hotel Finder

Explore and filter hotel recommendations.

### 🏙️ City Insights

Explore tourism and destination-level information.

### 📈 Demand Forecast

View tourism demand forecasts.

### 👤 My Profile

View user account information.

### 💼 Admin Panel

View application and tourism-related administrative insights.

---

# 🚀 Installation & Setup

## Prerequisites

Make sure the following are installed:

* Python 3.x
* PostgreSQL
* Git

---

## 1. Clone the repository

```bash
git clone https://github.com/akshayagosavi/TripIQ-Smart-Tourism-Intelligence-Travel-Planning-System.git

cd TripIQ-Smart-Tourism-Intelligence-Travel-Planning-System
```

---

## 2. Create a virtual environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure PostgreSQL

Create a PostgreSQL database.

Example:

```text
smart_tourism
```

Copy the example file to `.env` and replace the placeholders with your local settings:

```powershell
Copy-Item .env.example .env
```

The Streamlit application reads `DATABASE_URL`. The ETL script reads these settings:

- `DB_HOST` — PostgreSQL host, usually `localhost` for a local database.
- `DB_PORT` — PostgreSQL port, usually `5432`.
- `DB_NAME` — database name, such as `smart_tourism`.
- `DB_USER` — PostgreSQL role name.
- `DB_PASSWORD` — password for that role.

`etl/run_pipeline.py` loads `.env` from the project root using `python-dotenv`. Environment variables already set in the shell take precedence. The ETL derives `data_processed` from its own file location and checks that the required CSVs exist before it creates a database engine.

**Do not commit your real database credentials to GitHub.**

`.env` is excluded by `.gitignore`; commit only the placeholder `.env.example`.

### Initialize or reset the database

Run the safe schema initializer whenever the database needs its tables and indexes created:

```bash
psql -U postgres -d smart_tourism -f schema.sql
```

`schema.sql` uses `CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS`. Re-running it does not drop or clear existing tables. It also does not alter the columns of an existing table; this project does not use it as a migration script.

For a new/empty analytics database, load the processed CSVs once after initialization:

```bash
python etl/run_pipeline.py
```

The ETL loader appends rows. It is intended for an empty or appropriately prepared analytics database. Do not run it again against already populated analytical tables: duplicate primary keys will cause the load to fail, and the loader does not truncate tables or ignore duplicate keys. Its input directory is resolved relative to the project root.
If the ETL pipeline fails partway through, some earlier chunks may already have been committed to the database. Check the affected tables before retrying. Do not assume a failed run rolled back the entire load.
Only when you intentionally want to erase and rebuild the analytics tables, first back up the database, then run:

```bash
psql -v ON_ERROR_STOP=1 -U postgres -d smart_tourism -f reset_analytics.sql
psql -U postgres -d smart_tourism -f schema.sql
python etl/run_pipeline.py
```

`reset_analytics.sql` is destructive: it removes the five analytical tables (`fact_reviews`, `fact_visits`, `dim_hotels`, `dim_destination`, `dim_time`) and their data. It does not list or drop application tables such as `users`, `trips`, `trip_activities`, `saved_destinations`, `saved_hotels`, or `bookings`. It intentionally has no `CASCADE`, so an unexpected dependency causes the reset to fail rather than deleting dependent objects. **Do not run this reset sequence unless you intend to rebuild analytics and have a backup.**

---

## 5. Run the Streamlit application

```bash
streamlit run app.py
```

The dashboard will open in your browser.

## 6. Run the FastAPI service

Open a second terminal in the project folder and run:

```bash
uvicorn api:app --host 127.0.0.1 --port 8000
```

The Streamlit trip planner calls FastAPI for hotel recommendations by city, traveller group, and hotel-class budget band. The API also serves hotel sentiment and other analytics. Open `http://127.0.0.1:8000/docs` to explore its endpoints. If the API is not running, the planner falls back to local value-score ranking.

For Render, deploy `api.py` as a separate Web Service from the same repository and branch. Use this start command:

```bash
uvicorn api:app --host 0.0.0.0 --port $PORT
```

Then set `TRIPIQ_API_URL` on the Streamlit service to the public URL of that API service. The Streamlit dashboard continues to work without a hosted PostgreSQL database, but login and trip persistence require a reachable PostgreSQL database.

---

# 🔐 Environment Variables

Example configuration:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/smart_tourism
TRIPIQ_API_URL=http://127.0.0.1:8000
```

Never commit real passwords, API credentials, or other secrets.

---

# 📁 Data

TripIQ uses processed, deployment-ready analytical files for the dashboard.

Large raw datasets and temporary processing files are kept outside the deployment repository where appropriate.

The analytical pipeline produces processed datasets used by the dashboard for:

* Tourism insights
* Demand forecasting
* Hotel recommendations
* Weather advisories
* Review analysis

---

# 🌦️ Weather Data

Weather information is obtained through the **Open-Meteo API**.

The weather workflow is:

```text
Destination
     │
     ▼
Location / Coordinates
     │
     ▼
Open-Meteo Forecast API
     │
     ▼
Weather Forecast
     │
     ▼
Weather Analysis
     │
     ▼
Travel Advisory
```

The system uses forecast information to provide travel suitability insights.

---

# 🔒 Security

TripIQ follows basic application security practices including:

* Password hashing
* Environment-based database configuration
* No hardcoded database credentials
* User-specific trip access
* Role-based application access
* Parameterized database operations

---

# 📈 Future Enhancements

Possible future improvements include:

* Real-time tourism data ingestion
* Live hotel availability and pricing
* Flight information integration
* Interactive maps and route optimization
* More advanced personalized recommendation models
* Dynamic itinerary optimization
* Additional external travel APIs
* Cloud-based data pipelines
* Automated model retraining
* Advanced tourism demand prediction

---

# 🎯 Project Outcome

TripIQ demonstrates how data engineering, analytics, machine learning, sentiment analysis, external APIs, and application development can be combined into a single tourism intelligence platform.

The system transforms raw tourism and review data into actionable insights and combines those insights with weather information and user preferences to support smarter travel planning.

---

# 👩‍💻 Author

**Akshaya Gosavi**

GitHub:
[https://github.com/akshayagosavi](https://github.com/akshayagosavi)

---

## ⭐ Project Highlights

* Tourism analytics
* PySpark data processing
* Machine Learning
* Demand forecasting
* Hotel recommendation
* VADER sentiment analysis
* Open-Meteo weather integration
* PostgreSQL-backed application
* Personalized itinerary generation
* Interactive Streamlit dashboard
* FastAPI backend
* Cloud deployment with Render

## Dashboard screenshots

![TripIQ home page](docs/Screenshots/home.png)
![Trip planner](docs/Screenshots/trip_planner1.png)
![Trip planner itinerary](docs/Screenshots/trip_planner2.png)
![Hotel finder](docs/Screenshots/hotel_finder.png)
![Demand forecast](docs/Screenshots/demand_forecast1.png)
![Demand forecast details](docs/Screenshots/demand_forecast2.png)


[1]: https://github.com/akshayagosavi/TripIQ-Smart-Tourism-Intelligence-Travel-Planning-System "GitHub - akshayagosavi/TripIQ-Smart-Tourism-Intelligence-Travel-Planning-System · GitHub"
