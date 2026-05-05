"""
CRM E-commerce Pipeline
-----------------------
Cleans and transforms raw Google Merchandise Store transaction data
into an analytics-ready customer table used for RFM segmentation.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

RAW_PATH = Path("data/raw")
PROCESSED_PATH = Path("data/processed")
PROCESSED_PATH.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# 1. LOAD
# ─────────────────────────────────────────────
def load_data(filepath: str) -> pd.DataFrame:
    """Load raw transaction CSV."""
    df = pd.read_csv(filepath, parse_dates=["InvoiceDate"])
    print(f"[load]  {len(df):,} rows loaded from {filepath}")
    return df


# ─────────────────────────────────────────────
# 2. CLEAN
# ─────────────────────────────────────────────
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Drop rows with null CustomerID
    - Remove cancelled orders (InvoiceNo starting with 'C')
    - Remove negative quantities and prices
    - Deduplicate
    """
    original = len(df)

    df = df.dropna(subset=["CustomerID"])
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    df = df.drop_duplicates()

    df["CustomerID"] = df["CustomerID"].astype(int)
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    print(f"[clean] {original:,} → {len(df):,} rows after cleaning "
          f"({original - len(df):,} dropped)")
    return df


# ─────────────────────────────────────────────
# 3. TRANSFORM — aggregate to customer level
# ─────────────────────────────────────────────
def build_customer_table(df: pd.DataFrame, snapshot_date: datetime = None) -> pd.DataFrame:
    """
    Aggregate transaction data at CustomerID level.
    Returns a customer table with:
        - last_purchase_date
        - recency_days
        - frequency  (nb of distinct invoices)
        - monetary   (total revenue)
        - aov        (average order value)
        - clv_proxy  (frequency * monetary)
    """
    if snapshot_date is None:
        snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    agg = df.groupby("CustomerID").agg(
        last_purchase_date=("InvoiceDate", "max"),
        frequency=("InvoiceNo", "nunique"),
        monetary=("Revenue", "sum"),
        total_items=("Quantity", "sum"),
        country=("Country", lambda x: x.mode()[0]),
    ).reset_index()

    agg["recency_days"] = (snapshot_date - agg["last_purchase_date"]).dt.days
    agg["aov"] = agg["monetary"] / agg["frequency"]
    agg["clv_proxy"] = agg["frequency"] * agg["monetary"]

    print(f"[transform] {len(agg):,} unique customers")
    return agg


# ─────────────────────────────────────────────
# 4. SAVE
# ─────────────────────────────────────────────
def save(df: pd.DataFrame, filename: str):
    path = PROCESSED_PATH / filename
    df.to_csv(path, index=False)
    print(f"[save]  Saved → {path}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def run(filepath: str = "data/raw/online_retail.csv"):
    df_raw = load_data(filepath)
    df_clean = clean_data(df_raw)
    df_customers = build_customer_table(df_clean)
    save(df_clean, "transactions_clean.csv")
    save(df_customers, "customers.csv")
    print("\n✓ Pipeline complete.\n")
    return df_customers


if __name__ == "__main__":
    run()
