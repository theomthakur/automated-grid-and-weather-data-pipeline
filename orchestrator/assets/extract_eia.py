import pandas as pd
import requests
import os
import numpy as np
from dagster import asset
from datetime import datetime, timedelta

@asset
def raw_eia_load_parquet() -> None:
    """Fetches hourly electricity demand from EIA (or generates mock data if no key)."""
    api_key = os.environ.get("EIA_API_KEY")
    os.makedirs("data/raw", exist_ok=True)
    
    if api_key:
        print("Fetching real EIA data using API Key...")
        url = "https://api.eia.gov/v2/electricity/rto/region-data/data/"
        params = {
            "api_key": api_key,
            "frequency": "hourly",
            "data[0]": "value",
            "facets[respondent][]": "NYIS",
            "start": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%dT00:00:00"),
            "sort[0][column]": "period",
            "sort[0][direction]": "desc"
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()["response"]["data"]
        df = pd.DataFrame(data)
    else:
        # Generate mock data for the last 7 days
        # This allows the portfolio project to run without a user needing an API key immediately
        print("EIA_API_KEY not found. Generating mock NYISO grid data for demonstration...")
        dates = pd.date_range(end=datetime.now(), periods=24*7, freq="h")
        
        # Simulate diurnal cycle
        base_load = 15000
        cycle = np.sin(np.linspace(0, 7 * 2 * np.pi, 24 * 7)) * 3000
        noise = np.random.normal(0, 500, 24 * 7)
        values = base_load + cycle + noise
        
        df = pd.DataFrame({
            "period": dates.strftime("%Y-%m-%dT%H:00:00-0500"), # Simulated Eastern Time string
            "respondent": ["NYIS"] * (24 * 7),
            "respondent-name": ["NEW YORK INDEPENDENT SYSTEM OPERATOR"] * (24 * 7),
            "type": ["D"] * (24 * 7), # Demand
            "type-name": ["Demand"] * (24 * 7),
            "value": values,
            "value-units": ["megawatthours"] * (24 * 7)
        })
        
    df.to_parquet("data/raw/eia_load.parquet")
    print("Saved EIA load data to data/raw/eia_load.parquet")
