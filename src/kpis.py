"""
KPI Computation
---------------
Computes CRM KPIs from segmented customer data:
    - Retention rate
    - Churn rate
    - Customer Lifetime Value (CLV proxy)
    - Campaign performance by segment (open/conversion rates)
    - Revenue by segment
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROCESSED_PATH = Path("data/processed")


def compute_retention_rate(df: pd.DataFrame, active_threshold_days: int = 90) -> float:
    total = len(df)
    active = (df["recency_days"] <= active_threshold_days).sum()
    return round(active / total * 100, 2)


def compute_churn_rate(df: pd.DataFrame) -> float:
    return round((df["churn_risk"] == "At Risk").sum() / len(df) * 100, 2)


def compute_clv_by_segment(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("segment")
        .agg(
            customers=("CustomerID", "count"),
            avg_clv=("clv_proxy", "mean"),
            total_revenue=("monetary", "sum"),
            avg_frequency=("frequency", "mean"),
            avg_recency=("recency_days", "mean"),
        )
        .round(2)
        .sort_values("total_revenue", ascending=False)
        .reset_index()
    )


def simulate_campaign_kpis(df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """
    Simulate campaign KPIs (open rate, CTR, conversion) per segment.
    Values are calibrated to realistic CRM benchmarks.
    """
    rng = np.random.default_rng(seed)

    benchmarks = {
        "Champions":          (0.55, 0.18, 0.12),
        "Loyal Customers":    (0.48, 0.14, 0.09),
        "Potential Loyalists":(0.40, 0.11, 0.07),
        "New Customers":      (0.35, 0.09, 0.05),
        "Promising":          (0.32, 0.08, 0.04),
        "At-Risk":            (0.22, 0.05, 0.02),
        "Price-Sensitive":    (0.28, 0.07, 0.03),
        "Dormant":            (0.12, 0.03, 0.01),
    }

    rows = []
    for seg, (open_base, ctr_base, conv_base) in benchmarks.items():
        n = len(df[df["segment"] == seg])
        if n == 0:
            continue
        rows.append({
            "segment": seg,
            "sent": n,
            "open_rate": round(min(open_base + rng.uniform(-0.03, 0.03), 1.0), 3),
            "ctr": round(min(ctr_base + rng.uniform(-0.01, 0.01), 1.0), 3),
            "conversion_rate": round(min(conv_base + rng.uniform(-0.005, 0.005), 1.0), 3),
        })

    kpis = pd.DataFrame(rows)
    kpis["opened"] = (kpis["sent"] * kpis["open_rate"]).astype(int)
    kpis["converted"] = (kpis["sent"] * kpis["conversion_rate"]).astype(int)
    return kpis


def run():
    df = pd.read_csv(PROCESSED_PATH / "customers_segmented.csv", parse_dates=["last_purchase_date"])

    retention = compute_retention_rate(df)
    churn = compute_churn_rate(df)
    clv_df = compute_clv_by_segment(df)
    campaign_df = simulate_campaign_kpis(df)

    print(f"\n📊 CRM KPIs")
    print(f"  Retention rate (90d):  {retention}%")
    print(f"  Churn rate (180d+):    {churn}%")
    print(f"\n  CLV by segment:")
    print(clv_df.to_string(index=False))
    print(f"\n  Campaign KPIs by segment:")
    print(campaign_df.to_string(index=False))

    clv_df.to_csv(PROCESSED_PATH / "kpi_clv.csv", index=False)
    campaign_df.to_csv(PROCESSED_PATH / "kpi_campaign.csv", index=False)

    summary = {
        "retention_rate": retention,
        "churn_rate": churn,
        "total_customers": len(df),
        "total_revenue": round(df["monetary"].sum(), 2),
        "avg_clv": round(df["clv_proxy"].mean(), 2),
    }
    pd.DataFrame([summary]).to_csv(PROCESSED_PATH / "kpi_summary.csv", index=False)
    print("\n✓ KPIs saved.\n")
    return summary, clv_df, campaign_df


if __name__ == "__main__":
    run()
