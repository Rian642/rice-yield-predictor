"""Generate 4 realistic spreadsheet/data snapshot PNGs for Slides 04, 05, 13, and 14."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

CLEAN_CSV = ROOT / "data/processed/rice_yield_2018_2023_cleaned.csv"
NASA_CSV = ROOT / "data/processed/nasa_power_monthly_2018_2023.csv"
SEASONAL_CSV = ROOT / "data/processed/rice_yield_2018_2023_seasonal.csv"

plt.rcParams["font.family"] = "DejaVu Sans"


def _draw_table(
    ax,
    title_bar: str,
    right_note: str,
    right_color: str,
    headers: list[str],
    row_nums: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    cell_style_fn=None,
) -> None:
    """Draw a crisp Excel/CSV-style spreadsheet table on a matplotlib axis."""
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.add_patch(Rectangle((0.5, 2), 99, 96, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4))
    ax.add_patch(Rectangle((0.5, 86), 99, 12, facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=1.0))
    ax.text(2.5, 92, title_bar, fontsize=10.2, fontweight="bold", color="#0F172A", va="center")
    ax.text(97.5, 92, right_note, fontsize=9.5, fontweight="bold", color=right_color, va="center", ha="right")

    total_w = 99.0
    num_col_w = 7.5
    scale = (total_w - num_col_w) / sum(col_widths)
    widths = [num_col_w] + [w * scale for w in col_widths]
    xs = [0.5]
    for w in widths:
        xs.append(xs[-1] + w)

    n_rows = len(rows) + 1
    table_top = 86.0
    table_bottom = 3.0
    row_h = (table_top - table_bottom) / n_rows

    # Header row
    y0 = table_top - row_h
    for c_idx, h_text in enumerate(["Line"] + headers):
        ax.add_patch(
            Rectangle((xs[c_idx], y0), widths[c_idx], row_h, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.9)
        )
        ax.text(
            xs[c_idx] + widths[c_idx] / 2,
            y0 + row_h / 2,
            h_text,
            fontsize=9.5,
            fontweight="bold",
            color="#334155",
            ha="center",
            va="center",
        )

    # Data rows
    for r_idx, r_vals in enumerate(rows):
        yr = y0 - (r_idx + 1) * row_h
        ax.add_patch(
            Rectangle((xs[0], yr), widths[0], row_h, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.8)
        )
        ax.text(
            xs[0] + widths[0] / 2,
            yr + row_h / 2,
            row_nums[r_idx],
            fontsize=9.0,
            color="#64748B",
            ha="center",
            va="center",
        )
        for c_idx, val in enumerate(r_vals):
            col_i = c_idx + 1
            bg, fg, fw = ("#FFFFFF", "#0F172A", "normal")
            if cell_style_fn is not None:
                bg, fg, fw = cell_style_fn(r_idx, c_idx, r_vals)
            ax.add_patch(
                Rectangle((xs[col_i], yr), widths[col_i], row_h, facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8)
            )
            ha = "left" if c_idx == 0 else "right"
            tx = xs[col_i] + 1.4 if c_idx == 0 else xs[col_i] + widths[col_i] - 1.4
            ax.text(tx, yr + row_h / 2, val, fontsize=9.4, fontweight=fw, color=fg, ha=ha, va="center")


def build_data1_bps(clean: pd.DataFrame) -> None:
    sample_provs = [
        "Aceh",
        "Jawa Barat",
        "Jawa Timur",
        "Bali",
        "Kalimantan Selatan",
        "Sulawesi Selatan",
        "Papua",
    ]
    sub = clean[(clean["Year"] == 2023) & (clean["Province"].isin(sample_provs))].copy()
    sub["Line"] = sub.index + 2
    row_nums = [str(int(r["Line"])) for _, r in sub.iterrows()]
    rows = [
        [
            r["Province"],
            r["Island_Region"],
            str(int(r["Year"])),
            f"{int(r['Harvested_Area']):,}",
            f"{int(r['Production']):,}",
            f"{r['Yield']:.2f} t/ha",
        ]
        for _, r in sub.iterrows()
    ]

    def _style(_r_idx: int, c_idx: int, _vals: list[str]):
        if c_idx == 5:
            return ("#DCFCE7", "#166534", "bold")
        return ("#FFFFFF", "#0F172A", "normal")

    fig = plt.figure(figsize=(10.5, 8.2), dpi=220, facecolor="#FFFFFF")

    ax_top = fig.add_axes([0.03, 0.48, 0.94, 0.48])
    _draw_table(
        ax_top,
        title_bar="rice_yield_2018_2023_cleaned.csv (Year 2023 Sample)",
        right_note="Target: Yield = Harvest / Area",
        right_color="#166534",
        headers=["Province", "Island", "Year", "Area (ha)", "Harvest (tons)", "Yield (t/ha)"],
        row_nums=row_nums,
        rows=rows,
        col_widths=[25, 13, 8, 17, 18, 15],
        cell_style_fn=_style,
    )

    ax_bot = fig.add_axes([0.20, 0.08, 0.76, 0.33])
    reg = clean.groupby("Island_Region")["Yield"].mean().sort_values(ascending=True)
    bar_colors = ["#1F2BE0" if idx == "Java" else "#64748B" for idx in reg.index]
    bars = ax_bot.barh(range(len(reg)), reg.values, height=0.58, color=bar_colors)
    ax_bot.set_yticks(range(len(reg)))
    ax_bot.set_yticklabels(list(reg.index), fontsize=10.5, fontweight="bold", color="#0F172A")
    ax_bot.set_xlabel("Average Rice Yield 2018-2023 (tons / hectare)", fontsize=10, fontweight="bold", color="#0F172A")
    ax_bot.set_title("Why Location Matters: Average Yield by Island Region (91.2% Variance)", fontsize=11.2, fontweight="bold", color="#0F172A", pad=8)
    ax_bot.set_xlim(0, 6.8)
    for bar, val in zip(bars, reg.values):
        ax_bot.text(val + 0.12, bar.get_y() + bar.get_height() / 2, f"{val:.2f} t/ha", va="center", fontsize=10.0, fontweight="bold", color="#0F172A")
    ax_bot.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_bot.spines["top"].set_visible(False)
    ax_bot.spines["right"].set_visible(False)

    fig.savefig(ASSETS_DIR / "data1_bps_yields.png", dpi=220)
    plt.close(fig)


def build_data2_nasa(nasa: pd.DataFrame, seasonal: pd.DataFrame) -> None:
    m_sub = nasa[
        (nasa["Province"] == "Jawa Timur")
        & (nasa["Year"] == 2023)
        & (nasa["Month"].isin([1, 3, 6, 8, 9, 12]))
    ].copy()
    m_sub["Line"] = m_sub.index + 2
    row_nums_m = [str(int(r["Line"])) for _, r in m_sub.iterrows()]
    rows_m = [
        [
            r["Province"],
            r["Date"],
            f"{r['Monthly_Rainfall_mm']:.1f} mm",
            f"{r['T2M_C']:.1f} C",
            f"{r['T2M_MAX_C']:.1f} C",
            f"{r['RH2M_pct']:.1f}%",
        ]
        for _, r in m_sub.iterrows()
    ]

    def _style_nasa(r_idx: int, c_idx: int, _vals: list[str]):
        # Highlight Jun, Aug, Sep (indices 2, 3, 4) dry El Nino months
        if r_idx in (2, 3, 4) and c_idx >= 2:
            return ("#FEF3C7", "#92400E", "bold")
        return ("#FFFFFF", "#0F172A", "normal")

    s_sub = seasonal[
        (seasonal["Year"] == 2023)
        & (seasonal["Province"].isin(["Aceh", "Jawa Timur", "Bali", "Papua"]))
    ].copy()
    s_sub["Line"] = s_sub.index + 2
    row_nums_s = [str(int(r["Line"])) for _, r in s_sub.iterrows()]
    rows_s = [
        [
            r["Province"],
            f"{r['Yield']:.2f} t/ha",
            f"{r['Wet_Season_Rainfall']:.0f} mm",
            f"{r['Dry_Season_Rainfall']:.0f} mm",
            f"{int(r['Dry_Months_Count'])} mos",
            f"{r['Avg_Temperature']:.1f} C",
        ]
        for _, r in s_sub.iterrows()
    ]

    def _style_seas(_r_idx: int, c_idx: int, _vals: list[str]):
        if c_idx in (2, 3, 4, 5):
            return ("#DBEAFE", "#1E40AF", "bold")
        return ("#FFFFFF", "#0F172A", "normal")

    fig = plt.figure(figsize=(10.5, 8.2), dpi=220, facecolor="#FFFFFF")

    ax_top = fig.add_axes([0.03, 0.52, 0.94, 0.45])
    _draw_table(
        ax_top,
        title_bar="nasa_power_monthly_2018_2023.csv (Jawa Timur 2023 Sample)",
        right_note="2,448 Monthly Satellite Records",
        right_color="#92400E",
        headers=["Province", "Month", "Rain (mm)", "Avg Temp", "Peak Heat", "Humidity"],
        row_nums=row_nums_m,
        rows=rows_m,
        col_widths=[20, 14, 17, 15, 15, 14],
        cell_style_fn=_style_nasa,
    )

    # Middle connector banner
    ax_mid = fig.add_axes([0.03, 0.44, 0.94, 0.06])
    ax_mid.axis("off")
    ax_mid.text(
        0.5,
        0.5,
        "Aggregated into 6 seasonal features and merged cleanly onto 204 BPS rows (0 missing values)",
        fontsize=10.2,
        fontweight="bold",
        color="#1F2BE0",
        ha="center",
        va="center",
    )

    ax_bot = fig.add_axes([0.03, 0.03, 0.94, 0.39])
    _draw_table(
        ax_bot,
        title_bar="rice_yield_2018_2023_seasonal.csv (Final Model Table · 2023 Sample)",
        right_note="6 Engineered Seasonal Features",
        right_color="#1E40AF",
        headers=["Province", "Yield", "Wet Rain", "Dry Rain", "Dry Mos", "Avg Temp"],
        row_nums=row_nums_s,
        rows=rows_s,
        col_widths=[20, 15, 16, 16, 13, 15],
        cell_style_fn=_style_seas,
    )

    fig.savefig(ASSETS_DIR / "data2_nasa_weather.png", dpi=220)
    plt.close(fig)


def build_data3_final_csv(seasonal: pd.DataFrame) -> None:
    """Render a full-width, 13-column snapshot of rice_yield_2018_2023_seasonal.csv."""
    targets = [
        ("Aceh", 2023),
        ("Sumatera Utara", 2023),
        ("Jawa Barat", 2023),
        ("Jawa Timur", 2022),
        ("Jawa Timur", 2023),
        ("Bali", 2023),
        ("Nusa Tenggara Timur", 2023),
        ("Kalimantan Selatan", 2023),
        ("Sulawesi Selatan", 2023),
        ("Papua", 2023),
    ]
    selected = []
    for prov, yr in targets:
        match = seasonal[(seasonal["Province"] == prov) & (seasonal["Year"] == yr)]
        if len(match) != 1:
            raise ValueError(f"Expected 1 row for ({prov}, {yr}), got {len(match)}")
        selected.append(match.iloc[0])
    sub = pd.DataFrame(selected)
    row_nums = [str(int(idx) + 2) for idx in sub.index]

    headers = [
        "Line",
        "Province",
        "Island_\nRegion",
        "Year",
        "Harvested_\nArea (ha)",
        "Production\n(tons)",
        "Yield\n(t/ha)",
        "Wet_Season_\nRainfall",
        "Dry_Season_\nRainfall",
        "Annual_\nRainfall*",
        "Dry_Months_\nCount",
        "Avg_\nTemp (°C)",
        "Max_Dry_\nTemp (°C)",
        "Avg_\nHumidity",
    ]
    rows = []
    for _, r in sub.iterrows():
        rows.append(
            [
                r["Province"],
                r["Island_Region"],
                str(int(r["Year"])),
                f"{int(r['Harvested_Area']):,}",
                f"{int(r['Production']):,}",
                f"{r['Yield']:.2f}",
                f"{r['Wet_Season_Rainfall']:,.0f} mm",
                f"{r['Dry_Season_Rainfall']:,.0f} mm",
                f"{r['Annual_Rainfall']:,.0f} mm",
                f"{int(r['Dry_Months_Count'])}",
                f"{r['Avg_Temperature']:.1f}°C",
                f"{r['Max_Dry_Temp']:.1f}°C",
                f"{r['Avg_Humidity']:.1f}%",
            ]
        )

    rel_widths = [4.0, 14.0, 7.6, 4.4, 8.2, 8.2, 5.8, 7.6, 7.6, 7.4, 6.4, 6.2, 6.4, 6.2]
    total_w = 99.0
    scale = total_w / sum(rel_widths)
    widths = [w * scale for w in rel_widths]
    xs = [0.5]
    for w in widths:
        xs.append(xs[-1] + w)

    fig = plt.figure(figsize=(17.5, 6.55), dpi=220, facecolor="#FFFFFF")
    ax = fig.add_axes([0.008, 0.02, 0.984, 0.96])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Outer border
    ax.add_patch(Rectangle((0.5, 2.0), 99.0, 96.0, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4))

    # Row heights
    title_h = 9.2
    group_h = 7.2
    hdr_h = 11.4
    legend_h = 6.8
    data_h = (96.0 - title_h - group_h - hdr_h - legend_h) / len(rows)

    # 1. Top title bar
    y_title = 98.0 - title_h
    ax.add_patch(Rectangle((0.5, y_title), 99.0, title_h, facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=1.0))
    ax.text(
        1.8,
        y_title + title_h / 2,
        "rice_yield_2018_2023_seasonal.csv  —  Complete Model-Ready Table (BPS + NASA POWER)",
        fontsize=10.5,
        fontweight="bold",
        color="#0F172A",
        va="center",
    )
    ax.text(
        98.2,
        y_title + title_h / 2,
        "204 Rows × 13 Columns · 0 Missing Values",
        fontsize=9.8,
        fontweight="bold",
        color="#166534",
        va="center",
        ha="right",
    )

    # 2. Column-group banner row
    y_group = y_title - group_h
    groups = [
        (0, 4, "#F8FAFC", "#334155", "KEYS (3)"),
        (4, 7, "#DCFCE7", "#166534", "BPS RICE DATA (3 · TARGET = YIELD)"),
        (7, 14, "#DBEAFE", "#1E40AF", "NASA POWER SEASONAL CLIMATE (7 · 6 MODEL INPUTS + ANNUAL REF)"),
    ]
    for c_start, c_end, g_bg, g_fg, g_label in groups:
        gx = xs[c_start]
        gw = xs[c_end] - xs[c_start]
        ax.add_patch(Rectangle((gx, y_group), gw, group_h, facecolor=g_bg, edgecolor="#CBD5E1", linewidth=0.9))
        ax.text(
            gx + gw / 2,
            y_group + group_h / 2,
            g_label,
            fontsize=8.6,
            fontweight="bold",
            color=g_fg,
            ha="center",
            va="center",
        )

    # 3. Column header row
    y_hdr = y_group - hdr_h
    for c_idx, h_text in enumerate(headers):
        ax.add_patch(
            Rectangle((xs[c_idx], y_hdr), widths[c_idx], hdr_h, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.9)
        )
        ax.text(
            xs[c_idx] + widths[c_idx] / 2,
            y_hdr + hdr_h / 2,
            h_text,
            fontsize=8.4,
            fontweight="bold",
            color="#334155",
            ha="center",
            va="center",
        )

    # 4. Data rows
    for r_idx, r_vals in enumerate(rows):
        yr = y_hdr - (r_idx + 1) * data_h
        is_el_nino_extreme = r_vals[0] in ("Jawa Timur", "Nusa Tenggara Timur") and r_vals[2] == "2023"

        # Line number cell
        ax.add_patch(
            Rectangle((xs[0], yr), widths[0], data_h, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.8)
        )
        ax.text(
            xs[0] + widths[0] / 2,
            yr + data_h / 2,
            row_nums[r_idx],
            fontsize=8.4,
            color="#64748B",
            ha="center",
            va="center",
        )

        for c_idx, val in enumerate(r_vals):
            col_i = c_idx + 1
            bg, fg, fw = ("#FFFFFF", "#0F172A", "normal")
            if c_idx == 5:
                bg, fg, fw = ("#DCFCE7", "#166534", "bold")
            elif c_idx == 8:
                bg, fg, fw = ("#F8FAFC", "#64748B", "normal")
            elif c_idx in (6, 7, 9, 10, 11, 12):
                if is_el_nino_extreme and c_idx in (7, 9, 11):
                    bg, fg, fw = ("#FEF3C7", "#92400E", "bold")
                else:
                    bg = "#EFF6FF"
                    fg = "#1E40AF"
                    fw = "bold" if c_idx == 7 else "normal"

            ax.add_patch(
                Rectangle((xs[col_i], yr), widths[col_i], data_h, facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8)
            )
            if c_idx in (0, 1):
                ha = "left"
                tx = xs[col_i] + 0.7
            elif c_idx == 2:
                ha = "center"
                tx = xs[col_i] + widths[col_i] / 2
            else:
                ha = "right"
                tx = xs[col_i] + widths[col_i] - 0.7
            ax.text(tx, yr + data_h / 2, val, fontsize=8.5, fontweight=fw, color=fg, ha=ha, va="center")

    # 5. Bottom ellipsis / legend row
    y_leg = 2.0
    ax.add_patch(Rectangle((0.5, y_leg), 99.0, legend_h, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.9))
    ax.text(
        50.0,
        y_leg + legend_h / 2,
        "…  194 additional rows across 34 provinces × 6 years (2018–2023)   |   Green = BPS target (Yield)   ·   Blue = 6 NASA model inputs   ·   Amber = 2023 El Niño drought extremes   ·   *Annual_Rainfall kept for reference",
        fontsize=8.3,
        color="#475569",
        ha="center",
        va="center",
    )

    fig.savefig(ASSETS_DIR / "data3_final_merged_csv.png", dpi=220)
    plt.close(fig)


def build_data4_fe_slice(seasonal: pd.DataFrame) -> None:
    """Render Slide 13's formula + Jawa Timur 2022/2023 CSV slice + 6-feature reference."""
    jt22 = seasonal[(seasonal["Province"] == "Jawa Timur") & (seasonal["Year"] == 2022)].iloc[0]
    jt23 = seasonal[(seasonal["Province"] == "Jawa Timur") & (seasonal["Year"] == 2023)].iloc[0]

    fig = plt.figure(figsize=(11.2, 8.4), dpi=220, facecolor="#FFFFFF")

    # ── Top Panel: Formula bar + 2 real comparison rows (Jawa Timur 2022 vs 2023) ──
    ax_top = fig.add_axes([0.02, 0.54, 0.96, 0.43])
    ax_top.set_xlim(0, 100)
    ax_top.set_ylim(0, 100)
    ax_top.axis("off")

    ax_top.add_patch(Rectangle((0.5, 2.0), 99.0, 96.0, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4))
    title_h = 13.0
    hdr_h = 20.0
    data_h = (96.0 - title_h - hdr_h) / 3.0

    y_title = 98.0 - title_h
    ax_top.add_patch(Rectangle((0.5, y_title), 99.0, title_h, facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=1.0))
    ax_top.text(
        2.0,
        y_title + title_h / 2,
        "rice_yield_2018_2023_seasonal.csv — 6 Engineered Columns",
        fontsize=10.0,
        fontweight="bold",
        color="#0F172A",
        va="center",
    )
    ax_top.text(
        98.0,
        y_title + title_h / 2,
        "fx = Monthly NASA -> Seasonal",
        fontsize=9.4,
        fontweight="bold",
        color="#1F2BE0",
        va="center",
        ha="right",
    )

    rel_w = [14.0, 14.8, 14.8, 14.8, 13.5, 14.8, 13.3]
    scale = 99.0 / sum(rel_w)
    widths = [w * scale for w in rel_w]
    xs = [0.5]
    for w in widths:
        xs.append(xs[-1] + w)

    headers_top = [
        "Slice",
        "Wet_Season_\nRainfall",
        "Dry_Season_\nRainfall",
        "Dry_Months_\nCount",
        "Avg_\nTemp",
        "Max_Dry_\nTemp",
        "Avg_\nHumidity",
    ]
    y_hdr = y_title - hdr_h
    for c_idx, h_text in enumerate(headers_top):
        ax_top.add_patch(
            Rectangle((xs[c_idx], y_hdr), widths[c_idx], hdr_h, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.9)
        )
        ax_top.text(
            xs[c_idx] + widths[c_idx] / 2,
            y_hdr + hdr_h / 2,
            h_text,
            fontsize=8.6,
            fontweight="bold",
            color="#334155",
            ha="center",
            va="center",
        )

    rows_top = [
        [
            "fx Formula",
            "=SUM(Nov-Apr)",
            "=SUM(May-Oct)",
            "=COUNT(<100)",
            "=MEAN(12m)",
            "=MAX(May-Oct)",
            "=MEAN(12m)",
        ],
        [
            "Jatim 2022 (L90)",
            f"{jt22['Wet_Season_Rainfall']:,.0f} mm",
            f"{jt22['Dry_Season_Rainfall']:,.0f} mm",
            f"{int(jt22['Dry_Months_Count'])} mos",
            f"{jt22['Avg_Temperature']:.1f}°C",
            f"{jt22['Max_Dry_Temp']:.1f}°C",
            f"{jt22['Avg_Humidity']:.1f}%",
        ],
        [
            "Jatim 2023 (L91)",
            f"{jt23['Wet_Season_Rainfall']:,.0f} mm",
            f"{jt23['Dry_Season_Rainfall']:,.0f} mm",
            f"{int(jt23['Dry_Months_Count'])} mos",
            f"{jt23['Avg_Temperature']:.1f}°C",
            f"{jt23['Max_Dry_Temp']:.1f}°C",
            f"{jt23['Avg_Humidity']:.1f}%",
        ],
    ]

    for r_idx, r_vals in enumerate(rows_top):
        yr = y_hdr - (r_idx + 1) * data_h
        for c_idx, val in enumerate(r_vals):
            if r_idx == 0:
                bg, fg, fw = ("#DBEAFE", "#1E40AF", "bold")
            elif c_idx == 0:
                bg, fg, fw = ("#F8FAFC", "#334155", "bold")
            elif r_idx == 2 and c_idx in (2, 3, 5):
                bg, fg, fw = ("#FEF3C7", "#92400E", "bold")
            else:
                bg = "#EFF6FF"
                fg = "#1E40AF"
                fw = "bold" if c_idx == 2 else "normal"

            ax_top.add_patch(
                Rectangle((xs[c_idx], yr), widths[c_idx], data_h, facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8)
            )
            if c_idx == 0:
                ha, tx = "left", xs[c_idx] + 1.0
            elif r_idx == 0:
                ha, tx = "center", xs[c_idx] + widths[c_idx] / 2
            else:
                ha, tx = "right", xs[c_idx] + widths[c_idx] - 1.0
            ax_top.text(tx, yr + data_h / 2, val, fontsize=8.7, fontweight=fw, color=fg, ha=ha, va="center")

    # ── Middle Connector Banner ──
    ax_mid = fig.add_axes([0.02, 0.485, 0.96, 0.048])
    ax_mid.axis("off")
    ax_mid.text(
        0.5,
        0.5,
        "↓   Exact CSV column definitions & why each seasonal signal matters for paddy rice   ↓",
        fontsize=9.8,
        fontweight="bold",
        color="#1F2BE0",
        ha="center",
        va="center",
    )

    # ── Bottom Panel: 6-Row Feature Reference Table ──
    ax_bot = fig.add_axes([0.02, 0.02, 0.96, 0.46])
    ax_bot.set_xlim(0, 100)
    ax_bot.set_ylim(0, 100)
    ax_bot.axis("off")

    ax_bot.add_patch(Rectangle((0.5, 2.0), 99.0, 96.0, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4))
    b_title_h = 12.5
    b_hdr_h = 11.5
    b_data_h = (96.0 - b_title_h - b_hdr_h) / 6.0

    y_bt = 98.0 - b_title_h
    ax_bot.add_patch(Rectangle((0.5, y_bt), 99.0, b_title_h, facecolor="#F1F5F9", edgecolor="#CBD5E1", linewidth=1.0))
    ax_bot.text(
        2.0,
        y_bt + b_title_h / 2,
        "6 Engineered Seasonal Features (Exact CSV Headers)",
        fontsize=10.0,
        fontweight="bold",
        color="#0F172A",
        va="center",
    )
    ax_bot.text(
        98.0,
        y_bt + b_title_h / 2,
        "#1 Driver: Dry_Season_Rainfall (44.1%)",
        fontsize=9.2,
        fontweight="bold",
        color="#92400E",
        va="center",
        ha="right",
    )

    b_widths = [w * (99.0 / 100.0) for w in (27.0, 19.0, 54.0)]
    b_xs = [0.5, 0.5 + b_widths[0], 0.5 + b_widths[0] + b_widths[1], 99.5]
    y_bh = y_bt - b_hdr_h
    for c_idx, h_text in enumerate(["Exact CSV Column", "Rule", "Why It Matters for Rice"]):
        ax_bot.add_patch(
            Rectangle((b_xs[c_idx], y_bh), b_widths[c_idx], b_hdr_h, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.9)
        )
        ax_bot.text(
            b_xs[c_idx] + 1.4,
            y_bh + b_hdr_h / 2,
            h_text,
            fontsize=9.0,
            fontweight="bold",
            color="#334155",
            ha="left",
            va="center",
        )

    fe_defs = [
        ("Wet_Season_Rainfall", "Sum · Nov–Apr", "Peak monsoon rain for main planting & flood risk"),
        ("Dry_Season_Rainfall", "Sum · May–Oct", "#1 weather driver (44.1%): dry-season water stress"),
        ("Dry_Months_Count", "Count < 100 mm", "Months below Oldeman rice water threshold"),
        ("Avg_Temperature", "Mean · 12 mos", "Overall yearly heat across growing cycles"),
        ("Max_Dry_Temp", "Max · May–Oct", "Hottest dry-season spike stressing rice grains"),
        ("Avg_Humidity", "Mean · 12 mos", "Air moisture linked to water loss & pests"),
    ]
    for r_idx, row_vals in enumerate(fe_defs):
        yr = y_bh - (r_idx + 1) * b_data_h
        is_top = r_idx == 1
        for c_idx, val in enumerate(row_vals):
            bg = "#EFF6FF" if is_top else "#FFFFFF"
            fg = "#1E40AF" if (is_top and c_idx == 0) else "#0F172A"
            fw = "bold" if (is_top and c_idx in (0, 2)) else ("bold" if c_idx == 0 else "normal")
            ax_bot.add_patch(
                Rectangle((b_xs[c_idx], yr), b_widths[c_idx], b_data_h, facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8)
            )
            ax_bot.text(b_xs[c_idx] + 1.4, yr + b_data_h / 2, val, fontsize=8.9, fontweight=fw, color=fg, ha="left", va="center")

    fig.savefig(ASSETS_DIR / "data4_fe_formula_slice.png", dpi=220)
    plt.close(fig)


def main() -> None:
    clean = pd.read_csv(CLEAN_CSV)
    nasa = pd.read_csv(NASA_CSV)
    seasonal = pd.read_csv(SEASONAL_CSV)

    build_data1_bps(clean)
    build_data2_nasa(nasa, seasonal)
    build_data3_final_csv(seasonal)
    build_data4_fe_slice(seasonal)
    print("Generated 4 data snapshot PNGs in", ASSETS_DIR)


if __name__ == "__main__":
    main()
