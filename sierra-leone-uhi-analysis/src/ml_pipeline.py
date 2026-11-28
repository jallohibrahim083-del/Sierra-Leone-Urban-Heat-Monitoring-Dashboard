"""Machine Learning pipeline comparing Linear Regression, Random Forest, and XGBoost."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Dict, List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    root_mean_squared_error,
)
from sklearn.model_selection import KFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier, XGBRegressor

from src.config import (
    DATA_PROCESSED_DIR,
    OUTPUT_FIGURES_DIR,
    OUTPUT_MODELS_DIR,
    RANDOM_SEED,
    ensure_directories,
)

sns.set_theme(style="whitegrid", context="notebook")

NUMERIC_FEATURES: List[str] = [
    "ndvi",
    "ndbi",
    "albedo",
    "log_pop_density",
    "road_density_km_km2",
    "building_footprint_pct",
    "elevation_m",
    "coastal_dist_km",
    "ambient_temp_c",
    "rel_humidity_pct",
    "is_urban",
    "year",
]
CATEGORICAL_FEATURES: List[str] = ["season"]
FEATURE_COLUMNS: List[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = "lst_celsius"


def _build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )


def run_ml_pipeline(df: pd.DataFrame | None = None) -> Dict[str, object]:
    """Train, cross-validate, compare, and evaluate Linear Regression, RF, and XGBoost."""
    ensure_directories()
    if df is None:
        df = pd.read_csv(DATA_PROCESSED_DIR / "sl_uhi_cleaned.csv")

    X = df[FEATURE_COLUMNS].copy()
    y = df[TARGET_COLUMN].values
    y_hotspot = df["is_heat_hotspot"].values

    # Stratified split by zone + season so spatial & seasonal structure is preserved
    strat_key = df["zone"].astype(str) + "_" + df["season"].astype(str)
    X_train, X_test, y_train, y_test, yh_train, yh_test = train_test_split(
        X, y, y_hotspot, test_size=0.20, random_state=RANDOM_SEED, stratify=strat_key
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=250, max_depth=12, min_samples_leaf=3, random_state=RANDOM_SEED, n_jobs=-1
        ),
        "XGBoost": XGBRegressor(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=5,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=RANDOM_SEED,
            n_jobs=-1,
        ),
    }

    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    scoring = {
        "mae": "neg_mean_absolute_error",
        "rmse": "neg_root_mean_squared_error",
        "r2": "r2",
    }

    results_table: List[Dict[str, object]] = []
    fitted_pipelines: Dict[str, Pipeline] = {}
    predictions_test: Dict[str, np.ndarray] = {}

    for name, estimator in models.items():
        pipe = Pipeline([("prep", _build_preprocessor()), ("model", estimator)])
        cv_out = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)

        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        fitted_pipelines[name] = pipe
        predictions_test[name] = y_pred

        results_table.append(
            {
                "model": name,
                "test_mae": round(float(mean_absolute_error(y_test, y_pred)), 4),
                "test_rmse": round(float(root_mean_squared_error(y_test, y_pred)), 4),
                "test_r2": round(float(r2_score(y_test, y_pred)), 4),
                "cv_mae_mean": round(float(-cv_out["test_mae"].mean()), 4),
                "cv_mae_std": round(float(cv_out["test_mae"].std()), 4),
                "cv_rmse_mean": round(float(-cv_out["test_rmse"].mean()), 4),
                "cv_rmse_std": round(float(cv_out["test_rmse"].std()), 4),
                "cv_r2_mean": round(float(cv_out["test_r2"].mean()), 4),
                "cv_r2_std": round(float(cv_out["test_r2"].std()), 4),
            }
        )

    metrics_df = pd.DataFrame(results_table).sort_values("test_rmse").reset_index(drop=True)
    best_model_name = str(metrics_df.loc[0, "model"])
    best_pipe = fitted_pipelines[best_model_name]
    best_pred = predictions_test[best_model_name]
    residuals = y_test - best_pred

    # Save best model & feature metadata
    joblib.dump(best_pipe, OUTPUT_MODELS_DIR / "best_uhi_model.joblib")

    # Hotspot Classification Evaluation (Confusion Matrix)
    # 1. Thresholded regression hotspot prediction vs actual P75 hotspot
    hotspot_threshold_c = float(np.quantile(y_train, 0.75))
    reg_hotspot_pred = (best_pred >= hotspot_threshold_c).astype(int)

    # 2. Dedicated XGBoost Classifier for Urban Heat Hotspot identification
    clf_pipe = Pipeline(
        [
            ("prep", _build_preprocessor()),
            (
                "clf",
                XGBClassifier(
                    n_estimators=200,
                    learning_rate=0.06,
                    max_depth=4,
                    random_state=RANDOM_SEED,
                    eval_metric="logloss",
                ),
            ),
        ]
    )
    clf_pipe.fit(X_train, yh_train)
    clf_pred = clf_pipe.predict(X_test)

    cm_reg = confusion_matrix(yh_test, reg_hotspot_pred)
    cm_clf = confusion_matrix(yh_test, clf_pred)

    clf_metrics = {
        "threshold_lst_c": round(hotspot_threshold_c, 2),
        "regression_threshold_accuracy": round(float(accuracy_score(yh_test, reg_hotspot_pred)), 4),
        "regression_threshold_precision": round(float(precision_score(yh_test, reg_hotspot_pred)), 4),
        "regression_threshold_recall": round(float(recall_score(yh_test, reg_hotspot_pred)), 4),
        "regression_threshold_f1": round(float(f1_score(yh_test, reg_hotspot_pred)), 4),
        "xgb_classifier_accuracy": round(float(accuracy_score(yh_test, clf_pred)), 4),
        "xgb_classifier_precision": round(float(precision_score(yh_test, clf_pred)), 4),
        "xgb_classifier_recall": round(float(recall_score(yh_test, clf_pred)), 4),
        "xgb_classifier_f1": round(float(f1_score(yh_test, clf_pred)), 4),
        "xgb_confusion_matrix": cm_clf.tolist(),
    }

    # Feature importance from XGBoost / Random Forest
    prep_fitted = best_pipe.named_steps["prep"]
    cat_names = list(prep_fitted.named_transformers_["cat"].get_feature_names_out(CATEGORICAL_FEATURES))
    all_feat_names = NUMERIC_FEATURES + cat_names
    model_obj = best_pipe.named_steps["model"]
    if hasattr(model_obj, "feature_importances_"):
        importances = model_obj.feature_importances_
    else:
        importances = np.abs(model_obj.coef_)
    fi_df = pd.DataFrame({"feature": all_feat_names, "importance": importances}).sort_values("importance", ascending=False)

    # Visualization 1: Model Comparison (RMSE & R2)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    sns.barplot(data=metrics_df, x="model", y="test_rmse", hue="model", palette="viridis", legend=False, ax=axes[0])
    axes[0].set_title("A. Test RMSE Comparison (Lower is Better)")
    axes[0].set_ylabel("RMSE (°C)")
    axes[0].set_xlabel("")
    for p in axes[0].patches:
        axes[0].annotate(f"{p.get_height():.3f}", (p.get_x() + p.get_width() / 2.0, p.get_height()), ha="center", va="bottom", fontsize=9.5)

    sns.barplot(data=metrics_df, x="model", y="test_r2", hue="model", palette="magma", legend=False, ax=axes[1])
    axes[1].set_title("B. Test R² Score Comparison (Higher is Better)")
    axes[1].set_ylabel("R² Score")
    axes[1].set_ylim(0, 1.05)
    axes[1].set_xlabel("")
    for p in axes[1].patches:
        axes[1].annotate(f"{p.get_height():.4f}", (p.get_x() + p.get_width() / 2.0, p.get_height()), ha="center", va="bottom", fontsize=9.5)

    fig.suptitle("Machine Learning Model Performance Comparison for Sierra Leone LST Prediction", fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "ml_model_comparison.png", dpi=200)
    plt.close(fig)

    # Visualization 2: Residual Analysis
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    axes[0].scatter(y_test, best_pred, alpha=0.55, color="#1f78b4", edgecolors="k", linewidths=0.3)
    lims = [min(y_test.min(), best_pred.min()), max(y_test.max(), best_pred.max())]
    axes[0].plot(lims, lims, "r--", lw=2)
    axes[0].set_title(f"A. Actual vs. Predicted LST ({best_model_name})")
    axes[0].set_xlabel("Actual LST (°C)")
    axes[0].set_ylabel("Predicted LST (°C)")

    axes[1].scatter(best_pred, residuals, alpha=0.55, color="#e66101", edgecolors="k", linewidths=0.3)
    axes[1].axhline(0, color="black", linestyle="--", lw=1.5)
    axes[1].set_title("B. Residuals vs. Fitted Values")
    axes[1].set_xlabel("Predicted LST (°C)")
    axes[1].set_ylabel("Residual (Actual - Predicted °C)")

    sns.histplot(residuals, kde=True, bins=24, color="#5e3c99", ax=axes[2])
    axes[2].axvline(0, color="red", linestyle="--", lw=1.5)
    axes[2].set_title("C. Residual Error Distribution")
    axes[2].set_xlabel("Residual (°C)")

    fig.suptitle(f"Residual Diagnostics for Best Model: {best_model_name}", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "ml_residual_analysis.png", dpi=200)
    plt.close(fig)

    # Visualization 3: Feature Importance
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.barplot(data=fi_df, x="importance", y="feature", hue="feature", palette="rocket", legend=False, ax=ax)
    ax.set_title(f"Feature Importance Ranking ({best_model_name})", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Relative Importance Score")
    ax.set_ylabel("Predictor Variable")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "ml_feature_importance.png", dpi=200)
    plt.close(fig)

    # Visualization 4: Confusion Matrix (Hotspot Detection)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    ConfusionMatrixDisplay(cm_reg, display_labels=["Normal", "Hotspot"]).plot(ax=axes[0], cmap="Blues", colorbar=False)
    axes[0].set_title(f"A. {best_model_name} (LST ≥ {hotspot_threshold_c:.1f}°C)")
    ConfusionMatrixDisplay(cm_clf, display_labels=["Normal", "Hotspot"]).plot(ax=axes[1], cmap="Oranges", colorbar=False)
    axes[1].set_title("B. XGBoost Hotspot Classifier")
    fig.suptitle("Confusion Matrices for Urban Heat Hotspot Identification (Test Set)", fontsize=12.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_FIGURES_DIR / "ml_confusion_matrix.png", dpi=200)
    plt.close(fig)

    ml_summary = {
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "best_model": best_model_name,
        "model_comparison": metrics_df.to_dict(orient="records"),
        "feature_importance": fi_df.round(4).to_dict(orient="records"),
        "hotspot_classification": clf_metrics,
        "residual_stats": {
            "mean_residual": round(float(residuals.mean()), 4),
            "std_residual": round(float(residuals.std()), 4),
        },
    }
    with open(OUTPUT_MODELS_DIR / "ml_metrics.json", "w", encoding="utf-8") as f:
        json.dump(ml_summary, f, indent=2)
    return ml_summary


if __name__ == "__main__":
    summary = run_ml_pipeline()
    print("Best Model:", summary["best_model"])
    print(pd.DataFrame(summary["model_comparison"]))
