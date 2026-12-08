import nbformat as nbf
from pathlib import Path


def write_nb(filepath: str, cells: list) -> None:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        nbf.v4.new_markdown_cell(text) if kind == "md" else nbf.v4.new_code_cell(text)
        for kind, text in cells
    ]
    Path(filepath).write_text(nbf.writes(nb), encoding="utf-8")
    print(f"Created: {filepath}")


# ---------------- NOTEBOOK 1: CLEANING & SQLITE ----------------
write_nb("notebooks/01_cleaning.ipynb", [
    ("md", r"""# Phase 1–3: Flipkart Retail Catalog Audit, Cleaning & SQLite Load

## Phase 1: Project Brief
- **Stakeholder:** Head of Merchandising & Pricing Strategy at Flipkart Retail
- **Business Question:** How do pricing and discount tiers across primary categories and merchants affect customer product ratings, and which high-volume subcategories underperform quality benchmarks despite heavy discounting?
- **Decision Informed:** Optimize promotional discount caps across categories and enforce seller quality reviews on high-SKU, sub-4.0-rated subcategories.
- **Success Criteria:** Reproducible SQLite warehouse passing all 6 data-quality checks, statistical hypothesis test at alpha = 0.05, interactive Looker Studio dashboard, and quantified stakeholder recommendations."""),
    ("code", r"""import sys
import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path("..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.cleaning import audit_data_quality, clean_flipkart_data

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = PROCESSED_DIR / "capstone.db"

csv_files = list(RAW_DIR.glob("*.csv"))
assert csv_files, f"No CSV found in {RAW_DIR}"
df_raw = pd.read_csv(csv_files[0])
print(f"Loaded {csv_files[0].name}: {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns")
display(df_raw.head(3))"""),
    ("code", r"""# Six-Dimension Data-Quality Audit (Before Cleaning)
audit_before = audit_data_quality(df_raw)
display(audit_before)"""),
    ("code", r"""# Run Reusable Cleaning Pipeline & Inspect Audit Log
products_clean, sellers_clean, log_records = clean_flipkart_data(df_raw)
cleaning_log_df = pd.DataFrame(log_records)
display(cleaning_log_df)

print(f"Clean products table: {products_clean.shape}")
print(f"Clean sellers table:  {sellers_clean.shape}")"""),
    ("code", r"""# Export Clean CSVs (for Looker Studio) & Load Relational Tables into SQLite
products_clean.to_csv(PROCESSED_DIR / "products_clean.csv", index=False)
sellers_clean.to_csv(PROCESSED_DIR / "sellers_clean.csv", index=False)

with sqlite3.connect(DB_PATH) as conn:
    products_clean.to_sql("products", conn, if_exists="replace", index=False)
    sellers_clean.to_sql("sellers", conn, if_exists="replace", index=False)
    cleaning_log_df.to_sql("cleaning_log", conn, if_exists="replace", index=False)

    verify = pd.read_sql('''
        SELECT 'products' AS table_name, COUNT(*) AS rows FROM products
        UNION ALL SELECT 'sellers', COUNT(*) FROM sellers
        UNION ALL SELECT 'cleaning_log', COUNT(*) FROM cleaning_log
    ''', conn)
    display(verify)""")
])

# ---------------- NOTEBOOK 2: EDA ----------------
write_nb("notebooks/02_eda.ipynb", [
    ("md", r"""# Phase 4: Exploratory Data Analysis (Univariate, Bivariate & Segmentation)"""),
    ("code", r"""import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
DB_PATH = Path("..") / "data" / "processed" / "capstone.db"

with sqlite3.connect(DB_PATH) as conn:
    df = pd.read_sql('''
        SELECT p.*, s.seller_name, s.seller_rating
        FROM products p
        JOIN sellers s ON p.seller_id = s.seller_id
    ''', conn)

print("Loaded joined dataset:", df.shape)
display(df[["mrp", "selling_price", "discount_percent", "product_rating", "seller_rating"]].describe().round(2))"""),
    ("code", r"""# 1. Univariate Analysis: Discount Percentage & Product Rating Distributions
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

sns.histplot(df["discount_percent"], bins=35, kde=True, ax=axes[0], color="#2563eb")
axes[0].axvline(df["discount_percent"].median(), color="#dc2626", linestyle="--", label=f"Median: {df['discount_percent'].median():.1f}%")
axes[0].set_title("Univariate: Distribution of Discount Percentage")
axes[0].set_xlabel("Discount (%)")
axes[0].legend()

sns.histplot(df["product_rating"], bins=25, kde=True, ax=axes[1], color="#0d9488")
axes[1].axvline(df["product_rating"].mean(), color="#dc2626", linestyle="--", label=f"Mean: {df['product_rating'].mean():.2f}")
axes[1].set_title("Univariate: Distribution of Product Ratings")
axes[1].set_xlabel("Product Rating (1-5)")
axes[1].legend()

plt.tight_layout()
plt.show()"""),
    ("code", r"""# 2. Bivariate Analysis: SKU Count by Category & Product Rating by Discount Tier
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

cat_counts = df["category_1"].value_counts().reset_index()
cat_counts.columns = ["category_1", "sku_count"]
sns.barplot(data=cat_counts, x="sku_count", y="category_1", ax=axes[0], color="#2563eb")
axes[0].set_title("Bivariate: Catalog SKU Count by Primary Category")
axes[0].set_xlabel("Number of Products (SKUs)")
axes[0].set_ylabel("Primary Category")

sns.boxplot(
    data=df,
    x="discount_tier",
    y="product_rating",
    order=["Low (0-20%)", "Medium (21-50%)", "High (>50%)"],
    ax=axes[1],
    color="#38bdf8",
)
axes[1].set_title("Bivariate: Product Rating Across Discount Tiers")
axes[1].set_xlabel("Discount Tier")
axes[1].set_ylabel("Product Rating")

plt.tight_layout()
plt.show()"""),
    ("code", r"""# 3. Segmentation Analysis: Average Discount % Across Top Categories & Rating Bands
top_cats = df["category_1"].value_counts().nlargest(8).index
seg = df[df["category_1"].isin(top_cats)].pivot_table(
    index="category_1",
    columns="rating_band",
    values="discount_percent",
    aggfunc="mean",
)
seg = seg[["Low (<3.0)", "Moderate (3.0-3.9)", "High (>=4.0)"]]

plt.figure(figsize=(9, 5.5))
sns.heatmap(seg, annot=True, fmt=".1f", cmap="YlGnBu")
plt.title("Segmentation: Mean Discount (%) by Category and Rating Band")
plt.tight_layout()
plt.show()""")
])

# ---------------- NOTEBOOK 3: SQL, KPIs & STATS ----------------
write_nb("notebooks/03_analysis.ipynb", [
    ("md", r"""# Phase 4: SQL Results, KPI Scorecard, Hypothesis Test & Excel Export"""),
    ("code", r"""import sqlite3
from pathlib import Path
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path("..").resolve()
DB_PATH = PROJECT_ROOT / "data" / "processed" / "capstone.db"
SQL_PATH = PROJECT_ROOT / "sql" / "queries.sql"

queries = [q.strip() for q in SQL_PATH.read_text(encoding="utf-8").split(";") if q.strip()]
results = {}

with sqlite3.connect(DB_PATH) as conn:
    for idx, q in enumerate(queries, 1):
        results[f"q{idx}"] = pd.read_sql(q, conn)
        print(f"=== SQL Query {idx} ===")
        display(results[f"q{idx}"].head(10))"""),
    ("code", r"""# KPI Scorecard with Exact Business Definitions
with sqlite3.connect(DB_PATH) as conn:
    products = pd.read_sql("SELECT * FROM products", conn)
    sellers = pd.read_sql("SELECT * FROM sellers", conn)

kpi_scorecard = pd.DataFrame([
    {"KPI": "Total Clean Catalog SKUs", "Value": f"{len(products):,}", "Definition": "COUNT(DISTINCT product_id) after deduplication & price validation"},
    {"KPI": "Unique Active Merchants", "Value": f"{len(sellers):,}", "Definition": "COUNT(DISTINCT seller_id) in normalized sellers table"},
    {"KPI": "Average Selling Price (INR)", "Value": f"₹{products['selling_price'].mean():,.2f}", "Definition": "Mean selling_price across all valid catalog SKUs"},
    {"KPI": "Average Discount Rate (%)", "Value": f"{products['discount_percent'].mean():.2f}%", "Definition": "Mean ((mrp - selling_price) / mrp) * 100 across catalog"},
    {"KPI": "Catalog Average Product Rating", "Value": f"{products['product_rating'].mean():.2f} / 5.0", "Definition": "Mean customer product_rating across all catalog SKUs"},
    {"KPI": "High-Rated SKU Share (>= 4.0)", "Value": f"{((products['product_rating'] >= 4.0).mean() * 100):.2f}%", "Definition": "Percentage of catalog SKUs achieving >= 4.0 customer rating"},
])
display(kpi_scorecard)"""),
    ("code", r"""# Statistical Hypothesis Test:
# H0: Product ratings do not differ between High-Discount (>50%) and Low-Discount (0-20%) products.
# H1: Product ratings differ significantly between High-Discount and Low-Discount products.
high_disc_ratings = products.loc[products["discount_tier"] == "High (>50%)", "product_rating"]
low_disc_ratings = products.loc[products["discount_tier"] == "Low (0-20%)", "product_rating"]

u_stat, p_val = stats.mannwhitneyu(high_disc_ratings, low_disc_ratings, alternative="two-sided")
print(f"High Discount (>50%): n={len(high_disc_ratings):,}, median rating={high_disc_ratings.median():.2f}, mean={high_disc_ratings.mean():.2f}")
print(f"Low Discount (0-20%): n={len(low_disc_ratings):,}, median rating={low_disc_ratings.median():.2f}, mean={low_disc_ratings.mean():.2f}")
print(f"Mann-Whitney U = {u_stat:,.0f}, p-value = {p_val:.4e}")

if p_val < 0.05:
    print("INTERPRETATION: Reject H0 (p < 0.05). Customer ratings differ significantly between heavy-discount (>50%) and low-discount (0-20%) products.")
else:
    print("INTERPRETATION: Fail to reject H0 (p >= 0.05). Heavy discounting does not produce a statistically significant difference in customer ratings.")"""),
    ("code", r"""# Export Stakeholder-Friendly Summary Workbook to reports/stakeholder_summary.xlsx
out_excel = PROJECT_ROOT / "reports" / "stakeholder_summary.xlsx"
with pd.ExcelWriter(out_excel, engine="openpyxl") as writer:
    results["q1"].to_excel(writer, sheet_name="Category_Overview", index=False)
    results["q2"].to_excel(writer, sheet_name="Top_Sellers", index=False)
    results["q3"].to_excel(writer, sheet_name="Underperforming_Subcats", index=False)
    kpi_scorecard.to_excel(writer, sheet_name="KPI_Scorecard", index=False)
print("Saved stakeholder Excel report to:", out_excel)""")
])