import pandas as pd
import requests
import os
from dagster import asset

@asset
def raw_weather_parquet() -> None:
    """Fetches hourly weather data from Open-Meteo and saves as Parquet."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 40.7143, # NYC
        "longitude": -74.006,
        "past_days": 7,
        "hourly": "temperature_2m,precipitation",
        "timezone": "America/New_York"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    
    df = pd.DataFrame({
        "time": data["hourly"]["time"],
        "temperature_2m": data["hourly"]["temperature_2m"],
        "precipitation": data["hourly"]["precipitation"]
    })
    
    os.makedirs("data/raw", exist_ok=True)
    df.to_parquet("data/raw/weather.parquet")
    print("Saved weather data to data/raw/weather.parquet")
