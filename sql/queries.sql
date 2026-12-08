-- QUERY 1: Primary Category Catalog Depth, Pricing, Discount & Rating Overview
SELECT
    category_1,
    COUNT(product_id) AS total_skus,
    ROUND(AVG(mrp), 2) AS avg_mrp,
    ROUND(AVG(selling_price), 2) AS avg_selling_price,
    ROUND(AVG(discount_percent), 2) AS avg_discount_pct,
    ROUND(AVG(product_rating), 2) AS avg_product_rating
FROM products
GROUP BY category_1
ORDER BY total_skus DESC;

-- QUERY 2: Multi-Table JOIN — Top Merchants by Catalog Size, Pricing & Rating
SELECT
    s.seller_id,
    s.seller_name,
    COUNT(p.product_id) AS active_skus,
    ROUND(AVG(p.selling_price), 2) AS avg_selling_price,
    ROUND(AVG(p.discount_percent), 2) AS avg_discount_offered,
    ROUND(AVG(p.product_rating), 2) AS avg_product_rating,
    s.seller_rating
FROM sellers s
INNER JOIN products p
    ON s.seller_id = p.seller_id
GROUP BY s.seller_id, s.seller_name, s.seller_rating
ORDER BY active_skus DESC
LIMIT 15;

-- QUERY 3: GROUP BY with HAVING — High-Volume Subcategories Underperforming Rating Benchmark (< 4.0)
SELECT
    category_1,
    category_3 AS subcategory,
    COUNT(product_id) AS sku_count,
    ROUND(AVG(selling_price), 2) AS avg_selling_price,
    ROUND(AVG(discount_percent), 2) AS avg_discount_pct,
    ROUND(AVG(product_rating), 2) AS avg_product_rating
FROM products
GROUP BY category_1, category_3
HAVING COUNT(product_id) >= 30
   AND AVG(product_rating) < 4.0
ORDER BY sku_count DESC;

-- QUERY 4: Window Function — Top 3 Deepest-Discounted Products Within Each Primary Category
WITH ranked_discounts AS (
    SELECT
        category_1,
        product_id,
        title,
        mrp,
        selling_price,
        discount_percent,
        product_rating,
        RANK() OVER (PARTITION BY category_1 ORDER BY discount_percent DESC, discount_amount DESC) AS discount_rank,
        ROUND(AVG(discount_percent) OVER (PARTITION BY category_1), 2) AS category_avg_discount
    FROM products
)
SELECT *
FROM ranked_discounts
WHERE discount_rank <= 3
ORDER BY category_1, discount_rank;

-- QUERY 5: Discount Tier Comparison — Catalog Share, Pricing & Customer Rating
SELECT
    discount_tier,
    COUNT(product_id) AS sku_count,
    ROUND(COUNT(product_id) * 100.0 / (SELECT COUNT(*) FROM products), 2) AS pct_of_catalog,
    ROUND(AVG(mrp), 2) AS avg_mrp,
    ROUND(AVG(selling_price), 2) AS avg_selling_price,
    ROUND(AVG(product_rating), 2) AS avg_product_rating
FROM products
GROUP BY discount_tier
ORDER BY AVG(discount_percent) ASC;