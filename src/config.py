"""Configuration constants, paths, feature definitions, and CV grids."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

CLEANED_CSV = PROCESSED_DIR / "rice_yield_2018_2023_cleaned.csv"
MODELING_CSV = PROCESSED_DIR / "rice_yield_2018_2022_modeling.csv"
SEASONAL_CSV = PROCESSED_DIR / "rice_yield_2018_2023_seasonal.csv"

RANDOM_SEED = 42
SPATIAL_SEEDS = [42, 123, 456]

CAT_FEATURES = ["Province"]
REGION_FEATURES = ["Island_Region"]
NUM_FEATURES = [
    "Wet_Season_Rainfall",
    "Dry_Season_Rainfall",
    "Dry_Months_Count",
    "Avg_Temperature",
    "Max_Dry_Temp",
    "Avg_Humidity",
]
ALL_FEATURES = CAT_FEATURES + NUM_FEATURES
TARGET_COL = "Yield"

RF_PARAM_GRID = {
    "model__n_estimators": [100, 200],
    "model__max_depth": [None, 5, 10],
    "model__min_samples_leaf": [1, 2, 4],
}

GB_PARAM_GRID = {
    "model__n_estimators": [50, 100, 200],
    "model__learning_rate": [0.05, 0.1],
    "model__max_depth": [2, 3, 5],
    "model__min_samples_leaf": [1, 3],
}

# Proposal Table 3 Success Criteria
RANDOM_R2_MIN = 0.75
TEMPORAL_R2_MIN = 0.60
SPATIAL_R2_MIN = 0.60
MIN_GAIN_OVER_LR = 0.10
