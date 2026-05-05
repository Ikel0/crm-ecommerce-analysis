"""
generate_sample_data.py
-----------------------
Generates a realistic synthetic e-commerce dataset
that mirrors the UCI Online Retail dataset structure.
Allows the project to run out-of-the-box without downloading external data.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

RAW_PATH = Path("data/raw")
RAW_PATH.mkdir(parents=True, exist_ok=True)

PRODUCTS = [
    ("WHITE HANGING HEART T-LIGHT HOLDER", 2.55),
    ("REGENCY CAKESTAND 3 TIER", 12.75),
    ("JUMBO BAG RED RETROSPOT", 1.65),
    ("PARTY BUNTING", 4.95),
    ("LUNCH BAG RED RETROSPOT", 1.65),
    ("ASSORTED COLOUR BIRD ORNAMENT", 1.25),
    ("POPCORN HOLDER", 0.85),
    ("PACK OF 72 RETROSPOT CAKE CASES", 0.55),
    ("STRAWBERRY CERAMIC TRINKET BOX", 3.75),
    ("NATURAL SLATE HEART CHALKBOARD", 0.85),
    ("SET OF 3 CAKE TINS PANTRY DESIGN", 4.95),
    ("MINI PAINT SET VINTAGE", 0.65),
    ("WOODEN PICTURE FRAME WHITE FINISH", 2.46),
    ("HOME BUILDING BLOCK WORD", 5.95),
    ("PINK NEW BAROQUE SMALL MIRROR", 2.95),
]

COUNTRIES = ["United Kingdom"] * 70 + [
    "Germany", "France", "EIRE", "Spain", "Netherlands",
    "Belgium", "Switzerland", "Portugal", "Australia", "Norway",
]


def generate(n_customers: int = 1_500, seed: int = 42):
    rng = np.random.default_rng(seed)
    start = datetime(2022, 12, 1)
    end   = datetime(2024, 11, 30)
    date_range = (end - start).days

    rows = []
    invoice_counter = 536365

    for cust_id in range(10000, 10000 + n_customers):
        country = rng.choice(COUNTRIES)
        n_orders = int(rng.integers(1, 20))

        for _ in range(n_orders):
            order_date = start + timedelta(days=int(rng.integers(0, date_range)))
            n_lines = int(rng.integers(1, 8))
            invoice_no = str(invoice_counter)
            invoice_counter += 1

            for _ in range(n_lines):
                desc, price = PRODUCTS[rng.integers(0, len(PRODUCTS))]
                qty = int(rng.integers(1, 25))
                # occasional noise: negative price / qty (will be cleaned)
                if rng.random() < 0.02:
                    qty = -qty
                rows.append({
                    "InvoiceNo": invoice_no,
                    "StockCode": f"8{rng.integers(1000, 9999)}",
                    "Description": desc,
                    "Quantity": qty,
                    "InvoiceDate": order_date,
                    "UnitPrice": round(price * rng.uniform(0.9, 1.1), 2),
                    "CustomerID": float(cust_id),
                    "Country": country,
                })

        # Inject some null CustomerIDs (will be cleaned)
        if rng.random() < 0.05:
            rows[-1]["CustomerID"] = float("nan")

    df = pd.DataFrame(rows)
    path = RAW_PATH / "online_retail.csv"
    df.to_csv(path, index=False)
    print(f"[sample] Generated {len(df):,} rows → {path}")
    return df


if __name__ == "__main__":
    generate()
