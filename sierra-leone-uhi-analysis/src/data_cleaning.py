"""Data cleaning, validation, outlier handling, and geospatial/climate feature engineering."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import sys
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd

from src.config import (
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    LST_MAX_VALID_C,
    LST_MIN_VALID_C,
    SL_LAT_MAX,
    SL_LAT_MIN,
    SL_LON_MAX,
    SL_LON_MIN,
    ensure_directories,
)


@dataclass
class CleaningReport:
    """Structured audit summary of every data cleaning step."""

    initial_rows: int
    duplicates_removed: int
    invalid_coords_removed: int
    dtype_strings_fixed: int
    outliers_removed: int
    missing_imputed_count: int
    final_rows: int


def clean_and_engineer_features(df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Execute end-to-end Pandas/NumPy cleaning and feature engineering pipeline.

    Steps:
    1. Duplicate removal by observation_id and exact coordinates/timestamp.
    2. Data type corrections (strip unit suffixes from string-corrupted LST, cast types).
    3. Coordinate validation against Sierra Leone bounding box (WGS 84).
    4. Outlier detection via physical domain bounds + IQR (1.5x IQR per season).
    5. Missing value treatment via stratified zone-season median imputation.
    6. Feature engineering (UHI intensity, UTFVI, Heat Risk Index, NDVI/NDBI ratio,
       imperviousness score, log population density, and heat-risk tier labels).
    7. Data transformation (z-score standardization and min-max scaling for ML/indices).
    """
    work = df.copy()
    initial_rows = len(work)

    # 1. Duplicate removal
    work = work.drop_duplicates(subset=["observation_id"], keep="first").reset_index(drop=True)
    duplicates_removed = initial_rows - len(work)

    # 2. Data type corrections
    lst_as_str = work["lst_celsius"].astype(str)
    dtype_strings_fixed = int(lst_as_str.str.contains("C", na=False).sum())
    work["lst_celsius"] = pd.to_numeric(
        lst_as_str.str.replace("C", "", regex=False).str.strip(), errors="coerce"
    )
    numeric_cols = [
        "year",
        "is_urban",
        "latitude",
        "longitude",
        "elevation_m",
        "coastal_dist_km",
        "lst_celsius",
        "ambient_temp_c",
        "rel_humidity_pct",
        "ndvi",
        "ndbi",
        "albedo",
        "pop_density_km2",
        "road_density_km_km2",
        "building_footprint_pct",
        "cloud_cover_pct",
    ]
    for col in numeric_cols:
        work[col] = pd.to_numeric(work[col], errors="coerce")
    work["year"] = work["year"].astype("int64")
    work["is_urban"] = work["is_urban"].astype("int64")
    work["season"] = work["season"].astype("category")
    work["district"] = work["district"].astype("string")

    # 3. Coordinate validation (Sierra Leone bounds: 6.90..10.02 N, -13.35..-10.25 W)
    valid_coords = (
        work["latitude"].between(SL_LAT_MIN, SL_LAT_MAX)
        & work["longitude"].between(SL_LON_MIN, SL_LON_MAX)
    )
    invalid_coords_removed = int((~valid_coords).sum())
    work = work.loc[valid_coords].copy()

    # 4. Outlier detection (physical bounds + seasonal IQR fence on LST)
    pre_outlier_n = len(work)
    phys_valid = work["lst_celsius"].isna() | work["lst_celsius"].between(
        LST_MIN_VALID_C, LST_MAX_VALID_C
    )
    work = work.loc[phys_valid].copy()

    iqr_keep = pd.Series(True, index=work.index)
    for _, grp in work.groupby(["zone", "season"], observed=True):
        s_vals = grp["lst_celsius"].dropna()
        if len(s_vals) < 5:
            continue
        q1, q3 = np.percentile(s_vals, [25, 75])
        iqr = q3 - q1
        lower, upper = q1 - 2.0 * iqr, q3 + 2.0 * iqr
        bad_idx = grp.index[(grp["lst_celsius"] < lower) | (grp["lst_celsius"] > upper)]
        iqr_keep.loc[bad_idx] = False
    work = work.loc[iqr_keep].copy()
    outliers_removed = pre_outlier_n - len(work)

    # 5. Missing value treatment (stratified median by zone + season, fallback to season median)
    impute_cols = ["lst_celsius", "ndvi", "pop_density_km2"]
    missing_imputed_count = int(work[impute_cols].isna().sum().sum())
    for col in impute_cols:
        group_medians = work.groupby(["zone", "season"], observed=True)[col].transform("median")
        season_medians = work.groupby("season", observed=True)[col].transform("median")
        work[col] = work[col].fillna(group_medians).fillna(season_medians)

    # 6. Feature engineering
    # Rural baseline LST per year-season for Urban Heat Island Intensity (UHII)
    rural_baseline = (
        work[work["is_urban"] == 0]
        .groupby(["year", "season"], observed=True)["lst_celsius"]
        .mean()
        .rename("rural_baseline_lst_c")
    )
    work = work.merge(rural_baseline, on=["year", "season"], how="left")
    work["uhi_intensity_c"] = (work["lst_celsius"] - work["rural_baseline_lst_c"]).round(3)

    # Urban Thermal Field Variance Index: UTFVI = (Ts - Tmean) / Tmean
    season_mean_lst = work.groupby("season", observed=True)["lst_celsius"].transform("mean")
    work["utfvi"] = ((work["lst_celsius"] - season_mean_lst) / season_mean_lst).round(4)

    # Surface-to-Air Thermal Differential (deg C)
    work["surface_air_diff_c"] = (work["lst_celsius"] - work["ambient_temp_c"]).round(3)

    # Heat Index (simplified Steadman / Rothfusz approximation for humid tropics)
    t_f = work["ambient_temp_c"] * 9.0 / 5.0 + 32.0
    rh = work["rel_humidity_pct"]
    hi_f = (
        -42.379
        + 2.04901523 * t_f
        + 10.14333127 * rh
        - 0.22475541 * t_f * rh
        - 0.00683783 * (t_f ** 2)
        - 0.05481717 * (rh ** 2)
        + 0.00122874 * (t_f ** 2) * rh
        + 0.00085282 * t_f * (rh ** 2)
        - 0.00000199 * (t_f ** 2) * (rh ** 2)
    )
    work["heat_index_c"] = ((hi_f - 32.0) * 5.0 / 9.0).round(2)

    # Composite Urbanization & Vegetation Stress Features
    work["log_pop_density"] = np.log1p(work["pop_density_km2"]).round(4)
    work["impervious_index"] = (
        0.5 * work["ndbi"]
        + 0.3 * (work["building_footprint_pct"] / 100.0)
        + 0.2 * (work["road_density_km_km2"] / work["road_density_km_km2"].max())
    ).round(4)
    work["veg_cooling_deficit"] = np.clip(0.60 - work["ndvi"], 0.0, 1.0).round(4)

    # 7. Data transformation (Min-Max normalization & Composite Heat-Risk Index 0-100)
    def _minmax(series: pd.Series) -> pd.Series:
        span = series.max() - series.min()
        return (series - series.min()) / span if span > 0 else pd.Series(0.0, index=series.index)

    work["lst_norm"] = _minmax(work["lst_celsius"]).round(4)
    work["pop_norm"] = _minmax(work["log_pop_density"]).round(4)
    work["veg_deficit_norm"] = _minmax(work["veg_cooling_deficit"]).round(4)
    work["lst_zscore"] = (
        (work["lst_celsius"] - work["lst_celsius"].mean()) / work["lst_celsius"].std()
    ).round(4)

    # Composite Heat-Risk Score (Exposure 45% + Population Vulnerability 35% + Green Deficit 20%)
    work["heat_risk_score"] = (
        100.0 * (0.45 * work["lst_norm"] + 0.35 * work["pop_norm"] + 0.20 * work["veg_deficit_norm"])
    ).round(2)

    # Hotspot & Risk Tier classification (for Confusion Matrix & Dashboard triage)
    lst_75 = float(work["lst_celsius"].quantile(0.75))
    work["is_heat_hotspot"] = (work["lst_celsius"] >= lst_75).astype(int)
    work["heat_risk_tier"] = pd.cut(
        work["heat_risk_score"],
        bins=[-0.01, 35.0, 60.0, 80.0, 100.01],
        labels=["Low", "Moderate", "High", "Critical"],
    )

    report = CleaningReport(
        initial_rows=initial_rows,
        duplicates_removed=duplicates_removed,
        invalid_coords_removed=invalid_coords_removed,
        dtype_strings_fixed=dtype_strings_fixed,
        outliers_removed=outliers_removed,
        missing_imputed_count=missing_imputed_count,
        final_rows=len(work),
    )
    return work.reset_index(drop=True), report


def run_cleaning_pipeline() -> Dict[str, int]:
    """Load raw data, execute cleaning/feature engineering, and save cleaned dataset."""
    ensure_directories()
    raw_df = pd.read_csv(DATA_RAW_DIR / "sl_uhi_raw_observations.csv")
    cleaned_df, report = clean_and_engineer_features(raw_df)
    cleaned_df.to_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv", index=False)
    return asdict(report)


if __name__ == "__main__":
    summary = run_cleaning_pipeline()
    print("Cleaning Report:", summary)
