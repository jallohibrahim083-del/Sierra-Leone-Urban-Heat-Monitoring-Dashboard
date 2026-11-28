"""Descriptive statistics, correlation tests, and hypothesis testing for Sierra Leone UHI."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd
from scipy import stats

from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, OUTPUT_REPORTS_DIR, ensure_directories


def run_statistical_analysis(
    df: pd.DataFrame | None = None, ts_df: pd.DataFrame | None = None
) -> Dict[str, object]:
    """Compute descriptive stats, correlations with p-values, and hypothesis tests."""
    ensure_directories()
    if df is None:
        df = pd.read_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv")
    if ts_df is None:
        ts_df = pd.read_csv(DATA_RAW_DIR / "sl_climate_timeseries_2015_2025.csv")

    key_vars = [
        "lst_celsius",
        "uhi_intensity_c",
        "ambient_temp_c",
        "ndvi",
        "ndbi",
        "pop_density_km2",
        "road_density_km_km2",
        "heat_risk_score",
    ]

    descriptive = {}
    for col in key_vars:
        s = df[col].dropna()
        descriptive[col] = {
            "mean": round(float(s.mean()), 4),
            "median": round(float(s.median()), 4),
            "std": round(float(s.std(ddof=1)), 4),
            "variance": round(float(s.var(ddof=1)), 4),
            "min": round(float(s.min()), 4),
            "max": round(float(s.max()), 4),
            "iqr": round(float(s.quantile(0.75) - s.quantile(0.25)), 4),
        }

    # Group summaries: Urban vs Rural & Dry vs Wet
    urban_lst = df.loc[df["is_urban"] == 1, "lst_celsius"]
    rural_lst = df.loc[df["is_urban"] == 0, "lst_celsius"]
    dry_lst = df.loc[df["season"] == "Dry", "lst_celsius"]
    wet_lst = df.loc[df["season"] == "Wet", "lst_celsius"]

    # Correlation analysis against LST
    corr_targets = ["ndvi", "ndbi", "log_pop_density", "road_density_km_km2", "building_footprint_pct", "elevation_m", "coastal_dist_km"]
    correlations = {}
    for col in corr_targets:
        r_pearson, p_pearson = stats.pearsonr(df["lst_celsius"], df[col])
        r_spearman, p_spearman = stats.spearmanr(df["lst_celsius"], df[col])
        correlations[col] = {
            "pearson_r": round(float(r_pearson), 4),
            "pearson_p": float(f"{p_pearson:.3e}"),
            "spearman_rho": round(float(r_spearman), 4),
            "spearman_p": float(f"{p_spearman:.3e}"),
        }

    # Hypothesis Test 1: Urban vs Rural LST (Welch's t-test + Cohen's d)
    t_urb, p_urb = stats.ttest_ind(urban_lst, rural_lst, equal_var=False)
    pooled_sd_urb = np.sqrt((urban_lst.var(ddof=1) + rural_lst.var(ddof=1)) / 2.0)
    cohen_d_urb = float((urban_lst.mean() - rural_lst.mean()) / pooled_sd_urb)

    # Hypothesis Test 2: Dry vs Wet Season LST (Welch's t-test)
    t_sea, p_sea = stats.ttest_ind(dry_lst, wet_lst, equal_var=False)

    # Hypothesis Test 3: One-Way ANOVA across study zones
    zone_groups = [grp["lst_celsius"].values for _, grp in df.groupby("zone")]
    f_zone, p_zone = stats.f_oneway(*zone_groups)

    # Hypothesis Test 4: High-Vegetation (NDVI >= 0.45) vs Low-Vegetation (NDVI < 0.25) LST
    low_veg = df.loc[df["ndvi"] < 0.25, "lst_celsius"]
    high_veg = df.loc[df["ndvi"] >= 0.45, "lst_celsius"]
    t_veg, p_veg = stats.ttest_ind(low_veg, high_veg, equal_var=False)

    # Hypothesis Test 5: Linear warming trend (2015-2025) for Freetown vs Rural Baseline
    ftn_ts = ts_df[ts_df["city_region"] == "Freetown (Western Area Urban)"]
    rur_ts = ts_df[ts_df["city_region"] == "Rural Forested Baseline"]
    ftn_slope = stats.linregress(ftn_ts["year"], ftn_ts["mean_dry_lst_c"])
    rur_slope = stats.linregress(rur_ts["year"], rur_ts["mean_dry_lst_c"])

    results = {
        "descriptive_statistics": descriptive,
        "group_comparisons": {
            "urban_mean_lst_c": round(float(urban_lst.mean()), 3),
            "urban_std_lst_c": round(float(urban_lst.std(ddof=1)), 3),
            "rural_mean_lst_c": round(float(rural_lst.mean()), 3),
            "rural_std_lst_c": round(float(rural_lst.std(ddof=1)), 3),
            "mean_uhi_effect_c": round(float(urban_lst.mean() - rural_lst.mean()), 3),
            "dry_mean_lst_c": round(float(dry_lst.mean()), 3),
            "wet_mean_lst_c": round(float(wet_lst.mean()), 3),
            "seasonal_gap_c": round(float(dry_lst.mean() - wet_lst.mean()), 3),
        },
        "correlations_with_lst": correlations,
        "hypothesis_tests": {
            "h1_urban_vs_rural_welch_t": {
                "t_statistic": round(float(t_urb), 4),
                "p_value": float(f"{p_urb:.3e}"),
                "cohens_d": round(cohen_d_urb, 3),
                "significant_at_0_05": bool(p_urb < 0.05),
            },
            "h2_dry_vs_wet_welch_t": {
                "t_statistic": round(float(t_sea), 4),
                "p_value": float(f"{p_sea:.3e}"),
                "significant_at_0_05": bool(p_sea < 0.05),
            },
            "h3_zone_differences_anova": {
                "f_statistic": round(float(f_zone), 4),
                "p_value": float(f"{p_zone:.3e}"),
                "significant_at_0_05": bool(p_zone < 0.05),
            },
            "h4_low_vs_high_vegetation_t": {
                "low_veg_mean_c": round(float(low_veg.mean()), 3),
                "high_veg_mean_c": round(float(high_veg.mean()), 3),
                "cooling_benefit_c": round(float(low_veg.mean() - high_veg.mean()), 3),
                "t_statistic": round(float(t_veg), 4),
                "p_value": float(f"{p_veg:.3e}"),
                "significant_at_0_05": bool(p_veg < 0.05),
            },
            "h5_freetown_warming_trend_2015_2025": {
                "freetown_slope_c_per_yr": round(float(ftn_slope.slope), 4),
                "freetown_r2": round(float(ftn_slope.rvalue ** 2), 4),
                "freetown_p_value": float(f"{ftn_slope.pvalue:.3e}"),
                "rural_slope_c_per_yr": round(float(rur_slope.slope), 4),
                "rural_p_value": float(f"{rur_slope.pvalue:.3e}"),
            },
        },
    }

    with open(OUTPUT_REPORTS_DIR / "statistical_summary.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    return results


if __name__ == "__main__":
    res = run_statistical_analysis()
    print("Mean Urban vs Rural LST:", res["group_comparisons"]["urban_mean_lst_c"], "vs", res["group_comparisons"]["rural_mean_lst_c"])
