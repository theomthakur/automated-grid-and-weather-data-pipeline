with source as (
    select * from read_parquet('../data/raw/eia_load.parquet')
),

renamed as (
    select
        -- Extract up to the hour to create a clean timestamp
        cast(substr(period, 1, 13) || ':00:00' as timestamp) as load_timestamp,
        respondent as region_code,
        "respondent-name" as region_name,
        "type" as load_type,
        value as demand_mwh
    from source
)

select * from renamed
