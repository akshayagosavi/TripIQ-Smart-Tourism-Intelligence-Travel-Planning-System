"""FastAPI endpoints for TripIQ tourism analytics."""

import os

import pandas as pd
from fastapi import FastAPI, HTTPException, Query

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data_processed")
app = FastAPI(title="TripIQ API", version="1.0")


def load_data():
    files = {
        "vfm": "hotel_vfm_scores.parquet",
        "sentiment": "agg_hotel_sentiment.parquet",
        "trip_type": "agg_trip_type_ratings.parquet",
        "recommendations": "hotel_recommendations.parquet",
        "weather": "weather_advisories.csv",
        "forecast": "demand_forecasts_2025.parquet",
    }
    datasets = {}
    for name, filename in files.items():
        path = os.path.join(DATA, filename)
        if not os.path.exists(path):
            datasets[name] = pd.DataFrame()
        elif filename.endswith(".csv"):
            datasets[name] = pd.read_csv(path)
        else:
            datasets[name] = pd.read_parquet(path)
    return datasets


data = load_data()


def records(dataframe):
    clean = dataframe.astype(object).where(pd.notna(dataframe), None)
    return clean.to_dict(orient="records")


def require_dataset(name, columns):
    """Return a processed dataset or report which required file is unavailable."""
    dataset = data.get(name)
    if dataset is None or dataset.empty or any(column not in dataset.columns for column in columns):
        raise HTTPException(
            status_code=503,
            detail=f"The processed {name} dataset is missing, empty, or incomplete.",
        )
    return dataset


@app.get("/")
def home():
    return {"message": "Welcome to the TripIQ API", "documentation": "/docs"}


@app.get("/hotels")
def get_hotels(city: str | None = None, limit: int = Query(default=20, ge=1, le=100)):
    hotels = require_dataset(
        "vfm", ["hotel_id", "hotel_name", "city", "hotel_class", "avg_rating_overall", "vfm_score"]
    ).copy()
    if city:
        hotels = hotels[hotels["city"].str.lower() == city.lower()]
    columns = ["hotel_id", "hotel_name", "city", "hotel_class", "avg_rating_overall", "vfm_score"]
    return records(hotels.sort_values("vfm_score", ascending=False).head(limit)[columns])


@app.get("/hotels/{hotel_id}")
def get_hotel(hotel_id: int):
    vfm = require_dataset(
        "vfm", ["hotel_id", "hotel_name", "city", "hotel_class", "avg_rating_overall", "vfm_score"]
    )
    sentiment = require_dataset("sentiment", ["hotel_id"])
    trip_type = require_dataset("trip_type", ["hotel_id", "trip_type"])
    hotel = vfm[vfm["hotel_id"] == hotel_id]
    if hotel.empty:
        raise HTTPException(status_code=404, detail="Hotel not found")
    result = records(hotel)[0]
    result["sentiment"] = records(sentiment[sentiment["hotel_id"] == hotel_id])
    result["trip_type_ratings"] = records(trip_type[trip_type["hotel_id"] == hotel_id])
    return result


@app.get("/recommendations")
def recommend_hotels(
    city: str = Query(..., min_length=1),
    group_type: str = Query(..., min_length=1),
    budget: str = Query(default="Any", min_length=1),
    limit: int = Query(default=10, ge=1, le=100),
):
    """Recommend by group ratings and VFM; budget means hotel-star band, not nightly price."""
    city = city.strip()
    group_type = group_type.strip()
    budget = budget.strip()
    if not city or not group_type or not budget:
        raise HTTPException(status_code=422, detail="City, group_type, and budget cannot be blank.")

    hotels_data = require_dataset(
        "vfm", [
            "hotel_id", "hotel_name", "city", "hotel_class", "num_reviews",
            "avg_rating_overall", "vfm_score",
        ]
    )
    group_data = require_dataset(
        "trip_type", ["hotel_id", "trip_type", "review_count", "avg_rating_overall"]
    )

    budget_key = budget.casefold()
    if budget_key not in {
        "any", "budget (1–2 star)", "mid-range (3 star)", "luxury (4–5 star)"
    }:
        raise HTTPException(
            status_code=422,
            detail="budget must be Any, Budget (1–2 star), Mid-range (3 star), or Luxury (4–5 star).",
        )

    hotels = hotels_data[hotels_data["city"].str.casefold() == city.casefold()].copy()
    if hotels.empty:
        raise HTTPException(status_code=404, detail="No hotels found for this city.")

    if budget_key == "budget (1–2 star)":
        hotels = hotels[hotels["hotel_class"] <= 2]
    elif budget_key == "mid-range (3 star)":
        hotels = hotels[hotels["hotel_class"].between(2.5, 3.5)]
    elif budget_key == "luxury (4–5 star)":
        hotels = hotels[hotels["hotel_class"] >= 4]

    valid_groups = set(group_data["trip_type"].dropna().str.casefold())
    if group_type.casefold() not in valid_groups:
        raise HTTPException(status_code=422, detail="Unknown group_type.")

    group_ratings = group_data
    group_ratings = group_ratings[group_ratings["trip_type"].str.casefold() == group_type.casefold()]
    group_ratings = group_ratings[["hotel_id", "review_count", "avg_rating_overall"]].rename(columns={
        "review_count": "group_review_count",
        "avg_rating_overall": "group_rating",
    })
    hotels = hotels.merge(group_ratings, on="hotel_id", how="left")
    sentiment = data.get("sentiment", pd.DataFrame())
    if "hotel_id" in sentiment.columns:
        hotels = hotels.merge(sentiment, on="hotel_id", how="left")
    hotels = hotels.sort_values(
        ["group_rating", "vfm_score"], ascending=[False, False], na_position="last"
    )
    return records(hotels.head(limit))


@app.get("/recommendations/{hotel_id}")
def get_recommendations(hotel_id: int):
    recommendations = require_dataset("recommendations", ["hotel_id", "rank"])
    recommendations = recommendations[recommendations["hotel_id"] == hotel_id]
    if recommendations.empty:
        raise HTTPException(status_code=404, detail="Recommendations not found")
    return records(recommendations.sort_values("rank"))


@app.get("/weather/{city}")
def get_weather(city: str):
    weather = require_dataset("weather", ["city", "date"])
    weather = weather[weather["city"].str.lower() == city.lower()]
    if weather.empty:
        raise HTTPException(status_code=404, detail="City not found")
    return records(weather.sort_values("date"))


@app.get("/forecast")
def get_forecast(continent: str | None = None):
    forecast = require_dataset("forecast", ["continent", "forecast_arrivals"]).copy()
    if continent:
        forecast = forecast[forecast["continent"].str.lower() == continent.lower()]
    return records(forecast.sort_values("forecast_arrivals", ascending=False))
