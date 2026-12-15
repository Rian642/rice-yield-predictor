"""Generate Speaker_Notes.pdf synced 1-to-1 with Slides 01-11 of index.html."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_DIR = Path(__file__).resolve().parent
OUT_PDF = OUT_DIR / "Speaker_Notes.pdf"

COBALT = colors.HexColor("#1F2BE0")
COBALT_SOFT = colors.HexColor("#E8EAFD")
PAPER_TINT = colors.HexColor("#F7F5EE")
INK_DARK = colors.HexColor("#0F172A")
SLATE_MUTED = colors.HexColor("#475569")
BORDER_FAINT = colors.HexColor("#C7D2FE")


SLIDES_NOTES = [
    {
        "num": "01",
        "section": "Title Slide",
        "title": "Climate Impact on Indonesian Rice Yield",
        "main_point": "We built an end-to-end, rigorously validated machine learning system and interactive dashboard to quantify how seasonal monsoon climate shifts affect Indonesian rice yield.",
        "explanation": (
            "Open by framing the core goal: this is not just a curve-fitting exercise on a spreadsheet. "
            "We combined official Indonesian agricultural statistics (BPS) with satellite agroclimatology "
            "(NASA POWER AG) across all 34 provinces from 2018 to 2023 (n = 204 province-year rows). "
            "Because the slides are intentionally minimal, set expectations right away: we will walk through "
            "why the problem matters, how we caught and fixed major defects in the raw dataset, how we tested "
            "real out-of-distribution generalization, and what the deployed dashboard delivers."
        ),
        "numbers": "34 provinces | 6 years (2018-2023) | n = 204 panel rows | 6 seasonal climate features",
        "qa": (
            "Q: Why use 2018-2023 instead of adding 2024? A: BPS split Papua from 34 into 38 provinces in "
            "2023-2024; keeping 2018-2023 preserves consistent 34-province boundaries without boundary-break artifacts."
        ),
    },
    {
        "num": "02",
        "section": "01 / Background Problem",
        "title": "Why Rice Yield & Climate Matter",
        "main_point": "Rice underpins food security for 270M+ Indonesians, and monsoon extremes like the 2023 El Nino create urgent policy risk that standard ML benchmarks fail to test honestly.",
        "explanation": (
            "Emphasize both sides of the slide: real-world urgency and academic fit. On urgency: rice is the "
            "primary caloric staple for over 270 million people, and during the 2023 El Nino drought, national "
            "rice output dropped by roughly 1.4%. Climate volatility directly threatens SDG #2 (Zero Hunger) "
            "and SDG #13 (Climate Action). On course fit: most student ML projects on agricultural yields stop "
            "at a random 80/20 split, which silently leaks geographic baselines and gives inflated R^2 scores. "
            "This project is ideal for the course because it demands full-lifecycle engineering: data auditing, "
            "domain feature design, honest spatio-temporal validation, and a working Streamlit tool."
        ),
        "numbers": "270M+ consumers | -1.4% 2023 El Nino national output drop | 34 provinces (equatorial to monsoonal)",
        "qa": (
            "Q: Why not predict total production in tons directly? A: Production scales trivially with province "
            "land area (Jawa Timur vs. DKI Jakarta). Yield (tons/ha) normalizes for farm size and isolates climate productivity."
        ),
    },
    {
        "num": "03",
        "section": "02 / Dataset",
        "title": "Our Dataset: Rice Yields + Satellite Weather",
        "main_point": "We paired cleaned BPS provincial yields with 2,448 monthly NASA POWER agroclimatology records to build a clean, zero-NaN 204-row dataset.",
        "explanation": (
            "Explain the two halves of the dataset clearly. First, the agronomic target comes from BPS rice "
            "statistics (via Erlin et al. 2024, IEEE DataPort) covering 34 provinces over 6 years (204 rows). "
            "We define Yield = Production / Harvested_Area (tons/ha), spanning 2.65 to 7.28 t/ha (mean 4.52, "
            "SD 0.87 t/ha). Second, the climate inputs come from NASA POWER (community=AG) at provincial centroids: "
            "2,448 monthly records (34 provinces x 72 months) of PRECTOTCORR (precipitation), T2M (mean temp), "
            "T2M_MAX (max temp), and RH2M (relative humidity). Replacing broken annual raw climate with these "
            "6 seasonal predictors had the single largest impact on recovering genuine climate sensitivity."
        ),
        "numbers": "204 panel rows | 2,448 monthly NASA rows | 0 NaNs | Yield 2.65-7.28 t/ha (mean 4.52) | 91.2% between-province variance",
        "qa": (
            "Q: Why use NASA POWER centroids instead of local BMKG weather stations? A: Station density varies wildly "
            "outside Java, and the raw dataset's 2023 climate entries were completely frozen constants. NASA POWER provides uniform, gap-free coverage."
        ),
    },
    {
        "num": "04",
        "section": "03 / ML Pipeline Architecture",
        "title": "How Our Machine Learning Pipeline Works",
        "main_point": "A unified scikit-learn Pipeline wraps ColumnTransformer preprocessing and compares three regressors before deploying Gradient Boosting with 90% quantile intervals.",
        "explanation": (
            "Walk left-to-right across the architecture diagram. Seven raw inputs (Province + 6 seasonal climate "
            "features) enter a ColumnTransformer that applies OneHotEncoder(handle_unknown='ignore') to Province "
            "and StandardScaler to the 6 numeric features. Wrapping this inside an sklearn Pipeline guarantees zero "
            "data leakage during cross-validation. We benchmark three distinct model families: LinearRegression as an "
            "additive baseline for province fixed intercepts; RandomForestRegressor for parallel variance-reducing "
            "non-linear splits; and GradientBoostingRegressor, which fits residuals sequentially to capture subtle "
            "ENSO drought interactions and natively supports alpha = 0.05 / 0.95 quantile companions for uncertainty bands."
        ),
        "numbers": "7 raw inputs (1 categorical, 6 numeric) | 3 candidate models | 5th & 95th quantile GB companions",
        "qa": (
            "Q: Why not use deep learning (LSTM/XGBoost)? A: With n = 204 rows (and 170 in training), deep networks "
            "severely overfit. Shallow regularized Gradient Boosting gives higher stability and full interpretability."
        ),
    },
    {
        "num": "05",
        "section": "04A / EDA & Preprocessing",
        "title": "3 Big Data Bugs We Found & Fixed",
        "main_point": "Careful EDA uncovered three severe defects in the raw dataset—transposed blocks, frozen 2023 climate, and annual rain aggregation—that had to be fixed before modeling.",
        "explanation": (
            "Tell this as a detective story—this is often the strongest part of a presentation. Defect 1: In Kalimantan "
            "(5x6 = 30 rows) and Sulawesi (6x6 = 36 rows), Production values were pasted year-major instead of "
            "province-major, creating absurd yields from 0.12 t/ha up to 110.10 t/ha (Gorontalo 2020). Un-transposing "
            "those blocks fixed 58 rows and restored every province to 2.65-7.28 t/ha. Defect 2: Every single province "
            "in 2023 had identical placeholder climate (2,555 mm rain, 80% humidity, 28 C, variance = 0.0). Instead "
            "of patching only 2023—which would create a BMKG-vs-NASA source shift—we replaced all 6 years with NASA POWER. "
            "Defect 3: Annual rainfall hid dry-season droughts, showing 0.54% Temporal and 0.00% Random importance."
        ),
        "numbers": "66 transposed rows (58 modified) | Raw 0.12-110.10 -> Fixed 2.65-7.28 t/ha | 34 frozen 2023 rows | Annual rain 0.54% -> Dry rain 44.1%",
        "qa": (
            "Q: Did you check for remaining outliers after un-transposing? A: Yes—every single one of the 204 yields "
            "falls cleanly within 2.65-7.28 t/ha, matching Indonesian Ministry of Agriculture agronomic ranges."
        ),
    },
    {
        "num": "06",
        "section": "04B / Feature Engineering",
        "title": "6 Seasonal Features & 5 Data Checks",
        "main_point": "We aggregated 2,448 monthly NASA rows into 6 monsoon-aligned features and enforced 5 automated integrity checks to prove the merge fits without silent bugs.",
        "explanation": (
            "Explain how monthly NASA data becomes the 6 features on the left: Wet_Season_Rainfall sums Jan-Apr plus "
            "Nov-Dec; Dry_Season_Rainfall sums May-Oct; Dry_Months_Count counts months below 100 mm (Oldeman rule); "
            "Avg_Temperature averages 12-month T2M; Max_Dry_Temp takes the May-Oct peak of T2M_MAX; and Avg_Humidity "
            "averages 12-month RH2M. On the right, walk through the 5 automated checks in fetch_climate.py: exact "
            "34-province key equality, leap-year-safe PRECTOTCORR x days_in_month (skipping NASA's month 13 summary), "
            "-999.0 fill-value guard, len(merged) == 204 with 0 NaNs, and an ENSO sanity check confirming 2022 La Nina "
            "(1,332.4 mm dry rain) vs. 2023 El Nino (745.5 mm dry rain, 3.09 dry months)."
        ),
        "numbers": "6 seasonal features | 5 integrity checks | 2022 La Nina: 1,332.4 mm (0.94 dry mos) vs 2023 El Nino: 745.5 mm (3.09 dry mos, 32.73 C)",
        "qa": (
            "Q: Why use May-Oct for the dry season across all of Indonesia? A: It captures Indonesia's dominant Java/Bali/Nusa "
            "Tenggara monsoon cycle uniformly; region-specific monsoon calendars are a clear next development."
        ),
    },
    {
        "num": "07",
        "section": "05 / Training Method",
        "title": "How We Trained & Tested the Models",
        "main_point": "We used nested 5-fold GridSearchCV strictly inside training folds across Random, Expanding Temporal, and Spatial splits, leading directly to a shallow regularized Gradient Boosting model.",
        "explanation": (
            "Explain the three split diagrams on the left: (1) Random Stratified holds out 1 random year per province "
            "(170 train / 34 test); (2) Expanding Temporal runs 4 forward windows (testing 2020, 2021, 2022, and 2023 "
            "El Nino using only earlier years); (3) Spatial Group holds out 7 entire unseen provinces across 3 seeds "
            "(27 train / 7 test) to test geographic transferability. On the right, emphasize impact on architecture: "
            "because nested CV punished deep trees on n = 170 training rows, GridSearchCV selected shallow, conservative "
            "Gradient Boosting parameters (learning_rate = 0.05, max_depth = 3, min_samples_leaf = 1, n_estimators = 50) "
            "alongside 5th and 95th percentile quantile estimators."
        ),
        "numbers": "Nested 5-fold GridSearchCV | 170/34 Random | 4 Temporal windows | 3-seed 27/7 Spatial | Tuned GB: lr=0.05, depth=3, n=50",
        "qa": (
            "Q: Why keep LinearRegression if GradientBoosting was deployed? A: LR has higher R^2 on known provinces because "
            "91.2% of variance is fixed province baselines, which linear intercepts fit cleanly. GB captures non-linear climate shocks and quantile uncertainty."
        ),
    },
    {
        "num": "08",
        "section": "06 / Evaluation Results",
        "title": "Model Accuracy & Top Weather Drivers",
        "main_point": "Gradient Boosting passes both Random (0.769) and 2023 El Nino Temporal (0.682) benchmarks, while permutation importance proves Dry_Season_Rainfall is the #1 climate driver at 44.1%.",
        "explanation": (
            "Walk through the ledger table on the left first. Under Random Stratified (0.769 GB, 0.915 LR) and the 2023 "
            "El Nino holdout (0.682 GB, 0.815 LR), both criteria pass easily. Spatial Province OHE drops to -0.172 "
            "because 91.2% of total variance is between provinces (within-province median SD is only 0.167 t/ha)—so "
            "an unseen province defaults to the global mean. Replacing Province with Island_Region rescues Spatial GB "
            "to +0.139 (+0.31 gain). Then point to the pixel-stack chart on the right: on the held-out 2023 El Nino "
            "year, normalized climate permutation shares show Dry_Season_Rainfall at 44.1%, Avg_Temperature at 27.8%, "
            "Avg_Humidity at 15.4%, and Max_Dry_Temp at 11.3%."
        ),
        "numbers": "Random GB 0.769 | 2023 El Nino GB 0.682 (RMSE 0.447) | Spatial OHE -0.172 -> Island_Region +0.139 | Dry_Season_Rainfall 44.12% (Gini 35.30%)",
        "qa": (
            "Q: Why is Spatial R^2 still modest (+0.139) even with Island_Region? A: Without soil, irrigation infrastructure, "
            "or province fixed effects, climate alone cannot explain why Java yields ~5.7 t/ha while Kalimantan yields ~3.4 t/ha."
        ),
    },
    {
        "num": "09",
        "section": "07 / Deployment",
        "title": "Live Interactive Web App (Streamlit)",
        "main_point": "The frozen Gradient Boosting and quantile models power an interactive Streamlit dashboard verified by 5 automated pytest AppTests.",
        "explanation": (
            "Show how the research turns into a usable decision tool in app.py. On the left sidebar, users pick any of "
            "the 34 provinces, adjust 6 seasonal climate sliders bounded strictly to observed 2018-2023 ranges (preventing "
            "wild extrapolation), or click 'Reset to Historical Average (2018-2023)'. On the main canvas, the app loads "
            "frozen .joblib artifacts once via @st.cache_resource and displays predicted yield (t/ha), delta vs. historical "
            "average, a 90% prediction interval (5th to 95th quantile GBs), and interactive Plotly sensitivity and "
            "feature-importance charts. Everything is backed by 5/5 passing pytest AppTest checks in 3.34 seconds."
        ),
        "numbers": "34 provinces | 6 bounded sliders | 90% prediction interval | @st.cache_resource | 5/5 pytest AppTests passing (3.34 s)",
        "qa": (
            "Q: What happens if a user drags rainfall sliders to extreme values? A: Sliders are clamped to observed historical "
            "bounds so tree-based models remain inside supported climate ranges, and the 90% interval widens to reflect uncertainty."
        ),
    },
    {
        "num": "10",
        "section": "08 / Reflection",
        "title": "What We Learned & Future Impact",
        "main_point": "Our biggest lesson is that auditing raw data and engineering domain-aligned seasonal features outweighed algorithm choice, while honest OOD splits prevented false confidence.",
        "explanation": (
            "Pause and deliver the reflection cleanly. First, Data > Model Complexity: untangling 66 transposed rows and "
            "replacing frozen 2023 constants with seasonal NASA POWER data created more accuracy and scientific clarity "
            "than any model swap. Second, Honest OOD Validation: discovering that 91.2% of variance is geographic taught "
            "us never to trust a single random split on panel data. Third, Impact on Future Work: this discipline—leakage-free "
            "pipelines, physics-informed feature design, automated merge assertions, and headless UI testing—carries "
            "directly into our capstone and future data science courses."
        ),
        "numbers": "66 broken rows fixed | 0.54% -> 44.1% dry-rain importance | 91.2% between-province vs 8.8% within-province variance",
        "qa": (
            "Q: What surprised you most during the project? A: Discovering that an apparently clean published government-derived "
            "CSV had 34 identical climate rows in 2023 and block-transposed islands—proving you must audit raw numbers first."
        ),
    },
    {
        "num": "11",
        "section": "09 / Reflection — Further Developments",
        "title": "Where This Project Goes Next",
        "main_point": "Moving from 204 provincial rows to district-level, planting-season, and agronomic data is the clearest path from student MVP to an operational forecasting tool.",
        "explanation": (
            "Conclude with four concrete, realistic next steps: (1) Kabupaten-level resolution—expanding from 34 provinces "
            "(204 rows) to ~500 districts (~3,000+ rows) to break the small-sample ceiling; (2) Modeling planting seasons "
            "and Harvested_Area, since Indonesian droughts often shrink harvested hectares even more than yield per "
            "surviving hectare; (3) Adding irrigation coverage, soil properties, fertilizer, and satellite NDVI; and "
            "(4) Region-aware monsoon windows paired with two-stage residual modeling (predicting province baseline "
            "separately from year-to-year climate anomalies). Thank the audience and open the floor for questions."
        ),
        "numbers": "204 provincial rows -> ~3,000+ kabupaten rows | 4 concrete upgrade tracks | 5/5 tests passing",
        "qa": (
            "Q: Which single upgrade would add the most predictive value? A: Moving to kabupaten-level yields plus "
            "Harvested_Area modeling, because it both multiplies sample size 15x and captures drought crop-abandonment."
        ),
    },
]


def build_pdf() -> None:
    margin = 16 * mm
    usable_w = A4[0] - 2 * margin
    base = getSampleStyleSheet()

    st_title = ParagraphStyle(
        "NTitle",
        parent=base["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=COBALT,
        alignment=0,
        spaceAfter=4,
    )
    st_sub = ParagraphStyle(
        "NSub",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.2,
        textColor=INK_DARK,
        spaceAfter=2,
    )
    st_slide_hdr = ParagraphStyle(
        "NSlideHdr",
        parent=base["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=COBALT,
        spaceBefore=8,
        spaceAfter=2,
        keepWithNext=True,
    )
    st_lbl = ParagraphStyle(
        "NLbl",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.0,
        leading=12.5,
        textColor=COBALT,
        spaceAfter=2,
    )
    st_body = ParagraphStyle(
        "NBody",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=9.0,
        leading=13.0,
        textColor=INK_DARK,
        spaceAfter=4,
    )
    st_qa = ParagraphStyle(
        "NQA",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=12.4,
        textColor=SLATE_MUTED,
    )

    def _chrome(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(COBALT)
        canvas.setLineWidth(0.75)
        canvas.line(margin, 13 * mm, A4[0] - margin, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(SLATE_MUTED)
        canvas.drawString(
            margin,
            9 * mm,
            "Speaker Notes -- Climate Impact on Indonesian Rice Yield (Slides 01-11)",
        )
        canvas.drawRightString(A4[0] - margin, 9 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title="Speaker Notes -- Climate Impact on Indonesian Rice Yield",
    )
    story = []

    banner = Table(
        [
            [
                [
                    Paragraph("Presentation Speaker Notes (Slides 01-11)", st_title),
                    Paragraph(
                        "Presenter companion for <b>presentation/index.html</b> (Cobalt Grid edition) -- "
                        "synced 1-to-1 with the 9-section arrangement, including plain-English scripts, "
                        "exact verified numbers, and likely professor Q&amp;A.",
                        st_sub,
                    ),
                ]
            ]
        ],
        colWidths=[usable_w],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PAPER_TINT),
                ("BOX", (0, 0), (-1, -1), 0.8, BORDER_FAINT),
                ("LINEBEFORE", (0, 0), (0, -1), 4.0, COBALT),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 6))

    for s in SLIDES_NOTES:
        card_inner = [
            Paragraph(f"<b>Main Point:</b> {s['main_point']}", st_body),
            Paragraph("What to Say (Plain-English Walkthrough):", st_lbl),
            Paragraph(s["explanation"], st_body),
            Paragraph(f"<b>Key Numbers:</b> {s['numbers']}", st_body),
            Paragraph(f"<b>Likely Follow-Up Q&amp;A:</b> {s['qa']}", st_qa),
        ]
        card = Table([[card_inner]], colWidths=[usable_w])
        card.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), PAPER_TINT),
                    ("BOX", (0, 0), (-1, -1), 0.6, BORDER_FAINT),
                    ("LINEBEFORE", (0, 0), (0, -1), 3.0, COBALT),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ]
            )
        )
        story.append(
            KeepTogether(
                [
                    Paragraph(f"Slide {s['num']} ({s['section']}): {s['title']}", st_slide_hdr),
                    HRFlowable(width="100%", thickness=0.8, color=COBALT_SOFT, spaceAfter=4),
                    card,
                    Spacer(1, 5),
                ]
            )
        )

    doc.build(story, onFirstPage=_chrome, onLaterPages=_chrome)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
