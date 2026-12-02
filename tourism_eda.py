"""Rebuild tourism, hotel, destination, and calendar tables from data_raw."""

import ast
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).parent
RAW = ROOT / "data_raw"
PROCESSED = ROOT / "data_processed"
REGION_TO_CONTINENT = {
    "Africa": "Africa",
    "Asia": "Asia",
    "Europe": "Europe",
    "Oceania": "Oceania",
    "North America": "Americas",
    "South America": "Americas",
}


def parse_address(value):
    """Extract hotel city, state, country, and street from the address field."""
    try:
        address = ast.literal_eval(value)
    except (ValueError, SyntaxError, TypeError):
        address = {}
    return pd.Series({
        "city": address.get("locality"),
        "state": address.get("region"),
        "hotel_country": address.get("country-name"),
        "street": address.get("street-address"),
    })


def main():
    PROCESSED.mkdir(exist_ok=True)

    # Clean the country-year tourist arrival data.
    visits = pd.read_csv(RAW / "international-tourist-trips.csv")
    visits = visits.dropna(subset=["Code"]).rename(columns={
        "Entity": "country",
        "Code": "iso_code",
        "Year": "year",
        "Arrivals of tourists from abroad": "arrivals",
    })
    visits["continent"] = visits["World region according to OWID"].map(REGION_TO_CONTINENT)
    visits["data_status"] = visits["year"].apply(
        lambda year: "preliminary" if year >= 2023 else "confirmed"
    )
    visits = visits.drop(columns="World region according to OWID")
    visits.to_csv(PROCESSED / "fact_visits.csv", index=False)

    # Clean hotel listings and unpack their address dictionaries.
    hotels = pd.read_csv(RAW / "offerings.csv")
    address = hotels["address"].apply(parse_address)
    hotels = pd.concat([hotels.reset_index(drop=True), address], axis=1)
    hotels = hotels.drop(columns=["phone", "address", "url"], errors="ignore")
    hotels["hotel_class"] = hotels["hotel_class"].fillna(hotels["hotel_class"].median())
    hotels = hotels.rename(columns={"id": "offering_id", "name": "hotel_name"})
    hotels.to_csv(PROCESSED / "dim_hotels.csv", index=False)

    # Combine country and hotel-city destinations into one dimension table.
    countries = visits[["country", "iso_code", "continent"]].drop_duplicates().copy()
    countries["destination_type"] = "country"
    countries["city"] = None
    countries["hotel_country"] = None

    cities = hotels[["city", "state", "hotel_country"]].drop_duplicates().dropna(subset=["city"]).copy()
    cities["destination_type"] = "hotel_city"
    cities["country"] = cities["hotel_country"]
    cities["iso_code"] = None
    cities["continent"] = None

    countries.insert(0, "destination_id", [f"D_C_{i:04d}" for i in range(1, len(countries) + 1)])
    cities.insert(0, "destination_id", [f"D_H_{i:04d}" for i in range(1, len(cities) + 1)])
    pd.concat([countries, cities], ignore_index=True).to_csv(
        PROCESSED / "dim_destination.csv", index=False
    )

    # Create one calendar row for every month from 1995 through 2024.
    calendar = []
    for year in range(1995, 2025):
        for month in range(1, 13):
            season = (
                "Winter" if month in (12, 1, 2) else
                "Spring" if month in (3, 4, 5) else
                "Summer" if month in (6, 7, 8) else "Autumn"
            )
            calendar.append({
                "time_id": f"{year}{month:02d}",
                "year": year,
                "month": month,
                "quarter": (month - 1) // 3 + 1,
                "season": season,
                "is_peak_travel": int(month in (6, 7, 8, 12)),
            })
    pd.DataFrame(calendar).to_csv(PROCESSED / "dim_time.csv", index=False)

    print("Rebuilt base tables in data_processed:")
    for name in ("fact_visits.csv", "dim_hotels.csv", "dim_destination.csv", "dim_time.csv"):
        print(f"- {name}")
    print("Kept the cleaned fact_reviews.csv created by clean_reviews.py.")


if __name__ == "__main__":
    main()
