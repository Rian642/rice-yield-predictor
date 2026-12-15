"""Generate 5 publication-grade 300-DPI PNG charts summarizing project results."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import ARTIFACTS_DIR, CAT_FEATURES, DATA_DIR, NUM_FEATURES, PROJECT_ROOT, SEASONAL_CSV
from splits import get_temporal_splits
from train_eval import fit_and_evaluate_split

CHARTS_DIR = PROJECT_ROOT / "docs" / "charts"
RAW_CSV = DATA_DIR / "raw" / "Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv"

# Minimalist palette
GREEN = "#166534"
SKY = "#0284C7"
SLATE = "#475569"
AMBER = "#D97706"
RED = "#B91C1C"
PURPLE = "#7C3AED"

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#CBD5E1",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
    }
)


def plot_model_validation_r2(results: dict) -> None:
    schemes = [
        ("Random\nStratified", results["random_split"]["summary"]),
        ("Temporal\n(4-Win Mean)", results["temporal_expanding_2018_2023"]["summary"]),
        (
            "Temporal 2023\n(El Niño)",
            {
                m: {"r2_mean": results["temporal_expanding_2018_2023"]["per_split"][-1]["models"][m]["r2"]}
                for m in ["LinearRegression", "RandomForest", "GradientBoosting"]
            },
        ),
        ("Spatial\n(Province OHE)", results["spatial_province_ohe"]["summary"]),
        ("Spatial\n(Island_Region)", results["spatial_island_region_ablation"]["summary"]),
    ]

    labels = [s[0] for s in schemes]
    lr = [s[1]["LinearRegression"]["r2_mean"] for s in schemes]
    rf = [s[1]["RandomForest"]["r2_mean"] for s in schemes]
    gb = [s[1]["GradientBoosting"]["r2_mean"] for s in schemes]

    x = np.arange(len(labels))
    w = 0.25

    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    b1 = ax.bar(x - w, lr, w, label="Linear Regression", color=SLATE)
    b2 = ax.bar(x, rf, w, label="Random Forest", color=SKY)
    b3 = ax.bar(x + w, gb, w, label="Gradient Boosting", color=GREEN)

    ax.axhline(0, color="#0F172A", linewidth=0.9)
    ax.axhline(0.75, color=AMBER, linestyle="--", linewidth=1.1, label="Proposal Random Target (0.75)")
    ax.axhline(0.60, color=RED, linestyle=":", linewidth=1.2, label="Proposal Blocked Target (0.60)")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            va = "bottom" if h >= 0 else "top"
            offset = 0.025 if h >= 0 else -0.025
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + offset,
                f"{h:.2f}",
                ha="center",
                va=va,
                fontsize=7.8,
                fontweight="bold",
                color="#0F172A",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("R² Score (Out-of-Sample)")
    ax.set_ylim(-0.34, 1.08)
    ax.set_title("Model Performance (R²) Across All Validation Schemes (n = 204)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=8.5, ncol=2)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_model_validation_r2.png", dpi=300)
    plt.close(fig)


def plot_temporal_trajectory(results: dict) -> None:
    splits = results["temporal_expanding_2018_2023"]["per_split"]
    years = [str(s["metadata"]["test_year"]) for s in splits]
    years[-1] = "2023\n(El Niño)"
    x = np.arange(len(years))

    lr = [s["models"]["LinearRegression"]["r2"] for s in splits]
    rf = [s["models"]["RandomForest"]["r2"] for s in splits]
    gb = [s["models"]["GradientBoosting"]["r2"] for s in splits]

    fig, ax = plt.subplots(figsize=(8.8, 5.0), dpi=300)
    ax.plot(x, lr, marker="o", linewidth=2.3, color=SLATE, label="Linear Regression")
    ax.plot(x, rf, marker="s", linewidth=2.3, color=SKY, label="Random Forest")
    ax.plot(x, gb, marker="^", linewidth=2.6, color=GREEN, label="Gradient Boosting")

    ax.axhline(0.60, color=RED, linestyle="--", linewidth=1.2, label="Proposal Temporal Target (0.60)")

    for i in range(len(x)):
        ax.annotate(f"{lr[i]:.3f}", (x[i], lr[i]), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color=SLATE, fontweight="bold")
        ax.annotate(f"{gb[i]:.3f}", (x[i], gb[i]), textcoords="offset points", xytext=(-18, 9), ha="center", fontsize=8.5, color=GREEN, fontweight="bold")
        ax.annotate(f"{rf[i]:.3f}", (x[i], rf[i]), textcoords="offset points", xytext=(16, -15), ha="center", fontsize=8.5, color=SKY, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels([f"Test {y}\n({s['metadata']['n_train']} train rows)" for y, s in zip(years, splits)])
    ax.set_ylabel("Holdout R² Score")
    ax.set_ylim(0.0, 1.02)
    ax.set_title("Expanding-Window Temporal Validation Trajectory (2020–2023)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True, fontsize=8.8)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_temporal_expanding_trajectory.png", dpi=300)
    plt.close(fig)


def plot_feature_importance_2023(fi: dict) -> None:
    t23 = fi["temporal_2023_split"]
    perm = t23["permutation_climate_share"]
    imp = t23["impurity_climate_share"]

    label_map = {
        "Dry_Season_Rainfall": "Dry-Season Rainfall (May–Oct)",
        "Avg_Temperature": "Average Temperature",
        "Avg_Humidity": "Relative Humidity",
        "Max_Dry_Temp": "Peak Dry-Season Temp",
        "Wet_Season_Rainfall": "Wet-Season Rainfall (Nov–Apr)",
        "Dry_Months_Count": "Dry Months (< 100 mm/mo)",
    }

    keys = sorted(perm.keys(), key=lambda k: perm[k])
    y = np.arange(len(keys))
    h = 0.36

    perm_vals = [perm[k] * 100 for k in keys]
    imp_vals = [imp[k] * 100 for k in keys]

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    b1 = ax.barh(y + h / 2, perm_vals, h, label="Permutation Importance (Primary, Held-Out 2023)", color=GREEN)
    b2 = ax.barh(y - h / 2, imp_vals, h, label="Impurity Importance (Gini, Training)", color=SKY, alpha=0.85)

    for bar in b1:
        w = bar.get_width()
        ax.text(w + 0.8, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.5, fontweight="bold", color=GREEN)
    for bar in b2:
        w = bar.get_width()
        ax.text(w + 0.8, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.2, color=SKY)

    ax.set_yticks(y)
    ax.set_yticklabels([label_map[k] for k in keys])
    ax.set_xlabel("Normalized Climate Share (%)")
    ax.set_xlim(0, 53)
    ax.set_title("Climate Feature Importance: 2023 Holdout (Gradient Boosting)", fontsize=12)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True, fontsize=8.6)
    fig.text(
        0.5,
        0.01,
        "Note: Province baseline R² drop = 0.304. Prior to NASA POWER seasonal features, annual Rainfall had only 0.54% importance.",
        ha="center",
        fontsize=8.2,
        color=SLATE,
    )

    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(CHARTS_DIR / "03_feature_importance_2023.png", dpi=300)
    plt.close(fig)


def plot_actual_vs_predicted_2023(df: pd.DataFrame) -> None:
    temporal_splits = get_temporal_splits(df)
    split_2023 = temporal_splits[-1]
    metrics, pipe = fit_and_evaluate_split(split_2023, "GradientBoosting", CAT_FEATURES)

    te = split_2023.test_df.copy()
    te["Pred"] = pipe.predict(te[CAT_FEATURES + NUM_FEATURES])

    region_colors = {
        "Java": GREEN,
        "Sumatra": SKY,
        "Sulawesi": AMBER,
        "Kalimantan": RED,
        "Other": PURPLE,
    }

    fig, ax = plt.subplots(figsize=(8.2, 6.4), dpi=300)
    for reg, grp in te.groupby("Island_Region"):
        ax.scatter(
            grp["Yield"],
            grp["Pred"],
            s=65,
            alpha=0.88,
            color=region_colors.get(reg, SLATE),
            edgecolors="white",
            linewidth=0.7,
            label=reg,
        )

    lims = [2.4, 6.5]
    ax.plot(lims, lims, "--", color="#0F172A", linewidth=1.2, label="Ideal (Actual = Predicted)")

    offsets = {
        "Bali": (-18, -20),
        "Jawa Barat": (-68, 14),
        "Sulawesi Selatan": (10, -14),
        "Kalimantan Barat": (-15, 16),
        "DKI Jakarta": (-62, -12),
    }
    for prov, xy_off in offsets.items():
        row = te[te["Province"] == prov].iloc[0]
        ax.annotate(
            prov,
            (row["Yield"], row["Pred"]),
            textcoords="offset points",
            xytext=xy_off,
            fontsize=8.2,
            color="#0F172A",
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7),
        )

    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_xlabel("Actual 2023 Rice Yield (tons/ha)")
    ax.set_ylabel("Predicted 2023 Rice Yield (tons/ha)")
    ax.set_title(
        f"2023 El Niño Holdout: Actual vs. Predicted (R² = {metrics['r2']:.3f}, RMSE = {metrics['rmse']:.3f})",
        fontsize=11.8,
    )
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper left", frameon=True, fontsize=8.5, ncol=2)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_actual_vs_predicted_2023.png", dpi=300)
    plt.close(fig)


def plot_cleaning_and_enso(df_seasonal: pd.DataFrame) -> None:
    raw_df = pd.read_csv(RAW_CSV)
    raw_yield = raw_df["Production"] / raw_df["Harvested Area"]
    clean_yield = df_seasonal["Yield"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)

    # Panel A: Raw vs Cleaned Yield (Log scale so 0.12 and 110.10 are both legible)
    bp = ax1.boxplot(
        [raw_yield, clean_yield],
        tick_labels=["Raw Source CSV\n(Transposed Blocks)", "Cleaned Dataset\n(Un-Transposed)"],
        patch_artist=True,
        widths=0.42,
        flierprops=dict(marker="o", markersize=4.5, alpha=0.65),
    )
    bp["boxes"][0].set_facecolor("#FECACA")
    bp["boxes"][0].set_edgecolor(RED)
    bp["boxes"][1].set_facecolor("#BBF7D0")
    bp["boxes"][1].set_edgecolor(GREEN)
    for med in bp["medians"]:
        med.set_color("#0F172A")
        med.set_linewidth(1.8)

    ax1.set_yscale("log")
    ax1.set_ylabel("Rice Yield (tons/ha, log scale)")
    ax1.set_title("A. Data Cleaning Impact on Yield Range")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.annotate("Max 110.10 t/ha\n(Gorontalo 2020)", xy=(1, 110.1), xytext=(1.18, 55), fontsize=8, color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=0.8))
    ax1.annotate("Min 0.12 t/ha\n(Kalsel 2020)", xy=(1, 0.12), xytext=(1.18, 0.22), fontsize=8, color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED, lw=0.8))
    ax1.annotate("Realistic Range:\n2.65 – 7.28 t/ha", xy=(2, 7.28), xytext=(1.42, 14), fontsize=8.2, color=GREEN, fontweight="bold", arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.8))

    # Panel B: 2018-2023 ENSO Contrast (Dry-Season Rain vs Max Dry Temp)
    ann = df_seasonal.groupby("Year")[["Dry_Season_Rainfall", "Max_Dry_Temp"]].mean()
    yrs = ann.index.astype(str).tolist()
    x = np.arange(len(yrs))

    bar_colors = [AMBER if y in ("2019", "2023") else SKY for y in yrs]
    bars = ax2.bar(x, ann["Dry_Season_Rainfall"], width=0.52, color=bar_colors, alpha=0.88, label="Mean Dry-Season Rain (mm)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs)
    ax2.set_ylabel("Mean Dry-Season Rainfall (May–Oct, mm)", color=SKY)
    ax2.set_ylim(0, 1650)
    ax2.set_title("B. NASA POWER Captures 2019 & 2023 El Niño Droughts")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    for b in bars:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 28, f"{h:.0f}", ha="center", fontsize=8, fontweight="bold", color="#0F172A")

    ax2_t = ax2.twinx()
    ax2_t.spines["top"].set_visible(False)
    ax2_t.plot(x, ann["Max_Dry_Temp"], color=RED, marker="o", linewidth=2.2, label="Peak Dry-Season Temp (°C)")
    ax2_t.set_ylabel("Mean Peak Dry-Season Temp (°C)", color=RED)
    ax2_t.set_ylim(30.0, 33.6)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_cleaning_and_enso_overview.png", dpi=300)
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    results = json.loads((ARTIFACTS_DIR / "training_results.json").read_text(encoding="utf-8"))
    fi = json.loads((ARTIFACTS_DIR / "feature_importance.json").read_text(encoding="utf-8"))
    df_seasonal = pd.read_csv(SEASONAL_CSV)

    plot_model_validation_r2(results)
    plot_temporal_trajectory(results)
    plot_feature_importance_2023(fi)
    plot_actual_vs_predicted_2023(df_seasonal)
    plot_cleaning_and_enso(df_seasonal)
    print("Generated 5 charts in:", CHARTS_DIR)


if __name__ == "__main__":
    main()
