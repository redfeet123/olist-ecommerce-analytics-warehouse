select
    trim(cast(customer_id as varchar)) as customer_id,
    trim(cast(customer_unique_id as varchar)) as customer_unique_id,
    trim(cast(customer_zip_code_prefix as varchar)) as customer_zip_code_prefix,
    lower(trim(cast(customer_city as varchar))) as customer_city,
    upper(trim(cast(customer_state as varchar))) as customer_state
from {{ source('raw', 'olist_customers_dataset') }}

