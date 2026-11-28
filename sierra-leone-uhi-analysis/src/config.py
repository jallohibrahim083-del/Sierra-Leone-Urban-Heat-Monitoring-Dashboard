"""Configuration constants, Sierra Leone geographic bounds, and SDG metadata."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
OUTPUT_MODELS_DIR = PROJECT_ROOT / "outputs" / "models"
OUTPUT_REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"

# Sierra Leone geographic bounding box (WGS 84)
SL_LAT_MIN = 6.90
SL_LAT_MAX = 10.02
SL_LON_MIN = -13.35
SL_LON_MAX = -10.25

# Physical bounds for quality control
LST_MIN_VALID_C = 14.0
LST_MAX_VALID_C = 55.0

RANDOM_SEED = 42

# Representative study zones across Sierra Leone (urban wards, secondary cities, rural baselines)
STUDY_ZONES = [
    {"zone": "Kroo Bay & CBD", "district": "Western Area Urban", "lat": 8.488, "lon": -13.235, "zone_type": "Informal Coastal Core", "elev_m": 8, "base_ndvi": 0.14, "base_ndbi": 0.42, "pop_km2": 32500, "road_km_km2": 18.5, "coastal_km": 0.3, "is_urban": 1},
    {"zone": "Susan's Bay & East End", "district": "Western Area Urban", "lat": 8.489, "lon": -13.224, "zone_type": "High-Density Core", "elev_m": 12, "base_ndvi": 0.12, "base_ndbi": 0.45, "pop_km2": 35000, "road_km_km2": 19.8, "coastal_km": 0.4, "is_urban": 1},
    {"zone": "Cline Town & Kissy", "district": "Western Area Urban", "lat": 8.478, "lon": -13.195, "zone_type": "Industrial-Residential", "elev_m": 22, "base_ndvi": 0.16, "base_ndbi": 0.40, "pop_km2": 26500, "road_km_km2": 16.4, "coastal_km": 1.1, "is_urban": 1},
    {"zone": "Wellington Industrial", "district": "Western Area Urban", "lat": 8.466, "lon": -13.170, "zone_type": "Industrial Corridor", "elev_m": 28, "base_ndvi": 0.17, "base_ndbi": 0.44, "pop_km2": 21000, "road_km_km2": 15.2, "coastal_km": 1.8, "is_urban": 1},
    {"zone": "Calaba Town & Allen Town", "district": "Western Area Urban", "lat": 8.448, "lon": -13.145, "zone_type": "Peri-Urban Expansion", "elev_m": 45, "base_ndvi": 0.25, "base_ndbi": 0.31, "pop_km2": 15500, "road_km_km2": 11.4, "coastal_km": 3.4, "is_urban": 1},
    {"zone": "Brookfields & Congo Cross", "district": "Western Area Urban", "lat": 8.473, "lon": -13.252, "zone_type": "Commercial-Residential", "elev_m": 32, "base_ndvi": 0.22, "base_ndbi": 0.34, "pop_km2": 22000, "road_km_km2": 15.0, "coastal_km": 1.5, "is_urban": 1},
    {"zone": "Aberdeen & Lumley", "district": "Western Area Urban", "lat": 8.478, "lon": -13.285, "zone_type": "Coastal Commercial", "elev_m": 15, "base_ndvi": 0.27, "base_ndbi": 0.29, "pop_km2": 14500, "road_km_km2": 12.8, "coastal_km": 0.6, "is_urban": 1},
    {"zone": "Hill Station & Regent", "district": "Western Area Urban", "lat": 8.442, "lon": -13.230, "zone_type": "Hillside Deforested", "elev_m": 295, "base_ndvi": 0.46, "base_ndbi": 0.16, "pop_km2": 7200, "road_km_km2": 7.5, "coastal_km": 4.8, "is_urban": 1},
    {"zone": "Waterloo Growth Hub", "district": "Western Area Rural", "lat": 8.338, "lon": -13.071, "zone_type": "Peri-Urban Expansion", "elev_m": 38, "base_ndvi": 0.33, "base_ndbi": 0.27, "pop_km2": 9800, "road_km_km2": 9.8, "coastal_km": 6.5, "is_urban": 1},
    {"zone": "Peninsula Forest Reserve", "district": "Western Area Rural", "lat": 8.378, "lon": -13.208, "zone_type": "Vegetated Rural Baseline", "elev_m": 410, "base_ndvi": 0.78, "base_ndbi": -0.22, "pop_km2": 180, "road_km_km2": 0.8, "coastal_km": 5.2, "is_urban": 0},
    {"zone": "Bo City Center", "district": "Bo", "lat": 7.964, "lon": -11.738, "zone_type": "Secondary Urban Core", "elev_m": 93, "base_ndvi": 0.24, "base_ndbi": 0.32, "pop_km2": 11200, "road_km_km2": 11.6, "coastal_km": 92.0, "is_urban": 1},
    {"zone": "Kenema Urban Core", "district": "Kenema", "lat": 7.876, "lon": -11.187, "zone_type": "Secondary Urban Core", "elev_m": 238, "base_ndvi": 0.28, "base_ndbi": 0.29, "pop_km2": 9600, "road_km_km2": 10.4, "coastal_km": 128.0, "is_urban": 1},
    {"zone": "Makeni Urban Core", "district": "Bombali", "lat": 8.886, "lon": -12.044, "zone_type": "Secondary Urban Core", "elev_m": 84, "base_ndvi": 0.21, "base_ndbi": 0.33, "pop_km2": 8900, "road_km_km2": 10.1, "coastal_km": 118.0, "is_urban": 1},
    {"zone": "Koidu Mining Urban", "district": "Kono", "lat": 8.644, "lon": -10.971, "zone_type": "Mining-Urban Hub", "elev_m": 385, "base_ndvi": 0.23, "base_ndbi": 0.35, "pop_km2": 8400, "road_km_km2": 9.3, "coastal_km": 215.0, "is_urban": 1},
    {"zone": "Port Loko Corridor", "district": "Port Loko", "lat": 8.766, "lon": -12.787, "zone_type": "Peri-Urban Corridor", "elev_m": 35, "base_ndvi": 0.34, "base_ndbi": 0.24, "pop_km2": 6400, "road_km_km2": 8.2, "coastal_km": 38.0, "is_urban": 1},
    {"zone": "Gola Forest Buffer", "district": "Kailahun", "lat": 7.648, "lon": -10.902, "zone_type": "Vegetated Rural Baseline", "elev_m": 265, "base_ndvi": 0.82, "base_ndbi": -0.26, "pop_km2": 65, "road_km_km2": 0.4, "coastal_km": 145.0, "is_urban": 0},
    {"zone": "Outamba-Kilimi Savanna", "district": "Karene", "lat": 9.748, "lon": -12.104, "zone_type": "Rural Savanna Baseline", "elev_m": 155, "base_ndvi": 0.64, "base_ndbi": -0.09, "pop_km2": 45, "road_km_km2": 0.5, "coastal_km": 165.0, "is_urban": 0},
    {"zone": "Bonthe Rural Coast", "district": "Bonthe", "lat": 7.528, "lon": -12.502, "zone_type": "Rural Coastal Baseline", "elev_m": 6, "base_ndvi": 0.68, "base_ndbi": -0.14, "pop_km2": 220, "road_km_km2": 0.9, "coastal_km": 1.2, "is_urban": 0},
]


def ensure_directories() -> None:
    """Create all project data and output directories if absent."""
    for d in [
        DATA_RAW_DIR,
        DATA_PROCESSED_DIR,
        OUTPUT_FIGURES_DIR,
        OUTPUT_MODELS_DIR,
        OUTPUT_REPORTS_DIR,
    ]:
        d.mkdir(parents=True, exist_ok=True)
