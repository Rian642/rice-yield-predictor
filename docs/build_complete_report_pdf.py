"""Generate the comprehensive, novice-friendly Complete_Project_Report.pdf."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_PDF = Path(__file__).resolve().parent / "Complete_Project_Report.pdf"

MARGIN = 18 * mm
USABLE_W = A4[0] - 2 * MARGIN

SLATE_900 = colors.HexColor("#0F172A")
SLATE_700 = colors.HexColor("#334155")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_50 = colors.HexColor("#F8FAFC")

GREEN_900 = colors.HexColor("#14532D")
GREEN_800 = colors.HexColor("#166534")
GREEN_200 = colors.HexColor("#BBF7D0")
GREEN_100 = colors.HexColor("#DCFCE7")
GREEN_50 = colors.HexColor("#F0FDF4")

SKY_700 = colors.HexColor("#0369A1")
SKY_200 = colors.HexColor("#BAE6FD")
SKY_50 = colors.HexColor("#F0F9FF")

AMBER_700 = colors.HexColor("#B45309")
AMBER_200 = colors.HexColor("#FDE68A")
AMBER_50 = colors.HexColor("#FFFBEB")


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=18.5,
            leading=22.5,
            textColor=GREEN_900,
            spaceAfter=4,
            alignment=0,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=13.5,
            textColor=SLATE_700,
            spaceAfter=6,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.4,
            leading=11.8,
            textColor=SLATE_500,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.8,
            leading=16.5,
            textColor=GREEN_800,
            spaceBefore=13,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "H3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.3,
            leading=13.8,
            textColor=SKY_700,
            spaceBefore=8,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.4,
            leading=13.5,
            textColor=SLATE_900,
            spaceAfter=4.5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.1,
            textColor=SLATE_900,
            spaceAfter=2,
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.6,
            leading=12.8,
            textColor=SLATE_900,
            spaceAfter=3.5,
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.3,
            leading=11,
            textColor=colors.white,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=10.9,
            textColor=SLATE_900,
        ),
        "code": ParagraphStyle(
            "Code",
            fontName="Courier",
            fontSize=7.8,
            leading=10.4,
            textColor=SLATE_900,
        ),
    }


def _draw_chrome(canvas, doc) -> None:
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(SLATE_300)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, A4[1] - 13 * mm, A4[0] - MARGIN, A4[1] - 13 * mm)
    canvas.setStrokeColor(SLATE_300)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 13 * mm, A4[0] - MARGIN, 13 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE_500)
    canvas.drawString(
        MARGIN, 9 * mm, "Indonesian Rice Yield Predictor — Complete Project Report (Start to Finish)"
    )
    canvas.drawRightString(A4[0] - MARGIN, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _h2(text: str, styles: dict[str, ParagraphStyle]) -> list:
    return [
        Paragraph(text, styles["h2"]),
        HRFlowable(width="100%", thickness=1.2, color=GREEN_100, spaceBefore=0, spaceAfter=5),
    ]


def _bullets(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, styles["bullet"]), leftIndent=14) for item in items],
        bulletType="bullet",
        bulletFontName="Helvetica",
        bulletFontSize=8.8,
        bulletColor=GREEN_800,
        spaceBefore=2,
        spaceAfter=4,
    )


def _numbered(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, styles["bullet"]), leftIndent=16) for item in items],
        bulletType="1",
        bulletFontName="Helvetica-Bold",
        bulletFontSize=8.8,
        bulletColor=SKY_700,
        spaceBefore=2,
        spaceAfter=4,
    )


def _callout(
    title: str,
    body_flowables: list,
    styles: dict[str, ParagraphStyle],
    accent_color=SKY_700,
    bg_color=SKY_50,
    border_color=SKY_200,
) -> KeepTogether:
    inner = [Paragraph(title, styles["callout_title"]), *body_flowables]
    tbl = Table([[inner]], colWidths=[USABLE_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg_color),
                ("BOX", (0, 0), (-1, -1), 0.7, border_color),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent_color),
                ("TOPPADDING", (0, 0), (-1, -1), 7.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9.5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return KeepTogether([Spacer(1, 2.5), tbl, Spacer(1, 5.5)])


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    styles: dict[str, ParagraphStyle],
) -> KeepTogether:
    data = [[Paragraph(h, styles["th"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(cell, styles["td"]) for cell in row])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_800),
        ("GRID", (0, 0), (-1, -1), 0.5, SLATE_300),
        ("TOPPADDING", (0, 0), (-1, -1), 4.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for r_idx in range(1, len(data)):
        if r_idx % 2 == 0:
            ts.append(("BACKGROUND", (0, r_idx), (-1, r_idx), SLATE_50))
    tbl.setStyle(TableStyle(ts))
    return KeepTogether([Spacer(1, 2.5), tbl, Spacer(1, 6)])


def _code_block(text: str, styles: dict[str, ParagraphStyle]) -> KeepTogether:
    pre = Preformatted(text, styles["code"])
    tbl = Table([[pre]], colWidths=[USABLE_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_50),
                ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300),
                ("TOPPADDING", (0, 0), (-1, -1), 7.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([Spacer(1, 2.5), tbl, Spacer(1, 5.5)])


def build_pdf() -> None:
    styles = _build_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="Indonesian Rice Yield Predictor — Complete Project Report",
    )
    story = []

    # Cover Banner
    cover_tbl = Table(
        [
            [
                [
                    Paragraph("Indonesian Rice Yield Predictor &amp; Seasonal Climate Simulator", styles["cover_title"]),
                    Paragraph(
                        "Complete Start-to-Finish Project Report: Fundamentals, Every Problem Encountered, "
                        "How &amp; Why We Solved Them, Validation Results, and Presentation Q&amp;A",
                        styles["cover_sub"],
                    ),
                    Paragraph(
                        "Workspace: <font name='Courier'>/home/rian/rice-yield-predictor/</font> &nbsp;|&nbsp; "
                        "Data: Cleaned BPS Yields + NASA POWER AG (2018–2023, 34 Provinces, n=204)",
                        styles["cover_meta"],
                    ),
                ]
            ]
        ],
        colWidths=[USABLE_W],
    )
    cover_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREEN_50),
                ("BOX", (0, 0), (-1, -1), 1.0, GREEN_200),
                ("LINEBEFORE", (0, 0), (0, -1), 5.0, GREEN_800),
                ("TOPPADDING", (0, 0), (-1, -1), 11),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
            ]
        )
    )
    story.append(cover_tbl)
    story.append(Spacer(1, 5))

    # =========================================================================
    # PART 1
    # =========================================================================
    story.extend(_h2("Part 1 — What This Project Is (The Big Picture)", styles))
    story.append(
        Paragraph(
            "Rice is the staple food for over 270 million people in Indonesia. Extreme weather events—especially "
            "<b>El Ni&ntilde;o droughts</b> (2019, 2023) and <b>La Ni&ntilde;a wet years</b> (2020–2022)—threaten harvests. "
            "Our goal is to understand how seasonal climate factors (rainfall, temperature, humidity) affect provincial "
            "rice productivity (<b>tons per hectare</b>) across all 34 Indonesian provinces.",
            styles["body"],
        )
    )
    story.append(
        _numbered(
            [
                "<b>Clean Agronomic Data (<font name='Courier'>src/clean_data.py</font>):</b> Audited and repaired the raw 2018–2023 provincial rice dataset (204 rows: 34 provinces &times; 6 years).",
                "<b>Fetch Seasonal Climate Data (<font name='Courier'>src/fetch_climate.py</font>):</b> Replaced broken weather columns with real monthly satellite agroclimatology from <b>NASA POWER (<font name='Courier'>community=AG</font>)</b> and engineered 6 seasonal monsoon/drought features.",
                "<b>Train &amp; Stress-Test ML (<font name='Courier'>src/train_eval.py</font>):</b> Compared Linear Regression, Random Forest, and Gradient Boosting across Random, Temporal Expanding-Window, and Spatial splits, extracted feature importance, and built 90% prediction intervals.",
                "<b>Web Dashboard &amp; Automated Tests (<font name='Courier'>app.py</font>, <font name='Courier'>tests/test_app.py</font>):</b> Built an interactive Streamlit MVP with 6 bounded sliders and a Reset button, verified by 5 automated <font name='Courier'>pytest</font> checks.",
            ],
            styles,
        )
    )

    # =========================================================================
    # PART 2
    # =========================================================================
    story.extend(_h2("Part 2 — Machine Learning From Absolute Zero", styles))
    story.append(Paragraph("2.1 Rows, Columns, Features (X), and Target (y)", styles["h3"]))
    story.append(
        Paragraph(
            "An ML dataset is a spreadsheet table. Each <b>row</b> is one province in one year (204 rows total). "
            "The input columns are <b>features (X)</b>, and the output column we predict is the <b>target (y = Yield)</b>. "
            "<font name='Courier'>Year</font> is <i>not</i> given to the model—it is only used to split past from future. "
            "Here are 3 real rows from <font name='Courier'>rice_yield_2018_2023_seasonal.csv</font>:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Province (X)", "Year", "Yield (y, t/ha)", "Wet Rain (mm)", "Dry Rain (mm)", "Dry Mos", "Avg T / Max T", "Hum (%)"],
            [
                ["Jawa Barat", "2022", "<b>5.67</b>", "1,891.3", "1,527.6", "0", "21.5 / 27.6 °C", "90.1"],
                ["Jawa Barat", "2023", "<b>5.75</b>", "1,740.8", "<b>527.1</b>", "<b>4</b>", "21.8 / <b>30.2 °C</b>", "87.3"],
                ["Kalimantan Barat", "2023", "<b>3.08</b>", "1,911.6", "1,343.4", "0", "26.7 / 32.2 °C", "90.0"],
            ],
            [USABLE_W * 0.17, USABLE_W * 0.07, USABLE_W * 0.11, USABLE_W * 0.12, USABLE_W * 0.12, USABLE_W * 0.09, USABLE_W * 0.19, USABLE_W * 0.13],
            styles,
        )
    )

    story.append(Paragraph("2.2 Why We Predict Yield Instead of Total Production", styles["h3"]))
    story.append(
        Paragraph(
            "In 2023, Jawa Barat harvested 1,580,873 ha (9,095,938 tons) while DKI Jakarta harvested only 557 ha "
            "(2,803 tons). Predicting total tons just measures province size. Dividing "
            "<font name='Courier'>Yield = Production / Harvested_Area</font> gives <b>5.75 t/ha</b> for Jawa Barat and "
            "<b>5.03 t/ha</b> for DKI Jakarta—putting every province on a fair scale (2.65–7.28 t/ha).",
            styles["body"],
        )
    )

    story.append(Paragraph("2.3 Our Three Algorithms (Everyday Analogies)", styles["h3"]))
    story.append(
        _bullets(
            [
                "<b>Linear Regression (&ldquo;Weighted Recipe&rdquo;):</b> Multiplies each feature by a fixed weight and adds them up. Fast and great at giving each province an exact baseline offset, but assumes straight lines forever.",
                "<b>Random Forest (&ldquo;200 Agronomists Voting&rdquo;):</b> Builds 100–200 independent Decision Trees (yes/no flowcharts) on random data subsets and averages their predictions. Captures non-linear curves naturally.",
                "<b>Gradient Boosting (&ldquo;50-Person Relay Team&rdquo;):</b> Builds small trees (depth 2–3) <i>sequentially</i>—each tree corrects the leftover errors of the previous trees in small steps (<font name='Courier'>learning_rate=0.05</font>).",
            ],
            styles,
        )
    )

    story.append(Paragraph("2.4 Preprocessing, Data Leakage, Grading &amp; Validation", styles["h3"]))
    story.append(
        _bullets(
            [
                "<b>One-Hot Encoding &amp; StandardScaler:</b> Text province names become 34 binary 1/0 switches (never numbers 1..34). Numerical features are rescaled to mean 0, SD 1 so large millimeter numbers don't drown out temperature.",
                "<b>Leakage-Free Pipeline (&ldquo;Don't Peek at the Exam&rdquo;):</b> Wrapping encoding, scaling, and the model inside <font name='Courier'>sklearn.pipeline.Pipeline</font> ensures averages are fit <i>only</i> on training rows.",
                "<b>Metrics:</b> <b>MAE</b> = average miss (t/ha); <b>RMSE</b> = penalizes big blunders; <b>R²</b> = variance explained vs. guessing the average (1.0 perfect, 0.0 no better than average, &lt;0 worse than average).",
                "<b>Three Splits &amp; Nested 5-Fold CV:</b> <b>Random</b> tests interpolation; <b>Temporal Expanding</b> (2020–2023) tests forecasting; <b>Spatial</b> (7 unseen provinces &times; 3 seeds) tests geographic transfer. <font name='Courier'>GridSearchCV</font> tunes tree settings inside the training set only.",
                "<b>Permutation Importance &amp; Quantile Intervals:</b> Permutation shuffles one test-set column like cards (30 repeats) and measures R² drop. Companion quantile models (<font name='Courier'>alpha=0.05</font> &amp; <font name='Courier'>0.95</font>) form the 90% prediction interval.",
            ],
            styles,
        )
    )

    # =========================================================================
    # PART 3
    # =========================================================================
    story.extend(_h2("Part 3 — Every Problem We Encountered &amp; Our Solutions", styles))

    story.append(Paragraph("Problem 1: Corrupted Production in Kalimantan &amp; Sulawesi (66 of 204 rows)", styles["h3"]))
    story.append(
        Paragraph(
            "In the raw CSV (<font name='Courier'>Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv</font>), "
            "all <b>Kalimantan (30 rows)</b> and <b>Sulawesi (36 rows)</b> <font name='Courier'>Production</font> "
            "values were pasted <i>year-by-year</i> instead of <i>province-by-province</i> from wide BPS tables. "
            "Gorontalo 2020 (Line 172) showed <b>110.10 t/ha</b> and Kalimantan Utara 2021 (Line 143) showed "
            "<b>94.05 t/ha</b>, while Sulawesi Selatan 2018 (Line 158) showed <b>0.21 t/ha</b>. Reshaping both blocks "
            "in <font name='Courier'>src/clean_data.py</font> (58 modified rows) restored all 204 yields to "
            "<b>2.6532–7.2793 t/ha</b> (Kalimantan 2.79–4.11; Sulawesi 3.93–5.32). <i>Honest note:</i> with only "
            "n=6 years per province, the maximum possible sample z-score is (6-1)/&radic;6 = 2.041, so a &plusmn;3 SD "
            "outlier rule can mathematically never fire; inspecting extremes directly confirms all 204 yields are "
            "plausible (highest: DKI Jakarta 2018 at 7.28 t/ha on 634 ha).",
            styles["body"],
        )
    )

    story.append(Paragraph("Problem 2 &amp; 3: Fake 2023 Weather &amp; Annual Totals Hiding Droughts", styles["h3"]))
    story.append(
        Paragraph(
            "All 34 provinces in <b>2023</b> had identical constant values (<font name='Courier'>Rainfall=2555, "
            "Humidity=80, Temperature=28</font>), invalidating the 2023 temporal test. Worse, even on 2018–2022, "
            "annual rainfall sums hid monsoon timing—just like drinking 0L for 5 days and 10L on day 6 has the same "
            "total as 2L/day—leaving annual rainfall at <b>0.54%</b> importance. "
            "<b>Solution (<font name='Courier'>src/fetch_climate.py</font>):</b> We kept the cleaned 34-province BPS "
            "yields (avoiding the 2023–24 Papua 34&rarr;38 split) and replaced all 6 years of climate consistently "
            "using <b>NASA POWER (<font name='Courier'>community=AG</font>)</b> monthly data, engineering 6 seasonal "
            "features (including Oldeman dry months &lt; 100 mm):",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Year (ENSO Phase)", "Mean Yield", "Wet Rain (Nov–Apr)", "Dry Rain (May–Oct)", "Dry Mos (<100mm)", "Avg / Max Dry Temp", "Hum (%)"],
            [
                ["2018 (Moderate Dry)", "4.54 t/ha", "1,498.0 mm", "759.6 mm", "3.09 mos", "26.20 / 31.99 °C", "83.3%"],
                ["2019 (El Ni&ntilde;o)", "4.43 t/ha", "1,351.9 mm", "<b>621.7 mm</b>", "<b>4.50 mos</b>", "26.46 / 32.36 °C", "81.9%"],
                ["2020 (La Ni&ntilde;a)", "4.40 t/ha", "1,674.8 mm", "1,200.1 mm", "1.47 mos", "26.44 / 31.49 °C", "84.1%"],
                ["2021 (La Ni&ntilde;a)", "4.59 t/ha", "1,760.3 mm", "1,186.0 mm", "1.26 mos", "26.17 / 31.38 °C", "84.7%"],
                ["2022 (La Ni&ntilde;a)", "4.58 t/ha", "1,529.3 mm", "<b>1,332.4 mm</b>", "<b>0.94 mos</b>", "26.15 / 31.08 °C", "84.9%"],
                ["2023 (Strong El Ni&ntilde;o)", "4.60 t/ha", "1,409.9 mm", "<b>745.5 mm</b>", "<b>3.09 mos</b>", "26.54 / <b>32.73 °C</b>", "83.3%"],
            ],
            [USABLE_W * 0.21, USABLE_W * 0.11, USABLE_W * 0.14, USABLE_W * 0.14, USABLE_W * 0.12, USABLE_W * 0.18, USABLE_W * 0.10],
            styles,
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("Data Merging, Feature Derivation &amp; Automated Integrity Checks", styles["h3"]),
                Paragraph(
                    "Because NASA POWER returns <b>monthly</b> data (2,448 rows, also exported to "
                    "<font name='Courier'>nasa_power_monthly_2018_2023.csv</font>) while BPS yields are <b>annual</b> "
                    "(204 rows), <font name='Courier'>src/fetch_climate.py</font> aggregates each 12-month block using "
                    "variable-specific math—then verifies the merge with 5 automated checks: (1) exact 34-province key "
                    "match, (2) <font name='Courier'>PRECTOTCORR &times; days_in_month</font> (leap-year safe, skipping "
                    "month 13), (3) <font name='Courier'>-999.0</font> sentinel guard, (4) inner-join assertions "
                    "(<font name='Courier'>len == 204</font>, 0 NaNs), and (5) physical ENSO cross-checks:",
                    styles["body"],
                ),
                _styled_table(
                    ["Engineered Feature", "Operation", "Exact Derivation from Monthly NASA POWER"],
                    [
                        ["Wet_Season_Rainfall", "<b>Sum</b>", "Sum of Monthly_Rainfall_mm for Jan–Apr + Nov–Dec (wet monsoon)"],
                        ["Dry_Season_Rainfall", "<b>Sum</b>", "Sum of Monthly_Rainfall_mm for May–Oct (dry-season drought stress)"],
                        ["Dry_Months_Count", "<b>Count</b>", "Months out of 12 with &lt; 100 mm rain (Oldeman dry-month rule)"],
                        ["Avg_Temperature", "<b>Mean</b>", "Average of all 12 monthly T2M_C values (°C)"],
                        ["Max_Dry_Temp", "<b>Max</b>", "Highest monthly T2M_MAX_C during May–Oct (°C, peak heatwave)"],
                        ["Avg_Humidity", "<b>Mean</b>", "Average of all 12 monthly RH2M_pct values (%)"],
                    ],
                    [USABLE_W * 0.28, USABLE_W * 0.12, USABLE_W * 0.60],
                    styles,
                ),
            ]
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("Problem 4, 5 &amp; 6: Validation Behavior &amp; Demo-Safe Dashboard", styles["h3"]),
                _styled_table(
                    ["Validation Scheme", "Linear Regression\n(R² / RMSE / MAE)", "Random Forest\n(R² / RMSE / MAE)", "Gradient Boosting\n(R² / RMSE / MAE)"],
                    [
                        ["<b>Random Stratified</b> (170/34)", "<b>0.9152</b> / 0.2574 / 0.1952", "0.6975 / 0.4861 / 0.3850", "<b>0.7685</b> / 0.4252 / 0.3371"],
                        ["<b>Temporal Expanding</b> (4 windows)", "<b>0.7976 &plusmn; 0.1087</b> / 0.3618 / 0.2695", "0.3606 &plusmn; 0.2294 / 0.6489 / 0.5333", "0.4257 &plusmn; 0.1718 / 0.6166 / 0.5273"],
                        ["<b>Temporal Window 4 (2023 El Ni&ntilde;o)</b>", "0.8149", "0.6774", "<b>0.6822</b>"],
                        ["<b>Spatial — Province OHE</b> (3 seeds)", "-0.0268 &plusmn; 0.2801 / 0.8745 / 0.7207", "-0.1734 &plusmn; 0.1562 / 0.9407 / 0.8054", "-0.1719 &plusmn; 0.0340 / 0.9398 / 0.7859"],
                        ["<b>Spatial — Island_Region Ablation</b>", "-0.0228 &plusmn; 0.1284 / 0.8753 / 0.6609", "0.1255 &plusmn; 0.2801 / 0.8036 / 0.6440", "<b>0.1388 &plusmn; 0.2397</b> / 0.7995 / 0.6395"],
                    ],
                    [USABLE_W * 0.28, USABLE_W * 0.24, USABLE_W * 0.24, USABLE_W * 0.24],
                    styles,
                ),
            ]
        )
    )
    story.append(
        _bullets(
            [
                "<b>Problem 4 (Granularity Mismatch):</b> Adapted slider bounds from monthly 0–500 mm to real seasonal ranges (e.g., Wet Rain 200–4000 mm, Dry Rain 20–3500 mm, Max Dry Temp 24–40 °C).",
                "<b>Problem 5 (LR vs. Trees &amp; Negative Spatial R²):</b> <b>91.2%</b> of yield variance is stable between-province baselines (soil, irrigation) and only 8.8% is year-to-year within a province. LR fits 34 province intercepts cleanly, while trees fragment small n=204 panels. Unseen provinces get all-zero OHE vectors (-0.1719 R²); replacing Province with Island_Region lifts GB to <b>+0.1388</b>. GB beat RF overall (0.3408 vs. 0.2949) and hit <b>0.6822</b> on 2023.",
                "<b>Problem 6 (Removing Extra ENSO Preset Buttons):</b> Testing showed our temporary El Ni&ntilde;o button raised predicted yield in 20/34 provinces because shallow trees use Dry_Season_Rainfall partly as a Java/Bali geographic proxy. We removed those two extra buttons so <font name='Courier'>app.py</font> stays faithful to the proposal (6 sliders + Reset to Historical Average).",
            ],
            styles,
        )
    )

    # =========================================================================
    # PART 4
    # =========================================================================
    story.extend(_h2("Part 4 — Feature Importance, Dashboard &amp; Automated Tests", styles))
    story.append(
        _styled_table(
            ["Feature", "Random Split Perm R² Drop (Share)", "Temporal 2023 Perm R² Drop (Share)", "Temporal 2023 Impurity (Share)"],
            [
                ["<b>Province (Baseline)</b>", "0.5301 &plusmn; 0.1085 (—)", "0.3044 &plusmn; 0.0572 (—)", "0.3971 (—)"],
                ["<b>Dry_Season_Rainfall</b>", "0.2452 &plusmn; 0.1106 (<b>31.00%</b>)", "0.2358 &plusmn; 0.0627 (<b>44.12%</b>)", "0.2128 (<b>35.30%</b>)"],
                ["<b>Avg_Temperature</b>", "0.3141 &plusmn; 0.0889 (<b>39.71%</b>)", "0.1483 &plusmn; 0.0551 (<b>27.75%</b>)", "0.1617 (<b>26.81%</b>)"],
                ["<b>Avg_Humidity</b>", "0.1529 &plusmn; 0.0447 (<b>19.33%</b>)", "0.0825 &plusmn; 0.0282 (<b>15.44%</b>)", "0.1371 (<b>22.75%</b>)"],
                ["<b>Max_Dry_Temp</b>", "0.0542 &plusmn; 0.0214 (<b>6.85%</b>)", "0.0605 &plusmn; 0.0146 (<b>11.32%</b>)", "0.0749 (<b>12.42%</b>)"],
                ["<b>Wet_Season_Rainfall</b>", "0.0109 &plusmn; 0.0122 (<b>1.38%</b>)", "0.0073 &plusmn; 0.0055 (<b>1.37%</b>)", "0.0151 (<b>2.50%</b>)"],
                ["<b>Dry_Months_Count</b>", "0.0136 &plusmn; 0.0110 (<b>1.72%</b>)", "-0.0014 &plusmn; 0.0013 (<b>0.00%</b>)", "0.0013 (<b>0.22%</b>)"],
            ],
            [USABLE_W * 0.24, USABLE_W * 0.25, USABLE_W * 0.26, USABLE_W * 0.25],
            styles,
        )
    )
    story.append(
        Paragraph(
            "<b>Dashboard &amp; Tests:</b> <font name='Courier'>app.py</font> caches the frozen "
            "<font name='Courier'>.joblib</font> models with <font name='Courier'>@st.cache_resource</font> and "
            "renders Plotly yield comparisons + feature importance charts. All <b>5 automated tests</b> in "
            "<font name='Courier'>tests/test_app.py</font> passed in <b>3.34s</b> (clean boot, &lt;500 ms slider "
            "latency, Reset button callback, min/max/midpoint bounds, and rapid province switching).",
            styles["body"],
        )
    )

    # =========================================================================
    # PART 5
    # =========================================================================
    story.extend(_h2("Part 5 — Honest Limitations, Presentation Q&amp;A &amp; Commands", styles))
    story.append(
        _bullets(
            [
                "<b>Coordinates &amp; Seasonality:</b> Each province uses one NASA POWER coordinate (e.g., Bandung for Jawa Barat at 21.6 °C rather than coastal Pantura plains), and May–Oct is actually wetter than Nov–Apr in 5 eastern/equatorial provinces (Maluku, Maluku Utara, Kalimantan Timur, Sulawesi Barat, Sulawesi Tengah).",
                "<b>Omitted Non-Climatic Drivers &amp; Causation:</b> Fertilizer, irrigation share, pests, and seed varieties are absent. With 6 years, cross-province geography still influences tree splits, quantile intervals are wide (~2.3 t/ha), and droughts often shrink <b>Harvested Area</b> more than yield per surviving hectare.",
            ],
            styles,
        )
    )
    story.append(
        _styled_table(
            ["Likely Presentation Question", "Clear, Honest Answer"],
            [
                ["<b>Why modify the IEEE DataPort CSV?</b>", "Kalimantan (30 rows) and Sulawesi (36 rows) had transposed Production (up to 110 t/ha) and 2023 had constant weather (2555/80/28). Fixing both with NASA POWER made the data scientifically valid."],
                ["<b>Why did Linear Regression beat trees?</b>", "~91% of yield variance is stable between-province baselines on only 6 years per province. LR fits 34 province intercepts cleanly, while trees fragment small datasets."],
                ["<b>Why is Spatial R² negative (-0.17)?</b>", "Unseen provinces get all-zero OHE vectors, erasing local soil/irrigation baselines. Replacing Province with Island_Region lifted GB Spatial R² to +0.14."],
                ["<b>Why did Dry_Season_Rainfall jump to 44%?</b>", "Annual totals mask drought timing; separating May–Oct rain exposes dry-season El Ni&ntilde;o stress."],
                ["<b>Why no El Ni&ntilde;o preset button?</b>", "Kept the UI aligned with the proposal (6 sliders + Reset) and avoided the geographic-proxy artifact where shallow trees confuse low dry rain with high-yield Java/Bali."],
                ["<b>Can farmers use this for harvest forecasts?</b>", "No—it is a provincial-level exploratory MVP, not a field-level operational forecast."],
            ],
            [USABLE_W * 0.34, USABLE_W * 0.66],
            styles,
        )
    )
    story.append(
        _code_block(
            "# Full reproduction & launch commands:\n"
            "cd /home/rian/rice-yield-predictor\n"
            "python3 src/clean_data.py\n"
            ".venv/bin/python src/fetch_climate.py\n"
            ".venv/bin/python src/train_eval.py\n"
            ".venv/bin/pytest -v tests/test_app.py\n"
            ".venv/bin/streamlit run app.py",
            styles,
        )
    )

    doc.build(story, onFirstPage=_draw_chrome, onLaterPages=_draw_chrome)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
