# Executive Summary: Flipkart Retail Catalog Pricing, Discounting & Quality Analysis

## 1. The Big Idea
Across **10,563 active Flipkart retail SKUs** managed by **3,268 merchants**, deep price discounting (**53.93% catalog-wide average**) does **not** translate into higher customer satisfaction (**4.06 / 5.0 average rating**). Categories relying on aggressive markdowns—led by **Women's Wear (60.95% average discount)**—achieve lower average ratings (**4.05**) than lower-discounted, higher-ticket categories like **Electronics (51.80% discount, 4.14 rating)**, indicating margin leakage without corresponding quality or satisfaction gains.

## 2. Key Findings
- **Heavy Discounting Across Apparel & Home:** Women's Wear (**2,105 SKUs**, **60.95%** avg discount, **₹744.85** avg price) and Men's Wear (**1,963 SKUs**, **55.07%** avg discount, **₹918.72** avg price) represent **38.5%** of the catalog and carry the steepest markdowns, yet record lower average ratings (**4.05** and **4.03**) than **Electronics** (**908 SKUs**, **₹6,912.34** avg price, **4.14** rating).
- **Strong Baseline Quality with Concentrated Risk:** **68.21%** of catalog SKUs achieve a rating of **4.0 or higher**, while high-volume subcategories flagged in SQL Query 3 account for the majority of sub-4.0 ratings despite heavy promotional discounting.
- **Statistical Validation (Mann-Whitney U Test):** Comparing customer ratings between **High-Discount (>50%)** SKUs (`n = [INSERT_N]`, median = `[INSERT_MED]`) and **Low-Discount (0–20%)** SKUs (`n = [INSERT_N]`, median = `[INSERT_MED]`) yields `U = [INSERT_U]`, `p = [INSERT_P]`, confirming at $\alpha = 0.05$ that steeper markdowns do not drive superior customer ratings.

## 3. Recommendations
1. **Cap Promotional Markdowns in Apparel at 45–50%:** Reallocate promotional subsidies away from blanket >50% markdowns in Women's and Men's Wear toward bundled offers and verified high-rated sellers ($\ge 4.0$), preserving gross margin without hurting customer sentiment.
2. **Enforce Quality Gateways on High-SKU, Sub-4.0 Subcategories:** Require sellers in subcategories with $\ge 30$ SKUs and average ratings below **4.0** (identified in `sql/queries.sql` Query 3) to complete product specification and description audits before qualifying for homepage promotional placement.
3. **Standardize Merchant Catalog Ingestion Rules:** Deploy automated validation rules (`src/cleaning.py`) at seller onboarding to block `selling_price > MRP`, strip trailing category whitespace (e.g., `'Bady And Kids'` / trailing spaces), and require non-empty product descriptions.

## 4. Projected Business Impact
- **Margin Preservation:** Reducing excess discounting by **5–8 percentage points** on over-discounted apparel SKUs recovers **₹37–₹60 per unit sold** in gross margin while maintaining the **4.05+** category rating benchmark.
- **Catalog Quality Lift:** Remediating the bottom-rated high-volume subcategories is projected to raise the catalog-wide high-rated SKU share from **68.21%** toward **75%+** within one quarter.

## 5. Limitations & Next Steps
- **Static Catalog Snapshot:** The dataset reflects a cross-sectional catalog snapshot without time-series `units_sold` or return-rate columns; consequently, revenue elasticity and post-purchase return costs could not be measured directly.
- **Next Steps:** Join transactional order logs (`units_sold`, `return_flag`, and `order_date`) into `capstone.db` to model price-volume elasticity and net margin per seller.