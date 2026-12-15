"""Generate a concise, evidence-backed Data Audit Brief PDF for professor review."""

from __future__ import annotations

import csv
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
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv"
CLEANED_CSV = PROJECT_ROOT / "data" / "processed" / "rice_yield_2018_2023_cleaned.csv"
OUT_PDF = Path(__file__).resolve().parent / "Dataset_Audit_Evidence.pdf"

MARGIN = 18 * mm
USABLE_W = A4[0] - 2 * MARGIN

# Palette
SLATE_900 = colors.HexColor("#0F172A")
SLATE_700 = colors.HexColor("#334155")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_50 = colors.HexColor("#F8FAFC")

RED_800 = colors.HexColor("#991B1B")
RED_700 = colors.HexColor("#B91C1C")
RED_200 = colors.HexColor("#FECACA")
RED_50 = colors.HexColor("#FEF2F2")

GREEN_900 = colors.HexColor("#14532D")
GREEN_800 = colors.HexColor("#166534")
GREEN_200 = colors.HexColor("#BBF7D0")
GREEN_100 = colors.HexColor("#DCFCE7")
GREEN_50 = colors.HexColor("#F0FDF4")

SKY_700 = colors.HexColor("#0369A1")
AMBER_700 = colors.HexColor("#B45309")
AMBER_200 = colors.HexColor("#FDE68A")
AMBER_50 = colors.HexColor("#FFFBEB")


def _load_indexed_csv(path: Path) -> dict[tuple[str, int], dict]:
    out: dict[tuple[str, int], dict] = {}
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            row["_line"] = line_no
            out[(row["Province"].strip(), int(row["Year"]))] = row
    return out


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "AuditTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=17.5,
            leading=21.5,
            textColor=SLATE_900,
            spaceAfter=4,
            alignment=0,
        ),
        "sub": ParagraphStyle(
            "AuditSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=13.5,
            textColor=SLATE_700,
            spaceAfter=5,
        ),
        "meta": ParagraphStyle(
            "AuditMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=11.5,
            textColor=SLATE_500,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.2,
            leading=16,
            textColor=RED_800,
            spaceBefore=12,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "h2_green": ParagraphStyle(
            "H2Green",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.2,
            leading=16,
            textColor=GREEN_800,
            spaceBefore=12,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.3,
            leading=13.4,
            textColor=SLATE_900,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13,
            textColor=SLATE_900,
            spaceAfter=2,
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12.5,
            textColor=SLATE_900,
            spaceAfter=3,
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.2,
            leading=11,
            textColor=colors.white,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.1,
            leading=10.8,
            textColor=SLATE_900,
        ),
    }


def _draw_footer(canvas, doc) -> None:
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
    canvas.drawString(MARGIN, 9 * mm, "Dataset Audit & Evidence Brief — Erlin et al. (2024) vs. Cleaned BPS + NASA POWER")
    canvas.drawRightString(A4[0] - MARGIN, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _h2(text: str, style: ParagraphStyle, rule_color=RED_200) -> list:
    return [
        Paragraph(text, style),
        HRFlowable(width="100%", thickness=1.1, color=rule_color, spaceBefore=0, spaceAfter=5),
    ]


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    styles: dict[str, ParagraphStyle],
    header_bg=SLATE_900,
) -> KeepTogether:
    data = [[Paragraph(h, styles["th"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(cell, styles["td"]) for cell in row])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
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
    return KeepTogether([Spacer(1, 2), tbl, Spacer(1, 6)])


def _callout(
    title: str,
    paragraphs: list[Paragraph],
    styles: dict[str, ParagraphStyle],
    accent_color,
    bg_color,
    border_color,
) -> KeepTogether:
    inner = [Paragraph(title, styles["callout_title"]), *paragraphs]
    tbl = Table([[inner]], colWidths=[USABLE_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg_color),
                ("BOX", (0, 0), (-1, -1), 0.7, border_color),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent_color),
                ("TOPPADDING", (0, 0), (-1, -1), 7.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([Spacer(1, 2), tbl, Spacer(1, 5)])


def build_pdf() -> None:
    raw = _load_indexed_csv(RAW_CSV)
    clean = _load_indexed_csv(CLEANED_CSV)
    styles = _build_styles()

    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="Dataset Audit & Evidence Brief — Indonesian Rice Yield Project",
    )
    story = []

    # Cover / Header Banner
    banner = Table(
        [
            [
                [
                    Paragraph("Dataset Audit &amp; Evidence Brief", styles["title"]),
                    Paragraph(
                        "Concrete Examples of Data Corruption in the Original IEEE DataPort CSV "
                        "and Scientific Justification for Our Cleaned BPS + NASA POWER Pipeline",
                        styles["sub"],
                    ),
                    Paragraph(
                        "Source CSV: <font name='Courier'>Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv</font> "
                        "(204 rows: 34 provinces &times; 6 years) &nbsp;|&nbsp; "
                        "Reference: Erlin et al. (2024), <font name='Courier'>https://ieee-dataport.org/comment/6136</font>",
                        styles["meta"],
                    ),
                ]
            ]
        ],
        colWidths=[USABLE_W],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), RED_50),
                ("BOX", (0, 0), (-1, -1), 0.9, RED_200),
                ("LINEBEFORE", (0, 0), (0, -1), 4.5, RED_700),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 6))

    # Executive Summary
    story.append(
        _callout(
            "Executive Summary: Three Verifiable Defects Found During Exploratory Data Analysis",
            [
                ListFlowable(
                    [
                        ListItem(
                            Paragraph(
                                "<b>Issue 1 — Corrupted Production Column (66 of 204 rows, 32.4%):</b> "
                                "All Kalimantan (30 rows) and Sulawesi (36 rows) <font name='Courier'>Production</font> "
                                "values were pasted transposed, yielding impossible figures from <b>0.12 to 110.10 tons/ha</b>.",
                                styles["bullet"],
                            ),
                            leftIndent=14,
                        ),
                        ListItem(
                            Paragraph(
                                "<b>Issue 2 — Constant Placeholder Climate in 2023 (All 34 Provinces):</b> "
                                "Every 2023 row has identical constants (<font name='Courier'>Rainfall=2555, Humidity=80, Temperature=28</font>), "
                                "giving zero climate variance and invalidating the <font name='Courier'>2018–2022 &rarr; 2023</font> temporal test.",
                                styles["bullet"],
                            ),
                            leftIndent=14,
                        ),
                        ListItem(
                            Paragraph(
                                "<b>Issue 3 — Annual Rainfall Totals Mask Monsoon Timing:</b> "
                                "Even in 2018–2022, a single annual sum hides dry-season droughts, reducing Rainfall to "
                                "<b>0.54%</b> permutation importance before we upgraded to NASA POWER seasonal features.",
                                styles["bullet"],
                            ),
                            leftIndent=14,
                        ),
                    ],
                    bulletType="bullet",
                    bulletFontName="Helvetica",
                    bulletFontSize=8.5,
                    bulletColor=RED_700,
                )
            ],
            styles,
            accent_color=AMBER_700,
            bg_color=AMBER_50,
            border_color=AMBER_200,
        )
    )

    # =========================================================================
    # ISSUE 1
    # =========================================================================
    story.extend(_h2("Issue 1 — Transposed Production Column in Kalimantan &amp; Sulawesi", styles["h2"]))
    story.append(
        Paragraph(
            "When the secondary CSV was compiled from wide BPS tables (provinces as rows, years as columns), "
            "the <font name='Courier'>Production</font> blocks for <b>Kalimantan (5&times;6 = 30 rows)</b> and "
            "<b>Sulawesi (6&times;6 = 36 rows)</b> were flattened <i>year-by-year</i> instead of "
            "<i>province-by-province</i>. Because normal Indonesian rice yield is <b>2.6–7.3 tons/ha</b>, "
            "dividing <font name='Courier'>Production / Harvested Area</font> immediately exposes the corruption:",
            styles["body"],
        )
    )

    example_keys = [
        ("Gorontalo", 2020),
        ("Sulawesi Utara", 2020),
        ("Kalimantan Utara", 2021),
        ("Sulawesi Selatan", 2018),
        ("Kalimantan Barat", 2022),
        ("Kalimantan Selatan", 2020),
    ]
    ex_rows = []
    for prov, yr in example_keys:
        r = raw[(prov, yr)]
        c = clean[(prov, yr)]
        area = float(r["Harvested Area"])
        raw_p = float(r["Production"])
        raw_y = raw_p / area
        clean_p = float(c["Production"])
        clean_y = float(c["Yield"])
        ex_rows.append(
            [
                f"<b>{prov}</b> ({yr})<br/><font color='#64748B'>CSV Line {r['_line']}</font>",
                f"{area:,.0f} ha",
                f"{raw_p:,.0f} t",
                f"<font color='#B91C1C'><b>{raw_y:.2f} t/ha</b></font>",
                f"{clean_p:,.0f} t",
                f"<font color='#166534'><b>{clean_y:.2f} t/ha</b></font>",
            ]
        )

    story.append(
        _styled_table(
            [
                "Province (Year) & Line",
                "Harvested Area",
                "Raw Production",
                "Raw Yield (Broken)",
                "Fixed Production",
                "Fixed Yield (Valid)",
            ],
            ex_rows,
            [
                USABLE_W * 0.24,
                USABLE_W * 0.14,
                USABLE_W * 0.16,
                USABLE_W * 0.15,
                USABLE_W * 0.16,
                USABLE_W * 0.15,
            ],
            styles,
            header_bg=RED_800,
        )
    )

    story.append(
        _callout(
            "Proof of How the Transposition Happened (Sulawesi 2020 Example)",
            [
                Paragraph(
                    "In the raw CSV, <b>all 6 Sulawesi provinces in 2020</b> (Lines 148, 154, 160, 166, 172, 178) "
                    "received production numbers between <b>4,708,465 and 5,952,616 tons</b>—which are actually "
                    "<i>Sulawesi Selatan's</i> 2018–2023 production numbers! Meanwhile, Sulawesi Selatan itself "
                    "received 248k–792k tons in 2018, 2019, 2021, 2022, and 2023. Reshaping both regional blocks "
                    "back from <font name='Courier'>(6 years, N provinces)</font> to "
                    "<font name='Courier'>(N provinces, 6 years)</font> corrected 58 misaligned cells and restored "
                    "every single row to realistic BPS yields:",
                    styles["body"],
                )
            ],
            styles,
            accent_color=SKY_700,
            bg_color=SLATE_50,
            border_color=SLATE_300,
        )
    )

    story.append(
        _styled_table(
            ["Regional Scope", "Rows", "Raw Yield Range (Min – Max, Mean)", "Un-Transposed Yield Range (Min – Max, Mean)"],
            [
                ["<b>Overall (34 Provinces)</b>", "204", "0.1158 – 110.0967 (mean 7.1948, SD 13.86)", "<b>2.6532 – 7.2793</b> (mean 4.5239, SD 0.87)"],
                ["<b>Kalimantan (5 Provinces)</b>", "30", "0.1158 – 94.0527 (mean 10.5493, SD 20.64)", "<b>2.7916 – 4.1087</b> (mean 3.4602, SD 0.37)"],
                ["<b>Sulawesi (6 Provinces)</b>", "36", "0.2099 – 110.0967 (mean 13.8558, SD 26.06)", "<b>3.9269 – 5.3227</b> (mean 4.6285, SD 0.42)"],
            ],
            [USABLE_W * 0.24, USABLE_W * 0.08, USABLE_W * 0.34, USABLE_W * 0.34],
            styles,
            header_bg=SLATE_900,
        )
    )

    # =========================================================================
    # ISSUE 2
    # =========================================================================
    story.extend(_h2("Issue 2 — Identical Constant Placeholder Climate in 2023 (All 34 Rows)", styles["h2"]))
    story.append(
        Paragraph(
            "All 34 provinces in <b>2023</b> have identical climate values: "
            "<font name='Courier'>Rainfall = 2555</font>, <font name='Courier'>Humidity = 80</font>, "
            "<font name='Courier'>Temperature = 28</font> (sample variance = <b>0.0</b> across Indonesia). "
            "Below is a direct comparison of 5 diverse provinces between 2022 and 2023 in the raw CSV:",
            styles["body"],
        )
    )

    climate_provs = [
        "Sumatera Barat",
        "Jawa Barat",
        "DKI Jakarta",
        "Nusa Tenggara Timur",
        "Papua",
    ]
    c_rows = []
    for prov in climate_provs:
        r22 = raw[(prov, 2022)]
        r23 = raw[(prov, 2023)]
        c_rows.append(
            [
                f"<b>{prov}</b>",
                f"L{r22['_line']}: {int(float(r22['Rainfall'])):,} mm / {r22['Humidity']}% / {r22['Temperature']} °C",
                f"L{r23['_line']}: <font color='#B91C1C'><b>{int(float(r23['Rainfall'])):,} mm / {r23['Humidity']}% / {r23['Temperature']} °C</b></font>",
            ]
        )

    story.append(
        _styled_table(
            ["Province", "2022 Raw Climate (Rain / Hum / Temp)", "2023 Raw Climate (All 34 Provinces Identical)"],
            c_rows,
            [USABLE_W * 0.24, USABLE_W * 0.38, USABLE_W * 0.38],
            styles,
            header_bg=RED_800,
        )
    )
    story.append(
        Paragraph(
            "<b>Why this breaks the proposal:</b> Our proposal's primary temporal validation trains on "
            "<font name='Courier'>2018–2022</font> and tests on <font name='Courier'>2023</font>. With zero "
            "climate variation in 2023, the model cannot be evaluated on the real <b>2023 El Ni&ntilde;o drought</b>.",
            styles["body"],
        )
    )

    # =========================================================================
    # ISSUE 3 & RESOLUTION
    # =========================================================================
    story.extend(
        _h2(
            "Issue 3 — Annual Totals Mask Droughts &amp; How NASA POWER Fixed Both Problems",
            styles["h2_green"],
            rule_color=GREEN_200,
        )
    )
    story.append(
        Paragraph(
            "Even in 2018–2022, a single annual rainfall sum hides seasonal timing (2,000 mm spread evenly vs. "
            "2,000 mm dumped in 2 months followed by drought). Rather than mixing BMKG station integers (2018–2022) "
            "with a different 2023 weather source (which would create a source-shift bias at the test boundary), "
            "we replaced the climate columns across <b>all 6 years (2018–2023)</b> using the reproducible "
            "<b>NASA POWER Monthly Agroclimatology API</b> (<font name='Courier'>community=AG</font>) while keeping "
            "the cleaned 34-province BPS yields intact:",
            styles["body"],
        )
    )

    story.append(
        _styled_table(
            ["Metric / Evidence", "Original Annual CSV (Option A)", "Cleaned BPS + NASA POWER Seasonal (Option C)"],
            [
                ["<b>2023 Climate Data</b>", "Identical constants (2555 / 80 / 28); excluded from modeling.", "<b>Real monthly satellite reanalysis</b> for all 34 provinces."],
                ["<b>ENSO Drought Visibility</b>", "Masked by annual totals.", "<b>2022 La Ni&ntilde;a</b> dry rain: 1,332.4 mm (0.94 dry mos) vs.<br/><b>2023 El Ni&ntilde;o</b> dry rain: <b>745.5 mm</b> (3.09 dry mos, 32.73 °C)."],
                ["<b>Rainfall Feature Importance</b>", "Annual Rainfall: <b>0.54%</b> (Temporal) / <b>0.00%</b> (Random).", "Dry_Season_Rainfall: <b>44.12%</b> (#1 climate driver in 2023)."],
                ["<b>2023 Temporal Holdout R²</b>", "0.3374 (Gradient Boosting on placeholder 2023).", "<b>0.6822</b> (Gradient Boosting on real 2023 El Ni&ntilde;o, &ge; 0.60)."],
            ],
            [USABLE_W * 0.24, USABLE_W * 0.36, USABLE_W * 0.40],
            styles,
            header_bg=GREEN_800,
        )
    )

    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
