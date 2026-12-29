with source as (

    select * from {{ source('olist_raw', 'olist_order_payments') }}

),

stg_order_payments as (

    select
        order_id,
        payment_sequential as payment_method_sequence, -- e.g., 1st payment, 2nd payment
        case
            when payment_type = 'boleto' then 'invoice'
            else payment_type
        end as payment_method,
        cast(case when cast(payment_installments as integer) = 0 then 1 else cast(payment_installments as integer) end as integer) as installment_count,
        cast(payment_value as numeric(10,2)) as payment_amount

    from source

)

select * from stg_order_payments