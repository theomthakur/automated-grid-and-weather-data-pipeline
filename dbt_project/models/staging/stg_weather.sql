with source as (
    select * from read_parquet('../data/raw/weather.parquet')
),

renamed as (
    select
        cast(time as timestamp) as weather_timestamp,
        temperature_2m as temperature_celsius,
        precipitation as precipitation_mm
    from source
)

select * from renamed
