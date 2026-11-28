[README.md](https://github.com/user-attachments/files/35551327/README.md)
# Analyzing Urban Heat Islands in Sierra Leone Using Open-Source Climate, Land Surface Temperature, and Urbanization Data

A complete Data Science Fundamentals & Urban Climate Analytics project aligned with **UN Sustainable Development Goal 11 (Sustainable Cities and Communities)** and **Goal 13 (Climate Action)**.

## Project Structure

```text
sierra-leone-uhi-analysis/
├── README.md
├── REPORT.md                        # Complete 15-section academic & policy research report (APA 7th ed.)
├── requirements.txt
├── run_all.py                       # End-to-end reproducible pipeline runner
├── .gitignore
├── app/
│   └── streamlit_app.py             # Sierra Leone Urban Heat Monitoring Dashboard
├── data/
│   ├── raw/
│   │   ├── sl_uhi_raw_observations.csv
│   │   └── sl_climate_timeseries_2015_2025.csv
│   └── processed/
│       └── sl_uhi_cleaned.csv
├── outputs/
│   ├── figures/                     # EDA, Choropleth, Folium, Plotly, and ML evaluation charts
│   ├── models/
│   │   ├── best_uhi_model.joblib
│   │   └── ml_metrics.json
│   └── reports/
│       ├── eda_summary.json
│       ├── eda_zone_summary.csv
│       └── statistical_summary.json
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_acquisition.py
│   ├── data_cleaning.py
│   ├── eda_analysis.py
│   ├── statistical_analysis.py
│   ├── visualizations.py
│   └── ml_pipeline.py
└── tests/
    └── test_pipeline.py
```

## Quick Start

```bash
pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests -v
streamlit run app/streamlit_app.py
```

## Key Verified Outputs

- **Dataset**: 1,536 raw multi-source observations cleaned to 1,496 validated records across 18 Sierra Leone study zones (2020–2025) plus a 2015–2025 regional trend series.
- **Thermal Disparity**: Urban/peri-urban mean LST = **33.75 °C** vs. rural vegetated baseline = **23.55 °C** (**+10.20 °C** mean UHI contrast; Welch's *t* = 49.97, *p* < 0.001).
- **Peak Hotspot**: Susan's Bay & East End (Dry-season mean LST = **39.12 °C**, Heat-Risk Score = **82.79/100**).
- **Best ML Model**: **XGBoost Regressor** (Test RMSE = **0.6347 °C**, MAE = **0.5050 °C**, R² = **0.9867**) and **XGBoost Hotspot Classifier** (Accuracy = **96.00%**, F1 = **0.9200**).
