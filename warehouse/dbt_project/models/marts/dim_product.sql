-- Grain: product_id (one row per product).

with products as (
    select
        product_id,
        product_category_name,
        product_name_length,
        product_description_length,
        product_photos_qty,
        product_weight_g,
        product_length_cm,
        product_height_cm,
        product_width_cm
    from {{ ref('stg_products') }}
),

translations as (
    select
        product_category_name,
        product_category_name_english
    from {{ ref('stg_category_translation') }}
)

select
    p.product_id,
    coalesce(p.product_category_name, 'uncategorized') as product_category_name_pt,
    coalesce(t.product_category_name_english, p.product_category_name, 'uncategorized') as product_category_name_english,
    p.product_name_length,
    p.product_description_length,
    p.product_photos_qty,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm
from products p
left join translations t
    on p.product_category_name = t.product_category_name

