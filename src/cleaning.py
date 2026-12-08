import pandas as pd
import numpy as np
from typing import Dict, List, Tuple


def _parse_currency(series: pd.Series) -> pd.Series:
    """Strips currency symbols (₹), commas, and whitespace, then converts to float."""
    return pd.to_numeric(
        series.astype(str).str.replace(r"[₹,\s]", "", regex=True),
        errors="coerce",
    )


def audit_data_quality(df: pd.DataFrame, table_name: str = "flipkart_catalog") -> pd.DataFrame:
    """Audits the raw Flipkart dataset across all 6 data-quality dimensions."""
    total_rows = len(df)
    findings = []

    selling = _parse_currency(df["selling_price"])
    mrp = _parse_currency(df["mrp"])
    prod_rating = pd.to_numeric(df["product_rating"], errors="coerce")
    sell_rating = pd.to_numeric(df["seller_rating"], errors="coerce")

    # 1. Completeness (missing / null values)
    missing_cells = int(df.isna().sum().sum())
    null_cols = df.columns[df.isna().any()].tolist()
    findings.append({
        "table": table_name,
        "dimension": "1. Completeness",
        "check": "Missing / Null values across all 12 columns",
        "issues_found": missing_cells,
        "pct_affected": round((missing_cells / max(total_rows * len(df.columns), 1)) * 100, 2),
        "details": f"Columns with nulls: {null_cols}" if null_cols else "No nulls found",
    })

    # 2. Uniqueness (exact duplicate rows & duplicate title + seller listings)
    exact_dupes = int(df.duplicated().sum())
    listing_dupes = int(df.duplicated(subset=["title", "seller_name", "selling_price"]).sum())
    findings.append({
        "table": table_name,
        "dimension": "2. Uniqueness",
        "check": "Exact duplicate rows & duplicate (title, seller_name, selling_price) listings",
        "issues_found": exact_dupes + listing_dupes,
        "pct_affected": round(((exact_dupes + listing_dupes) / max(total_rows, 1)) * 100, 2),
        "details": f"Exact row duplicates: {exact_dupes}; Duplicate listings: {listing_dupes}",
    })

    # 3. Validity (ratings outside [0,5] or unparseable prices)
    bad_prod_rating = int(((prod_rating < 0) | (prod_rating > 5)).sum())
    bad_sell_rating = int(((sell_rating < 0) | (sell_rating > 5)).sum())
    unparseable_price = int((selling.isna() & df["selling_price"].notna()).sum() + (mrp.isna() & df["mrp"].notna()).sum())
    findings.append({
        "table": table_name,
        "dimension": "3. Validity",
        "check": "Ratings in [0, 5] and parseable numeric currency strings",
        "issues_found": bad_prod_rating + bad_sell_rating + unparseable_price,
        "pct_affected": round(((bad_prod_rating + bad_sell_rating + unparseable_price) / max(total_rows, 1)) * 100, 2),
        "details": f"Out-of-range ratings: {bad_prod_rating + bad_sell_rating}; Unparseable prices: {unparseable_price}",
    })

    # 4. Accuracy (non-positive prices or selling_price exceeding MRP)
    non_pos_price = int(((selling <= 0) | (mrp <= 0)).sum())
    exceeds_mrp = int((selling > mrp).sum())
    findings.append({
        "table": table_name,
        "dimension": "4. Accuracy",
        "check": "Positive prices and selling_price <= MRP",
        "issues_found": non_pos_price + exceeds_mrp,
        "pct_affected": round(((non_pos_price + exceeds_mrp) / max(total_rows, 1)) * 100, 2),
        "details": f"Zero/negative prices: {non_pos_price}; selling_price > mrp: {exceeds_mrp}",
    })

    # 5. Consistency (leading/trailing whitespace in text columns like 'Cricket ')
    ws_issues = 0
    for col in df.select_dtypes(include=["object", "string"]).columns:
        s = df[col].dropna().astype(str)
        ws_issues += int((s != s.str.strip()).sum())
    findings.append({
        "table": table_name,
        "dimension": "5. Consistency",
        "check": "Extra leading/trailing whitespace in text fields",
        "issues_found": ws_issues,
        "pct_affected": round((ws_issues / max(total_rows, 1)) * 100, 2),
        "details": f"Text cells with extra whitespace: {ws_issues}",
    })

    # 6. Timeliness (missing row-level scrape timestamp in static catalog snapshot)
    has_timestamp = any("date" in c.lower() or "time" in c.lower() for c in df.columns)
    findings.append({
        "table": table_name,
        "dimension": "6. Timeliness",
        "check": "Presence of row-level listing/scrape timestamp",
        "issues_found": 0 if has_timestamp else total_rows,
        "pct_affected": 0.0 if has_timestamp else 100.0,
        "details": "Timestamp column present" if has_timestamp else "Static catalog export lacks row-level timestamp (anchored to access date 2026-12-08)",
    })

    return pd.DataFrame(findings)


def clean_flipkart_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, List[Dict]]:
    """
    Cleans raw Flipkart catalog data and returns (products_df, sellers_df, cleaning_log).
    """
    clean_df = df.copy()
    log: List[Dict] = []

    def add_log(step: str, before: int, after: int, affected: int, reason: str) -> None:
        log.append({
            "step": step,
            "rows_before": before,
            "rows_after": after,
            "affected_count": affected,
            "justification": reason,
        })

    # 1. Trim whitespace and standardize category text casing
    rows_before = len(clean_df)
    trimmed_cells = 0
    for col in clean_df.select_dtypes(include=["object", "string"]).columns:
        mask = clean_df[col].notna()
        s = clean_df.loc[mask, col].astype(str)
        trimmed = s.str.strip()
        trimmed_cells += int((s != trimmed).sum())
        clean_df.loc[mask, col] = trimmed
    for col in ["category_1", "category_2", "category_3"]:
        clean_df[col] = clean_df[col].fillna("Uncategorized").str.title()
    add_log(
        "Trim whitespace & standardize categories",
        rows_before,
        len(clean_df),
        trimmed_cells,
        "Removed trailing whitespace (e.g., 'Cricket ') and standardized casing so categories group cleanly.",
    )

    # 2. Parse currency strings (₹1,615 -> 1615.0) and numeric ratings
    rows_before = len(clean_df)
    clean_df["selling_price"] = _parse_currency(clean_df["selling_price"])
    clean_df["mrp"] = _parse_currency(clean_df["mrp"])
    clean_df["product_rating"] = pd.to_numeric(clean_df["product_rating"], errors="coerce")
    clean_df["seller_rating"] = pd.to_numeric(clean_df["seller_rating"], errors="coerce")
    clean_df = clean_df.dropna(subset=["selling_price", "mrp", "title"]).copy()
    add_log(
        "Parse currency & numeric ratings",
        rows_before,
        len(clean_df),
        rows_before - len(clean_df),
        "Stripped '₹' and commas to convert selling_price and mrp to floats; dropped rows missing core price/title.",
    )

    # 3. Remove duplicate listings and assign surrogate primary key product_id
    rows_before = len(clean_df)
    clean_df = clean_df.drop_duplicates()
    clean_df = clean_df.drop_duplicates(subset=["title", "seller_name", "selling_price"], keep="first").copy()
    clean_df.insert(0, "product_id", ["PROD_" + str(i + 1).zfill(5) for i in range(len(clean_df))])
    add_log(
        "Deduplicate listings & generate product_id",
        rows_before,
        len(clean_df),
        rows_before - len(clean_df),
        "Removed duplicate product-seller listings and generated unique product_id keys.",
    )

    # 4. Enforce valid price & rating bounds (selling_price > 0, selling_price <= mrp, ratings in [0, 5])
    rows_before = len(clean_df)
    valid_mask = (
        (clean_df["selling_price"] > 0)
        & (clean_df["mrp"] >= clean_df["selling_price"])
        & (clean_df["product_rating"].isna() | clean_df["product_rating"].between(0, 5))
        & (clean_df["seller_rating"].isna() | clean_df["seller_rating"].between(0, 5))
    )
    clean_df = clean_df[valid_mask].copy()
    add_log(
        "Enforce valid price & rating bounds",
        rows_before,
        len(clean_df),
        rows_before - len(clean_df),
        "Removed records where selling_price <= 0, selling_price > MRP, or ratings fell outside [0, 5].",
    )

    # 5. Impute missing non-critical fields & track description completeness
    rows_before = len(clean_df)
    clean_df["has_description"] = clean_df["description"].notna().astype(int)
    clean_df["description"] = clean_df["description"].fillna("No description provided")
    clean_df["highlights"] = clean_df["highlights"].fillna("No highlights provided")
    clean_df["seller_name"] = clean_df["seller_name"].fillna("Unknown Seller")

    # Impute missing ratings with category median so valid priced SKUs are retained
    missing_ratings = int(clean_df["product_rating"].isna().sum() + clean_df["seller_rating"].isna().sum())
    clean_df["product_rating"] = clean_df["product_rating"].fillna(
        clean_df.groupby("category_1")["product_rating"].transform("median")
    ).fillna(clean_df["product_rating"].median())
    clean_df["seller_rating"] = clean_df["seller_rating"].fillna(clean_df["seller_rating"].median())
    add_log(
        "Impute missing descriptions & ratings",
        rows_before,
        len(clean_df),
        missing_ratings,
        "Retained catalog SKUs by imputing missing ratings with category median and flagging description presence.",
    )

    # 6. Feature engineering: discount_amount, discount_percent, discount_tier, rating_band
    clean_df["discount_amount"] = (clean_df["mrp"] - clean_df["selling_price"]).round(2)
    clean_df["discount_percent"] = ((clean_df["discount_amount"] / clean_df["mrp"]) * 100).round(2)
    clean_df["discount_tier"] = pd.cut(
        clean_df["discount_percent"],
        bins=[-0.01, 20, 50, 100],
        labels=["Low (0-20%)", "Medium (21-50%)", "High (>50%)"],
    ).astype(str)
    clean_df["rating_band"] = pd.cut(
        clean_df["product_rating"],
        bins=[-0.01, 2.99, 3.99, 5.0],
        labels=["Low (<3.0)", "Moderate (3.0-3.9)", "High (>=4.0)"],
    ).astype(str)
    add_log(
        "Engineer discount & rating features",
        len(clean_df),
        len(clean_df),
        len(clean_df),
        "Computed discount_amount, discount_percent, discount_tier, and rating_band for SQL & statistical analysis.",
    )

    # 7. Normalize into relational 'sellers' and 'products' tables (drop raw image URLs from warehouse tables)
    sellers_df = (
        clean_df.groupby("seller_name", as_index=False)
        .agg(
            seller_rating=("seller_rating", "mean"),
            catalog_sku_count=("product_id", "count"),
        )
        .sort_values("catalog_sku_count", ascending=False)
        .reset_index(drop=True)
    )
    sellers_df["seller_rating"] = sellers_df["seller_rating"].round(2)
    sellers_df.insert(0, "seller_id", ["SEL_" + str(i + 1).zfill(4) for i in range(len(sellers_df))])

    products_df = clean_df.merge(sellers_df[["seller_id", "seller_name"]], on="seller_name", how="left")
    keep_cols = [
        "product_id",
        "title",
        "category_1",
        "category_2",
        "category_3",
        "seller_id",
        "mrp",
        "selling_price",
        "discount_amount",
        "discount_percent",
        "discount_tier",
        "product_rating",
        "rating_band",
        "has_description",
    ]
    products_df = products_df[keep_cols].reset_index(drop=True)

    return products_df, sellers_df, log