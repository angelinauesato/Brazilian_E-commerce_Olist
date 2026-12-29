{{
    config(
        materialized='table'
    )
}}

with generated_dates as (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('1990-01-01' as date)",
        end_date="cast('2030-01-01' as date)"
    ) }}
),

dim_dates as (

    select
        {{ dbt_utils.generate_surrogate_key(['date_day']) }} as sk_date,
        date_day as date_actual,
        extract(year from date_day) as year_actual,
        extract(month from date_day) as month_actual,
        extract(day from date_day) as day_actual,
        to_char(date_day, 'MMMM') as month_name,
        trim(to_char(date_day, 'DY')) as day_name_short,     -- e.g., Mon, Tue
        trim(to_char(date_day, 'DAY')) as day_name_full,    -- e.g., Monday
        extract(dow from date_day) as day_of_week, -- 0-6 where 0 is Sunday
        extract(quarter from date_day) as quarter,  -- noqa: RF04
        extract(doy from date_day) as day_of_year

    from generated_dates
)

select * from dim_dates
