"""Geospatial and analytical visualizations using Matplotlib, Seaborn, Plotly, and Folium."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import folium
from folium.plugins import HeatMap
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns
from shapely.geometry import box, Polygon
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint

from src.config import (
    DATA_PROCESSED_DIR,
    OUTPUT_FIGURES_DIR,
    SL_LAT_MAX,
    SL_LAT_MIN,
    SL_LON_MAX,
    SL_LON_MIN,
    ensure_directories,
)

sns.set_theme(style="whitegrid", context="notebook")


def build_district_geodataframe(df: pd.DataFrame) -> gpd.GeoDataFrame:
    """Create a clean GeoDataFrame of Sierra Leone study districts clipped to national bounds."""
    district_stats = (
        df.groupby("district", as_index=False)
        .agg(
            lat=("latitude", "mean"),
            lon=("longitude", "mean"),
            mean_lst_c=("lst_celsius", "mean"),
            dry_lst_c=("lst_celsius", lambda s: s[df.loc[s.index, "season"] == "Dry"].mean()),
            mean_uhi_c=("uhi_intensity_c", "mean"),
            mean_ndvi=("ndvi", "mean"),
            mean_pop_km2=("pop_density_km2", "mean"),
            mean_heat_risk=("heat_risk_score", "mean"),
        )
        .round(3)
    )

    # Approximate Sierra Leone national polygon for clean offline choropleth clipping
    sl_outline = Polygon(
        [
            (-13.30, 8.48), (-13.15, 8.95), (-12.90, 9.60), (-12.20, 9.98),
            (-11.20, 9.90), (-10.60, 9.20), (-10.30, 8.45), (-10.65, 7.60),
            (-11.50, 6.95), (-12.55, 7.30), (-13.05, 8.05), (-13.30, 8.48),
        ]
    )

    pts = MultiPoint([tuple(xy) for xy in zip(district_stats["lon"], district_stats["lat"])])
    envelope = box(SL_LON_MIN, SL_LAT_MIN, SL_LON_MAX, SL_LAT_MAX)
    regions = voronoi_diagram(pts, envelope=envelope)

    polygons = []
    for _, row in district_stats.iterrows():
        pt = gpd.points_from_xy([row["lon"]], [row["lat"]])[0]
        matched = next((poly for poly in regions.geoms if poly.contains(pt)), envelope)
        polygons.append(matched.intersection(sl_outline))

    gdf = gpd.GeoDataFrame(district_stats, geometry=polygons, crs="EPSG:4326")
    return gdf


def create_all_visualizations(df: pd.DataFrame | None = None) -> Dict[str, str]:
    """Generate Matplotlib, Seaborn, Plotly, and Folium visualizations for Section 8."""
    ensure_directories()
    if df is None:
        df = pd.read_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv")

    dry_df = df[df["season"] == "Dry"].copy()
    zone_agg = (
        dry_df.groupby(["zone", "district", "zone_type", "is_urban"], as_index=False)
        .agg(
            lat=("latitude", "mean"),
            lon=("longitude", "mean"),
            mean_lst_c=("lst_celsius", "mean"),
            mean_uhi_c=("uhi_intensity_c", "mean"),
            mean_ndvi=("ndvi", "mean"),
            mean_pop_km2=("pop_density_km2", "mean"),
            mean_heat_risk=("heat_risk_score", "mean"),
        )
        .round(3)
    )
    district_gdf = build_district_geodataframe(df)

    # 1. Land Surface Temperature & Freetown Urban Heat Maps (Matplotlib + Seaborn)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    sc1 = axes[0].scatter(
        dry_df["longitude"], dry_df["latitude"],
        c=dry_df["lst_celsius"], cmap="inferno", s=38, alpha=0.8, edgecolors="k", linewidths=0.2,
    )
    plt.colorbar(sc1, ax=axes[0], label="Dry-Season LST (°C)")
    for _, r in zone_agg[zone_agg["district"] != "Western Area Urban"].iterrows():
        axes[0].annotate(r["zone"].split()[0], (r["lon"], r["lat"]), fontsize=7.5, xytext=(4, 3), textcoords="offset points")
    axes[0].set_title("A. Sierra Leone National Land Surface Temperature Map (Dry Season)")
    axes[0].set_xlabel("Longitude (°W)")
    axes[0].set_ylabel("Latitude (°N)")

    ftn = dry_df[dry_df["district"].isin(["Western Area Urban", "Western Area Rural"])]
    sc2 = axes[1].scatter(
        ftn["longitude"], ftn["latitude"],
        c=ftn["uhi_intensity_c"], cmap="YlOrRd", s=55, alpha=0.85, edgecolors="k", linewidths=0.25,
    )
    plt.colorbar(sc2, ax=axes[1], label="UHI Intensity ΔT (°C vs Rural Baseline)")
    ftn_zones = zone_agg[zone_agg["district"].isin(["Western Area Urban", "Western Area Rural"])]
    for _, r in ftn_zones.iterrows():
        axes[1].annotate(r["zone"].split("&")[0].strip(), (r["lon"], r["lat"]), fontsize=7.5, xytext=(4, 3), textcoords="offset points")
    axes[1].set_title("B. Freetown Peninsula Urban Heat Island (UHI) Intensity Map")
    axes[1].set_xlabel("Longitude (°W)")
    axes[1].set_ylabel("Latitude (°N)")

    fig.suptitle("Spatial Thermal Profiling Across Sierra Leone and Greater Freetown", fontsize=13.5, fontweight="bold")
    fig.tight_layout()
    lst_uhi_png = OUTPUT_FIGURES_DIR / "viz_lst_and_uhi_maps.png"
    fig.savefig(lst_uhi_png, dpi=200)
    plt.close(fig)

    # 2. District Choropleth Map (GeoPandas + Matplotlib PNG & Plotly Interactive HTML)
    fig, ax = plt.subplots(figsize=(8.8, 7.5))
    district_gdf.plot(
        column="dry_lst_c", cmap="OrRd", linewidth=1.1, edgecolor="#222222", legend=True,
        legend_kwds={"label": "Mean Dry-Season LST (°C)"}, ax=ax,
    )
    for _, row in district_gdf.iterrows():
        centroid = row.geometry.centroid
        ax.annotate(
            f"{row['district']}\n{row['dry_lst_c']:.1f}°C",
            xy=(centroid.x, centroid.y), ha="center", fontsize=7.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.75, ec="none"),
        )
    ax.set_title("Choropleth Map: District-Level Dry-Season Land Surface Temperature", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Longitude (°W)")
    ax.set_ylabel("Latitude (°N)")
    fig.tight_layout()
    choropleth_png = OUTPUT_FIGURES_DIR / "viz_district_choropleth.png"
    fig.savefig(choropleth_png, dpi=200)
    plt.close(fig)

    geojson_dict = json.loads(district_gdf.to_json())
    fig_choro = px.choropleth(
        district_gdf,
        geojson=geojson_dict,
        locations="district",
        featureidkey="properties.district",
        color="dry_lst_c",
        color_continuous_scale="YlOrRd",
        hover_data=["mean_uhi_c", "mean_ndvi", "mean_pop_km2", "mean_heat_risk"],
        title="Sierra Leone District Choropleth: Dry-Season Land Surface Temperature (°C)",
    )
    fig_choro.update_geos(fitbounds="locations", visible=False)
    choropleth_html = OUTPUT_FIGURES_DIR / "viz_district_choropleth.html"
    fig_choro.write_html(str(choropleth_html))

    # 3. Population Density & Vegetation Cover Maps (Matplotlib)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    sc_pop = axes[0].scatter(
        zone_agg["lon"], zone_agg["lat"],
        s=np.clip(zone_agg["mean_pop_km2"] / 65.0, 45, 750),
        c=np.log1p(zone_agg["mean_pop_km2"]), cmap="PuRd", alpha=0.85, edgecolors="black", linewidths=0.6,
    )
    plt.colorbar(sc_pop, ax=axes[0], label="log(1 + Population Density / km²)")
    for _, r in zone_agg.iterrows():
        if r["mean_pop_km2"] > 8000 or r["is_urban"] == 0:
            axes[0].annotate(r["zone"].split("&")[0].strip(), (r["lon"], r["lat"]), fontsize=7, xytext=(5, 4), textcoords="offset points")
    axes[0].set_title("A. Population Density Distribution Map (WorldPop Scale)")
    axes[0].set_xlabel("Longitude (°W)")
    axes[0].set_ylabel("Latitude (°N)")

    sc_veg = axes[1].scatter(
        dry_df["longitude"], dry_df["latitude"],
        c=dry_df["ndvi"], cmap="YlGn", vmin=0.05, vmax=0.85, s=40, alpha=0.85, edgecolors="#222222", linewidths=0.2,
    )
    plt.colorbar(sc_veg, ax=axes[1], label="Dry-Season NDVI (Vegetation Cover)")
    axes[1].set_title("B. Vegetation Cover (NDVI) Spatial Map")
    axes[1].set_xlabel("Longitude (°W)")
    axes[1].set_ylabel("Latitude (°N)")

    fig.suptitle("Demographic Pressure and Green Canopy Spatial Patterns in Sierra Leone", fontsize=13.5, fontweight="bold")
    fig.tight_layout()
    pop_veg_png = OUTPUT_FIGURES_DIR / "viz_population_and_vegetation_maps.png"
    fig.savefig(pop_veg_png, dpi=200)
    plt.close(fig)

    # 4. Urban Hotspot Map (Seaborn/Matplotlib + Plotly Interactive)
    fig, ax = plt.subplots(figsize=(11, 6.5))
    tier_palette = {"Low": "#2b83ba", "Moderate": "#abdda4", "High": "#fdae61", "Critical": "#d7191c"}
    sns.scatterplot(
        data=zone_agg.assign(
            tier=pd.cut(zone_agg["mean_heat_risk"], bins=[-0.1, 35, 60, 80, 100.1], labels=["Low", "Moderate", "High", "Critical"])
        ),
        x="mean_ndvi", y="mean_lst_c", size="mean_pop_km2", hue="tier",
        palette=tier_palette, sizes=(90, 850), alpha=0.88, edgecolor="black", ax=ax,
    )
    for _, r in zone_agg.iterrows():
        ax.annotate(r["zone"].split("&")[0].strip(), (r["mean_ndvi"], r["mean_lst_c"]), fontsize=7.5, xytext=(5, 4), textcoords="offset points")
    ax.set_title("Urban Heat Hotspot Triage: Vegetation Cover vs. Dry-Season LST Scaled by Population", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Mean Dry-Season NDVI (Lower = Less Vegetation)")
    ax.set_ylabel("Mean Dry-Season LST (°C)")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", title="Heat Risk / Pop")
    fig.tight_layout()
    hotspot_png = OUTPUT_FIGURES_DIR / "viz_urban_hotspot_map.png"
    fig.savefig(hotspot_png, dpi=200)
    plt.close(fig)

    fig_plotly = px.scatter_map(
        zone_agg,
        lat="lat",
        lon="lon",
        color="mean_lst_c",
        size="mean_pop_km2",
        hover_name="zone",
        hover_data=["district", "zone_type", "mean_uhi_c", "mean_ndvi", "mean_heat_risk"],
        color_continuous_scale="Inferno",
        zoom=6.8,
        center={"lat": 8.48, "lon": -12.15},
        title="Interactive Sierra Leone Urban Heat Hotspot Map (Dry Season)",
    )
    hotspot_html = OUTPUT_FIGURES_DIR / "viz_urban_hotspot_map_plotly.html"
    fig_plotly.write_html(str(hotspot_html))

    # 5. Folium Multi-Layer Interactive Web Map
    fmap = folium.Map(location=[8.47, -12.25], zoom_start=8, tiles="OpenStreetMap")

    folium.Choropleth(
        geo_data=geojson_dict,
        name="District LST Choropleth",
        data=district_gdf,
        columns=["district", "dry_lst_c"],
        key_on="feature.properties.district",
        fill_color="YlOrRd",
        fill_opacity=0.45,
        line_opacity=0.7,
        legend_name="Mean Dry-Season LST (°C)",
    ).add_to(fmap)

    heat_data = [[r["latitude"], r["longitude"], float(r["lst_celsius"])] for _, r in dry_df.iterrows()]
    HeatMap(heat_data, name="Dry-Season Thermal HeatMap", radius=16, blur=14, min_opacity=0.35).add_to(fmap)

    hotspot_layer = folium.FeatureGroup(name="Study Zones & Heat-Risk Hotspots")
    for _, r in zone_agg.iterrows():
        color = "#d7191c" if r["mean_heat_risk"] >= 75 else ("#fdae61" if r["mean_heat_risk"] >= 55 else "#2b83ba")
        popup_html = (
            f"<b>{r['zone']}</b> ({r['district']})<br>"
            f"Zone Type: {r['zone_type']}<br>"
            f"Dry LST: <b>{r['mean_lst_c']:.2f} °C</b><br>"
            f"UHI Intensity: +{r['mean_uhi_c']:.2f} °C<br>"
            f"Mean NDVI: {r['mean_ndvi']:.3f}<br>"
            f"Pop Density: {r['mean_pop_km2']:,.0f} /km²<br>"
            f"Heat-Risk Score: <b>{r['mean_heat_risk']:.1f}/100</b>"
        )
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=float(np.clip(r["mean_heat_risk"] / 6.5, 5, 16)),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"{r['zone']}: {r['mean_lst_c']:.1f}°C",
        ).add_to(hotspot_layer)
    hotspot_layer.add_to(fmap)
    folium.LayerControl(collapsed=False).add_to(fmap)

    folium_html = OUTPUT_FIGURES_DIR / "viz_folium_sierra_leone_uhi_map.html"
    fmap.save(str(folium_html))

    return {
        "lst_uhi_png": str(lst_uhi_png),
        "choropleth_png": str(choropleth_png),
        "choropleth_html": str(choropleth_html),
        "pop_veg_png": str(pop_veg_png),
        "hotspot_png": str(hotspot_png),
        "hotspot_html": str(hotspot_html),
        "folium_html": str(folium_html),
    }


if __name__ == "__main__":
    paths = create_all_visualizations()
    print("Generated visualizations:", list(paths.keys()))
