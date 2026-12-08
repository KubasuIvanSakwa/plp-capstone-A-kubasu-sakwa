
import sqlite3
import pandas as pd
from scipy import stats
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

# 1. Print Statistical Test & Discount Tier breakdown
with sqlite3.connect("data/processed/capstone.db") as conn:
    products = pd.read_sql("SELECT * FROM products", conn)

high_disc = products.loc[products["discount_tier"] == "High (>50%)", "product_rating"]
low_disc = products.loc[products["discount_tier"] == "Low (0-20%)", "product_rating"]
u_stat, p_val = stats.mannwhitneyu(high_disc, low_disc, alternative="two-sided")

print(f"High Discount (>50%): n={len(high_disc):,}, median={high_disc.median():.2f}, mean={high_disc.mean():.2f}")
print(f"Low Discount (0-20%): n={len(low_disc):,}, median={low_disc.median():.2f}, mean={low_disc.mean():.2f}")
print(f"Mann-Whitney U = {u_stat:,.0f} | p-value = {p_val:.4e}\n")

print("--- DISCOUNT TIERS ---")
print(products.groupby("discount_tier").agg(
    skus=("product_id", "count"),
    avg_price=("selling_price", "mean"),
    avg_rating=("product_rating", "mean")
).round(2))

# 2. Polish reports/stakeholder_summary.xlsx with AutoFilters & styling
xlsx_path = "reports/stakeholder_summary.xlsx"
wb = load_workbook(xlsx_path)
header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True)

for ws in wb.worksheets:
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "A2"
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)

wb.save(xlsx_path)
print("\nFormatted reports/stakeholder_summary.xlsx with AutoFilters and column widths.")