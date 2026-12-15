"""Generate a minimalist 11-slide PPTX deck and detailed Speaker_Notes.pdf."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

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
OUT_PPTX = OUT_DIR / "Rice_Yield_Climate_Presentation.pptx"
OUT_PDF = OUT_DIR / "Speaker_Notes.pdf"

# Minimalist Palette (PPTX)
BG_LIGHT = RGBColor(0xFA, 0xFA, 0xFA)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_GRAY = RGBColor(0xE2, 0xE8, 0xF0)
GREEN = RGBColor(0x16, 0x65, 0x34)
GREEN_SOFT = RGBColor(0xF0, 0xFD, 0xF4)
SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE_BODY = RGBColor(0x33, 0x41, 0x55)
SLATE_MUTED = RGBColor(0x64, 0x74, 0x8B)
RED_ACCENT = RGBColor(0xB9, 0x1C, 0x1C)
SKY_ACCENT = RGBColor(0x03, 0x69, 0xA1)
BAR_TRACK = RGBColor(0xE2, 0xE8, 0xF0)

FONT = "DejaVu Sans"
TOTAL_SLIDES = 11


# =============================================================================
# PPTX HELPERS
# =============================================================================
def _new_slide(prs: Presentation, slide_num: int, total: int = TOTAL_SLIDES, kicker: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_LIGHT

    if kicker:
        tb = slide.shapes.add_textbox(Inches(0.85), Inches(0.45), Inches(8.0), Inches(0.32))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = kicker.upper()
        p.font.name = FONT
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = GREEN

    if slide_num > 1:
        ft = slide.shapes.add_textbox(Inches(0.85), Inches(6.95), Inches(8.5), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = "Indonesian Rice Yield Predictor  |  2018–2023"
        fp.font.name = FONT
        fp.font.size = Pt(9.5)
        fp.font.color.rgb = SLATE_MUTED

        nt = slide.shapes.add_textbox(Inches(11.6), Inches(6.95), Inches(0.9), Inches(0.3))
        np_p = nt.text_frame.paragraphs[0]
        np_p.text = f"{slide_num} / {total}"
        np_p.alignment = PP_ALIGN.RIGHT
        np_p.font.name = FONT
        np_p.font.size = Pt(9.5)
        np_p.font.color.rgb = SLATE_MUTED

    return slide


def _add_title(slide, title: str, subtitle: str = "") -> None:
    tb = slide.shapes.add_textbox(Inches(0.85), Inches(0.82), Inches(11.6), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = SLATE_DARK

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.58), Inches(1.1), Inches(0.045)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = GREEN
    line.line.fill.background()

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.85), Inches(1.72), Inches(11.6), Inches(0.45))
        stf = sb.text_frame
        stf.word_wrap = True
        sp = stf.paragraphs[0]
        sp.text = subtitle
        sp.font.name = FONT
        sp.font.size = Pt(14)
        sp.font.color.rgb = SLATE_MUTED


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    accent_color: RGBColor = GREEN,
    bg_color: RGBColor = CARD_BG,
) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = BORDER_GRAY
    card.line.width = Pt(1.0)

    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_color
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(
        Inches(left + 0.28), Inches(top + 0.22), Inches(width - 0.45), Inches(height - 0.35)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = SLATE_DARK
    p0.space_after = Pt(10)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = FONT
        p.font.size = Pt(13.2)
        p.font.color.rgb = SLATE_BODY
        p.space_after = Pt(8)


def _add_bullets(
    slide, left: float, top: float, width: float, height: float, items: list[tuple[str, str]]
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run()
        r1.text = f"•  {lead} "
        r1.font.name = FONT
        r1.font.size = Pt(15.5)
        r1.font.bold = True
        r1.font.color.rgb = SLATE_DARK

        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(15.5)
        r2.font.color.rgb = SLATE_BODY


def _set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


# =============================================================================
# SLIDE CONTENT + SPEAKER NOTES DATA (11 SLIDES)
# =============================================================================
SLIDES_DATA = [
    {
        "num": 1,
        "title": "Climate Impact on Indonesian Rice Yield",
        "subtitle": "Machine Learning Evaluation & Seasonal Climate Simulator (2018–2023)",
        "cue": "Introduce the project in 20 seconds: we analyze how seasonal climate affects rice productivity across all 34 Indonesian provinces using cleaned BPS yields and NASA POWER weather.",
        "main_point": "We built a transparent Machine Learning pipeline and interactive simulator to measure how seasonal climate drives rice yield (tons/ha) across 34 Indonesian provinces.",
        "explanation": (
            "Welcome everyone. Today we are presenting our Indonesian Rice Yield Predictor and Seasonal Climate "
            "Simulator. Rice is the staple food for over 270 million Indonesians, and droughts or erratic monsoons "
            "can disrupt national food stability. Instead of just fitting a black-box model on a raw spreadsheet, "
            "we audited the underlying government data, fixed major quality bugs, integrated satellite weather data "
            "from NASA, verified every merge step, stress-tested three ML models on future years and unseen provinces, "
            "and packaged the result into a clean web dashboard."
        ),
        "numbers": "34 Indonesian provinces  |  6 years (2018–2023)  |  204 annual observations  |  Target: Yield (tons/ha)",
        "qa": "Q: Are you predicting total tons of rice? — A: No, we predict Yield (tons per hectare) = Production / Harvested Area, so large provinces like Jawa Timur and tiny ones like DKI Jakarta are compared fairly.",
    },
    {
        "num": 2,
        "title": "Problem & Project Objectives",
        "subtitle": "Why standard ML evaluations fail in agriculture",
        "cue": "Explain the core gap: prior studies only used random train-test splits, which overestimate reliability for future years and new regions.",
        "main_point": "Most prior studies test only on random splits (interpolation). Real deployment requires testing on unseen future years (temporal) and unseen provinces (spatial).",
        "explanation": (
            "Prior research on Indonesian rice yields reported high accuracy (R² > 0.90), but those studies used a "
            "standard random 80/20 split. A random split lets the model peek at 2018 and 2022 to guess 2020—that is "
            "easy interpolation, not real forecasting. Our project has four concrete objectives: (1) compare Linear "
            "Regression, Random Forest, and Gradient Boosting; (2) test generalization on Temporal and Spatial splits; "
            "(3) measure which climate variables actually drive yield using Permutation Importance; and (4) deploy an "
            "interactive Streamlit MVP dashboard."
        ),
        "numbers": "3 Algorithms (LR, RF, GB)  |  3 Validation Schemes (Random, Temporal, Spatial)  |  Proposal Thresholds: R² >= 0.75 (Random), >= 0.60 (Temporal/Spatial)",
        "qa": "Q: Why include Linear Regression if trees are more powerful? — A: Linear Regression is our diagnostic baseline. If complex tree models cannot beat a simple linear model, the added complexity isn't justified.",
    },
    {
        "num": 3,
        "title": "Data Audit: Two Critical Defects Found",
        "subtitle": "Exploratory inspection of Data_Tanaman_Padi_Indonesia_2018-2023",
        "cue": "Walk through the two bugs we caught in the IEEE DataPort CSV: transposed Kalimantan/Sulawesi production (up to 110 t/ha) and fake constant 2023 weather.",
        "main_point": "Before modeling, our audit uncovered two severe defects in the source CSV: 66 rows with transposed Production numbers and 34 rows of fake constant 2023 weather.",
        "explanation": (
            "This was our biggest detective discovery. First, when we divided Production by Harvested Area to get "
            "Yield, Gorontalo in 2020 showed 110.10 tons/ha and Sulawesi Selatan showed 0.21 tons/ha—physically "
            "impossible when real Indonesian rice yields are 2.6 to 7.3 tons/ha. We proved that when the original "
            "researcher flattened wide BPS tables, Kalimantan (30 rows) and Sulawesi (36 rows) were pasted year-by-year "
            "instead of province-by-province. Un-transposing both blocks restored all 204 rows to realistic yields "
            "(2.65–7.28 t/ha). Second, every single province in 2023 had identical weather constants (Rainfall=2555, "
            "Humidity=80, Temperature=28)—erasing the 2023 El Niño drought."
        ),
        "numbers": "66/204 rows transposed (58 cells modified)  |  Raw Yield: 0.12–110.10 t/ha -> Fixed: 2.65–7.28 t/ha  |  2023 climate variance: 0.0",
        "qa": "Q: Why didn't the original paper catch 110 t/ha? — A: Because they predicted raw Production (tons) directly instead of Yield (tons/ha), so misaligned millions looked normal at a glance.",
    },
    {
        "num": 4,
        "title": "Merging BPS Yields + NASA POWER (Verified Pipeline)",
        "subtitle": "How 2,448 monthly weather rows were aligned and verified against 204 BPS rows",
        "cue": "Emphasize that we didn't merge blindly: explain daily-rate-to-monthly conversion (including leap year 2020), inner-join assertions, and physical ENSO checks.",
        "main_point": "We converted 2,448 monthly NASA POWER rows into 204 annual summaries and merged them onto our cleaned BPS yields with strict automated integrity checks.",
        "explanation": (
            "To fix the broken climate columns without mixing two incompatible weather sources, we queried the NASA "
            "POWER Agroclimatology API (community=AG) for all 34 provinces across 2018–2023. That gave us 2,448 "
            "monthly rows (34 provinces × 6 years × 12 months), which we also saved as a standalone CSV. Because NASA "
            "reports rainfall as mm/day, our script multiplies each month's rate by the exact number of days in that "
            "month (handling 29 days in February 2020) and skips NASA's summary month 13. Before saving the final "
            "merged dataset, our code runs four hard checks: (1) all 34 province names match 1-to-1 with zero typos "
            "or drops, (2) no NASA -999 missing sentinels exist, (3) the inner join produces exactly 204 rows with "
            "0 NaNs, and (4) physical ENSO cross-checks confirm 2023 El Niño dry-season rain dropped sharply vs. 2022 La Niña."
        ),
        "numbers": "2,448 monthly rows -> 204 merged rows  |  0 missing values  |  2022 La Niña dry rain: 1,332.4 mm vs. 2023 El Niño: 745.5 mm (32.73 °C)",
        "qa": "Q: How do you know the merge didn't silently drop or misalign any province? — A: fetch_climate.py asserts an exact set equality on all 34 province names, inner-joins on (Province, Year), and asserts len(merged) == 204 and 0 NaNs—if even one row failed, the script crashes immediately.",
    },
    {
        "num": 5,
        "title": "How the 6 Seasonal Features Were Engineered",
        "subtitle": "Why we summed rain, counted dry months, averaged climate, and took peak heat",
        "cue": "Use the water-drinking analogy: annual rainfall hides droughts. Walk through the 6 rows of the table showing exact mathematical operations.",
        "main_point": "Instead of blindly averaging all 12 months, we applied domain-specific operations (Sum, Count, Mean, Max) to capture monsoon timing and drought stress.",
        "explanation": (
            "Why not just average all 12 months for every column? Because different weather variables hurt rice in "
            "different ways. Think of rainfall like drinking water: 2 liters a day keeps you healthy, while 0 liters "
            "for 5 days and 10 liters on day 6 makes you sick—even though the average is the same. So we split each "
            "year's 12 months into 6 agronomically meaningful features: we SUMMED Wet-Season Rainfall (Jan–Apr + "
            "Nov–Dec) and SUMMED Dry-Season Rainfall (May–Oct); we COUNTED Dry Months (< 100 mm/month, Indonesia's "
            "standard Oldeman dry-month rule); we AVERAGED 12 monthly values for Avg_Temperature and Avg_Humidity; "
            "and we took the MAXIMUM monthly T2M_MAX during May–Oct for Max_Dry_Temp to capture peak heatwaves."
        ),
        "numbers": "6 engineered features: 2 Sums (Wet/Dry Rain), 1 Count (Dry Months <100 mm), 2 Means (Temp/Humidity), 1 Max (Dry-Season Peak Temp)",
        "qa": "Q: Why sum rainfall instead of averaging daily mm/day? — A: Seasonal totals in millimeters (mm) directly measure total water volume delivered to paddies during the wet vs. dry cropping windows and match standard Indonesian agroclimatology.",
    },
    {
        "num": 6,
        "title": "Methodology & Leakage-Free Pipeline",
        "subtitle": "Preventing data leakage while testing generalization",
        "cue": "Explain Pipeline ('don't peek at the exam'), Nested 5-Fold CV ('practice quizzes inside study material'), and the 3 splits.",
        "main_point": "All encoding and scaling sit inside a scikit-learn Pipeline tuned via Nested 5-Fold CV strictly on training splits, then tested on Random, Temporal, and Spatial exams.",
        "explanation": (
            "To keep our evaluation completely honest, we wrapped One-Hot Encoding (turning 34 province names into "
            "binary 1/0 switches) and StandardScaler (rescaling climate numbers) inside a scikit-learn Pipeline. This "
            "guarantees test-set averages never leak into training ('no peeking at the exam'). Tree hyperparameters "
            "(depth, tree count, learning rate) were tuned using Nested 5-Fold Cross-Validation inside each training "
            "split only. We evaluated three algorithms: Linear Regression ('weighted recipe'), Random Forest ('200 "
            "agronomists voting'), and Gradient Boosting ('50-person relay team correcting prior errors')."
        ),
        "numbers": "Random: 170 train / 34 test  |  Temporal: 4 expanding windows (2020–2023)  |  Spatial: 27 train / 7 unseen provinces × 3 seeds",
        "qa": "Q: Why wasn't Year included as a model feature? — A: In a climate simulator, predictions must respond to weather changes, not the calendar year number.",
    },
    {
        "num": 7,
        "title": "Validation Results Across All Schemes",
        "subtitle": "Model R² comparison on the 204-row seasonal dataset",
        "cue": "Walk through the table: LR wins Random (0.915) and Temporal (0.798), GB hits 0.682 on 2023 El Niño, and Spatial drops negative without regional priors.",
        "main_point": "Linear Regression led on Random (0.915) and Temporal (0.798); Gradient Boosting outperformed Random Forest and passed >= 0.60 on the real 2023 El Niño holdout (0.682).",
        "explanation": (
            "This table shows R² (variance explained, where 1.0 is perfect, 0.0 is guessing the average, and negative "
            "means worse than guessing the average). On Random Split, Gradient Boosting passed the proposal's 0.75 "
            "threshold at 0.769. On the 4-window Temporal Expanding CV, Gradient Boosting averaged 0.426—pulled down "
            "by early 2–3 year training windows—but once it had 5 years of history for the real 2023 El Niño test, "
            "it jumped to 0.682 (passing >= 0.60). Under Spatial Split on unseen provinces, all models scored negative "
            "with Province OHE, though replacing Province with Island_Region lifted Gradient Boosting back to +0.139."
        ),
        "numbers": "Random R²: LR 0.915, RF 0.698, GB 0.769  |  Temporal 2023 R²: LR 0.815, RF 0.677, GB 0.682  |  Spatial OHE: GB -0.172 -> Island_Region +0.139",
        "qa": "Q: What does a negative Spatial R² mean? — A: It means predicting a brand-new province with zero baseline information is less accurate than simply guessing the national average yield.",
    },
    {
        "num": 8,
        "title": "Why Did These Results Happen?",
        "subtitle": "Three core insights from our statistical diagnostics",
        "cue": "Explain the 91.2% between-province variance finding simply: geography/irrigation dominates baseline yield, while weather causes smaller year-to-year shifts.",
        "main_point": "91.2% of Indonesian rice yield differences are stable gaps between provinces (irrigation, soil), leaving 8.8% for year-to-year weather fluctuations.",
        "explanation": (
            "Why did simple Linear Regression beat complex trees? Because 91.2% of yield variation in Indonesia is "
            "between provinces—Bali averages ~6.0 t/ha while Kalimantan Barat averages ~3.0 t/ha—driven by local "
            "irrigation, soil fertility, and infrastructure. Linear Regression gives each of the 34 provinces a clean "
            "additive intercept, while decision trees fragment small 68–170 row datasets. Similarly, when testing on an "
            "unseen province, One-Hot Encoding sets all 27 province switches to zero, erasing local infrastructure "
            "knowledge. Adding coarse Island_Region priors recovered substantial spatial signal (+0.139 R²)."
        ),
        "numbers": "Between-province variance: 91.2%  |  Within-province variance: 8.8% (median SD 0.17 t/ha)  |  GB selected over RF (avg R² 0.341 vs. 0.295)",
        "qa": "Q: If Linear Regression had higher R², why deploy Gradient Boosting? — A: Our proposal focused on comparing non-linear tree ensembles for climate interactions and uncertainty intervals; Gradient Boosting won among tree models and captured the 2023 El Niño split at 0.682.",
    },
    {
        "num": 9,
        "title": "Climate Feature Importance (2023 Holdout)",
        "subtitle": "Permutation importance (30 repeats) on the held-out 2023 test set",
        "cue": "Highlight the big win of Option C: Dry_Season_Rainfall jumped from 0.54% (annual) to 44.1% (#1 climate driver).",
        "main_point": "Separating wet vs. dry seasons transformed rainfall from a dead feature (0.54%) into the #1 climate predictor (Dry_Season_Rainfall = 44.1%).",
        "explanation": (
            "How do we know which climate variables matter? We used Permutation Importance on the held-out 2023 test "
            "set: imagine shuffling just one column like a deck of cards so Aceh gets Papua's rainfall, and measuring "
            "how much R² drops. Province baseline still accounts for the largest raw drop (0.304), reflecting local "
            "agronomy. Among the 6 climate variables (normalized to 100%), Dry-Season Rainfall leads at 44.1%, "
            "followed by Average Temperature (27.8%), Humidity (15.4%), and Peak Dry-Season Temp (11.3%). Wet-season "
            "rain is only 1.4% because Indonesia's wet monsoon already supplies ample water; drought stress hits in May–Oct."
        ),
        "numbers": "Dry_Season_Rainfall: 44.1%  |  Avg_Temperature: 27.8%  |  Avg_Humidity: 15.4%  |  Max_Dry_Temp: 11.3%  |  Wet_Season_Rainfall: 1.4%",
        "qa": "Q: Why use Permutation Importance instead of default Gini Impurity? — A: Training-set Gini is biased when weather variables are correlated; test-set Permutation measures true out-of-sample predictive impact.",
    },
    {
        "num": 10,
        "title": "Interactive Streamlit MVP & Testing",
        "subtitle": "Fast, cached, automated-tested web application (app.py)",
        "cue": "Walk through the live dashboard design: 34 provinces, 6 bounded sliders, Reset button, 90% quantile intervals, Plotly charts, and 5/5 passing pytest checks.",
        "main_point": "We deployed the trained Gradient Boosting model and companion 5th/95th quantile models in a cached Streamlit dashboard verified by 5 automated AppTest checks.",
        "explanation": (
            "To make the model accessible to stakeholders, we built app.py with Streamlit and Plotly. Models are saved "
            "as frozen .joblib files and loaded once via @st.cache_resource so slider updates respond in milliseconds. "
            "Users pick any of 34 provinces, adjust 6 bounded seasonal sliders, or click 'Reset to Historical Average'. "
            "The main panel shows the predicted yield, delta vs. 2018–2023 mean, and a 90% prediction interval from "
            "companion quantile models (alpha=0.05 and 0.95). All 5 automated pytest + AppTest checks pass in 3.34s."
        ),
        "numbers": "6 bounded sliders  |  90% Quantile Prediction Interval  |  5 / 5 pytest AppTests passing (3.34 s)",
        "qa": "Q: Why didn't you add one-click El Niño preset buttons? — A: We kept the UI strictly aligned with the proposal (sliders + Reset) because shallow trees partly use dry-season rain as a proxy for Java/Bali, which can distort extreme presets.",
    },
    {
        "num": 11,
        "title": "Limitations & Key Takeaways",
        "subtitle": "Honest scientific scope and what mattered most",
        "cue": "Close honestly: acknowledge provincial coarseness, omitted irrigation/fertilizer, and that data quality + seasonal features mattered more than model complexity.",
        "main_point": "Data auditing and seasonal domain engineering mattered far more than algorithm complexity—and transparent limitations make the tool trustworthy.",
        "explanation": (
            "Every responsible AI system must state its boundaries clearly. First, our data is aggregated at the "
            "province level (1 NASA coordinate and 1 annual yield per province); district-level (kabupaten) data and "
            "planting-season yields would improve resolution. Second, non-climatic drivers—irrigation coverage, "
            "fertilizer, pests, and seed varieties—are omitted, which is why unseen-province Spatial R² is negative. "
            "Third, droughts in Indonesia often shrink Harvested Area even more than yield per surviving hectare. "
            "Overall, catching the CSV bugs, verifying the monthly-to-seasonal NASA merge, and engineering seasonal "
            "features turned a broken spreadsheet into a reproducible, scientifically honest benchmark."
        ),
        "numbers": "2,448 monthly rows -> 204 clean rows  |  0 placeholder climate rows  |  Dry_Season_Rainfall #1 (44.1%)  |  2023 Holdout R² = 0.682",
        "qa": "Q: What is the #1 upgrade for future work? — A: Moving from 34 provinces (204 rows) to ~500 kabupaten districts (~3,000+ rows) with irrigation share and satellite NDVI.",
    },
]


# =============================================================================
# BUILD PPTX (11 SLIDES)
# =============================================================================
def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1 — Title
    s1 = _new_slide(prs, 1)
    bar = s1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(2.2), Inches(0.1), Inches(2.6)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = GREEN
    bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.3), Inches(2.2), Inches(10.8), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Climate Impact on\nIndonesian Rice Yield"
    p.font.name = FONT
    p.font.size = Pt(42)
    p.font.bold = True
    p.font.color.rgb = SLATE_DARK
    p.space_after = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "Machine Learning Evaluation & Seasonal Climate Simulator (2018–2023)"
    p2.font.name = FONT
    p2.font.size = Pt(19)
    p2.font.color.rgb = SLATE_BODY
    p2.space_after = Pt(18)

    p3 = tf.add_paragraph()
    p3.text = "34 Indonesian Provinces   ·   Cleaned BPS Yields + NASA POWER Agroclimatology   ·   Streamlit MVP"
    p3.font.name = FONT
    p3.font.size = Pt(12.5)
    p3.font.bold = True
    p3.font.color.rgb = GREEN
    _set_notes(s1, SLIDES_DATA[0]["cue"])

    # Slide 2 — Problem & Objective
    s2 = _new_slide(prs, 2, kicker="01 / Context & Goal")
    _add_title(s2, SLIDES_DATA[1]["title"], SLIDES_DATA[1]["subtitle"])
    _add_bullets(
        s2,
        0.85,
        2.45,
        11.6,
        4.1,
        [
            ("Food Security Stakes:", "Rice feeds 270M+ people; El Niño droughts & erratic monsoons threaten harvests."),
            ("Literature Gap:", "Prior Indonesian ML studies rely on random splits, masking drops on unseen years or provinces."),
            ("Project Goal:", "Compare Linear Regression, Random Forest & Gradient Boosting under Random, Temporal, and Spatial splits."),
            ("Deliverable:", "Identify top climate drivers via Permutation Importance and deploy an interactive Streamlit MVP."),
        ],
    )
    _set_notes(s2, SLIDES_DATA[1]["cue"])

    # Slide 3 — Data Audit
    s3 = _new_slide(prs, 3, kicker="02 / Data Audit")
    _add_title(s3, SLIDES_DATA[2]["title"], SLIDES_DATA[2]["subtitle"])
    _add_card(
        s3,
        0.85,
        2.45,
        5.6,
        4.0,
        "1. Transposed Production (66 / 204 rows)",
        [
            "Kalimantan (30) & Sulawesi (36) pasted year-major instead of province-major.",
            "Raw yields hit impossible extremes: 0.12 to 110.10 tons/ha.",
            "Fix: Programmatically un-transposed both blocks (58 cells corrected).",
            "Result: All 204 rows restored to 2.65 – 7.28 tons/ha.",
        ],
        accent_color=RED_ACCENT,
        bg_color=CARD_BG,
    )
    _add_card(
        s3,
        6.85,
        2.45,
        5.6,
        4.0,
        "2. Fake 2023 Weather Constants (34 rows)",
        [
            "Every province in 2023 had identical values: Rain 2555, Hum 80%, Temp 28 °C.",
            "Zero climate variance across all of Indonesia.",
            "Erased the real 2023 El Niño drought signal.",
            "Invalidated the proposal's 2018–2022 -> 2023 temporal holdout.",
        ],
        accent_color=RED_ACCENT,
        bg_color=CARD_BG,
    )
    _set_notes(s3, SLIDES_DATA[2]["cue"])

    # Slide 4 — Merging BPS Yields + NASA POWER (Verified Pipeline)
    s4 = _new_slide(prs, 4, kicker="03 / Verified Data Merge")
    _add_title(s4, SLIDES_DATA[3]["title"], SLIDES_DATA[3]["subtitle"])
    _add_card(
        s4,
        0.85,
        2.45,
        5.6,
        4.0,
        "Alignment & Aggregation Pipeline",
        [
            "Fetched 2,448 monthly NASA POWER rows (34 provs × 72 mos, community=AG).",
            "Multiplied PRECTOTCORR (mm/day) by exact days_in_month (leap-year safe).",
            "Skipped NASA summary month 13; rolled 12 months up to 1 row per (Province, Year).",
            "Inner-joined onto 204 cleaned BPS rows (consistent 2018–2023 climate source).",
        ],
        accent_color=GREEN,
    )
    _add_card(
        s4,
        6.85,
        2.45,
        5.6,
        4.0,
        "Automated Integrity Checks (Not Blind)",
        [
            "Province key assertion: exact 1-to-1 match across all 34 provinces (0 typos).",
            "Missing sentinel guard: rejects any NASA -999.0 fill values.",
            "Shape & NaN assertions: len(merged) == 204 and 0 missing values.",
            "Physical ENSO check: 2023 El Niño dry rain (746 mm) < 2022 La Niña (1,332 mm).",
        ],
        accent_color=SKY_ACCENT,
    )
    _set_notes(s4, SLIDES_DATA[3]["cue"])

    # Slide 5 — How the 6 Seasonal Features Were Engineered
    s5 = _new_slide(prs, 5, kicker="04 / Feature Engineering")
    _add_title(s5, SLIDES_DATA[4]["title"], SLIDES_DATA[4]["subtitle"])

    feat_rows = [
        ["Engineered Feature", "Operation", "Exact Derivation from Monthly NASA POWER & Why"],
        ["Wet_Season_Rainfall", "Sum", "Sum of Monthly_Rainfall_mm for Jan–Apr + Nov–Dec (wet monsoon water supply)"],
        ["Dry_Season_Rainfall", "Sum", "Sum of Monthly_Rainfall_mm for May–Oct (isolates dry-season drought stress)"],
        ["Dry_Months_Count", "Count", "Count of months (0–12) with Monthly_Rainfall_mm < 100 mm (Oldeman rule)"],
        ["Avg_Temperature", "Mean", "Average of all 12 monthly T2M_C values (°C)"],
        ["Max_Dry_Temp", "Max", "Highest monthly T2M_MAX_C during May–Oct (°C, captures peak heatwaves)"],
        ["Avg_Humidity", "Mean", "Average of all 12 monthly RH2M_pct values (%)"],
    ]
    ft_shape = s5.shapes.add_table(
        len(feat_rows), 3, Inches(0.85), Inches(2.4), Inches(11.6), Inches(4.25)
    )
    ftbl = ft_shape.table
    ftbl.columns[0].width = Inches(3.0)
    ftbl.columns[1].width = Inches(1.4)
    ftbl.columns[2].width = Inches(7.2)

    for r_idx, row_vals in enumerate(feat_rows):
        for c_idx, val in enumerate(row_vals):
            cell = ftbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = GREEN
            elif r_idx % 2 == 0:
                cell.fill.fore_color.rgb = BG_LIGHT
            else:
                cell.fill.fore_color.rgb = CARD_BG

            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(12.5)
            p.alignment = PP_ALIGN.CENTER if (r_idx > 0 and c_idx == 1) else PP_ALIGN.LEFT
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_BG
            else:
                p.font.bold = c_idx in (0, 1)
                p.font.color.rgb = SKY_ACCENT if c_idx == 1 else SLATE_DARK
    _set_notes(s5, SLIDES_DATA[4]["cue"])

    # Slide 6 — Methodology
    s6 = _new_slide(prs, 6, kicker="05 / Methodology")
    _add_title(s6, SLIDES_DATA[5]["title"], SLIDES_DATA[5]["subtitle"])

    steps = [
        ("1. Pipeline", "OneHotEncoder (Province)\n+ StandardScaler\nFit on train splits only"),
        ("2. 3 Algorithms", "Linear Regression\nRandom Forest\nGradient Boosting"),
        ("3. Nested CV", "5-fold GridSearchCV\nInside training splits\n(No test-set peeking)"),
        ("4. 3 Validation Splits", "Random (170 / 34)\nTemporal (4 windows)\nSpatial (27 / 7 × 3 seeds)"),
    ]
    for idx, (st_title, st_body) in enumerate(steps):
        left = 0.85 + idx * 2.95
        slide_box = s6.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(2.55), Inches(2.7), Inches(3.75)
        )
        slide_box.fill.solid()
        slide_box.fill.fore_color.rgb = CARD_BG
        slide_box.line.color.rgb = BORDER_GRAY
        slide_box.line.width = Pt(1.0)

        top_bar = s6.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(2.55), Inches(2.7), Inches(0.07)
        )
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = GREEN
        top_bar.line.fill.background()

        tb = s6.shapes.add_textbox(
            Inches(left + 0.18), Inches(2.8), Inches(2.35), Inches(3.2)
        )
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = st_title
        p1.font.name = FONT
        p1.font.size = Pt(15.5)
        p1.font.bold = True
        p1.font.color.rgb = SLATE_DARK
        p1.space_after = Pt(14)

        for line_txt in st_body.split("\n"):
            pl = tf.add_paragraph()
            pl.text = line_txt
            pl.font.name = FONT
            pl.font.size = Pt(13)
            pl.font.color.rgb = SLATE_BODY
            pl.space_after = Pt(8)
    _set_notes(s6, SLIDES_DATA[5]["cue"])

    # Slide 7 — Validation Results Table
    s7 = _new_slide(prs, 7, kicker="06 / Validation Results")
    _add_title(s7, SLIDES_DATA[6]["title"], SLIDES_DATA[6]["subtitle"])

    rows_data = [
        ["Validation Scheme", "Linear Regression (R²)", "Random Forest (R²)", "Gradient Boosting (R²)"],
        ["Random Stratified (170 / 34)", "0.915", "0.698", "0.769  (Pass >= 0.75)"],
        ["Temporal Expanding (4 windows, mean)", "0.798 ± 0.109", "0.361 ± 0.229", "0.426 ± 0.172"],
        ["Temporal Window 4: 2023 El Niño", "0.815", "0.677", "0.682  (Pass >= 0.60)"],
        ["Spatial Split — Province OHE (3 seeds)", "-0.027 ± 0.280", "-0.173 ± 0.156", "-0.172 ± 0.034"],
        ["Spatial Ablation — Island_Region OHE", "-0.023 ± 0.128", "0.126 ± 0.280", "0.139 ± 0.240"],
    ]
    tbl_shape = s7.shapes.add_table(
        len(rows_data), 4, Inches(0.85), Inches(2.45), Inches(11.6), Inches(4.0)
    )
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(4.4)
    tbl.columns[1].width = Inches(2.3)
    tbl.columns[2].width = Inches(2.3)
    tbl.columns[3].width = Inches(2.6)

    for r_idx, row_vals in enumerate(rows_data):
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = GREEN
            elif r_idx % 2 == 0:
                cell.fill.fore_color.rgb = BG_LIGHT
            else:
                cell.fill.fore_color.rgb = CARD_BG

            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(13)
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = CARD_BG
            else:
                p.font.bold = c_idx == 0 or ("Pass" in val)
                p.font.color.rgb = GREEN if "Pass" in val else SLATE_DARK
    _set_notes(s7, SLIDES_DATA[6]["cue"])

    # Slide 8 — Key Scientific Findings
    s8 = _new_slide(prs, 8, kicker="07 / Interpretation")
    _add_title(s8, SLIDES_DATA[7]["title"], SLIDES_DATA[7]["subtitle"])
    _add_bullets(
        s8,
        0.85,
        2.45,
        11.6,
        4.1,
        [
            ("91.2% Between-Province Variance:", "Stable local baselines (irrigation, soil) dominate; weather explains smaller year-to-year shifts (8.8%)."),
            ("Why Linear Regression Beat Trees:", "34 one-hot province intercepts fit small panels (n=204) cleanly without fragmenting data."),
            ("2023 Holdout Cleared 0.60:", "With 5 full years of training data (170 rows), Gradient Boosting reached R² = 0.682 on the 2023 El Niño."),
            ("Spatial Generalization Gap:", "Unseen provinces get all-zero OHE vectors (-0.172 R²); coarse Island_Region priors recover +0.139 R²."),
        ],
    )
    _set_notes(s8, SLIDES_DATA[7]["cue"])

    # Slide 9 — Feature Importance Bars
    s9 = _new_slide(prs, 9, kicker="08 / Feature Importance")
    _add_title(s9, SLIDES_DATA[8]["title"], SLIDES_DATA[8]["subtitle"])

    bars = [
        ("Dry-Season Rainfall (May–Oct)", 0.441, True),
        ("Average Temperature", 0.278, False),
        ("Relative Humidity", 0.154, False),
        ("Peak Dry-Season Temp", 0.113, False),
        ("Wet-Season Rainfall (Nov–Apr)", 0.014, False),
        ("Dry Months (< 100 mm/mo)", 0.000, False),
    ]
    max_bar_w = 5.8
    for idx, (label, share, is_top) in enumerate(bars):
        y = 2.45 + idx * 0.68
        ltb = s9.shapes.add_textbox(Inches(0.85), Inches(y), Inches(3.8), Inches(0.45))
        lp = ltb.text_frame.paragraphs[0]
        lp.text = label
        lp.font.name = FONT
        lp.font.size = Pt(13.5)
        lp.font.bold = is_top
        lp.font.color.rgb = SLATE_DARK

        track = s9.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(4.8), Inches(y + 0.08), Inches(max_bar_w), Inches(0.3)
        )
        track.fill.solid()
        track.fill.fore_color.rgb = BAR_TRACK
        track.line.fill.background()

        if share > 0:
            fill_bar = s9.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(4.8),
                Inches(y + 0.08),
                Inches(max_bar_w * (share / 0.50)),
                Inches(0.3),
            )
            fill_bar.fill.solid()
            fill_bar.fill.fore_color.rgb = GREEN if is_top else SKY_ACCENT
            fill_bar.line.fill.background()

        vtb = s9.shapes.add_textbox(Inches(10.8), Inches(y), Inches(1.4), Inches(0.45))
        vp = vtb.text_frame.paragraphs[0]
        vp.text = f"{share * 100:.1f}%"
        vp.font.name = FONT
        vp.font.size = Pt(13.5)
        vp.font.bold = is_top
        vp.font.color.rgb = GREEN if is_top else SLATE_BODY

    ft_note = s9.shapes.add_textbox(Inches(0.85), Inches(6.52), Inches(11.6), Inches(0.35))
    fp = ft_note.text_frame.paragraphs[0]
    fp.text = "Note: Climate shares normalized to 100% (Province baseline R² drop = 0.304). Annual rainfall rose from 0.5% to 44.1% as Dry-Season Rainfall."
    fp.font.name = FONT
    fp.font.size = Pt(11)
    fp.font.color.rgb = SLATE_MUTED
    _set_notes(s9, SLIDES_DATA[8]["cue"])

    # Slide 10 — Streamlit MVP & Tests
    s10 = _new_slide(prs, 10, kicker="09 / Application")
    _add_title(s10, SLIDES_DATA[9]["title"], SLIDES_DATA[9]["subtitle"])
    _add_card(
        s10,
        0.85,
        2.45,
        5.6,
        4.0,
        "Interactive Controls (Sidebar)",
        [
            "Province selector covering all 34 Indonesian provinces.",
            "6 bounded seasonal sliders matched to observed 2018–2023 ranges.",
            "One-click 'Reset to Historical Average (2018–2023)' button.",
            "Loads frozen .joblib models once via @st.cache_resource.",
        ],
        accent_color=GREEN,
    )
    _add_card(
        s10,
        6.85,
        2.45,
        5.6,
        4.0,
        "Outputs & Verification",
        [
            "Predicted Yield (tons/ha) + delta vs. historical average.",
            "90% Prediction Interval via 5th & 95th quantile GB models.",
            "Plotly yield simulation & toggleable feature-importance charts.",
            "5 / 5 automated pytest + AppTest checks passing (3.34 s).",
        ],
        accent_color=SKY_ACCENT,
    )
    _set_notes(s10, SLIDES_DATA[9]["cue"])

    # Slide 11 — Limitations & Conclusion
    s11 = _new_slide(prs, 11, kicker="10 / Conclusion")
    _add_title(s11, SLIDES_DATA[10]["title"], SLIDES_DATA[10]["subtitle"])
    _add_bullets(
        s11,
        0.85,
        2.4,
        11.6,
        3.1,
        [
            ("Provincial Coarseness:", "1 coordinate & 1 annual yield per province; kabupaten-level data is the next leap."),
            ("Omitted Agronomic Factors:", "Irrigation, fertilizer, pests, and seed varieties are not included in the dataset."),
            ("Area vs. Yield:", "Indonesian droughts often reduce Harvested Area even more than yield per surviving hectare."),
        ],
    )
    takeaway = s11.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(5.65), Inches(11.6), Inches(0.95)
    )
    takeaway.fill.solid()
    takeaway.fill.fore_color.rgb = GREEN_SOFT
    takeaway.line.color.rgb = BORDER_GRAY
    takeaway.line.width = Pt(1.0)
    ttb = s11.shapes.add_textbox(Inches(1.1), Inches(5.82), Inches(11.1), Inches(0.65))
    tp = ttb.text_frame.paragraphs[0]
    tp.text = "Key Takeaway:  Auditing raw data & engineering seasonal features mattered far more than model complexity."
    tp.font.name = FONT
    tp.font.size = Pt(15)
    tp.font.bold = True
    tp.font.color.rgb = GREEN
    _set_notes(s11, SLIDES_DATA[10]["cue"])

    prs.save(OUT_PPTX)
    print(f"Generated {OUT_PPTX}")


# =============================================================================
# BUILD SPEAKER NOTES PDF
# =============================================================================
def build_notes_pdf() -> None:
    margin = 18 * mm
    usable_w = A4[0] - 2 * margin
    base = getSampleStyleSheet()

    st_title = ParagraphStyle(
        "NTitle", parent=base["Title"], fontName="Helvetica-Bold", fontSize=18, leading=22,
        textColor=colors.HexColor("#14532D"), alignment=0, spaceAfter=4,
    )
    st_sub = ParagraphStyle(
        "NSub", parent=base["Normal"], fontName="Helvetica", fontSize=9.8, leading=13.5,
        textColor=colors.HexColor("#334155"), spaceAfter=4,
    )
    st_slide_hdr = ParagraphStyle(
        "NSlideHdr", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=16,
        textColor=colors.HexColor("#166534"), spaceBefore=10, spaceAfter=2, keepWithNext=True,
    )
    st_lbl = ParagraphStyle(
        "NLbl", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=13,
        textColor=colors.HexColor("#0369A1"), spaceAfter=2,
    )
    st_body = ParagraphStyle(
        "NBody", parent=base["Normal"], fontName="Helvetica", fontSize=9.2, leading=13.2,
        textColor=colors.HexColor("#0F172A"), spaceAfter=4,
    )
    st_qa = ParagraphStyle(
        "NQA", parent=base["Normal"], fontName="Helvetica", fontSize=8.9, leading=12.6,
        textColor=colors.HexColor("#334155"),
    )

    def _chrome(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.5)
        canvas.line(margin, 13 * mm, A4[0] - margin, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(margin, 9 * mm, "Speaker Notes — Climate Impact on Indonesian Rice Yield (Slides 1–11)")
        canvas.drawRightString(A4[0] - margin, 9 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(OUT_PDF), pagesize=A4, leftMargin=margin, rightMargin=margin,
        topMargin=margin, bottomMargin=margin, title="Speaker Notes — Rice Yield Presentation",
    )
    story = []

    banner = Table(
        [[[
            Paragraph("Presentation Speaker Notes (Slides 1–11)", st_title),
            Paragraph(
                "Complete presenter companion for <b>Rice_Yield_Climate_Presentation.pptx</b> — includes "
                "main points, plain-English scripts, exact numbers, and follow-up Q&amp;A for every slide.",
                st_sub,
            ),
        ]]],
        colWidths=[usable_w],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F0FDF4")),
        ("BOX", (0, 0), (-1, -1), 0.9, colors.HexColor("#BBF7D0")),
        ("LINEBEFORE", (0, 0), (0, -1), 4.5, colors.HexColor("#166534")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(banner)
    story.append(Spacer(1, 6))

    for s in SLIDES_DATA:
        card_inner = [
            Paragraph(f"<b>Main Point:</b> {s['main_point']}", st_body),
            Paragraph("What to Say (Plain-English Walkthrough):", st_lbl),
            Paragraph(s["explanation"], st_body),
            Paragraph(f"<b>Key Numbers:</b> {s['numbers']}", st_body),
            Paragraph(f"<b>Likely Follow-Up Q&amp;A:</b> {s['qa']}", st_qa),
        ]
        card = Table([[card_inner]], colWidths=[usable_w])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
            ("LINEBEFORE", (0, 0), (0, -1), 3.0, colors.HexColor("#166534")),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ]))
        story.append(
            KeepTogether([
                Paragraph(f"Slide {s['num']}: {s['title']}", st_slide_hdr),
                HRFlowable(width="100%", thickness=1.0, color=colors.HexColor("#DCFCE7"), spaceAfter=4),
                card,
                Spacer(1, 5),
            ])
        )

    doc.build(story, onFirstPage=_chrome, onLaterPages=_chrome)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pptx()
    build_notes_pdf()
