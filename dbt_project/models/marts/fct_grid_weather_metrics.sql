{{ config(materialized='table') }}

with load_data as (
    select * from {{ ref('stg_eia_load') }}
),

weather_data as (
    select * from {{ ref('stg_weather') }}
)

select
    l.load_timestamp as timestamp,
    l.region_code,
    l.demand_mwh,
    w.temperature_celsius,
    w.precipitation_mm
from load_data l
left join weather_data w
    on l.load_timestamp = w.weather_timestamp
order by l.load_timestamp desc
