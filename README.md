# Automated Grid & Weather Data Pipeline

An end-to-end batch data pipeline that extracts regional electrical grid load data and merges it with corresponding weather forecasts. This project is built from scratch to demonstrate a **Modern Data Stack** approach for reliable data engineering, orchestration, and dimensional modeling.

## 🚀 Tech Stack

*   **Orchestration**: [Dagster](https://dagster.io/) (Software-Defined Assets)
*   **Extraction (EL)**: Python (`requests`, `pandas`, `pyarrow`)
*   **Data Lake Storage**: Local Parquet Files
*   **Data Warehouse / Analytical Engine**: [DuckDB](https://duckdb.org/)
*   **Data Transformation (T)**: [dbt (Data Build Tool)](https://www.getdbt.com/) via `dbt-duckdb`

## 📊 Data Sources

1.  **Weather Data**: [Open-Meteo API](https://open-meteo.com/)
    *   *Free, highly reliable, and requires no API key.*
    *   Currently configured to fetch hourly temperature and precipitation for New York City.
2.  **Grid Load Data**: [US EIA API v2 (Energy Information Administration)](https://www.eia.gov/opendata/)
    *   *Requires a free API key.*
    *   **Graceful Fallback**: If an `EIA_API_KEY` environment variable is not detected, the extraction script will automatically generate highly realistic mock NYISO (New York Independent System Operator) diurnal grid load data. This allows the pipeline to be run completely out-of-the-box for demonstration purposes without any credential configuration.

## 🏗️ Architecture & Flow

1.  **Extract**: Python Dagster assets pull data from the APIs and land the raw JSON data as highly-compressed `parquet` files in the `data/raw/` directory. This acts as our Data Lake.
2.  **Load**: DuckDB acts as the compute engine, seamlessly reading the raw parquet files directly.
3.  **Transform**: dbt is orchestrated by Dagster to run SQL models against DuckDB.
    *   `stg_weather` and `stg_eia_load`: Standardize column names and cast strict timestamp data types.
    *   `fct_grid_weather_metrics`: The final data mart that joins grid load (MWh) with weather metrics (Celsius, mm) on their corresponding hourly timestamps.

## 💻 Local Setup & Execution

### 1. Environment Setup

Ensure you have Python 3.12+ installed.

```bash
# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

*(Note: If you don't have a `requirements.txt` yet, you can install the core packages manually: `pip install dagster dagster-webserver dbt-duckdb dagster-dbt requests pandas pyarrow`)*

### 2. (Optional) Set EIA API Key

If you want to use real grid data, get a free key from the EIA and export it:

```bash
export EIA_API_KEY="your_api_key_here"
```

### 3. Launch Dagster UI

Launch the Dagster webserver to view and orchestrate the pipeline:

```bash
dagster-webserver -h 0.0.0.0 -p 3000
```

1.  Navigate to `http://localhost:3000` in your web browser.
2.  Click on **Lineage** in the left-hand navigation menu.
3.  Click the **Materialize All** button in the top right corner to execute the entire ELT pipeline asynchronously.

### 4. Query the Final Data

Once the pipeline succeeds, you can query the analytical DuckDB database using Python or the DuckDB CLI:

```python
import duckdb
con = duckdb.connect("data/db/pipeline.duckdb")
print(con.execute("SELECT * FROM main.fct_grid_weather_metrics ORDER BY timestamp DESC LIMIT 5;").df())
```
