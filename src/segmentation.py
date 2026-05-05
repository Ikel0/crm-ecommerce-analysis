"""
RFM Segmentation
----------------
Scores customers on Recency, Frequency and Monetary dimensions,
then applies K-Means clustering to assign business segments.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings("ignore")

PROCESSED_PATH = Path("data/processed")


# ─────────────────────────────────────────────
# 1. RFM SCORES (quintile-based, 1-5)
# ─────────────────────────────────────────────
def compute_rfm_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Assign a score 1-5 to each R / F / M dimension.
    Recency: lower = better → reverse ranking.
    """
    df = df.copy()

    df["R_score"] = pd.qcut(df["recency_days"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    df["F_score"] = pd.qcut(df["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    df["M_score"] = pd.qcut(df["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)

    df["RFM_score"] = df["R_score"].astype(str) + df["F_score"].astype(str) + df["M_score"].astype(str)
    df["RFM_total"] = df["R_score"] + df["F_score"] + df["M_score"]

    return df


# ─────────────────────────────────────────────
# 2. K-MEANS CLUSTERING
# ─────────────────────────────────────────────
def find_optimal_k(X_scaled: np.ndarray, k_range: range = range(2, 9)) -> int:
    """Elbow + silhouette to select best k."""
    inertias, silhouettes = [], []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, km.labels_))

    best_k = list(k_range)[np.argmax(silhouettes)]
    print(f"[rfm]   Best k = {best_k} (silhouette = {max(silhouettes):.3f})")
    return best_k


SEGMENT_LABELS = {
    0: "Champions",
    1: "Loyal Customers",
    2: "At-Risk",
    3: "Dormant",
    4: "New Customers",
    5: "Potential Loyalists",
    6: "Price-Sensitive",
    7: "Promising",
}


def assign_segment_label(cluster_id: int, cluster_stats: pd.DataFrame) -> str:
    """
    Map cluster IDs to business labels based on RFM centroids.
    Sorted by RFM_total descending so cluster 0 = best customers.
    """
    return SEGMENT_LABELS.get(cluster_id, f"Cluster {cluster_id}")


def cluster_customers(df: pd.DataFrame) -> pd.DataFrame:
    features = ["recency_days", "frequency", "monetary"]
    X = df[features].copy()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    best_k = find_optimal_k(X_scaled)
    km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    df["cluster"] = km.fit_predict(X_scaled)

    # Re-rank clusters by descending RFM_total so label 0 = Champions
    cluster_means = df.groupby("cluster")["RFM_total"].mean().sort_values(ascending=False)
    rank_map = {old: new for new, old in enumerate(cluster_means.index)}
    df["cluster"] = df["cluster"].map(rank_map)
    df["segment"] = df["cluster"].map(SEGMENT_LABELS).fillna("Other")

    print(f"[rfm]   Segments assigned:")
    print(df.groupby("segment")[["CustomerID"]].count().rename(columns={"CustomerID": "customers"}))
    return df


# ─────────────────────────────────────────────
# 3. CHURN FLAG
# ─────────────────────────────────────────────
def flag_churn(df: pd.DataFrame, churn_threshold_days: int = 180) -> pd.DataFrame:
    df["churn_risk"] = (df["recency_days"] > churn_threshold_days).map({True: "At Risk", False: "Active"})
    return df


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def run():
    df = pd.read_csv(PROCESSED_PATH / "customers.csv", parse_dates=["last_purchase_date"])
    df = compute_rfm_scores(df)
    df = cluster_customers(df)
    df = flag_churn(df)

    out = PROCESSED_PATH / "customers_segmented.csv"
    df.to_csv(out, index=False)
    print(f"\n✓ Segmentation complete → {out}\n")
    return df


if __name__ == "__main__":
    run()
