cat << 'EOF' > data/README.md
# Dataset Documentation & Ethics Statement

## 1. Data Source & Licence
- **Dataset:** Flipkart Retail Product Dataset (`flipkard_dataset.csv`)
- **Source:** Kaggle (`rohiteng/flipkart-retail-product-dataset` / referenced via `abdullahmazari/flipkart-retail-product-analysis`)
- **Licence:** Public / Educational Open Dataset (Kaggle)
- **Date Accessed:** 2026-12-08

## 2. Table Grain & Schema
During cleaning (`notebooks/01_cleaning.ipynb`), the raw 80,000-row product catalog is normalized into two relational tables in `data/processed/capstone.db`:
- **`products`:** One row per unique product listing (`product_id`). Key fields: `product_name`, `category`, `brand`, `seller_id`, `price`, `discount_percent`, `final_price`, `rating`, `review_count`, `stock_available`, `units_sold`, `listing_date`, `delivery_days`, `is_returnable`, `estimated_revenue`.
- **`sellers`:** One row per unique merchant (`seller_id`). Key fields: `seller_name`, `seller_city`.

## 3. Ethics & Privacy Statement (Section 3.23)
- **Personal & Sensitive Fields Identified:** No individual shopper PII (customer names, emails, phone numbers, or home addresses) is present in the dataset. Merchant store names (`seller`) and merchant cities (`seller_city`) represent commercial entities.
- **Remediation Applied:** Merchant names are mapped to surrogate identifiers (`seller_id`) in the `products` table so transactional analysis runs on non-identifying keys.
- **Re-identification Prevention:** All published outputs (Looker Studio dashboard, `stakeholder_summary.xlsx`, and `executive_summary.pdf`) aggregate performance by product category, brand tier, discount bracket, and city—never exposing individual customer records.
EOF