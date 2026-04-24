from dagster_dbt import DbtCliResource, dbt_assets
import os
from pathlib import Path

DBT_PROJECT_DIR = Path(__file__).parent.parent.parent / "dbt_project"

@dbt_assets(manifest=DBT_PROJECT_DIR / "target" / "manifest.json")
def dbt_pipeline_assets(context, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()
