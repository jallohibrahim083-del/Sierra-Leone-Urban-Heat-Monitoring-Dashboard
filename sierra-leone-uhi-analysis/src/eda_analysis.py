"""Exploratory Data Analysis (EDA) visualizations and summary statistics."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.config import (
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    OUTPUT_FIGURES_DIR,
    OUTPUT_REPORTS_DIR,
    ensure_directories,
)

sns.set_theme(style="whitegrid", context="notebook")


def run_eda(df: pd.DataFrame | None = None, ts_df: pd.DataFrame | None = None) -> Dict[str, object]:
    """Generate all EDA plots (histograms, boxplots, scatterplots, correlation heatmap, urban trends)."""
    ensure_directories()
    if df is None:
        df = pd.read_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv")
    if ts_df is None:
        ts_df = pd.read_csv(DATA_RAW_DIR / "sl_climate_timeseries_2015_2025.csv")

    df = df.copy()
    df["Setting"] = np.where(df["is_urban"] == 1, "Urban / Peri-Urban", "Rural / Vegetated")

    # 1. Histograms: LST, NDVI, and Log Population Density distributions
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    sns.histplot(data=df, x="lst_celsius", hue="Setting", kde=True, bins=28, ax=axes[0], palette=["#d95f02", "#1b9e77"])
    axes[0].set_title("A. Land Surface Temperature Distribution")
    axes[0].set_xlabel("LST (°C)")

    sns.histplot(data=df, x="ndvi", hue="Setting", kde=True, bins=28, ax=axes[1], palette=["#d95f02", "#1b9e77"])
    axes[1].set_title("B. Vegetation Cover (NDVI) Distribution")
    axes[1].set_xlabel("NDVI")

    sns.histplot(data=df, x="log_pop_density", hue="Setting", kde=True, bins=25, ax=axes[2], palette=["#d95f02", "#1b9e77"])
    axes[2].set_title("C. Log Population Density Distribution")
    axes[2].set_xlabel("log(1 + Population / km²)")

    fig.suptitle("Exploratory Distributions of Thermal, Vegetation, and Demographic Variables in Sierra Leone", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_histograms.png", dpi=200)
    plt.close(fig)

    # 2. Boxplots: LST by District & Season
    order = (
        df.groupby("district")["lst_celsius"].median().sort_values(ascending=False).index.tolist()
    )
    fig, ax = plt.subplots(figsize=(13, 6))
    sns.boxplot(data=df, x="district", y="lst_celsius", hue="season", order=order, palette={"Dry": "#e66101", "Wet": "#5e3c99"}, ax=ax)
    ax.set_title("Land Surface Temperature Distribution Across Sierra Leone Districts by Season", fontsize=13, fontweight="bold")
    ax.set_xlabel("District")
    ax.set_ylabel("Land Surface Temperature (°C)")
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_boxplots_district_season.png", dpi=200)
    plt.close(fig)

    # 3. Scatterplots: NDVI vs LST, NDBI vs LST, Log Pop Density vs LST
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5))
    sns.regplot(data=df, x="ndvi", y="lst_celsius", scatter_kws={"alpha": 0.35, "s": 22, "color": "#1b9e77"}, line_kws={"color": "#b2182b", "lw": 2}, ax=axes[0])
    axes[0].set_title("A. Vegetation (NDVI) vs. LST")
    axes[0].set_xlabel("NDVI (Sentinel-2 / Landsat 8)")
    axes[0].set_ylabel("LST (°C)")

    sns.regplot(data=df, x="ndbi", y="lst_celsius", scatter_kws={"alpha": 0.35, "s": 22, "color": "#d95f02"}, line_kws={"color": "#2166ac", "lw": 2}, ax=axes[1])
    axes[1].set_title("B. Built-Up Index (NDBI) vs. LST")
    axes[1].set_xlabel("NDBI")
    axes[1].set_ylabel("LST (°C)")

    sns.regplot(data=df, x="log_pop_density", y="lst_celsius", scatter_kws={"alpha": 0.35, "s": 22, "color": "#7570b3"}, line_kws={"color": "#b2182b", "lw": 2}, ax=axes[2])
    axes[2].set_title("C. Population Density vs. LST")
    axes[2].set_xlabel("log(1 + Population / km²)")
    axes[2].set_ylabel("LST (°C)")

    fig.suptitle("Bivariate Relationships Driving Urban Heat Islands in Sierra Leone", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_scatterplots.png", dpi=200)
    plt.close(fig)

    # 4. Correlation Matrix Heatmap
    corr_cols = [
        "lst_celsius",
        "uhi_intensity_c",
        "ambient_temp_c",
        "ndvi",
        "ndbi",
        "albedo",
        "log_pop_density",
        "road_density_km_km2",
        "building_footprint_pct",
        "elevation_m",
        "coastal_dist_km",
        "heat_risk_score",
    ]
    corr_mat = df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(11, 8.5))
    mask = np.triu(np.ones_like(corr_mat, dtype=bool))
    sns.heatmap(corr_mat, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, linewidths=0.5, ax=ax)
    ax.set_title("Pearson Correlation Matrix of Thermal, Biophysical, and Urbanization Indicators", fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_correlation_heatmap.png", dpi=200)
    plt.close(fig)

    # 5. Zone x Year Dry-Season LST Heatmap
    dry_pivot = (
        df[df["season"] == "Dry"]
        .pivot_table(index="zone", columns="year", values="lst_celsius", aggfunc="mean")
    )
    dry_pivot = dry_pivot.loc[dry_pivot.mean(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(10.5, 7.5))
    sns.heatmap(dry_pivot, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.4, ax=ax)
    ax.set_title("Dry-Season Mean LST (°C) Across Sierra Leone Study Zones (2020–2025)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Study Zone")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_zone_year_heatmap.png", dpi=200)
    plt.close(fig)

    # 6. Urban Expansion & Warming Trends (2015-2025)
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.2))
    sns.lineplot(data=ts_df, x="year", y="mean_dry_lst_c", hue="city_region", marker="o", linewidth=2.2, ax=axes[0])
    axes[0].set_title("A. Dry-Season LST Warming Trajectory (2015–2025)")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Mean Dry-Season LST (°C)")
    axes[0].legend(fontsize=8, title="Region")

    sns.lineplot(data=ts_df, x="year", y="built_up_cover_pct", hue="city_region", marker="s", linewidth=2.2, ax=axes[1])
    axes[1].set_title("B. Built-Up Impervious Surface Expansion (2015–2025)")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Built-Up Cover (%)")
    axes[1].legend(fontsize=8, title="Region")

    fig.suptitle("Long-Term Urban Expansion and Thermal Trends in Sierra Leone (2015–2025)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "eda_urban_expansion_trends.png", dpi=200)
    plt.close(fig)

    # Export EDA tabular summary
    zone_summary = (
        df.groupby(["zone", "district", "zone_type"], as_index=False)
        .agg(
            mean_lst_c=("lst_celsius", "mean"),
            dry_mean_lst_c=("lst_celsius", lambda s: s[df.loc[s.index, "season"] == "Dry"].mean()),
            mean_uhi_c=("uhi_intensity_c", "mean"),
            mean_ndvi=("ndvi", "mean"),
            mean_ndbi=("ndbi", "mean"),
            mean_pop_km2=("pop_density_km2", "mean"),
            mean_heat_risk=("heat_risk_score", "mean"),
        )
        .sort_values("mean_lst_c", ascending=False)
        .round(3)
    )
    zone_summary.to_csv(OUTPUT_REPORTS_DIR / "eda_zone_summary.csv", index=False)

    summary = {
        "n_observations": int(len(df)),
        "top_5_hottest_zones": zone_summary.head(5)[["zone", "mean_lst_c", "dry_mean_lst_c", "mean_uhi_c", "mean_heat_risk"]].to_dict(orient="records"),
        "coolest_3_zones": zone_summary.tail(3)[["zone", "mean_lst_c", "dry_mean_lst_c", "mean_ndvi"]].to_dict(orient="records"),
    }
    with open(OUTPUT_REPORTS_DIR / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    out = run_eda()
    print("EDA completed. Top hotspot:", out["top_5_hottest_zones"][0])
