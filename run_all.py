"""
run_all.py
----------
Entry point: runs the full pipeline end to end.
    1. Data pipeline (clean + transform)
    2. RFM segmentation
    3. KPI computation
    4. Dashboard data export
"""

from src.pipeline import run as run_pipeline
from src.segmentation import run as run_segmentation
from src.kpis import run as run_kpis
from src.generate_sample_data import generate

import sys

if __name__ == "__main__":
    use_sample = "--sample" in sys.argv or len(sys.argv) == 1

    if use_sample:
        print("=" * 55)
        print("  Generating sample data (no raw file provided)...")
        print("=" * 55)
        generate()
        filepath = "data/raw/online_retail.csv"
    else:
        filepath = sys.argv[1]

    print("\n" + "=" * 55)
    print("  STEP 1 — Data Pipeline")
    print("=" * 55)
    run_pipeline(filepath)

    print("\n" + "=" * 55)
    print("  STEP 2 — RFM Segmentation")
    print("=" * 55)
    run_segmentation()

    print("\n" + "=" * 55)
    print("  STEP 3 — KPI Computation")
    print("=" * 55)
    run_kpis()

    print("\n✅  All steps complete.")
    print("    Open dashboard/index.html in your browser to explore results.\n")
