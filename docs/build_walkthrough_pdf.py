"""Generate an in-depth, novice-friendly A4 PDF walkthrough using ReportLab Platypus."""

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

OUT_PDF = Path(__file__).resolve().parent / "Project_Walkthrough_From_Zero.pdf"

MARGIN = 18 * mm
USABLE_W = A4[0] - 2 * MARGIN

# Palette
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
            fontSize=19,
            leading=23,
            textColor=GREEN_900,
            spaceAfter=4,
            alignment=0,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=SLATE_700,
            spaceAfter=6,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=SLATE_500,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=GREEN_800,
            spaceBefore=14,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "H3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=14,
            textColor=SKY_700,
            spaceBefore=9,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13.8,
            textColor=SLATE_900,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.3,
            leading=13.3,
            textColor=SLATE_900,
            spaceAfter=2,
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.7,
            leading=13,
            textColor=SLATE_900,
            spaceAfter=4,
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.4,
            leading=11.2,
            textColor=colors.white,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=11.2,
            textColor=SLATE_900,
        ),
        "code": ParagraphStyle(
            "Code",
            fontName="Courier",
            fontSize=7.9,
            leading=10.6,
            textColor=SLATE_900,
        ),
    }


def _draw_page_chrome(canvas, doc) -> None:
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
        MARGIN, 9 * mm, "Indonesian Rice Yield Predictor — Complete Team Guide (From Zero)"
    )
    canvas.drawRightString(A4[0] - MARGIN, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _h2(text: str, styles: dict[str, ParagraphStyle]) -> list:
    return [
        Paragraph(text, styles["h2"]),
        HRFlowable(
            width="100%",
            thickness=1.2,
            color=GREEN_100,
            spaceBefore=0,
            spaceAfter=6,
        ),
    ]


def _bullets(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, styles["bullet"]), leftIndent=14) for item in items],
        bulletType="bullet",
        bulletFontName="Helvetica",
        bulletFontSize=9,
        bulletColor=GREEN_800,
        spaceBefore=2,
        spaceAfter=5,
    )


def _numbered(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, styles["bullet"]), leftIndent=16) for item in items],
        bulletType="1",
        bulletFontName="Helvetica-Bold",
        bulletFontSize=9,
        bulletColor=SKY_700,
        spaceBefore=2,
        spaceAfter=5,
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
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return KeepTogether([Spacer(1, 3), tbl, Spacer(1, 6)])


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
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for r_idx in range(1, len(data)):
        if r_idx % 2 == 0:
            ts.append(("BACKGROUND", (0, r_idx), (-1, r_idx), SLATE_50))
    tbl.setStyle(TableStyle(ts))
    return KeepTogether([Spacer(1, 3), tbl, Spacer(1, 7)])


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
    return KeepTogether([Spacer(1, 3), tbl, Spacer(1, 6)])


def build_pdf() -> None:
    styles = _build_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="Indonesian Rice Yield Predictor — Complete Team Guide (From Zero)",
    )

    story = []

    # Cover Banner
    cover_cell = [
        Paragraph("Indonesian Rice Yield Predictor", styles["cover_title"]),
        Paragraph(
            "An Intuitive, From-Zero Team Guide: Machine Learning Fundamentals, Data Cleaning, "
            "NASA POWER Seasonal Weather, Model Validation, and Presentation Q&amp;A",
            styles["cover_sub"],
        ),
        Paragraph(
            "Workspace: <font name='Courier'>/home/rian/rice-yield-predictor/</font> &nbsp;|&nbsp; "
            "Data: BPS Yields + NASA POWER Agroclimatology (2018–2023, 34 Provinces, n=204)",
            styles["cover_meta"],
        ),
    ]
    cover_tbl = Table([[cover_cell]], colWidths=[USABLE_W])
    cover_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREEN_50),
                ("BOX", (0, 0), (-1, -1), 1.0, GREEN_200),
                ("LINEBEFORE", (0, 0), (0, -1), 5.0, GREEN_800),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ]
        )
    )
    story.append(cover_tbl)
    story.append(Spacer(1, 6))

    # Executive Overview
    story.extend(_h2("Executive Overview (The 30-Second Summary)", styles))
    story.append(
        Paragraph(
            "Imagine a policymaker or agricultural planner asking: <i>&ldquo;If East Java or West Java gets "
            "hit by a severe El Ni&ntilde;o drought this dry season, how much will rice productivity drop?&rdquo;</i> "
            "Our project answers that question with a <b>Machine Learning (ML) model</b> wrapped inside an "
            "interactive <b>web dashboard</b>.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "Along the way, we did something rare in student projects: instead of blindly trusting a downloaded "
            "spreadsheet, we audited every row, discovered two serious bugs in the published dataset, replaced "
            "broken annual weather numbers with real monthly satellite weather from <b>NASA POWER</b>, and "
            "stress-tested our models against future years and unseen provinces.",
            styles["body"],
        )
    )
    pipeline_tbl = Table(
        [
            [
                Paragraph(
                    "<b>1. Clean BPS Yields</b> (<font name='Courier'>clean_data.py</font>) &rarr; "
                    "<b>2. Fetch NASA Seasonal Weather</b> (<font name='Courier'>fetch_climate.py</font>) &rarr; "
                    "<b>3. Train &amp; Stress-Test ML</b> (<font name='Courier'>train_eval.py</font>) &rarr; "
                    "<b>4. Web App &amp; Tests</b> (<font name='Courier'>app.py</font>)",
                    styles["td"],
                )
            ]
        ],
        colWidths=[USABLE_W],
    )
    pipeline_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_50),
                ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(KeepTogether([pipeline_tbl, Spacer(1, 6)]))

    # =========================================================================
    # CHAPTER 1
    # =========================================================================
    story.extend(_h2("Chapter 1 — Machine Learning From Absolute Zero", styles))
    story.append(
        Paragraph(
            "If you have never built an ML model before, this chapter explains every building block using "
            "plain English and concrete examples from our actual data.",
            styles["body"],
        )
    )

    story.append(Paragraph("1.1 Rows, Columns, Features (X), and the Target (y)", styles["h3"]))
    story.append(
        Paragraph(
            "A Machine Learning dataset is just a spreadsheet table. Each <b>row</b> is one historical example "
            "(one province in one year). The input columns we feed into the model are called <b>features (X)</b>, "
            "and the single column we want the model to predict is called the <b>target (y)</b>. Here are 3 real "
            "rows from our final dataset:",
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
    story.append(
        Paragraph(
            "Notice how <font name='Courier'>Year</font> is <i>not</i> given to the model as a feature—we only use "
            "it to split past years from future years. Why? Because in a real simulator, you want predictions driven "
            "by <b>climate</b>, not by the calendar year number.",
            styles["body"],
        )
    )

    story.append(Paragraph("1.2 Why We Predict &ldquo;Yield&rdquo; Instead of &ldquo;Production&rdquo;", styles["h3"]))
    story.append(
        Paragraph(
            "In 2023, <b>Jawa Barat</b> harvested 1,580,873 hectares and produced 9,095,938 tons of rice. "
            "Meanwhile, <b>DKI Jakarta</b> harvested only 557 hectares and produced 2,803 tons. If we asked ML "
            "to predict total tons, it would basically just memorize which provinces are physically big! Instead, "
            "we divide: <font name='Courier'>Yield = Production / Harvested_Area</font>. That gives "
            "<b>5.75 tons/ha</b> for Jawa Barat and <b>5.03 tons/ha</b> for DKI Jakarta—putting every province on "
            "a fair, apples-to-apples scale (2.65 to 7.28 tons/ha across Indonesia).",
            styles["body"],
        )
    )

    story.append(Paragraph("1.3 How Our Three Algorithms Think (With Analogies)", styles["h3"]))
    story.append(
        Paragraph(
            "Because our target (<font name='Courier'>Yield</font>) is a continuous number rather than a category, "
            "this problem is called <b>Regression</b>. We compared three algorithms:",
            styles["body"],
        )
    )
    story.append(
        _bullets(
            [
                "<b>1. Linear Regression — &ldquo;The Weighted Recipe&rdquo;:</b> Assigns one fixed weight to each input and adds them up: <font name='Courier'>Yield = Base + w1*(Dry_Rain) + w2*(Avg_Temp) + ...</font>. <i>Strength:</i> Fast, transparent, and great at giving each province its own starting baseline. <i>Weakness:</i> It assumes straight-line effects forever—it cannot easily learn that <i>both</i> severe drought and extreme flooding hurt yield.",
                "<b>2. Decision Tree &amp; Random Forest — &ldquo;200 Agronomists Voting&rdquo;:</b> A single Decision Tree asks a chain of yes/no questions (e.g., <i>Is Province = Bali? &rarr; Is Dry_Season_Rainfall &lt; 600 mm? &rarr; Predict 5.4 t/ha</i>). One tree can memorize noise, so <b>Random Forest</b> trains 100–200 different trees on random subsets of rows and averages their votes. <i>Strength:</i> Captures curves and thresholds naturally.",
                "<b>3. Gradient Boosting — &ldquo;A 50-Person Relay Team&rdquo;:</b> Instead of building trees independently, Gradient Boosting builds small trees (depth 2–3) <i>one after another</i>. Tree #1 makes a rough guess; Tree #2 studies where Tree #1 was wrong and nudges the answer closer by a small step (<font name='Courier'>learning_rate = 0.05</font>); Tree #3 fixes Tree #2's remaining errors, and so on for 50 trees. This sequential correction often wins on structured tabular data.",
            ],
            styles,
        )
    )

    story.append(Paragraph("1.4 Preprocessing: Turning Text &amp; Units Into Clean Math", styles["h3"]))
    story.append(
        Paragraph(
            "Before any algorithm can train, we must prepare the columns:",
            styles["body"],
        )
    )
    story.append(
        _bullets(
            [
                "<b>One-Hot Encoding (OHE) for Province:</b> Computers cannot multiply the word <font name='Courier'>\"Aceh\"</font>. If we numbered provinces 1 to 34, Linear Regression would falsely think Riau (4) is &ldquo;twice as much&rdquo; as Sumatera Utara (2). Instead, OHE creates 34 binary yes/no switches (<font name='Courier'>is_Aceh</font>, <font name='Courier'>is_Bali</font>, ...), where only the matching province is <font name='Courier'>1</font> and all others are <font name='Courier'>0</font>.",
                "<b>StandardScaler (Z-Score Scaling):</b> <font name='Courier'>Wet_Season_Rainfall</font> ranges up to 3,035 mm while <font name='Courier'>Avg_Temperature</font> is ~26 °C. StandardScaler converts every numerical column into &ldquo;how many standard deviations above or below average&rdquo; (mean 0, SD 1) so huge numbers do not drown out smaller-unit features.",
            ],
            styles,
        )
    )
    story.append(
        _callout(
            "Critical Rule: Never Leak Test Data Into Training (Why We Use Pipelines)",
            [
                Paragraph(
                    "Suppose a student steals the final exam questions to decide what to study—their 99% score does "
                    "not prove they learned the subject. In ML, if you compute StandardScaler's averages using the "
                    "<i>entire</i> 204-row table before splitting out the test set, information from the test set leaks "
                    "into training. We prevent this by locking One-Hot Encoding, StandardScaler, and the model inside a "
                    "single <font name='Courier'>sklearn.pipeline.Pipeline</font>. Every time we train on a split, the "
                    "pipeline learns averages <b>only from the training rows</b>.",
                    styles["body"],
                )
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 2
    # =========================================================================
    story.extend(_h2("Chapter 2 — How We Grade &amp; Stress-Test Models", styles))

    story.append(Paragraph("2.1 The Three Report-Card Metrics (MAE, RMSE, R²)", styles["h3"]))
    story.append(
        _bullets(
            [
                "<b>MAE (Mean Absolute Error):</b> The average miss in tons/ha. If your predictions are off by 0.20, 0.30, and 0.40 t/ha, MAE is <b>0.30 t/ha</b>. Very easy to interpret.",
                "<b>RMSE (Root Mean Squared Error):</b> Squares each error before averaging, then takes the square root. Because squaring punishes big errors heavily (e.g., 1.0² = 1.00 vs. 0.2² = 0.04), RMSE is always &ge; MAE and warns us if the model makes occasional huge blunders.",
                "<b>R² (Coefficient of Determination):</b> Compares our model against a &ldquo;dumb baseline&rdquo; that ignores all climate data and just guesses the national average yield every time. <b>R² = 1.0</b> means zero error; <b>R² = 0.77</b> means we explain 77% of yield variation; <b>R² = 0.0</b> means we are no better than guessing the average; and a <b>negative R²</b> (like -0.17) means our model is actually <i>worse</i> than just guessing the average!",
            ],
            styles,
        )
    )

    story.append(Paragraph("2.2 Why a Random Split Isn't Enough (Three Validation Schemes)", styles["h3"]))
    story.append(
        Paragraph(
            "Most tutorials only do one random 80/20 split. Our proposal explicitly pointed out why that is "
            "misleading for agriculture, so we built three distinct exams:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Validation Scheme", "How Data Is Split", "Real-World Question It Answers"],
            [
                ["<b>1. Random Stratified</b>", "170 train / 34 test (holds out 1 random year per province).", "<i>Interpolation:</i> Can the model fill in a missing year when it already saw that province's other 5 years?"],
                ["<b>2. Temporal Expanding</b>", "4 windows: train 2018–19 &rarr; test 2020; 2018–20 &rarr; 2021; 2018–21 &rarr; 2022; 2018–22 &rarr; 2023.", "<i>Forecasting:</i> Can the model predict a <b>future year</b> using only past history?"],
                ["<b>3. Spatial Split (3 seeds)</b>", "Trains on 27 provinces, tests on 7 <i>unseen</i> provinces (stratified by island region).", "<i>Geographic Transfer:</i> Can the model predict rice yield in a province it has <b>never seen before</b>?"],
            ],
            [USABLE_W * 0.24, USABLE_W * 0.36, USABLE_W * 0.40],
            styles,
        )
    )

    story.append(Paragraph("2.3 Hyperparameters &amp; Nested 5-Fold Cross-Validation", styles["h3"]))
    story.append(
        Paragraph(
            "Trees have dial settings called <b>hyperparameters</b> (like <font name='Courier'>max_depth</font> "
            "and <font name='Courier'>n_estimators</font>). If we tried 18 combinations directly on the test set "
            "and picked the winner, we would be cheating. Instead, we use <b>Nested 5-Fold Cross-Validation</b> "
            "(<font name='Courier'>GridSearchCV</font>): inside the <i>training</i> set only, the code splits the "
            "training rows into 5 mini-folds (study on 4, practice-quiz on 1, rotate 5 times), picks the best "
            "settings, and only <i>then</i> takes the real exam on the untouched test set.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 3
    # =========================================================================
    story.extend(_h2("Chapter 3 — The Data Detective Story", styles))

    story.append(Paragraph("3.1 Bug #1: The Kalimantan &amp; Sulawesi Transposition (clean_data.py)", styles["h3"]))
    story.append(
        Paragraph(
            "Our raw CSV (<font name='Courier'>Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv</font>) has "
            "<b>204 rows</b> (34 provinces &times; 6 years) and zero blank cells. Everything looked fine until we "
            "computed <font name='Courier'>Yield = Production / Harvested_Area</font> and saw <b>110.10 tons/ha</b> "
            "in Gorontalo and <b>0.21 tons/ha</b> in Sulawesi Selatan (real Indonesian rice yield is ~3–6 tons/ha).",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>How it happened:</b> BPS publishes tables in wide format (provinces as rows, years as columns). "
            "When the dataset's author flattened Kalimantan (5&times;6 = 30 rows) and Sulawesi (6&times;6 = 36 rows) "
            "into a single column, they accidentally copied <i>year-by-year</i> instead of <i>province-by-province</i>. "
            "Our script <font name='Courier'>src/clean_data.py</font> un-transposed both blocks (updating 58 of the "
            "66 rows) and verified every single row landed inside realistic Indonesian yields:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Region", "Rows", "Before Cleaning (Min–Max, Mean)", "After Cleaning (Min–Max, Mean)"],
            [
                ["<b>Overall (All 34 Provinces)</b>", "204", "0.1158 – 110.0967 (mean 7.1948)", "<b>2.6532 – 7.2793</b> (mean 4.5239, SD 0.8660)"],
                ["<b>Kalimantan (5 Provinces)</b>", "30", "0.1158 – 94.0527 (mean 10.5493)", "<b>2.7916 – 4.1087</b> (mean 3.4602, SD 0.3718)"],
                ["<b>Sulawesi (6 Provinces)</b>", "36", "0.2099 – 110.0967 (mean 13.8558)", "<b>3.9269 – 5.3227</b> (mean 4.6285, SD 0.4235)"],
            ],
            [USABLE_W * 0.25, USABLE_W * 0.08, USABLE_W * 0.33, USABLE_W * 0.34],
            styles,
        )
    )

    story.append(Paragraph("3.2 Bug #2 &amp; Why We Upgraded to NASA POWER Seasonal Data (fetch_climate.py)", styles["h3"]))
    story.append(
        Paragraph(
            "We found two more climate problems in the raw CSV: (1) all 34 provinces in <b>2023</b> had identical "
            "placeholder numbers (<font name='Courier'>Rainfall=2555, Humidity=80, Temperature=28</font>), and "
            "(2) even in 2018–2022, a single annual rainfall total cannot tell the difference between gentle rain "
            "all year and a flood followed by a 4-month drought—which caused annual rainfall to have <b>~0%</b> "
            "importance in our first model.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Our Solution (Option C):</b> Using <font name='Courier'>src/fetch_climate.py</font>, we pulled "
            "consistent monthly satellite agroclimatology (2018–2023) for all 34 provinces from NASA's "
            "<b>POWER API</b> (<font name='Courier'>community=AG</font>). Replacing all 6 years (not just 2023) "
            "prevents mixing two different weather sources, and monthly data let us engineer 6 agronomically "
            "meaningful features—including the Indonesian <b>Oldeman dry-month rule</b> (months &lt; 100 mm rain):",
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

    # =========================================================================
    # CHAPTER 4
    # =========================================================================
    story.extend(_h2("Chapter 4 — Understanding Our ML Validation Results", styles))
    story.append(
        Paragraph(
            "Below is the complete scorecard from <font name='Courier'>src/train_eval.py</font> across all 204 "
            "seasonal rows. Every number comes directly from <font name='Courier'>artifacts/training_results.json</font>:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Validation Scheme", "Linear Regression\n(R² / RMSE / MAE)", "Random Forest\n(R² / RMSE / MAE)", "Gradient Boosting\n(R² / RMSE / MAE)"],
            [
                ["<b>Random Stratified</b><br/>170 train / 34 test", "<b>0.9152</b> / 0.2574 / 0.1952", "0.6975 / 0.4861 / 0.3850", "<b>0.7685</b> / 0.4252 / 0.3371"],
                ["<b>Temporal Expanding (4 windows)</b><br/>Mean &plusmn; SD (2020–2023)", "<b>0.7976 &plusmn; 0.1087</b> / 0.3618 / 0.2695", "0.3606 &plusmn; 0.2294 / 0.6489 / 0.5333", "0.4257 &plusmn; 0.1718 / 0.6166 / 0.5273"],
                ["<b>Temporal Window 4: 2023 El Ni&ntilde;o</b><br/>2018–2022 &rarr; 2023 (170 / 34)", "0.8149", "0.6774", "<b>0.6822</b>"],
                ["<b>Spatial Split — Province OHE</b><br/>Mean &plusmn; SD (3 seeds, 27/7 provs)", "-0.0268 &plusmn; 0.2801 / 0.8745 / 0.7207", "-0.1734 &plusmn; 0.1562 / 0.9407 / 0.8054", "-0.1719 &plusmn; 0.0340 / 0.9398 / 0.7859"],
                ["<b>Spatial Ablation — Island_Region</b><br/>Diagnostic replacing Province", "-0.0228 &plusmn; 0.1284 / 0.8753 / 0.6609", "0.1255 &plusmn; 0.2801 / 0.8036 / 0.6440", "<b>0.1388 &plusmn; 0.2397</b> / 0.7995 / 0.6395"],
            ],
            [USABLE_W * 0.28, USABLE_W * 0.24, USABLE_W * 0.24, USABLE_W * 0.24],
            styles,
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("4.1 &ldquo;Wait, Why Did That Happen?&rdquo; — Three Big Insights", styles["h3"]),
                _callout(
                    "How to Explain Our Validation Results Clearly to Anyone",
                    [
                        Paragraph(
                            "<b>1. Why did Linear Regression beat Random Forest &amp; Gradient Boosting on Random (0.9152) and Temporal (0.7976)?</b><br/>"
                            "Each province has a very stable baseline yield (because soil, irrigation, and farming methods don't "
                            "change overnight). With only 6 rows per province, Linear Regression effortlessly gives each of the "
                            "34 provinces its own exact starting offset. Decision trees, however, must chop the data one yes/no "
                            "split at a time—which fragments a small 68–170 row dataset.",
                            styles["body"],
                        ),
                        Paragraph(
                            "<b>2. Why did Gradient Boosting jump to R² = 0.6822 on 2023 (vs. 0.3373 in 2020)?</b><br/>"
                            "Look at the 4 temporal windows in order: 2020 (<font name='Courier'>0.3373</font>) &rarr; 2021 "
                            "(<font name='Courier'>0.3621</font>) &rarr; 2022 (<font name='Courier'>0.3211</font>) &rarr; 2023 "
                            "(<font name='Courier'>0.6822</font>). Once the tree model had 5 full years of history (170 rows) "
                            "instead of just 2–4 years, it cleared the proposal's &ge; 0.60 target on the real 2023 El Ni&ntilde;o year.",
                            styles["body"],
                        ),
                        Paragraph(
                            "<b>3. Why was Spatial Split R² negative (-0.1719) for unseen provinces?</b><br/>"
                            "If you train a model on 27 provinces and then ask it to predict Bali (which it has never seen), "
                            "One-Hot Encoding turns all 27 province switches to <font name='Courier'>0</font>. The model has no "
                            "idea whether Bali has Java-style irrigated terraces (6.0 t/ha) or Kalimantan-style swamps (3.0 t/ha). "
                            "When we ran a diagnostic replacing <font name='Courier'>Province</font> with <font name='Courier'>Island_Region</font>, "
                            "Gradient Boosting's Spatial R² jumped from <b>-0.1719 to +0.1388</b>—proving that regional baselines "
                            "matter enormously, and climate alone cannot predict non-climatic infrastructure.",
                            styles["body"],
                        ),
                    ],
                    styles,
                    accent_color=AMBER_700,
                    bg_color=AMBER_50,
                    border_color=AMBER_200,
                ),
            ]
        )
    )
    story.append(
        Paragraph(
            "<b>Why we deployed Gradient Boosting:</b> Between the two non-linear tree candidates, Gradient Boosting "
            "scored higher overall (avg R² 0.3408 vs. Random Forest 0.2949) and reached 0.6822 on the 2023 holdout. "
            "We retrained it on all 204 rows (<font name='Courier'>learning_rate=0.05, max_depth=3, min_samples_leaf=1, "
            "n_estimators=50</font>) and saved it to <font name='Courier'>artifacts/best_model.joblib</font>.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 5
    # =========================================================================
    story.extend(_h2("Chapter 5 — Feature Importance &amp; 90% Prediction Intervals", styles))

    story.append(Paragraph("5.1 How Permutation Importance Works (The Card-Shuffling Analogy)", styles["h3"]))
    story.append(
        Paragraph(
            "Imagine a model already took its exam on 2023 and scored <b>R² = 0.68</b>. Now we take just <i>one</i> "
            "column—say <font name='Courier'>Dry_Season_Rainfall</font>—and randomly shuffle its values across the "
            "34 provinces (like shuffling a deck of cards so Aceh gets Papua's rainfall). If the model's score "
            "crashes from 0.68 down to 0.44, that feature was doing real work! We repeat this 30 times per feature "
            "and compare it against training-set <b>Impurity (Gini)</b> importance:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Feature", "Random Split\nPermutation R² Drop (Share)", "Temporal 2023 El Ni&ntilde;o\nPermutation R² Drop (Share)", "Temporal 2023\nImpurity Gini (Share)"],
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
            "<b>Why this proves Option C worked:</b> With annual rainfall totals, rainfall had only <b>0.54%</b> "
            "importance. Splitting rain into wet vs. dry seasons made <b>Dry_Season_Rainfall the #1 climate driver "
            "(44.12%)</b> during the 2023 El Ni&ntilde;o holdout.",
            styles["body"],
        )
    )

    story.append(Paragraph("5.2 How 90% Prediction Intervals Work (Pessimist &amp; Optimist Models)", styles["h3"]))
    story.append(
        Paragraph(
            "A single number (e.g., 5.20 t/ha) gives false confidence. So alongside our main Gradient Boosting model "
            "(which predicts the average outcome), we trained two companion models using <b>Quantile Regression</b>: "
            "one &ldquo;pessimist&rdquo; model (<font name='Courier'>alpha=0.05</font>, saved in "
            "<font name='Courier'>gb_quantile_05.joblib</font>) and one &ldquo;optimist&rdquo; model "
            "(<font name='Courier'>alpha=0.95</font>, saved in <font name='Courier'>gb_quantile_95.joblib</font>). "
            "Together they form the <b>90% Prediction Interval</b> shown on the dashboard.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 6
    # =========================================================================
    story.extend(_h2("Chapter 6 — How the Web App &amp; Automated Tests Work", styles))
    story.append(
        _bullets(
            [
                "<b>Frozen Models (<font name='Courier'>.joblib</font>) &amp; Caching:</b> Training takes ~80 seconds, so we never retrain inside the web app. Instead, <font name='Courier'>app.py</font> uses <font name='Courier'>@st.cache_resource</font> to load the frozen <font name='Courier'>.joblib</font> files once into memory so slider moves update in milliseconds.",
                "<b>6 Seasonal Sliders &amp; 3 One-Click Presets:</b> The sidebar lets users pick any of the 34 provinces, drag 6 bounded climate sliders, or click <b>Reset to Historical Average</b>, <b>El Ni&ntilde;o Drought</b> (-30% Dry-Season Rain, +2 Dry Months, +1.5 °C Peak Dry Temp), or <b>La Ni&ntilde;a Wet Year</b> (+25% Wet-Season Rain, -1 Dry Month).",
                "<b>Automated Testing (<font name='Courier'>tests/test_app.py</font>):</b> Instead of clicking buttons manually after every edit, we wrote 5 automated tests using <font name='Courier'>pytest</font> and Streamlit's <font name='Courier'>AppTest</font> (checking clean boot, &lt;500 ms slider latency, all 3 preset buttons, extreme min/max bounds, and rapid province switching). All <b>5 tests passed in 8.73s</b>.",
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 7
    # =========================================================================
    story.extend(_h2("Chapter 7 — Presentation Q&amp;A Cheat Sheet for Teammates", styles))
    story.append(
        Paragraph(
            "If a lecturer or panelist asks a tough question during your presentation, here are concise, honest answers:",
            styles["body"],
        )
    )
    story.append(
        _styled_table(
            ["Likely Question", "Clear, Accurate Answer"],
            [
                ["<b>Why did you modify the IEEE DataPort CSV?</b>", "During EDA we proved Kalimantan (30 rows) and Sulawesi (36 rows) had transposed Production values (up to 110 t/ha) and 2023 had identical placeholder climate constants. Fixing the transposition and pulling NASA POWER monthly data made the dataset scientifically valid."],
                ["<b>Why did Linear Regression beat Gradient Boosting on Random/Temporal?</b>", "Provincial yield baselines are very stable and we only have 6 years per province (204 rows). Linear Regression models per-province intercepts cleanly with 34 OHE columns, while trees fragment small datasets. We still kept Gradient Boosting for non-linear climate interaction and quantile intervals."],
                ["<b>Why is Spatial R² negative on unseen provinces?</b>", "With 34 province dummies, an unseen province gets all zeros—removing all knowledge of local soil and irrigation. Adding Island_Region lifted Gradient Boosting Spatial R² from -0.17 to +0.14, proving regional baselines matter."],
                ["<b>Why does Dry-Season Rainfall matter more than Wet-Season Rainfall?</b>", "Indonesia's wet monsoon usually provides plenty of water; crop stress happens during May–October dry-season shortages (like the 2023 El Ni&ntilde;o), which is why Dry_Season_Rainfall holds 44.12% of climate permutation importance."],
                ["<b>Can farmers use this to forecast next month's exact harvest?</b>", "No—this is a provincial-level MVP simulator for strategic planning, not a field-level forecast. It omits fertilizer, irrigation, pests, and seed varieties, which is transparently disclosed in the dashboard."],
            ],
            [USABLE_W * 0.34, USABLE_W * 0.66],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 8
    # =========================================================================
    story.append(
        KeepTogether(
            [
                *_h2("Chapter 8 — Project Map, Commands &amp; Honest Limitations", styles),
                _code_block(
                    "/home/rian/rice-yield-predictor/\n"
                    "|-- data/\n"
                    "|   |-- raw/{Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv, nasa_power_monthly.json}\n"
                    "|   +-- processed/\n"
                    "|       |-- rice_yield_2018_2023_cleaned.csv\n"
                    "|       |-- rice_yield_2018_2023_seasonal.csv\n"
                    "|       +-- cleaning_report.json\n"
                    "|-- src/{clean_data.py, fetch_climate.py, config.py, splits.py, train_eval.py}\n"
                    "|-- artifacts/\n"
                    "|   |-- best_model.joblib, gb_quantile_05.joblib, gb_quantile_95.joblib\n"
                    "|   +-- training_results.json, feature_importance.json, province_stats.json\n"
                    "|-- tests/test_app.py\n"
                    "|-- docs/{build_walkthrough_pdf.py, Project_Walkthrough_From_Zero.pdf}\n"
                    "|-- app.py\n"
                    "+-- requirements.txt",
                    styles,
                ),
            ]
        )
    )
    story.append(
        _code_block(
            "# Reproduce the full Option C pipeline & launch the dashboard:\n"
            "cd /home/rian/rice-yield-predictor\n"
            "python3 src/clean_data.py\n"
            ".venv/bin/python src/fetch_climate.py\n"
            ".venv/bin/python src/train_eval.py\n"
            ".venv/bin/pytest -v tests/test_app.py\n"
            ".venv/bin/streamlit run app.py",
            styles,
        )
    )
    story.append(
        _callout(
            "Honest Limitations & Future Work",
            [
                _bullets(
                    [
                        "<b>Provincial Aggregation:</b> Each province uses one representative coordinate in NASA POWER and annual BPS totals; district-level (kabupaten) data would capture local microclimates.",
                        "<b>Omitted Agronomic Variables:</b> Fertilizer, irrigation, pest outbreaks, and seed varieties are not included; predictions are climate-attributable estimates conditional on provincial baselines.",
                        "<b>Spatial Transfer Gap:</b> Even with seasonal climate features, unseen-province Spatial R² remains negative (-0.1719) because climate alone cannot predict non-climatic yield baselines across islands.",
                    ],
                    styles,
                )
            ],
            styles,
            accent_color=GREEN_800,
            bg_color=GREEN_50,
            border_color=GREEN_200,
        )
    )

    doc.build(story, onFirstPage=_draw_page_chrome, onLaterPages=_draw_page_chrome)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
