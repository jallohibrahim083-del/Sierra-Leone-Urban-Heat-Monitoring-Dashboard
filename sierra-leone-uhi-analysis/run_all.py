"""End-to-end execution script for the Sierra Leone Urban Heat Island (UHI) project."""

from __future__ import annotations

import json

from src.data_acquisition import generate_calibrated_sierra_leone_datasets
from src.data_cleaning import run_cleaning_pipeline
from src.eda_analysis import run_eda
from src.ml_pipeline import run_ml_pipeline
from src.statistical_analysis import run_statistical_analysis
from src.visualizations import create_all_visualizations


def main() -> None:
    print("1. Generating/loading multi-source Sierra Leone UHI datasets...")
    raw_df, ts_df = generate_calibrated_sierra_leone_datasets()
    print(f"   Raw observations: {raw_df.shape}, Time series: {ts_df.shape}")

    print("2. Running data cleaning & feature engineering...")
    clean_report = run_cleaning_pipeline()
    print("   Cleaning report:", json.dumps(clean_report))

    print("3. Running Exploratory Data Analysis (EDA)...")
    eda_summary = run_eda()
    print("   Top hottest zone:", eda_summary["top_5_hottest_zones"][0])

    print("4. Running Statistical Analysis & Hypothesis Testing...")
    stat_summary = run_statistical_analysis()
    print(
        f"   Urban Mean LST: {stat_summary['group_comparisons']['urban_mean_lst_c']} C vs "
        f"Rural Mean LST: {stat_summary['group_comparisons']['rural_mean_lst_c']} C"
    )

    print("5. Creating Geospatial & Analytical Visualizations...")
    viz_paths = create_all_visualizations()
    print(f"   Saved {len(viz_paths)} visualization artifacts.")

    print("6. Training & Evaluating Machine Learning Models...")
    ml_summary = run_ml_pipeline()
    print("   Best ML Model:", ml_summary["best_model"])
    for row in ml_summary["model_comparison"]:
        print("  ", row)


if __name__ == "__main__":
    main()
