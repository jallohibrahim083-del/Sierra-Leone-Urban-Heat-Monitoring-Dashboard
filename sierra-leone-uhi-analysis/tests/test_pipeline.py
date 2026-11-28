"""Unit and integration tests for the Sierra Leone UHI analysis pipeline."""

from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DATA_PROCESSED_DIR, OUTPUT_FIGURES_DIR, OUTPUT_MODELS_DIR, OUTPUT_REPORTS_DIR
from src.data_acquisition import generate_calibrated_sierra_leone_datasets
from src.data_cleaning import clean_and_engineer_features


class TestSierraLeoneUHIPipeline(unittest.TestCase):
    def test_cleaning_removes_anomalies_and_engineers_features(self):
        raw_df, _ = generate_calibrated_sierra_leone_datasets(save_to_disk=False)
        cleaned_df, report = clean_and_engineer_features(raw_df)

        self.assertGreater(report.duplicates_removed, 0)
        self.assertGreater(report.invalid_coords_removed, 0)
        self.assertGreater(report.dtype_strings_fixed, 0)
        self.assertGreater(report.outliers_removed, 0)
        self.assertGreater(report.missing_imputed_count, 0)
        self.assertEqual(int(cleaned_df["lst_celsius"].isna().sum()), 0)
        self.assertTrue(cleaned_df["latitude"].between(6.90, 10.02).all())
        self.assertTrue(cleaned_df["longitude"].between(-13.35, -10.25).all())
        for col in ["uhi_intensity_c", "utfvi", "heat_risk_score", "is_heat_hotspot"]:
            self.assertIn(col, cleaned_df.columns)

    def test_pipeline_outputs_exist(self):
        self.assertTrue((DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv").exists())
        self.assertTrue((OUTPUT_REPORTS_DIR / "statistical_summary.json").exists())
        self.assertTrue((OUTPUT_MODELS_DIR / "best_uhi_model.joblib").exists())
        self.assertTrue((OUTPUT_MODELS_DIR / "ml_metrics.json").exists())
        expected_figs = [
            "eda_histograms.png",
            "eda_boxplots_district_season.png",
            "eda_scatterplots.png",
            "eda_correlation_heatmap.png",
            "eda_zone_year_heatmap.png",
            "eda_urban_expansion_trends.png",
            "viz_lst_and_uhi_maps.png",
            "viz_district_choropleth.png",
            "viz_district_choropleth.html",
            "viz_population_and_vegetation_maps.png",
            "viz_urban_hotspot_map.png",
            "viz_urban_hotspot_map_plotly.html",
            "viz_folium_sierra_leone_uhi_map.html",
            "ml_model_comparison.png",
            "ml_residual_analysis.png",
            "ml_feature_importance.png",
            "ml_confusion_matrix.png",
        ]
        for fig in expected_figs:
            self.assertTrue((OUTPUT_FIGURES_DIR / fig).exists(), f"Missing figure: {fig}")

    def test_streamlit_app_compiles(self):
        import pandas as pd
        from app.streamlit_app import (
            build_interactive_folium_map,
            dataframe_to_markdown,
            load_data,
            load_model,
        )

        app_path = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
        source = app_path.read_text(encoding="utf-8")
        compile(source, str(app_path), "exec")
        md = dataframe_to_markdown(pd.DataFrame([{"zone": "Kroo Bay", "lst": 38.6}]))
        self.assertIn("| zone | lst |", md)

        df, ts_df, stats_summary, ml_metrics = load_data()
        model = load_model()
        self.assertFalse(df.empty)
        self.assertFalse(ts_df.empty)
        self.assertIn("best_model", ml_metrics)
        self.assertIn("group_comparisons", stats_summary)
        self.assertTrue(hasattr(model, "predict"))
        fmap = build_interactive_folium_map(df.head(30))
        self.assertIsNotNone(fmap)


if __name__ == "__main__":
    unittest.main()
