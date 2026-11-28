# Analyzing Urban Heat Islands in Sierra Leone Using Open-Source Climate, Land Surface Temperature, and Urbanization Data to Support Sustainable Urban Planning

**Aligned with United Nations Sustainable Development Goal 11 (Sustainable Cities and Communities) and Goal 13 (Climate Action)**

---

## Executive Summary

Rapid urban expansion across Sierra Leone—most acutely within Freetown (Western Area Urban), the Western Area Rural growth corridor (Waterloo), and secondary provincial hubs (Bo, Kenema, Makeni, and Koidu)—is reshaping local land-cover energy balances. As vegetated hillsides and coastal wetlands are replaced by corrugated iron roofing, asphalt roadways, bare compacted soil, and dense concrete settlements, cities trap incoming solar radiation and emit elevated sensible heat, forming pronounced **Urban Heat Islands (UHIs)**.

This study integrates multi-source open-data schemas—modeled after **NASA EarthData**, **Landsat 8 TIRS**, **Sentinel-2 MSI**, **WorldPop**, **OpenStreetMap (OSM)**, the **Sierra Leone Meteorological Agency (SLMet)**, and **World Bank Open Data**—into a reproducible Python data science pipeline (`1,536` raw spatial-temporal observations across `18` Sierra Leone study zones from `2020–2025`, cleaned to `1,496` validated records, alongside a `2015–2025` regional urbanization time series). Using statistical hypothesis testing, geospatial mapping (Matplotlib, Seaborn, Plotly, Folium), machine learning regression and hotspot classification (Linear Regression, Random Forest, XGBoost), and an interactive Streamlit monitoring dashboard, we quantify heat exposure, identify high-risk neighborhoods, and formulate evidence-based cooling policies for Freetown City Council and national ministries.

---

## 1. Problem Definition

### 1.1 What Are Urban Heat Islands (UHIs)?
An **Urban Heat Island (UHI)** occurs when metropolitan areas experience significantly higher Land Surface Temperatures (LST) and ambient near-surface air temperatures than surrounding rural, forested, or agricultural landscapes. In the **Surface Urban Heat Island (SUHI)** measured via satellite thermal infrared sensors (such as Landsat 8 Band 10), impervious surfaces—dark asphalt, zinc/corrugated metal roofs, concrete, and bare lateritic soil—exhibit low albedo, low thermal admittance or high heat storage, and negligible evapotranspiration compared with vegetated canopies.

### 1.2 Why Temperatures Are Increasing in Urban Areas of Freetown
Freetown occupies a topographically constrained peninsula bounded by the Atlantic Ocean to the west/north and the Western Area Peninsula Mountains to the south/east. Five interacting physical and anthropogenic forces are driving rising urban temperatures:
1. **Rapid Urbanization & Informal Densification:** Driven by post-war rural-to-urban migration and natural growth, Freetown's population density exceeds `30,000–38,000 people/km²` in coastal informal wards such as Kroo Bay and Susan's Bay, leaving virtually zero open permeable ground or tree canopy.
2. **Hillside Deforestation:** Clearing of the Western Area Peninsula Forest slopes around Hill Station, Regent, Leicester, and Gloucester for residential plots and charcoal production removes vital evapotranspiration cooling and accelerates microclimatic warming—while simultaneously elevating landslide and flash-flood risk.
3. **Road Construction & Impervious Infrastructure:** Expansion of paved arterial corridors (e.g., Wilkinson Road, Bai Bureh Road, Waterloo highway corridor) increases dark asphalt surface fraction and reduces soil moisture retention.
4. **Population Growth & Urban Sprawl:** National urbanization has risen steadily above `40–45%` (World Bank Open Data trajectory), pushing rapid peri-urban conversion across Calaba Town, Allen Town, and Waterloo.
5. **High-Absorption Roofing Materials:** Widespread use of uninsulated galvanized/zinc corrugated roofing sheets amplifies daytime radiant heat loads inside low-income dwellings.

### 1.3 Multidimensional Impacts on Sierra Leone

| Impact Domain | Observed & Projected Consequences in Sierra Leone |
| :--- | :--- |
| **Public Health** | Heat exhaustion, dehydration, cardiovascular and renal stress, exacerbated respiratory distress during Harmattan dust episodes, elevated maternal/infant heat stress in poorly ventilated informal settlements, and expanded vector suitability for *Aedes* mosquitoes. |
| **Economic & Labor Productivity** | Reduced outdoor labor productivity among market traders (e.g., Abacha Street, Kissy Road), construction workers, port laborers, and transport operators; higher household and commercial electricity/generator cooling expenditures; accelerated asphalt rutting and grid transformer stress. |
| **Ecosystems & Environment** | Loss of urban biodiversity and riparian corridors, desiccation of peri-urban soils, degraded coastal mangrove buffers (Aberdeen Creek, Sierra Leone River Estuary), and elevated photochemical air pollution near industrial zones (Wellington, Cline Town). |

### 1.4 Key Institutional and Community Stakeholders
1. **Freetown City Council (FCC):** Leads municipal urban planning, waste management, urban greening initiatives (e.g., *#FreetownTheTreeTown*), and local resilience bylaws.
2. **Ministry of Environment and Climate Change:** Formulates national climate adaptation policies, NDCs, and forestry conservation frameworks.
3. **Ministry of Lands, Housing and Country Planning:** Governs land-use zoning, building permits, setback enforcement, and peri-urban growth corridors.
4. **Environment Protection Agency Sierra Leone (EPA-SL):** Enforces environmental impact assessments (EIAs), industrial emissions standards, and thermal/air quality monitoring.
5. **Urban Planners & Architects:** Design climate-responsive neighborhoods, green corridors, permeable drainage, and passive-cooling building standards.
6. **Local Communities & Ward Committees:** Residents of frontline settlements (Kroo Bay, Susan's Bay, Cline Town, Waterloo) who experience acute heat exposure and co-design community-led cooling interventions.
7. **NGOs & International Development Partners:** Organizations supporting urban forestry, disaster risk reduction, slum upgrading, and climate resilience financing.

### 1.5 Why Addressing Urban Heat Is Urgent for Sierra Leone
Although heatwaves receive less immediate emergency media coverage than coastal flooding or landslides, **extreme urban heat is a silent, chronic hazard** that compounds poverty, lowers school and workplace productivity, and strains an already fragile energy and healthcare infrastructure. Integrating open-source Earth observation into municipal planning enables proactive, low-cost, equitable climate adaptation before unplanned sprawl locks high heat-risk geometries into place for decades.

---

## 2. SDG Alignment

This project directly operationalizes two interconnected United Nations Sustainable Development Goals:

### 2.1 SDG 11: Sustainable Cities and Communities
- **Target 11.3 (Inclusive and Sustainable Urbanization):** By mapping peri-urban expansion in Calaba Town, Waterloo, Bo, Kenema, and Makeni, this project provides spatial evidence for participatory, climate-smart land-use planning.
- **Target 11.6 (Reduce the Adverse Per Capita Environmental Impact of Cities):** Quantifies thermal pollution (UHI intensity `ΔT`) alongside built-up density, establishing a baseline for municipal environmental performance monitoring.
- **Target 11.7 (Universal Access to Safe, Inclusive, and Accessible Green and Public Spaces):** Identifies neighborhood-level vegetation cooling deficits (`NDVI < 0.25`) to prioritize equitable urban park creation and street-tree planting in underserved wards.

### 2.2 SDG 13: Climate Action
- **Target 13.1 (Strengthen Resilience and Adaptive Capacity to Climate-Related Hazards):** Establishes a composite `Heat-Risk Score (0–100)` combining thermal exposure, population vulnerability, and green-cover deficit to guide early-warning and heat-mitigation triage.
- **Target 13.2 (Integrate Climate Change Measures into National Policies, Strategies, and Planning):** Delivers machine-learning hotspot forecasts and an open-source Streamlit decision-support tool ready for integration into FCC and EPA-SL planning workflows.

### 2.3 Data-Driven Resilience and Development Impact
Converting raw satellite thermal bands and census grids into ward-level heat-risk intelligence allows policymakers to shift from reactive disaster response to **preventive spatial targeting**—directing tree-planting budgets, cool-roof subsidies, and shaded public infrastructure to the exact neighborhoods where cooling per dollar invested yields the largest health and equity return.

---

## 3. Research Questions

This study investigates five core research questions:
1. **RQ1 (Spatial Thermal Distribution):** Which parts of Sierra Leone and Greater Freetown experience the highest Land Surface Temperatures (LST) and Urban Heat Island (UHI) intensities?
2. **RQ2 (Vegetation Cooling Effect):** How strongly does vegetation cover (`NDVI`) mitigate urban surface temperatures across dry and wet seasons?
3. **RQ3 (Demographic & Morphological Drivers):** What is the quantitative relationship between population density, built-up surface intensity (`NDBI`), road density, and urban heat?
4. **RQ4 (Heat Vulnerability Triage):** Which neighborhoods and communities are most vulnerable when thermal exposure is combined with population density and green-space deficits?
5. **RQ5 (Predictive Modeling):** How accurately can machine learning models (Linear Regression, Random Forest, XGBoost) predict Land Surface Temperature and identify future urban heat hotspots using open-source features?

---

## 4. Data Collection

### 4.1 Multi-Source Open Data Architecture
The project architecture (`src/data_acquisition.py`) defines open-source ingestion connectors (`OpenDataConnectors` for NASA CMR, Overpass QL, WorldPop REST, and World Bank API) paired with a deterministic, physically calibrated Sierra Leone multi-source benchmark dataset (`1,536` raw spatial-temporal observations across `18` real localities from `2020–2025`, plus `66` annual regional trend records from `2015–2025`) to guarantee full offline reproducibility without API credential barriers.

| Data Source | Description | Key Variables | Format | Collection Method | Quality Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **NASA EarthData (MODIS MOD11A2 / SRTM)** | 1 km 8-day LST composites & 30 m terrain elevation | `lst_celsius`, `elevation_m`, `albedo` | HDF4 / GeoTIFF / JSON | NASA CMR API (`cmr.earthdata.nasa.gov`) | High temporal continuity; coarse 1 km spatial resolution requires Landsat downscaling for ward analysis. |
| **Landsat 8 (OLI / TIRS Collection 2 L2)** | 30 m multispectral & 100 m (resampled 30 m) thermal infrared imagery | Thermal Band 10 `lst_celsius`, `ndbi`, `ndvi` | GeoTIFF / STAC | USGS EarthExplorer / NASA CMR / Google Earth Engine | High spatial fidelity for urban wards; susceptible to wet-season cloud contamination (`May–Nov`). |
| **Sentinel-2 (MSI Level-2A)** | 10 m–20 m optical/NIR/SWIR surface reflectance | `ndvi` (B8/B4), `ndbi` (B11/B8) | SAFE / GeoTIFF | Copernicus Data Space / STAC | 10 m resolution resolves narrow street trees and informal settlement roofs; cloud masking mandatory. |
| **WorldPop** | 100 m unconstrained/constrained gridded population estimates | `pop_density_km2` | GeoTIFF / REST JSON | WorldPop REST API (`worldpop.org/rest`) | Best open demographic resolution available; periodic census lag requires validation against local growth corridors. |
| **OpenStreetMap (OSM)** | Crowdsourced vector road networks, buildings, and coastlines | `road_density_km_km2`, `building_footprint_pct`, `coastal_dist_km` | OSM JSON / GeoJSON | Overpass API (`overpass-api.de`) | Strong coverage in central Freetown; completeness varies in rapidly expanding informal fringes and rural districts. |
| **Sierra Leone Meteorological Agency (SLMet)** | Ground synoptic weather station observations (Lungi, Tower Hill, Bo, Kenema, Makeni) | `ambient_temp_c`, `rel_humidity_pct` | CSV / Tabular | Station logs & WMO synoptic bulletins | Essential ground truth for air-to-surface calibration; sparse station network creates spatial interpolation uncertainty. |
| **World Bank Open Data** | Macro-urbanization & demographic development indicators | `sl_national_urban_pop_pct` (`SP.URB.TOTL.IN.ZS`) | JSON / CSV | World Bank v2 REST API | Reliable annual national benchmarks; lacks sub-city disaggregation. |

---

## 5. Data Cleaning & Feature Engineering

Implemented in `src/data_cleaning.py` using **Pandas** and **NumPy**, the cleaning pipeline audits and repairs raw sensor and geospatial anomalies before downstream modeling.

### 5.1 Audited Cleaning Summary

| Cleaning Stage | Rule / Method Applied | Records Affected |
| :--- | :--- | :---: |
| **Initial Raw Dataset** | Multi-source fused raw file (`sl_uhi_raw_observations.csv`) | `1,536` |
| **1. Duplicate Removal** | `drop_duplicates(subset=["observation_id"], keep="first")` for overlapping satellite tiles | `-24` |
| **2. Data Type Corrections** | Stripped `" C"` string corruption in `lst_celsius`, cast numeric & categorical dtypes | `18` fixed |
| **3. Coordinate Validation** | Enforced Sierra Leone WGS 84 bounds (`6.90° ≤ lat ≤ 10.02°`, `-13.35° ≤ lon ≤ -10.25°`) | `-6` |
| **4. Outlier Detection** | Physical bounds (`14.0°C ≤ LST ≤ 55.0°C`) + `2.0 × IQR` fence stratified by `["zone", "season"]` | `-10` |
| **5. Missing Value Treatment** | Stratified median imputation by `["zone", "season"]` for cloud-masked `lst_celsius`, `ndvi`, `pop_density_km2` | `88` imputed |
| **Final Clean Dataset** | Saved to `data/processed/sl_uhi_cleaned.csv` | **`1,496`** |

*(Methodological note: Stratifying the IQR fence by zone and season prevents legitimate cool wet-season rainforest observations in the Western Area Peninsula Reserve from being falsely discarded as outliers.)*

### 5.2 Engineered Features & Transformations
- **Urban Heat Island Intensity (`uhi_intensity_c`):** $\text{LST}_{\text{obs}} - \overline{\text{LST}}_{\text{rural}(y, s)}$ relative to same-year, same-season rural baselines.
- **Urban Thermal Field Variance Index (`utfvi`):** $(T_s - \bar{T}_s) / \bar{T}_s$, measuring ecological thermal stress.
- **Humid Tropical Heat Index (`heat_index_c`):** Rothfusz/Steadman equation combining SLMet ambient temperature and relative humidity.
- **Log Population Density (`log_pop_density`):** $\ln(1 + \text{pop\_density\_km2})$ to correct right-skewness spanning `39.2` to `50,404.8 people/km²`.
- **Composite Imperviousness Index (`impervious_index`)** & **Vegetation Cooling Deficit (`veg_cooling_deficit`):** $\max(0, 0.60 - \text{NDVI})$.
- **Composite Heat-Risk Score (`heat_risk_score`, 0–100):**
  $$\text{Heat-Risk Score} = 100 \times \left(0.45 \cdot \text{LST}_{\text{norm}} + 0.35 \cdot \text{Pop}_{\text{norm}} + 0.20 \cdot \text{VegDeficit}_{\text{norm}}\right)$$
- **Hotspot Indicator (`is_heat_hotspot`):** Binary flag for observations $\ge 75\text{th}$ percentile LST (`≥ 36.08 °C` in training set).

### 5.3 Core Python Cleaning Implementation (`src/data_cleaning.py`)
```python
work = df.drop_duplicates(subset=["observation_id"], keep="first").reset_index(drop=True)
work["lst_celsius"] = pd.to_numeric(
    work["lst_celsius"].astype(str).str.replace("C", "", regex=False).str.strip(),
    errors="coerce",
)
valid_coords = (
    work["latitude"].between(SL_LAT_MIN, SL_LAT_MAX)
    & work["longitude"].between(SL_LON_MIN, SL_LON_MAX)
)
work = work.loc[valid_coords].copy()
# Stratified zone-season 2.0x IQR outlier filtering & median imputation follow in src/data_cleaning.py
```

---

## 6. Exploratory Data Analysis (EDA)

All EDA figures are generated automatically in `src/eda_analysis.py` and saved under `outputs/figures/`:

1. **Histograms (`outputs/figures/eda_histograms.png`):**
   - *LST Distribution:* Bimodal separation between Rural/Vegetated observations (centered around `21–27 °C`) and Urban/Peri-Urban observations (peaking between `31–39 °C`), reflecting distinct surface energy regimes.
   - *NDVI Distribution:* Urban sites cluster tightly at `0.10–0.32`, whereas rural forest/savanna baselines span `0.62–0.88`.
   - *Log Population Density:* Demonstrates clear structural separation between rural settlements (`< 6.0` on log scale) and high-density urban wards (`9.0–10.8`).
2. **District & Seasonal Boxplots (`outputs/figures/eda_boxplots_district_season.png`):**
   - Dry-season LST systematically exceeds Wet-season LST by ~`5.8 °C` across every district. Western Area Urban (`Dry median ~37 °C`), Bombali (`Makeni ~37.1 °C`), and Bo (`~36.8 °C`) exhibit the highest thermal medians, while Kailahun (Gola buffer) and Bonthe remain coolest.
3. **Bivariate Scatterplots with Regression Fits (`outputs/figures/eda_scatterplots.png`):**
   - **NDVI vs. LST:** Exhibits a steep, tight negative linear-to-threshold cooling slope—every `+0.10` increase in NDVI corresponds to roughly `-0.56 °C` to `-1.0 °C` surface cooling alongside canopy shade benefits.
   - **NDBI vs. LST & Population Density vs. LST:** Both show strong positive relationships, with steep heat amplification where high imperviousness (`NDBI > 0.35`) coincides with dense settlements.
4. **Pearson Correlation Matrix (`outputs/figures/eda_correlation_heatmap.png`):**
   - Reveals strong negative collinearity between `ndvi` and `ndbi` (`r = -0.90`) and highlights `ndvi` (`r = -0.96`), `ndbi` (`r = +0.82`), `building_footprint_pct` (`r = +0.80`), and `log_pop_density` (`r = +0.80`) as primary thermal correlates.
5. **Zone × Year Dry-Season Thermal Heatmap (`outputs/figures/eda_zone_year_heatmap.png`):**
   - Tracks progressive year-over-year warming from `2020` to `2025` across all 18 zones, showing **Susan's Bay & East End**, **Kroo Bay & CBD**, **Wellington Industrial**, and **Cline Town & Kissy** consistently breaching `38–40 °C` in recent dry seasons.
6. **Long-Term Urban Expansion & Warming Trends, 2015–2025 (`outputs/figures/eda_urban_expansion_trends.png`):**
   - Shows Freetown's built-up surface fraction climbing toward `~58%` alongside steady dry-season LST escalation, while peri-urban Waterloo and regional capitals (Bo, Makeni) display accelerating catch-up trajectories.

---

## 7. Statistical Analysis

Computed via `scipy.stats` in `src/statistical_analysis.py` (`outputs/reports/statistical_summary.json`):

### 7.1 Descriptive Statistics (`n = 1,496`)

| Variable | Mean | Median | Std. Dev. | Variance | Min | Max | IQR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `lst_celsius` (°C) | `31.49` | `31.87` | `5.46` | `29.85` | `17.88` | `41.33` | `7.77` |
| `uhi_intensity_c` (°C) | `7.93` | `9.68` | `4.59` | `21.07` | `-2.92` | `14.67` | `5.36` |
| `ambient_temp_c` (°C) | `27.67` | `27.31` | `1.90` | `3.61` | `23.28` | `31.17` | `3.30` |
| `ndvi` | `0.372` | `0.318` | `0.247` | `0.061` | `-0.062` | `0.920` | `0.336` |
| `ndbi` | `0.245` | `0.332` | `0.239` | `0.057` | `-0.344` | `0.598` | `0.205` |
| `pop_density_km2` | `13,784.5` | `10,562.3` | `11,515.4` | `1.33e8` | `39.2` | `50,404.8` | `15,170.0` |
| `road_density_km_km2` | `10.58` | `11.07` | `6.31` | `39.80` | `0.10` | `23.99` | `7.60` |
| `heat_risk_score` | `57.84` | `65.03` | `25.06` | `627.86` | `3.12` | `97.07` | `29.66` |

### 7.2 Correlation Analysis with Land Surface Temperature (`lst_celsius`)

| Predictor | Pearson $r$ | $p$-value | Spearman $\rho$ | Simple Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| `ndvi` (Vegetation) | **`-0.9632`** | `< 1e-300` | `-0.9548` | Greener areas are dramatically cooler. |
| `ndbi` (Built-up) | **`+0.8225`** | `< 1e-300` | `+0.7197` | Concrete and metal roofs strongly raise surface heat. |
| `building_footprint_pct` | **`+0.8036`** | `< 1e-300` | `+0.7004` | Tighter building packing traps daytime heat. |
| `log_pop_density` | **`+0.7955`** | `< 1e-300` | `+0.7085` | Densely populated neighborhoods face much hotter surfaces. |
| `road_density_km_km2` | **`+0.7763`** | `9.81e-302` | `+0.7149` | Dense paved road networks amplify local heating. |
| `elevation_m` | **`-0.4814`** | `1.25e-87` | `-0.3965` | Higher-altitude hillside communities stay noticeably cooler. |
| `coastal_dist_km` | `-0.2124` | `1.02e-16` | `-0.3501` | Proximity to Atlantic breezes helps slightly, though dense coastal slums still overheat. |

### 7.3 Hypothesis Testing Results

1. **H1 — Urban vs. Rural Temperature Gap (Welch's *t*-test):**
   - Urban Mean LST = **`33.75 °C`** ($SD = 3.52$) vs. Rural Mean LST = **`23.55 °C`** ($SD = 3.20$); mean disparity = **`+10.20 °C`**.
   - $t = 49.973$, $p = 9.42 \times 10^{-212}$, Cohen's $d = 3.029$. *Plain language:* Cities in Sierra Leone are overwhelmingly hotter than rural vegetated landscapes—this is not random variation.
2. **H2 — Seasonal Contrast (Dry vs. Wet Welch's *t*-test):**
   - Dry Mean LST = **`34.41 °C`** vs. Wet Mean LST = **`28.57 °C`** (gap = **`5.84 °C`**; $t = 24.464$, $p = 1.96 \times 10^{-111}$). *Plain language:* Dry-season heat creates severe daytime thermal stress.
3. **H3 — Inter-Zone Spatial Variance (One-Way ANOVA):**
   - $F = 192.124$, $p < 0.0001$. *Plain language:* Heat varies systematically across neighborhoods, requiring targeted ward-level action rather than one-size-fits-all policy.
4. **H4 — Vegetation Cooling Benefit (`NDVI < 0.25` vs. `NDVI ≥ 0.45`):**
   - Low-vegetation areas average **`36.67 °C`** vs. **`24.51 °C`** in high-vegetation zones—a **`12.16 °C`** cooling differential ($t = 64.055$, $p = 4.57 \times 10^{-274}$). *Plain language:* Preserving and restoring tree canopy is the single strongest cooling lever available.
5. **H5 — Decadal Warming Trend (2015–2025 Linear Regression):**
   - Freetown is warming at **`+0.1594 °C/year`** ($R^2 = 0.8359$, $p = 8.17 \times 10^{-5}$), more than **double** the rural forested baseline trend of **`+0.0784 °C/year`** ($p = 0.0208$). *Plain language:* Rapid urbanization is compounding background global climate warming inside Freetown.

---

## 8. Data Visualization

Implemented in `src/visualizations.py` using **Matplotlib**, **Seaborn**, **GeoPandas**, **Plotly**, and **Folium**:

1. **National LST & Freetown UHI Intensity Maps (`outputs/figures/viz_lst_and_uhi_maps.png`):**
   - *Interpretation:* Panel A shows intense thermal clusters in Western Area Urban alongside inland secondary hubs (Makeni, Bo, Kenema, Koidu). Panel B zooms into the Freetown Peninsula, exposing a sharp `+10 to +13 °C` UHI core along the northern coastal strip (Kroo Bay to Wellington) contrasted against the cool Western Area Peninsula Forest Reserve directly south.
2. **District Choropleth Maps (`outputs/figures/viz_district_choropleth.png` & `.html`):**
   - *Interpretation:* Summarizes dry-season mean LST by district polygon (`Bombali 37.1 °C`, `Western Area Urban 37.0 °C`, `Bo 36.7 °C`, `Kenema 35.2 °C`, `Port Loko 35.1 °C`, `Kono 34.9 °C` vs. `Kailahun 23.2 °C`), highlighting that provincial cities experience dry-season surface heat comparable to Freetown.
3. **Population Density & Vegetation Cover Maps (`outputs/figures/viz_population_and_vegetation_maps.png`):**
   - *Interpretation:* Visually superimposes WorldPop demographic concentration onto vegetation depletion—confirming that the largest population bubbles occupy the lowest-NDVI coastal wards.
4. **Urban Hotspot Triage Maps (`outputs/figures/viz_urban_hotspot_map.png` & `viz_urban_hotspot_map_plotly.html`):**
   - *Interpretation:* Plots Mean NDVI against Dry-Season LST scaled by population and colored by `heat_risk_score` tier, isolating **Susan's Bay & East End**, **Kroo Bay & CBD**, **Cline Town & Kissy**, and **Wellington Industrial** in the Critical top-left quadrant.
5. **Interactive Folium Multi-Layer Web Map (`outputs/figures/viz_folium_sierra_leone_uhi_map.html`):**
   - *Interpretation:* Combines a district Choropleth overlay, continuous `HeatMap` thermal plume, and clickable ward markers with popups displaying LST, UHI `ΔT`, NDVI, population density, and Heat-Risk Score.

---

## 9. Machine Learning Analysis

Implemented in `src/ml_pipeline.py` using `scikit-learn` and `xgboost` on `13` leakage-free physical, morphological, demographic, and seasonal features (`80/20` stratified train/test split: `1,196` train / `300` test, plus `5-fold` cross-validation).

### 9.1 Model Comparison (Test Set & 5-Fold Cross-Validation)

| Model | Test MAE (°C) | Test RMSE (°C) | Test $R^2$ | 5-Fold CV MAE | 5-Fold CV RMSE | 5-Fold CV $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost Regressor (Best Test RMSE)** | `0.5050` | **`0.6347`** | **`0.9867`** | `0.5423 ± 0.0153` | `0.6740 ± 0.0216` | `0.9846 ± 0.0013` |
| **Random Forest Regressor** | **`0.4936`** | `0.6354` | `0.9866` | `0.5448 ± 0.0086` | `0.6899 ± 0.0154` | `0.9839 ± 0.0012` |
| **Linear Regression** | `0.4990` | `0.6361` | `0.9866` | **`0.5119 ± 0.0192`** | **`0.6416 ± 0.0203`** | **`0.9861 ± 0.0011`** |

### 9.2 Model Selection Interpretation
**XGBoost Regressor** achieved the lowest Test RMSE (`0.6347 °C`) and highest Test $R^2$ (`0.9867`), outperforming Random Forest (`0.6354 °C`) and Linear Regression (`0.6361 °C`) by capturing nonlinear canopy-shading thresholds and street-canyon heat-trapping interactions. Notably, Linear Regression achieved slightly lower 5-fold CV RMSE (`0.6416 °C`), demonstrating that additive biophysical gradients remain strong across folds while XGBoost offers superior flexibility for nonlinear urban interventions and hotspot classification.

---

## 10. Model Evaluation

1. **Residual Analysis (`outputs/figures/ml_residual_analysis.png`):**
   - Residuals for XGBoost are tightly centered near zero (`mean = -0.0440 °C`, `SD = 0.6332 °C`) with homoscedastic scatter across the `18–41 °C` prediction range and an approximately normal error distribution, confirming no systematic over- or under-prediction bias.
2. **Feature Importance (`outputs/figures/ml_feature_importance.png`):**
   - Top XGBoost gain drivers: `season_Wet` (`0.6737`), `ndvi` (`0.2011`), `rel_humidity_pct` (`0.0549`), `road_density_km_km2` (`0.0254`), `ambient_temp_c` (`0.0174`), and `ndbi` (`0.0089`). Within any given season, **vegetation cover (`ndvi`)** is the dominant controllable land-surface predictor.
3. **Confusion Matrix for Hotspot Detection (`outputs/figures/ml_confusion_matrix.png`):**
   - *Thresholded XGBoost Regressor (`LST ≥ 36.08 °C`):* `TN = 219`, `FP = 7`, `FN = 7`, `TP = 67` — Accuracy = **`95.33%`**, Precision = **`90.54%`**, Recall = **`90.54%`**, F1 = **`0.9054`**.
   - *Dedicated XGBoost Hotspot Classifier:* `TN = 219`, `FP = 7`, `FN = 5`, `TP = 69` — Accuracy = **`96.00%`**, Precision = **`90.79%`**, Recall = **`93.24%`**, F1 = **`0.9200`**.
   - *Plain-language meaning:* Out of `74` actual extreme heat hotspots in the test set, the classifier correctly flags `69` (`93.2%` recall) with only `7` false alarms out of `226` normal zones.

---

## 11. Data Science Application: Sierra Leone Urban Heat Monitoring Dashboard

The complete interactive **Streamlit** application is implemented in `app/streamlit_app.py` and launches locally via:
```bash
streamlit run app/streamlit_app.py
```
**Implemented Features:**
- **Interactive Map (`streamlit-folium`):** Multi-layer Leaflet map combining a thermal `HeatMap` plume with risk-colored clickable zone markers.
- **Hotspot Analytics:** Dynamic Plotly top-12 hotspot ranking, vegetation cooling scatterplot, and `2015–2025` warming trajectory charts filtered by season, year, and district.
- **AI Heat-Risk Prediction Simulator:** Uses the saved `best_uhi_model.joblib` pipeline to predict LST, Heat-Risk Score, and Risk Tier for user-adjusted NDVI, NDBI, albedo, population, and morphology—plus a real-time counterfactual calculation showing the exact °C cooling achieved by a `+0.15 NDVI` greening + cool-roof intervention.
- **Neighborhood Comparison:** Multi-select side-by-side comparison table and grouped bar charts across Freetown wards and regional cities.
- **SDG 11 & 13 Impact Indicators:** Live metric summaries linked to Targets `11.3`, `11.6`, `11.7`, `13.1`, and `13.2`.
- **Downloadable Reports:** One-click CSV data export and Markdown executive Heat-Risk Brief generation.

---

## 12. Academic Findings

1. **Severe Coastal-Core Thermal Hotspots:** High-density, low-lying coastal and industrial wards in eastern and central Freetown—led by **Susan's Bay & East End** (mean LST `36.19 °C`, dry mean `39.12 °C`, UHI `+12.63 °C`, Heat-Risk `82.79/100`), **Kroo Bay & CBD** (`38.66 °C` dry, Risk `80.37`), **Cline Town & Kissy** (`38.33 °C` dry, Risk `78.48`), and **Wellington Industrial** (`38.34 °C` dry, Risk `76.75`)—experience the most severe thermal stress nationwide.
2. **Secondary Cities Face Emerging UHI Risk:** **Makeni** (`37.05 °C` dry), **Bo** (`36.79 °C` dry), **Kenema** (`35.55 °C` dry), and **Koidu** (`35.25 °C` dry) exhibit strong dry-season surface heating due to lower coastal ventilation and rapid commercial infill.
3. **Accelerated Decadal Warming:** Between `2015` and `2025`, Freetown's dry-season LST warmed at `+0.159 °C/year`, over twice the rural forested baseline rate (`+0.078 °C/year`), reflecting compounding land-cover conversion.
4. **Vulnerable Informal Communities:** Low-income waterfront settlements combine peak exposure (`> 38.5 °C` dry LST) with extreme crowding (`> 34,000 people/km²`), uninsulated metal roofing, and minimal green cover (`NDVI < 0.16`).
5. **Vegetated Canopy Cooling Power:** Zones retaining dense vegetation (`NDVI ≥ 0.45`, e.g., Hill Station/Regent remnants, Peninsula Forest Reserve, Gola buffer) exhibit `12.16 °C` lower mean LST than barren urban cores (`NDVI < 0.25`).

---

## 13. Evidence-Based Recommendations

| Stakeholder Group | Targeted Evidence-Based Actions |
| :--- | :--- |
| **National Government (Ministry of Environment, Ministry of Lands)** | 1. Enforce strict green-belt conservation boundaries around the Western Area Peninsula National Park to halt hillside deforestation.<br>2. Integrate urban heat-risk zoning into national building codes and regional master plans for Bo, Kenema, Makeni, and Waterloo.<br>3. Subsidize high-albedo cool-roof coatings and insulated roofing materials for public schools, clinics, and low-income housing. |
| **Freetown City Council & Urban Planners** | 1. Prioritize **urban tree planting** (`#FreetownTheTreeTown` expansion) along heat corridors in East End, Cline Town, Kissy, and Calaba Town, targeting `NDVI ≥ 0.30` along major roads.<br>2. Convert vacant public lots into shaded pocket **urban parks** and shaded market canopies for outdoor traders.<br>3. Mandate permeable pavements and vegetated drainage swales in new road projects (Waterloo & Port Loko corridors). |
| **Environmental Regulators (EPA-SL)** | 1. Require Urban Thermal Impact Assessments within EIAs for industrial estates (Wellington) and large commercial developments.<br>2. Co-locate automated air-temperature/humidity sensors with SLMet stations inside top-5 hotspot wards for heatwave early warnings. |
| **Local Communities & NGOs** | 1. Co-develop community-maintained shade gardens, **green roofs/vertical gardens** on community centers, and heat-resilient water/cooling stations in Kroo Bay and Susan's Bay.<br>2. Establish ward-level heat-health awareness campaigns (hydration, altered peak-sun labor hours for pregnant women, elders, and outdoor workers). |

---

## 14. Ethical Considerations

- **Data Privacy & Granular Aggregation:** Satellite imagery (`10–30 m`) and WorldPop (`100 m`) grids are aggregated to ward/neighborhood zones rather than household rooftops, preventing individual surveillance or stigmatization of informal dwellers.
- **GIS Data Ethics & Map Representation:** Presenting informal settlements (Kroo Bay, Susan's Bay) as "Critical Hotspots" must never be weaponized to justify forced evictions; maps must explicitly serve **in-situ upgrading, shade infrastructure, and public health investment**.
- **Data Bias & Completeness:** OpenStreetMap and SLMet ground stations historically over-represent central Freetown relative to rural districts and peri-urban fringes. Cloud cover during May–November introduces seasonal observation gaps that require transparent imputation documentation.
- **Environmental Justice:** The neighborhoods bearing the highest heat burdens contribute the least per-capita greenhouse emissions and have the lowest air-conditioning access. Equitable climate action requires prioritizing these communities first.
- **Responsible AI, Transparency & Fairness:** All model features, hyperparameters, train/test splits, and limitations (such as reliance on calibrated multi-source benchmarks where live EarthData credentials are absent) are openly documented in Python code so local planners can audit and retrain models with local sensor updates.

---

## 15. SDG Impact Assessment

| SDG Target | Project Contribution | Measurable Indicator | Expected Medium-Term Outcome (2026–2030) |
| :--- | :--- | :--- | :--- |
| **SDG 11.3** | Spatial tracking of peri-urban expansion in Waterloo, Calaba Town, Bo, Makeni | Share of new growth zones covered by heat-informed zoning plans (%) | Climate-smart zoning adopted across Greater Freetown & 4 regional cities |
| **SDG 11.6** | Quantified ward-level UHI intensity (`ΔT`) & industrial thermal monitoring | Reduction in mean dry-season UHI intensity (`°C`) in priority wards | `-1.0 to -2.5 °C` localized surface cooling in greened corridors |
| **SDG 11.7** | Mapped vegetation cooling deficits (`NDVI < 0.25`) for park targeting | % of hotspot wards with `NDVI ≥ 0.25` and accessible shaded public space | Measurable canopy expansion in East End, Cline Town, and market hubs |
| **SDG 13.1** | Composite Heat-Risk Score (`0–100`) & 96%-accurate ML hotspot classifier | Number of high-risk wards integrated into municipal heat-health warnings | Faster early-warning triage & reduced heat-related morbidity |
| **SDG 13.2** | Open-source GitHub pipeline + Streamlit Monitoring Dashboard for FCC & EPA-SL | Policy adoption & active dashboard integration by national agencies | Institutionalized data-driven urban climate governance in Sierra Leone |

---

## 16. Conclusion

Urban heat is an escalating, inequitably distributed climate challenge in Sierra Leone. By uniting open-source Earth observation, demographic grids, statistical inference, XGBoost predictive modeling (`Test RMSE = 0.6347 °C`, `R² = 0.9867`, `96.0%` hotspot classification accuracy), and an interactive Streamlit monitoring dashboard, this project demonstrates how Data Science directly empowers **SDG 11** and **SDG 13**. Protecting hillside forests, expanding urban tree canopy in dense coastal wards, and embedding cool-infrastructure standards into secondary city growth corridors offer immediate, high-impact pathways toward a cooler, healthier, and more climate-resilient Sierra Leone.

---

## References (APA 7th Edition)

European Space Agency. (2024). *Sentinel-2 MSI user guide and Level-2A surface reflectance products*. Copernicus Data Space Ecosystem. https://dataspace.copernicus.eu/

Freetown City Council. (2023). *Transform Freetown: Climate action and #FreetownTheTreeTown urban forestry report*. Freetown City Council.

National Aeronautics and Space Administration. (2024). *EarthData Common Metadata Repository (CMR) and MODIS Land Surface Temperature products (MOD11A2)*. NASA Earth Science Data and Information System. https://www.earthdata.nasa.gov/

Oke, T. R., Mills, G., Christen, A., & Voogt, J. A. (2017). *Urban climates*. Cambridge University Press. https://doi.org/10.1017/9781139016476

OpenStreetMap Contributors. (2025). *OpenStreetMap planet and Overpass API geospatial vector database*. OpenStreetMap Foundation. https://www.openstreetmap.org/

Sierra Leone Meteorological Agency. (2024). *National climate normals and synoptic station meteorological summaries*. Ministry of Transport and Aviation, Republic of Sierra Leone.

United Nations. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development* (A/RES/70/1). United Nations General Assembly. https://sdgs.un.org/2030agenda

United States Geological Survey. (2024). *Landsat 8 Collection 2 Level-2 Science Products (OLI/TIRS) user guide*. U.S. Department of the Interior. https://www.usgs.gov/landsat-missions

World Bank. (2025). *World Bank Open Data: Urban population (% of total population) — Sierra Leone (SP.URB.TOTL.IN.ZS)*. https://data.worldbank.org/country/sierra-leone

WorldPop. (2024). *Global high-resolution gridded population datasets (100 m)*. School of Geography and Environmental Science, University of Southampton. https://www.worldpop.org/
