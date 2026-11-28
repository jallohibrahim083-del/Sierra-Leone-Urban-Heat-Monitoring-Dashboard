"""Sierra Leone Urban Heat Monitoring Dashboard (Streamlit Application)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import folium
from folium.plugins import HeatMap
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    OUTPUT_MODELS_DIR,
    OUTPUT_REPORTS_DIR,
)

st.set_page_config(
    page_title="Sierra Leone Urban Heat Monitoring Dashboard",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv")
    ts = pd.read_csv(DATA_RAW_DIR / "sl_climate_timeseries_2015_2025.csv")
    with open(OUTPUT_REPORTS_DIR / "statistical_summary.json", "r", encoding="utf-8") as f:
        stats_summary = json.load(f)
    with open(OUTPUT_MODELS_DIR / "ml_metrics.json", "r", encoding="utf-8") as f:
        ml_metrics = json.load(f)
    return df, ts, stats_summary, ml_metrics


@st.cache_resource
def load_model():
    return joblib.load(OUTPUT_MODELS_DIR / "best_uhi_model.joblib")


def build_interactive_folium_map(filtered_df: pd.DataFrame) -> folium.Map:
    zone_agg = (
        filtered_df.groupby(["zone", "district", "zone_type"], as_index=False)
        .agg(
            lat=("latitude", "mean"),
            lon=("longitude", "mean"),
            lst_c=("lst_celsius", "mean"),
            uhi_c=("uhi_intensity_c", "mean"),
            ndvi=("ndvi", "mean"),
            pop_km2=("pop_density_km2", "mean"),
            risk=("heat_risk_score", "mean"),
        )
    )
    center_lat = float(zone_agg["lat"].mean()) if len(zone_agg) else 8.47
    center_lon = float(zone_agg["lon"].mean()) if len(zone_agg) else -12.25
    m = folium.Map(location=[center_lat, center_lon], zoom_start=8, tiles="OpenStreetMap")

    heat_pts = [[r["latitude"], r["longitude"], float(r["lst_celsius"])] for _, r in filtered_df.iterrows()]
    if heat_pts:
        HeatMap(heat_pts, radius=15, blur=13, min_opacity=0.35, name="Thermal HeatMap").add_to(m)

    for _, r in zone_agg.iterrows():
        color = "#d7191c" if r["risk"] >= 75 else ("#fdae61" if r["risk"] >= 55 else "#2b83ba")
        popup = (
            f"<b>{r['zone']}</b> ({r['district']})<br>"
            f"Mean LST: <b>{r['lst_c']:.2f} °C</b><br>"
            f"UHI Intensity: +{r['uhi_c']:.2f} °C<br>"
            f"NDVI: {r['ndvi']:.3f}<br>"
            f"Pop Density: {r['pop_km2']:,.0f}/km²<br>"
            f"Heat Risk Score: <b>{r['risk']:.1f}/100</b>"
        )
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=float(np.clip(r["risk"] / 6.0, 5, 16)),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.82,
            popup=folium.Popup(popup, max_width=250),
            tooltip=f"{r['zone']} ({r['lst_c']:.1f}°C)",
        ).add_to(m)

    folium.LayerControl().add_to(m)
    return m


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table without requiring tabulate."""
    headers = [str(col) for col in df.columns]
    header_row = "| " + " | ".join(headers) + " |"
    separator_row = "| " + " | ".join("---" for _ in headers) + " |"
    data_rows = [
        "| " + " | ".join(str(val) for val in row) + " |"
        for row in df.itertuples(index=False, name=None)
    ]
    return "\n".join([header_row, separator_row, *data_rows])


def main() -> None:
    st.markdown(
        "<style>.stAppDeployButton, [data-testid='stAppDeployButton'] { display: none !important; }</style>",
        unsafe_allow_html=True,
    )
    df, ts_df, stats_summary, ml_metrics = load_data()
    model = load_model()

    st.title("🌡️ Sierra Leone Urban Heat Monitoring Dashboard")
    st.markdown(
        "**Analyzing Urban Heat Islands (UHIs) in Sierra Leone** using open-source satellite, "
        "demographic, and climate data to support **SDG 11 (Sustainable Cities)** and **SDG 13 (Climate Action)**."
    )

    # Sidebar Filters
    st.sidebar.header("Dashboard Controls")
    seasons = st.sidebar.multiselect(
        "Season", options=sorted(df["season"].unique()), default=["Dry"]
    )
    years = st.sidebar.slider(
        "Observation Years",
        min_value=int(df["year"].min()),
        max_value=int(df["year"].max()),
        value=(2022, int(df["year"].max())),
    )
    districts = st.sidebar.multiselect(
        "Districts",
        options=sorted(df["district"].unique()),
        default=sorted(df["district"].unique()),
    )

    filtered = df[
        df["season"].isin(seasons if seasons else df["season"].unique())
        & df["year"].between(years[0], years[1])
        & df["district"].isin(districts if districts else df["district"].unique())
    ].copy()

    if filtered.empty:
        st.warning("No observations match the selected filters. Adjust sidebar selections.")
        return

    # KPI Row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Mean LST", f"{filtered['lst_celsius'].mean():.2f} °C")
    c2.metric("Peak Zone LST", f"{filtered['lst_celsius'].max():.2f} °C")
    c3.metric(
        "Mean Urban UHI ΔT",
        f"+{filtered.loc[filtered['is_urban'] == 1, 'uhi_intensity_c'].mean():.2f} °C",
    )
    c4.metric("Mean NDVI", f"{filtered['ndvi'].mean():.3f}")
    c5.metric(
        "Critical/High Risk Share",
        f"{(filtered['heat_risk_score'] >= 60).mean() * 100:.1f}%",
    )

    tab_map, tab_hotspots, tab_predict, tab_compare, tab_sdg, tab_reports = st.tabs(
        [
            "🗺️ Interactive Map",
            "🔥 Hotspot Analytics",
            "🤖 Heat-Risk Prediction",
            "🏘️ Neighborhood Comparison",
            "🎯 SDG 11 & 13 Indicators",
            "📥 Downloadable Reports",
        ]
    )

    # Tab 1: Interactive Map
    with tab_map:
        st.subheader("Geospatial Thermal & Vulnerability Map of Sierra Leone")
        st.caption("Red markers indicate Critical heat-risk zones (Score ≥ 75); orange indicates High (55–74); blue indicates Moderate/Low.")
        fmap = build_interactive_folium_map(filtered)
        st_folium(fmap, width=None, height=540, returned_objects=[])

    # Tab 2: Temperature Hotspot Visualization
    with tab_hotspots:
        st.subheader("Temperature Hotspot Ranking & Urban Warming Trends")
        zone_rank = (
            filtered.groupby(["zone", "district", "zone_type"], as_index=False)
            .agg(
                mean_lst_c=("lst_celsius", "mean"),
                mean_uhi_c=("uhi_intensity_c", "mean"),
                mean_ndvi=("ndvi", "mean"),
                mean_heat_risk=("heat_risk_score", "mean"),
                mean_pop_km2=("pop_density_km2", "mean"),
            )
            .sort_values("mean_lst_c", ascending=False)
        )
        col_a, col_b = st.columns(2)
        with col_a:
            fig_bar = px.bar(
                zone_rank.head(12),
                x="mean_lst_c",
                y="zone",
                color="mean_heat_risk",
                orientation="h",
                color_continuous_scale="YlOrRd",
                title="Top 12 Hottest Zones (Mean LST °C)",
                labels={"mean_lst_c": "Mean LST (°C)", "zone": "Zone", "mean_heat_risk": "Heat Risk"},
            )
            fig_bar.update_layout(yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_bar, width="stretch")
        with col_b:
            fig_scatter = px.scatter(
                zone_rank,
                x="mean_ndvi",
                y="mean_lst_c",
                size="mean_pop_km2",
                color="mean_uhi_c",
                hover_name="zone",
                color_continuous_scale="Inferno",
                title="Vegetation Cooling Effect vs. Surface Temperature",
                labels={"mean_ndvi": "Mean NDVI", "mean_lst_c": "Mean LST (°C)", "mean_uhi_c": "UHI ΔT (°C)"},
            )
            st.plotly_chart(fig_scatter, width="stretch")

        fig_trend = px.line(
            ts_df,
            x="year",
            y="mean_dry_lst_c",
            color="city_region",
            markers=True,
            title="Long-Term Dry-Season Warming Trajectory (2015–2025)",
            labels={"year": "Year", "mean_dry_lst_c": "Mean Dry-Season LST (°C)", "city_region": "City / Region"},
        )
        st.plotly_chart(fig_trend, width="stretch")

    # Tab 3: Heat-Risk Prediction Simulator
    with tab_predict:
        st.subheader(f"AI Heat-Risk & Intervention Simulator ({ml_metrics['best_model']})")
        st.markdown(
            "Simulate how urban planning interventions (e.g., urban tree planting to raise NDVI, "
            "cool roofs to raise albedo, or zoning density controls) alter predicted Land Surface Temperature."
        )
        p1, p2, p3 = st.columns(3)
        with p1:
            in_ndvi = st.slider("Vegetation Cover (NDVI)", 0.05, 0.85, 0.18, 0.02)
            in_ndbi = st.slider("Built-Up Index (NDBI)", -0.30, 0.60, 0.38, 0.02)
            in_albedo = st.slider("Surface Albedo (Cool Roofs)", 0.08, 0.35, 0.15, 0.01)
            in_season = st.selectbox("Season", ["Dry", "Wet"])
        with p2:
            in_pop = st.number_input("Population Density (people/km²)", 50, 45000, 22000, step=500)
            in_road = st.slider("Road Density (km/km²)", 0.5, 22.0, 15.0, 0.5)
            in_bldg = st.slider("Building Footprint (%)", 5.0, 85.0, 52.0, 2.0)
            in_urban = st.selectbox("Urban Setting", [1, 0], format_func=lambda x: "Urban / Peri-Urban" if x == 1 else "Rural")
        with p3:
            in_elev = st.slider("Elevation (m)", 5, 450, 25, 5)
            in_coast = st.slider("Coastal Distance (km)", 0.2, 220.0, 1.5, 0.5)
            in_amb = st.slider("Ambient Air Temp (°C)", 23.0, 34.0, 30.0, 0.2)
            in_rh = st.slider("Relative Humidity (%)", 40.0, 95.0, 64.0, 1.0)

        sim_input = pd.DataFrame(
            [
                {
                    "ndvi": in_ndvi,
                    "ndbi": in_ndbi,
                    "albedo": in_albedo,
                    "log_pop_density": float(np.log1p(in_pop)),
                    "road_density_km_km2": in_road,
                    "building_footprint_pct": in_bldg,
                    "elevation_m": in_elev,
                    "coastal_dist_km": in_coast,
                    "ambient_temp_c": in_amb,
                    "rel_humidity_pct": in_rh,
                    "is_urban": in_urban,
                    "year": 2025,
                    "season": in_season,
                }
            ]
        )
        pred_lst = float(model.predict(sim_input)[0])

        # Compute simulated green-intervention counterfactual (+0.15 NDVI, -0.08 NDBI, +0.05 albedo)
        green_input = sim_input.copy()
        green_input["ndvi"] = min(0.88, in_ndvi + 0.15)
        green_input["ndbi"] = max(-0.30, in_ndbi - 0.08)
        green_input["albedo"] = min(0.35, in_albedo + 0.05)
        green_pred_lst = float(model.predict(green_input)[0])
        cooling_gain = pred_lst - green_pred_lst

        # Risk score approximation using dataset bounds
        lst_norm = np.clip((pred_lst - df["lst_celsius"].min()) / (df["lst_celsius"].max() - df["lst_celsius"].min()), 0, 1)
        pop_norm = np.clip((np.log1p(in_pop) - df["log_pop_density"].min()) / (df["log_pop_density"].max() - df["log_pop_density"].min()), 0, 1)
        veg_def_norm = np.clip(max(0.0, 0.60 - in_ndvi) / df["veg_cooling_deficit"].max(), 0, 1)
        sim_risk = float(100.0 * (0.45 * lst_norm + 0.35 * pop_norm + 0.20 * veg_def_norm))
        tier = "Critical" if sim_risk >= 80 else ("High" if sim_risk >= 60 else ("Moderate" if sim_risk >= 35 else "Low"))

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Predicted LST", f"{pred_lst:.2f} °C")
        m2.metric("Heat-Risk Score", f"{sim_risk:.1f} / 100")
        m3.metric("Risk Tier", tier)
        m4.metric("Green Canopy Intervention Effect", f"{green_pred_lst:.2f} °C", delta=f"-{cooling_gain:.2f} °C cooling", delta_color="normal")

    # Tab 4: Neighborhood Comparison
    with tab_compare:
        st.subheader("Neighborhood & Secondary City Thermal Comparison")
        all_zones = sorted(filtered["zone"].unique())
        default_sel = [z for z in ["Susan's Bay & East End", "Kroo Bay & CBD", "Hill Station & Regent", "Waterloo Growth Hub", "Bo City Center", "Peninsula Forest Reserve"] if z in all_zones]
        selected_zones = st.multiselect("Select Neighborhoods / Zones to Compare", options=all_zones, default=default_sel[:5])
        if selected_zones:
            comp_df = (
                filtered[filtered["zone"].isin(selected_zones)]
                .groupby("zone", as_index=False)
                .agg(
                    mean_lst_c=("lst_celsius", "mean"),
                    mean_uhi_c=("uhi_intensity_c", "mean"),
                    mean_ndvi=("ndvi", "mean"),
                    mean_ndbi=("ndbi", "mean"),
                    mean_pop_km2=("pop_density_km2", "mean"),
                    mean_heat_risk=("heat_risk_score", "mean"),
                )
                .round(2)
            )
            st.dataframe(comp_df, width="stretch")
            fig_comp = px.bar(
                comp_df.melt(id_vars="zone", value_vars=["mean_lst_c", "mean_uhi_c", "mean_heat_risk"]),
                x="zone",
                y="value",
                color="variable",
                barmode="group",
                title="Side-by-Side Thermal & Risk Comparison",
            )
            st.plotly_chart(fig_comp, width="stretch")

    # Tab 5: SDG Impact Indicators
    with tab_sdg:
        st.subheader("SDG 11 & SDG 13 Alignment Indicators")
        s1, s2 = st.columns(2)
        with s1:
            st.markdown("### 🏙️ SDG 11: Sustainable Cities & Communities")
            st.info(
                "**Target 11.3 (Inclusive & Sustainable Urbanization):** Tracks built-up expansion in "
                "Waterloo, Calaba Town, and secondary cities to guide climate-smart zoning.\n\n"
                "**Target 11.6 (Environmental Impact of Cities):** Monitors urban surface thermal pollution "
                f"(mean urban UHI intensity: **+{stats_summary['group_comparisons']['mean_uhi_effect_c']:.2f} °C**).\n\n"
                "**Target 11.7 (Safe & Inclusive Green Spaces):** Quantifies cooling deficit where NDVI < 0.25 "
                f"(cooling benefit of vegetated zones: **{stats_summary['hypothesis_tests']['h4_low_vs_high_vegetation_t']['cooling_benefit_c']:.2f} °C**)."
            )
        with s2:
            st.markdown("### 🌍 SDG 13: Climate Action")
            st.success(
                "**Target 13.1 (Climate Resilience & Adaptive Capacity):** Identifies critical heat-risk wards "
                "(Susan's Bay, Kroo Bay, Wellington, Cline Town) for targeted early-warning & greening.\n\n"
                "**Target 13.2 (Climate Policy Integration):** Provides Freetown City Council, EPA-SL, and "
                "Ministry of Environment with predictive ML hotspots "
                f"(**{ml_metrics['best_model']}** Test R² = **{ml_metrics['model_comparison'][0]['test_r2']:.4f}**)."
            )

    # Tab 6: Downloadable Reports
    with tab_reports:
        st.subheader("Export Data & Planning Reports")
        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered UHI Dataset (CSV)",
            data=csv_bytes,
            file_name="sierra_leone_uhi_filtered.csv",
            mime="text/csv",
        )

        zone_summary_csv = (
            filtered.groupby(["zone", "district", "zone_type"], as_index=False)
            .agg(
                mean_lst_c=("lst_celsius", "mean"),
                mean_uhi_c=("uhi_intensity_c", "mean"),
                mean_ndvi=("ndvi", "mean"),
                mean_pop_km2=("pop_density_km2", "mean"),
                mean_heat_risk=("heat_risk_score", "mean"),
            )
            .round(3)
            .sort_values("mean_heat_risk", ascending=False)
        )
        summary_md = (
            "# Sierra Leone Urban Heat Monitoring Summary Brief\n\n"
            f"- Observations included: {len(filtered)}\n"
            f"- Mean LST: {filtered['lst_celsius'].mean():.2f} °C\n"
            f"- Mean Urban UHI Intensity: +{filtered.loc[filtered['is_urban']==1, 'uhi_intensity_c'].mean():.2f} °C\n"
            f"- Best ML Model: {ml_metrics['best_model']} (RMSE: {ml_metrics['model_comparison'][0]['test_rmse']} °C, R²: {ml_metrics['model_comparison'][0]['test_r2']})\n\n"
            "## Priority Zones by Heat-Risk Score\n\n"
            + dataframe_to_markdown(zone_summary_csv)
        )
        st.download_button(
            label="⬇️ Download Executive Heat-Risk Brief (Markdown)",
            data=summary_md.encode("utf-8"),
            file_name="sierra_leone_heat_risk_brief.md",
            mime="text/markdown",
        )


if __name__ == "__main__":
    main()
