select
    lower(trim(cast(product_category_name as varchar))) as product_category_name,
    lower(trim(cast(product_category_name_english as varchar))) as product_category_name_english
from {{ source('raw', 'product_category_name_translation') }}

