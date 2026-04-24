import os
from pathlib import Path
from dagster import Definitions, load_assets_from_modules, define_asset_job, ScheduleDefinition
from dagster_dbt import DbtCliResource

from .assets import extract_eia, extract_weather, dbt

# Load all python assets
python_assets = load_assets_from_modules([extract_eia, extract_weather])
# Load dbt assets
dbt_assets_obj = [dbt.dbt_pipeline_assets]

all_assets = python_assets + dbt_assets_obj

# Define a job that runs everything
pipeline_job = define_asset_job(
    name="grid_weather_pipeline_job",
    selection="*",
)

# Schedule it to run daily
daily_schedule = ScheduleDefinition(
    job=pipeline_job,
    cron_schedule="0 0 * * *",
)

DBT_PROJECT_DIR = Path(__file__).parent.parent / "dbt_project"

defs = Definitions(
    assets=all_assets,
    schedules=[daily_schedule],
    resources={
        "dbt": DbtCliResource(project_dir=os.fspath(DBT_PROJECT_DIR)),
    },
)
