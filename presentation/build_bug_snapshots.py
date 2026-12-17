"""Generate 3 realistic spreadsheet/data evidence PNGs for Slides 05-07."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

RAW_CSV = ROOT / "data/raw/Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv"
CLEAN_CSV = ROOT / "data/processed/rice_yield_2018_2023_cleaned.csv"
SEASONAL_CSV = ROOT / "data/processed/rice_yield_2018_2023_seasonal.csv"
NASA_CSV = ROOT / "data/processed/nasa_power_monthly_2018_2023.csv"

plt.rcParams["font.family"] = "DejaVu Sans"


def _draw_spreadsheet_table(
    ax,
    title_bar: str,
    headers: list[str],
    row_nums: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    highlight_cols: set[int],
    bad_note: str,
) -> None:
    """Draw a realistic Excel/CSV spreadsheet viewer frame on a matplotlib axis."""
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Outer window border
    ax.add_patch(Rectangle((0.5, 2), 99, 96, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4))
    # Spreadsheet title strip
    ax.add_patch(Rectangle((0.5, 86), 99, 12, facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=1.0))
    ax.text(2.5, 92, title_bar, fontsize=10.5, fontweight="bold", color="#0F172A", va="center")
    ax.text(97.5, 92, bad_note, fontsize=9.5, fontweight="bold", color="#B91C1C", va="center", ha="right")

    # Column letter header bar (Line # + A..E)
    total_w = 99.0
    num_col_w = 8.0
    scale = (total_w - num_col_w) / sum(col_widths)
    widths = [num_col_w] + [w * scale for w in col_widths]
    xs = [0.5]
    for w in widths:
        xs.append(xs[-1] + w)

    n_rows = len(rows) + 1  # +1 for header row
    table_top = 86.0
    table_bottom = 4.0
    row_h = (table_top - table_bottom) / n_rows

    # Header row
    y0 = table_top - row_h
    all_headers = ["Line"] + headers
    for c_idx, h_text in enumerate(all_headers):
        ax.add_patch(
            Rectangle((xs[c_idx], y0), widths[c_idx], row_h, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.9)
        )
        ax.text(
            xs[c_idx] + widths[c_idx] / 2,
            y0 + row_h / 2,
            h_text,
            fontsize=9.8,
            fontweight="bold",
            color="#334155",
            ha="center",
            va="center",
        )

    # Data rows
    for r_idx, r_vals in enumerate(rows):
        yr = y0 - (r_idx + 1) * row_h
        # Line number gutter
        ax.add_patch(
            Rectangle((xs[0], yr), widths[0], row_h, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.8)
        )
        ax.text(
            xs[0] + widths[0] / 2,
            yr + row_h / 2,
            row_nums[r_idx],
            fontsize=9.2,
            color="#64748B",
            ha="center",
            va="center",
        )
        for c_idx, val in enumerate(r_vals):
            col_i = c_idx + 1
            is_bad = c_idx in highlight_cols
            bg = "#FEE2E2" if is_bad else "#FFFFFF"
            fg = "#B91C1C" if is_bad else "#0F172A"
            fw = "bold" if is_bad else "normal"
            ax.add_patch(
                Rectangle((xs[col_i], yr), widths[col_i], row_h, facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8)
            )
            ha = "left" if c_idx == 0 else "right"
            tx = xs[col_i] + 1.5 if c_idx == 0 else xs[col_i] + widths[col_i] - 1.5
            ax.text(tx, yr + row_h / 2, val, fontsize=9.8, fontweight=fw, color=fg, ha=ha, va="center")


def build_bug1_png(raw: pd.DataFrame, clean: pd.DataFrame) -> None:
    raw_c = raw.copy()
    raw_c["Yield"] = raw_c["Production"] / raw_c["Harvested Area"]
    raw_c["Line"] = raw_c.index + 2

    # 5 real impossible rows from Kalimantan & Sulawesi
    sample_specs = [
        ("Gorontalo", 2020),
        ("Sulawesi Utara", 2020),
        ("Kalimantan Utara", 2021),
        ("Sulawesi Selatan", 2018),
        ("Kalimantan Selatan", 2020),
    ]
    picked = []
    for prov, yr in sample_specs:
        row = raw_c[(raw_c["Province"] == prov) & (raw_c["Year"] == yr)].iloc[0]
        picked.append(row)

    row_nums = [str(int(r["Line"])) for r in picked]
    rows = [
        [
            r["Province"],
            str(int(r["Year"])),
            f"{int(r['Harvested Area']):,}",
            f"{int(r['Production']):,}",
            f"{r['Yield']:.2f} t/ha",
        ]
        for r in picked
    ]

    fig = plt.figure(figsize=(10.5, 8.2), dpi=220, facecolor="#FFFFFF")
    ax_top = fig.add_axes([0.04, 0.54, 0.93, 0.42])
    _draw_spreadsheet_table(
        ax_top,
        title_bar="Raw CSV Snapshot (Erlin_New.csv)",
        headers=["Province", "Year", "Harvested Area (ha)", "Production (tons)", "Yield (= D / C)"],
        row_nums=row_nums,
        rows=rows,
        col_widths=[25, 9, 20, 20, 18],
        highlight_cols={4},
        bad_note="Impossible: 0.12 - 110.10 t/ha",
    )

    ax_bot = fig.add_axes([0.21, 0.09, 0.76, 0.38])
    ks_provs = [
        p for p in raw_c["Province"].unique()
        if p.startswith("Kalimantan") or p.startswith("Sulawesi") or p == "Gorontalo"
    ]
    raw_ks = raw_c[raw_c["Province"].isin(ks_provs)]["Yield"].values
    clean_ks = clean[clean["Province"].isin(ks_provs)]["Yield"].values

    rng = np.random.default_rng(42)
    y_raw = rng.uniform(0.72, 1.28, size=len(raw_ks))
    y_cln = rng.uniform(-0.28, 0.28, size=len(clean_ks))

    ax_bot.axvspan(2.5, 7.5, color="#DCFCE7", alpha=0.75, zorder=0)
    ax_bot.text(8.5, 1.44, "Realistic Rice Yield Band (2.5 - 7.5 t/ha)", fontsize=9.5, color="#166534", fontweight="bold", ha="left")

    ax_bot.scatter(raw_ks, y_raw, color="#DC2626", alpha=0.82, s=36, edgecolors="white", linewidth=0.5, zorder=3)
    ax_bot.scatter(clean_ks, y_cln, color="#16A34A", alpha=0.88, s=40, edgecolors="white", linewidth=0.5, zorder=3)

    ax_bot.annotate(
        "Gorontalo 2020\n(110.10 t/ha)",
        xy=(110.0967, y_raw[np.argmax(raw_ks)]),
        xytext=(88, 1.32),
        fontsize=9.2,
        fontweight="bold",
        color="#B91C1C",
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1.2),
    )

    ax_bot.set_yticks([0, 1])
    ax_bot.set_yticklabels(["After Un-Transposing\n(2.79 - 5.32 t/ha)", "Raw CSV (66 Rows)\n(0.12 - 110.10 t/ha)"], fontsize=10, fontweight="bold", color="#0F172A")
    ax_bot.set_xlabel("Calculated Rice Yield (tons / hectare)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax_bot.set_title("Kalimantan & Sulawesi Yields: Before vs. After Un-Transposing", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax_bot.set_xlim(-3, 118)
    ax_bot.set_ylim(-0.6, 1.65)
    ax_bot.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_bot.spines["top"].set_visible(False)
    ax_bot.spines["right"].set_visible(False)

    fig.savefig(ASSETS_DIR / "bug1_scrambled_rows.png", dpi=220)
    plt.close(fig)


def build_bug2_png(raw: pd.DataFrame, seasonal: pd.DataFrame) -> None:
    r23 = raw[raw["Year"] == 2023].copy()
    r23["Line"] = r23.index + 2
    provs_to_show = ["Aceh", "Bengkulu", "Jawa Barat", "Bali", "Kalimantan Selatan", "Papua"]
    picked = [r23[r23["Province"] == p].iloc[0] for p in provs_to_show]

    row_nums = [str(int(r["Line"])) for r in picked]
    rows = [
        [
            r["Province"],
            str(int(r["Year"])),
            f"{int(r['Rainfall']):,}",
            f"{int(r['Humidity'])}%",
            f"{int(r['Temperature'])} C",
        ]
        for r in picked
    ]

    fig = plt.figure(figsize=(10.5, 8.2), dpi=220, facecolor="#FFFFFF")
    ax_top = fig.add_axes([0.04, 0.54, 0.93, 0.42])
    _draw_spreadsheet_table(
        ax_top,
        title_bar="Raw CSV Year = 2023 (6 Sample Provinces out of 34)",
        headers=["Province", "Year", "Rainfall (mm)", "Humidity", "Temperature"],
        row_nums=row_nums,
        rows=rows,
        col_widths=[28, 10, 18, 18, 18],
        highlight_cols={2, 3, 4},
        bad_note="All 34 Rows Identical (Variance = 0.0)",
    )

    ax_bot = fig.add_axes([0.11, 0.10, 0.86, 0.37])
    rng = np.random.default_rng(7)
    for yr in range(2018, 2024):
        vals = raw[raw["Year"] == yr]["Rainfall"].values
        jitter = rng.uniform(-0.14, 0.14, size=len(vals))
        if yr == 2023:
            ax_bot.scatter([yr] * len(vals), vals, color="#DC2626", s=55, zorder=4, label="Raw 2023 (All 34 stacked at 2,555 mm)")
        else:
            ax_bot.scatter(yr + jitter, vals, color="#64748B", alpha=0.65, s=26, zorder=2)

    # Plot real 2023 NASA POWER annual total (Wet + Dry) shifted slightly right for crystal-clear comparison
    nasa_2023 = seasonal[seasonal["Year"] == 2023]
    nasa_tot = (nasa_2023["Wet_Season_Rainfall"] + nasa_2023["Dry_Season_Rainfall"]).values
    jitter_n = rng.uniform(0.24, 0.44, size=len(nasa_tot))
    ax_bot.scatter(2023 + jitter_n, nasa_tot, color="#16A34A", alpha=0.85, s=34, zorder=3, label="NASA POWER 2023 (Real provincial spread)")

    ax_bot.annotate(
        "Raw 2023: 34 identical\nconstants (2,555 mm)",
        xy=(2023.0, 2555),
        xytext=(2021.35, 4220),
        fontsize=9.3,
        fontweight="bold",
        color="#B91C1C",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#FCA5A5"),
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1.3),
    )

    ax_bot.set_xticks([2018, 2019, 2020, 2021, 2022, 2023])
    ax_bot.set_xticklabels(["2018", "2019", "2020", "2021", "2022", "2023\n(Raw vs NASA)"], fontsize=10, fontweight="bold", color="#0F172A")
    ax_bot.set_ylabel("Annual Rainfall (mm)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax_bot.set_title("Raw CSV Rainfall by Year vs. Real NASA POWER 2023 Spread", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax_bot.set_ylim(400, 4950)
    ax_bot.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=9.0)
    ax_bot.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_bot.spines["top"].set_visible(False)
    ax_bot.spines["right"].set_visible(False)

    fig.savefig(ASSETS_DIR / "bug2_frozen_2023.png", dpi=220)
    plt.close(fig)


def build_bug3_png(nasa: pd.DataFrame) -> None:
    monthly = nasa[nasa["Year"].isin([2022, 2023])].groupby(["Year", "Month"])["Monthly_Rainfall_mm"].mean().unstack(0)
    months = np.arange(1, 13)
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig = plt.figure(figsize=(10.5, 8.2), dpi=220, facecolor="#FFFFFF")
    gs = fig.add_gridspec(2, 1, height_ratios=[2.35, 1.0], hspace=0.32)

    ax = fig.add_subplot(gs[0])
    # Shade May-Oct Dry Season
    ax.axvspan(5, 10, color="#FEF3C7", alpha=0.65, zorder=0)
    ax.text(7.5, 330, "Dry Season Window (May - Oct)\n2022: 1,332 mm  vs.  2023 El Nino: 746 mm (-44%)", fontsize=9.8, fontweight="bold", color="#92400E", ha="center", va="top")

    ax.plot(months, monthly[2022].values, marker="o", linewidth=2.8, markersize=6, color="#0284C7", label="2022 Wet La Nina (Dry-Season Total: 1,332 mm)")
    ax.plot(months, monthly[2023].values, marker="s", linewidth=2.8, markersize=6, color="#DC2626", label="2023 El Nino Drought (Dry-Season Total: 746 mm)")

    ax.axhline(100, linestyle="--", linewidth=1.3, color="#64748B")
    ax.text(1.1, 106, "100 mm/mo Dry-Month Threshold (Oldeman)", fontsize=9.0, color="#475569", fontweight="bold")

    ax.set_xticks(months)
    ax.set_xticklabels(month_names, fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_ylabel("34-Province Avg Rainfall (mm / mo)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax.set_title("Monthly NASA POWER Rainfall: Why Yearly Sums Hid the 2023 Drought", fontsize=12, fontweight="bold", color="#0F172A", pad=10)
    ax.set_ylim(40, 345)
    ax.set_xlim(0.7, 12.3)
    ax.legend(loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Bottom panel: Feature importance Before vs After
    ax_imp = fig.add_subplot(gs[1])
    labels = ["Before:\nAnnual Total Rain", "After:\nDry-Season Rain (May-Oct)"]
    vals = [0.54, 44.12]
    colors_bar = ["#94A3B8", "#1F2BE0"]
    bars = ax_imp.barh([0, 1], vals, height=0.52, color=colors_bar)
    ax_imp.set_yticks([0, 1])
    ax_imp.set_yticklabels(labels, fontsize=10.5, fontweight="bold", color="#0F172A")
    ax_imp.set_xlabel("Model Permutation Importance Share (%)", fontsize=10, fontweight="bold", color="#0F172A")
    ax_imp.set_title("Impact on Gradient Boosting Importance (Temporal 2023 Test)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=8)
    ax_imp.set_xlim(0, 58)
    for bar, v in zip(bars, vals):
        ax_imp.text(v + 1.0, bar.get_y() + bar.get_height() / 2, f"{v:.2f}%" if v < 1 else f"{v:.1f}% (#1 Driver)", va="center", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax_imp.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_imp.spines["top"].set_visible(False)
    ax_imp.spines["right"].set_visible(False)

    fig.subplots_adjust(left=0.25, right=0.96, top=0.94, bottom=0.09)
    fig.savefig(ASSETS_DIR / "bug3_hidden_droughts.png", dpi=220)
    plt.close(fig)


def main() -> None:
    raw = pd.read_csv(RAW_CSV)
    clean = pd.read_csv(CLEAN_CSV)
    seasonal = pd.read_csv(SEASONAL_CSV)
    nasa = pd.read_csv(NASA_CSV)

    build_bug1_png(raw, clean)
    build_bug2_png(raw, seasonal)
    build_bug3_png(nasa)
    print("Generated 3 bug snapshot PNGs in", ASSETS_DIR)


if __name__ == "__main__":
    main()
