"""Train, tune, validate, and explain rice yield ML models on 2018-2023 seasonal data."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    ALL_FEATURES,
    ARTIFACTS_DIR,
    CAT_FEATURES,
    GB_PARAM_GRID,
    MIN_GAIN_OVER_LR,
    NUM_FEATURES,
    RANDOM_R2_MIN,
    RANDOM_SEED,
    REGION_FEATURES,
    RF_PARAM_GRID,
    SEASONAL_CSV,
    SPATIAL_R2_MIN,
    TARGET_COL,
    TEMPORAL_R2_MIN,
)
from splits import (
    SplitData,
    get_random_split,
    get_spatial_splits,
    get_temporal_splits,
)


def build_pipeline(model_name: str, cat_cols: list[str]) -> Pipeline:
    """Create a leakage-free preprocessing + estimator pipeline."""
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                cat_cols,
            ),
            ("num", StandardScaler(), NUM_FEATURES),
        ],
        remainder="drop",
    )
    if model_name == "LinearRegression":
        estimator = LinearRegression()
    elif model_name == "RandomForest":
        estimator = RandomForestRegressor(random_state=RANDOM_SEED)
    elif model_name == "GradientBoosting":
        estimator = GradientBoostingRegressor(random_state=RANDOM_SEED)
    else:
        raise ValueError(f"Unknown model_name: {model_name}")

    return Pipeline([("prep", preprocessor), ("model", estimator)])


def fit_and_evaluate_split(
    split: SplitData,
    model_name: str,
    cat_cols: list[str],
) -> tuple[dict, Pipeline]:
    """Fit model (with nested 5-fold GridSearchCV for tree models) and score test set."""
    feature_cols = cat_cols + NUM_FEATURES
    X_train = split.train_df[feature_cols]
    y_train = split.train_df[TARGET_COL].to_numpy()
    X_test = split.test_df[feature_cols]
    y_test = split.test_df[TARGET_COL].to_numpy()

    pipeline = build_pipeline(model_name, cat_cols)

    if model_name == "LinearRegression":
        pipeline.fit(X_train, y_train)
        best_pipe = pipeline
        best_params: dict = {}
    else:
        param_grid = RF_PARAM_GRID if model_name == "RandomForest" else GB_PARAM_GRID
        search = GridSearchCV(
            estimator=pipeline,
            param_grid=param_grid,
            cv=5,
            scoring="r2",
            n_jobs=-1,
        )
        search.fit(X_train, y_train)
        best_pipe = search.best_estimator_
        best_params = {
            k.replace("model__", ""): v for k, v in search.best_params_.items()
        }

    preds = best_pipe.predict(X_test)
    metrics = {
        "r2": round(float(r2_score(y_test, preds)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, preds))), 4),
        "mae": round(float(mean_absolute_error(y_test, preds)), 4),
        "best_params": best_params,
    }
    return metrics, best_pipe


def aggregate_split_metrics(split_results: list[dict]) -> dict[str, dict]:
    """Compute mean and std of R2, RMSE, MAE across splits per model."""
    summary: dict[str, dict] = {}
    models = list(split_results[0]["models"].keys())
    for m in models:
        r2s = [s["models"][m]["r2"] for s in split_results]
        rmses = [s["models"][m]["rmse"] for s in split_results]
        maes = [s["models"][m]["mae"] for s in split_results]
        summary[m] = {
            "r2_mean": round(float(np.mean(r2s)), 4),
            "r2_std": round(float(np.std(r2s, ddof=1)) if len(r2s) > 1 else 0.0, 4),
            "rmse_mean": round(float(np.mean(rmses)), 4),
            "rmse_std": round(
                float(np.std(rmses, ddof=1)) if len(rmses) > 1 else 0.0, 4
            ),
            "mae_mean": round(float(np.mean(maes)), 4),
            "mae_std": round(float(np.std(maes, ddof=1)) if len(maes) > 1 else 0.0, 4),
        }
    return summary


def evaluate_suite(
    splits: list[SplitData],
    cat_cols: list[str],
    models: list[str],
) -> tuple[list[dict], dict[str, dict], dict[str, Pipeline]]:
    """Run all models across a list of splits and return per-split + aggregated stats."""
    per_split = []
    last_fitted: dict[str, Pipeline] = {}
    for s in splits:
        model_metrics = {}
        for m in models:
            metrics, pipe = fit_and_evaluate_split(s, m, cat_cols)
            model_metrics[m] = metrics
            last_fitted[m] = pipe
        per_split.append(
            {
                "split": s.name,
                "metadata": s.metadata,
                "models": model_metrics,
            }
        )
    summary = aggregate_split_metrics(per_split)
    return per_split, summary, last_fitted


def extract_feature_importance(pipe: Pipeline, split: SplitData) -> dict:
    """Compute test-set permutation importance and aggregated impurity importance."""
    X_test = split.test_df[ALL_FEATURES]
    y_test = split.test_df[TARGET_COL].to_numpy()

    perm = permutation_importance(
        pipe,
        X_test,
        y_test,
        n_repeats=30,
        random_state=RANDOM_SEED,
        scoring="r2",
        n_jobs=-1,
    )
    perm_dict = {
        feat: {
            "mean": round(float(perm.importances_mean[idx]), 4),
            "std": round(float(perm.importances_std[idx]), 4),
        }
        for idx, feat in enumerate(ALL_FEATURES)
    }

    prep: ColumnTransformer = pipe.named_steps["prep"]
    ohe: OneHotEncoder = prep.named_transformers_["cat"]
    n_ohe = len(ohe.get_feature_names_out(["Province"]))
    raw_imp = pipe.named_steps["model"].feature_importances_

    prov_imp = float(np.sum(raw_imp[:n_ohe]))
    climate_imps = {
        feat: float(raw_imp[n_ohe + i]) for i, feat in enumerate(NUM_FEATURES)
    }
    impurity_all = {
        "Province": round(prov_imp, 4),
        **{k: round(v, 4) for k, v in climate_imps.items()},
    }

    climate_total = sum(climate_imps.values())
    impurity_climate_share = {
        k: round(v / climate_total, 4) if climate_total > 0 else 0.0
        for k, v in climate_imps.items()
    }

    perm_climate_pos = {k: max(0.0, perm_dict[k]["mean"]) for k in NUM_FEATURES}
    perm_climate_total = sum(perm_climate_pos.values())
    perm_climate_share = {
        k: round(v / perm_climate_total, 4) if perm_climate_total > 0 else 0.0
        for k, v in perm_climate_pos.items()
    }

    return {
        "split": split.name,
        "permutation_r2_drop": perm_dict,
        "permutation_climate_share": perm_climate_share,
        "impurity_all_features": impurity_all,
        "impurity_climate_share": impurity_climate_share,
    }


def select_best_tree_model(
    random_summary: dict[str, dict],
    temporal_summary: dict[str, dict],
    spatial_summary: dict[str, dict],
) -> tuple[str, dict[str, float]]:
    """Select best tree model across Random + Temporal + Spatial; prefer RF within 0.01."""
    avg_scores = {}
    for m in ["RandomForest", "GradientBoosting"]:
        avg_scores[m] = round(
            float(
                np.mean(
                    [
                        random_summary[m]["r2_mean"],
                        temporal_summary[m]["r2_mean"],
                        spatial_summary[m]["r2_mean"],
                    ]
                )
            ),
            4,
        )
    if avg_scores["GradientBoosting"] - avg_scores["RandomForest"] > 0.01:
        return "GradientBoosting", avg_scores
    return "RandomForest", avg_scores


def compute_province_stats(df: pd.DataFrame) -> dict[str, dict]:
    """Compute 2018-2023 historical averages per province for the dashboard."""
    stats: dict[str, dict] = {}
    for prov, grp in df.groupby("Province"):
        row = {
            "Island_Region": str(grp["Island_Region"].iloc[0]),
            "Yield_mean": round(float(grp["Yield"].mean()), 4),
            "Yield_std": round(float(grp["Yield"].std(ddof=1)), 4),
        }
        for col in NUM_FEATURES:
            row[f"{col}_mean"] = round(float(grp[col].mean()), 2)
        stats[str(prov)] = row
    return dict(sorted(stats.items()))


def compute_feature_bounds(df: pd.DataFrame) -> dict[str, dict]:
    """Record observed min/max across 2018-2023 for each climate feature."""
    return {
        col: {
            "min": round(float(df[col].min()), 2),
            "max": round(float(df[col].max()), 2),
        }
        for col in NUM_FEATURES
    }


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SEASONAL_CSV)
    models = ["LinearRegression", "RandomForest", "GradientBoosting"]

    # 1. Random Split
    random_split = get_random_split(df)
    random_per_split, random_summary, random_pipes = evaluate_suite(
        [random_split], CAT_FEATURES, models
    )

    # 2. Temporal Expanding-Window Splits (4 windows: 2020, 2021, 2022, 2023)
    temporal_splits = get_temporal_splits(df)
    temporal_per_split, temporal_summary, temporal_pipes = evaluate_suite(
        temporal_splits, CAT_FEATURES, models
    )

    # 3. Spatial Splits (Province OHE) + Spatial Ablation (Island_Region OHE)
    spatial_splits = get_spatial_splits(df)
    spatial_per_split, spatial_summary, _ = evaluate_suite(
        spatial_splits, CAT_FEATURES, models
    )
    spatial_region_per_split, spatial_region_summary, _ = evaluate_suite(
        spatial_splits, REGION_FEATURES, models
    )

    # 4. Select best tree model
    best_model_name, avg_tree_r2 = select_best_tree_model(
        random_summary, temporal_summary, spatial_summary
    )

    # 5. Evaluate Proposal Table 3 Success Criteria
    best_tree_random_r2 = random_summary[best_model_name]["r2_mean"]
    best_tree_temporal_r2 = temporal_summary[best_model_name]["r2_mean"]
    best_tree_spatial_r2 = spatial_summary[best_model_name]["r2_mean"]

    lr_temporal_r2 = temporal_summary["LinearRegression"]["r2_mean"]
    lr_spatial_r2 = spatial_summary["LinearRegression"]["r2_mean"]

    criteria = {
        "random_split_r2_ge_0_75": {
            "threshold": RANDOM_R2_MIN,
            "observed": best_tree_random_r2,
            "passed": bool(best_tree_random_r2 >= RANDOM_R2_MIN),
        },
        "temporal_expanding_r2_ge_0_60": {
            "threshold": TEMPORAL_R2_MIN,
            "observed": best_tree_temporal_r2,
            "passed": bool(best_tree_temporal_r2 >= TEMPORAL_R2_MIN),
        },
        "spatial_split_r2_ge_0_60": {
            "threshold": SPATIAL_R2_MIN,
            "observed": best_tree_spatial_r2,
            "passed": bool(best_tree_spatial_r2 >= SPATIAL_R2_MIN),
        },
        "tree_gain_over_lr_ge_0_10_both_blocked": {
            "threshold": MIN_GAIN_OVER_LR,
            "temporal_gain": round(best_tree_temporal_r2 - lr_temporal_r2, 4),
            "spatial_gain": round(best_tree_spatial_r2 - lr_spatial_r2, 4),
            "passed": bool(
                (best_tree_temporal_r2 - lr_temporal_r2) >= MIN_GAIN_OVER_LR
                and (best_tree_spatial_r2 - lr_spatial_r2) >= MIN_GAIN_OVER_LR
            ),
        },
    }

    # 6. Feature Importance on held-out test sets (Random & Temporal 2023)
    fi_random = extract_feature_importance(random_pipes[best_model_name], random_split)
    fi_temporal_2023 = extract_feature_importance(
        temporal_pipes[best_model_name], temporal_splits[-1]
    )
    feature_importance_payload = {
        "model": best_model_name,
        "random_split": fi_random,
        "temporal_2023_split": fi_temporal_2023,
    }
    (ARTIFACTS_DIR / "feature_importance.json").write_text(
        json.dumps(feature_importance_payload, indent=2), encoding="utf-8"
    )

    # 7. Retrain selected model on full 2018-2023 seasonal dataset (204 rows)
    full_split = SplitData(
        name="full_2018_2023",
        train_df=df,
        test_df=df,
        metadata={"n_rows": len(df)},
    )
    _, full_best_pipe = fit_and_evaluate_split(full_split, best_model_name, CAT_FEATURES)
    joblib.dump(full_best_pipe, ARTIFACTS_DIR / "best_model.joblib")

    best_params_full = {
        k: v
        for k, v in full_best_pipe.named_steps["model"].get_params().items()
        if k in ["n_estimators", "max_depth", "min_samples_leaf", "learning_rate"]
    }

    quantile_artifacts = []
    if best_model_name == "GradientBoosting":
        interval_method = "gb_quantile_models"
        X_full = df[ALL_FEATURES]
        y_full = df[TARGET_COL].to_numpy()
        for alpha, fname in [
            (0.05, "gb_quantile_05.joblib"),
            (0.95, "gb_quantile_95.joblib"),
        ]:
            q_pipe = build_pipeline("GradientBoosting", CAT_FEATURES)
            q_pipe.named_steps["model"].set_params(
                loss="quantile",
                alpha=alpha,
                **best_params_full,
            )
            q_pipe.fit(X_full, y_full)
            out_path = ARTIFACTS_DIR / fname
            joblib.dump(q_pipe, out_path)
            quantile_artifacts.append(str(out_path))
    else:
        interval_method = "rf_tree_quantiles"

    # 8. Save province stats & training results
    province_stats = compute_province_stats(df)
    (ARTIFACTS_DIR / "province_stats.json").write_text(
        json.dumps(province_stats, indent=2), encoding="utf-8"
    )

    training_results = {
        "dataset_source": str(SEASONAL_CSV),
        "dataset_rows_modeling": len(df),
        "selected_model": best_model_name,
        "interval_method": interval_method,
        "selected_model_avg_r2": avg_tree_r2,
        "selected_model_full_params": best_params_full,
        "quantile_artifacts": quantile_artifacts,
        "feature_bounds": compute_feature_bounds(df),
        "random_split": {
            "per_split": random_per_split,
            "summary": random_summary,
        },
        "temporal_expanding_2018_2023": {
            "per_split": temporal_per_split,
            "summary": temporal_summary,
        },
        "spatial_province_ohe": {
            "per_split": spatial_per_split,
            "summary": spatial_summary,
        },
        "spatial_island_region_ablation": {
            "per_split": spatial_region_per_split,
            "summary": spatial_region_summary,
        },
        "proposal_table3_criteria": criteria,
    }
    (ARTIFACTS_DIR / "training_results.json").write_text(
        json.dumps(training_results, indent=2), encoding="utf-8"
    )

    print(f"Selected model: {best_model_name} (avg R2={avg_tree_r2[best_model_name]})")
    print(f"Random R2:   {random_summary[best_model_name]['r2_mean']}")
    print(f"Temporal R2: {temporal_summary[best_model_name]['r2_mean']}")
    print(f"Spatial R2:  {spatial_summary[best_model_name]['r2_mean']}")
    print("Artifacts saved to:", ARTIFACTS_DIR)


if __name__ == "__main__":
    main()
