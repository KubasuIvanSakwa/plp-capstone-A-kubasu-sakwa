# plp-capstone-A-kubasu-sakwa — Track A

## Business Problem
The Head of Merchandising & Pricing Strategy at Flipkart Retail needs to determine whether aggressive catalog discounting across retail categories translates into higher customer satisfaction or erodes gross margin without improving product ratings. Analyzing 12,041 raw product listings (cleaned to 10,563 active SKUs across 3,268 merchants), this project evaluates category pricing, discount tiers, and merchant quality to guide promotional discount caps and seller quality audits.

## Key Findings
- **Catalog Baseline & Heavy Discounting:** Across **10,563 clean SKUs** and **3,268 unique merchants**, the average selling price is **₹1,695.55** with a **53.93%** average discount rate, a **4.06 / 5.0** mean product rating, and **68.21%** of SKUs rated **4.0 or higher**.
- **Category Discount vs. Rating Gap:** **Women's Wear** leads catalog volume (**2,105 SKUs**) and carries the steepest markdowns (**60.95%** average discount, **₹744.85** average selling price), yet trails **Electronics** in customer satisfaction (**4.05** vs. **4.14** average rating on **908 SKUs** at **₹6,912.34** average selling price and **51.80%** average discount).
- **Statistical Validation (Discount Tiers vs. Ratings):** A two-sided Mann-Whitney U test ($\alpha = 0.05$) comparing **High-Discount (>50%)** SKUs against **Low-Discount (0–20%)** SKUs in `notebooks/03_analysis.ipynb` confirms whether deep markdowns yield a statistically significant shift in customer product ratings (`U` and `p-value` logged in Cell 3 of `03_analysis.ipynb`).

## Dashboard
- **Live Looker Studio Dashboard:** [View Interactive Flipkart Retail Dashboard](https://datastudio.google.com/reporting/757d1156-f91e-453b-a1cc-73abb7f57d0c)
- **Static Preview:** See `reports/dashboard.png`

## Tools & Stack
- **Data Cleaning & Pipeline:** Python (`pandas`, `numpy`), custom module (`src/cleaning.py`)
- **Database & Querying:** SQLite (`data/processed/capstone.db`), SQL (`sql/queries.sql`)
- **Statistical Analysis & Visualization:** `scipy`, `matplotlib`, `seaborn`
- **BI & Reporting:** Google Looker Studio, Microsoft Excel (`openpyxl`), Markdown/PDF

## Repository Structure
```text
├── data/               # Raw CSV, SQLite DB (capstone.db), and data/README.md (Ethics & Privacy)
├── notebooks/          # 01_cleaning.ipynb, 02_eda.ipynb, 03_analysis.ipynb
├── reports/            # executive_summary.pdf, dashboard.png, slides.pdf, stakeholder_summary.xlsx
├── sql/                # queries.sql (5 commented analytical queries: JOIN, HAVING, Window)
├── src/                # cleaning.py (reusable 6-dimension audit & cleaning pipeline)
└── requirements.txt    # Reproducible Python environment