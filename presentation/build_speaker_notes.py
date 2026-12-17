"""Generate Speaker_Notes.pdf synced 1-to-1 with Slides 01-25 of index.html."""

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
        "section": "02 / Chapter Cover",
        "title": "The Data Behind Our Predictions",
        "main_point": "We combined two independent real-world datasets—Indonesian government rice yields (BPS) and NASA satellite weather—into one clean 204-row panel.",
        "explanation": (
            "Use this cover slide to orient the audience: 'To see how climate affects rice, we need two things: how much "
            "rice each province grew, and what the weather was like there.' Preview both data sources before showing the "
            "actual table snapshots on the next two slides."
        ),
        "numbers": "2 independent sources | 34 provinces x 6 years (2018-2023) = 204 rows",
        "qa": (
            "Q: Why combine two separate sources instead of using one CSV? A: The raw published CSV had frozen 2023 "
            "weather constants, so pairing BPS harvests with NASA satellite weather gives clean, reliable inputs."
        ),
    },
    {
        "num": "04",
        "section": "02A / Dataset · 1 of 2",
        "title": "Source 1: Government Rice Yields (BPS)",
        "main_point": "Cleaned BPS records provide 204 province-year rice yields (Harvest / Area, 2.65-7.28 t/ha) across 34 consistent provinces from 2018 to 2023.",
        "explanation": (
            "Walk through the real BPS table snapshot on the right: each row is one province in one year, showing "
            "Harvested Area, total Production, and our target variable Yield = Harvest / Area (tons per hectare). "
            "Dividing by land area lets small Bali (6.04 t/ha) compare fairly against huge Jawa Timur (5.69 t/ha). "
            "Point to the Island Region bar chart at the bottom: Java averages 5.46 t/ha while Kalimantan averages "
            "3.46 t/ha—showing visually why 91.2% of yield differences come from location."
        ),
        "numbers": "204 rows (34 provinces x 6 years) | Yield 2.65-7.28 t/ha (avg 4.52) | 0 missing values | 91.2% location variance",
        "qa": (
            "Q: Why stop at 2023 instead of adding 2024? A: BPS split Papua from 34 into 38 provinces in 2023-2024; "
            "stopping at 2023 keeps consistent map borders."
        ),
    },
    {
        "num": "05",
        "section": "02B / Dataset · 2 of 2",
        "title": "Source 2: NASA Satellite Weather (POWER)",
        "main_point": "2,448 monthly NASA POWER agroclimatology records capture rainfall, temperature, peak heat, and humidity, aggregated into 6 seasonal features.",
        "explanation": (
            "Point to the top table on the right showing real monthly NASA records for Jawa Timur in 2023: notice how "
            "January (315 mm) and December (887 mm) are soaked by the wet monsoon, while June-September plunge to "
            "1-12 mm and 38 C during the El Nino dry season. Those 2,448 monthly rows are aggregated into 6 seasonal "
            "features and merged onto the 204 BPS rows in the bottom table with zero missing values."
        ),
        "numbers": "2,448 monthly rows (34 provinces x 72 months) | 4 raw measures -> 6 seasonal features | 0 NaNs after join",
        "qa": (
            "Q: Why use NASA satellite data instead of local weather stations? A: Ground station coverage is uneven "
            "outside Java, whereas NASA POWER provides gap-free global agro-climate grids for every province."
        ),
    },
    {
        "num": "06",
        "section": "03 / Chapter Cover",
        "title": "How Our Machine Learning System Works",
        "main_point": "We built a clean, repeatable workflow that turns raw province and weather numbers into yield predictions, and compared three models fairly.",
        "explanation": (
            "Use this chapter cover to introduce the ML Pipeline section simply: 'Now that we have clean rice yields "
            "and satellite weather, how does the computer actually learn from them?' Preview the two parts: first the "
            "4-step workflow, then the 3 models we compared."
        ),
        "numbers": "7 raw inputs -> 3 candidate models -> 1 deployed Gradient Boosting model",
        "qa": (
            "Q: Why not jump straight to the final model? A: Showing the full workflow and comparing 3 models proves "
            "our choice is evidence-based, not guesswork."
        ),
    },
    {
        "num": "07",
        "section": "03A / ML Pipeline · 1 of 2",
        "title": "The 4-Step Workflow (Beginner Guide)",
        "main_point": "A unified Pipeline encodes province names into 0s/1s and scales weather numbers on the same footing before training, preventing data leakage.",
        "explanation": (
            "Walk left-to-right across the 4 steps, then explain the 3 beginner concepts below: (1) One-Hot Encoding "
            "turns text like 'Jawa Barat' into 0s and 1s so math models can read locations; (2) StandardScaler puts "
            "rainfall (1,500 mm) and temperature (27 C) on the same scale so larger numbers don't dominate; (3) Bundling "
            "everything into a single sklearn Pipeline guarantees test data never leaks into training averages."
        ),
        "numbers": "7 raw inputs (1 categorical + 6 numeric) | OneHotEncoder + StandardScaler inside Pipeline",
        "qa": (
            "Q: Why not use deep learning (LSTM/XGBoost)? A: With n = 204 rows (170 in training), deep networks "
            "overfit heavily. A clean Pipeline with regularized Gradient Boosting is far more stable and explainable."
        ),
    },
    {
        "num": "08",
        "section": "03B / ML Pipeline · 2 of 2",
        "title": "The 3 Models We Compared & Why",
        "main_point": "We chose three complementary tabular models—Linear Regression (straight-line baseline), Random Forest (parallel bagging), and Gradient Boosting (sequential error-fixing + quantile intervals)—and skipped deep learning because n = 204 rows is too small.",
        "explanation": (
            "Walk across the three cards cleanly: (1) Linear Regression tests whether a simple straight-line sum of "
            "province baseline + weather weights is already enough, and flags collinearity—its weakness is assuming "
            "every 100 mm of rain has the exact same effect, missing drought tipping points; (2) Random Forest builds "
            "many independent decision trees and averages their votes to handle curved weather thresholds and resist "
            "outliers, though averaging softens sharp drought shocks (0.698 Random, 0.677 2023); (3) Gradient Boosting "
            "builds shallow trees sequentially so each fixes earlier errors—winning on non-linear scores (0.769 Random, "
            "0.682 2023, +0.139 Island) while supporting 5th/95th quantile loss for our 90% likely range. Highlight "
            "the bottom bar: with 204 rows (170 training), neural networks/LSTMs overfit heavily."
        ),
        "numbers": "GB: 0.769 Random / 0.682 2023 / +0.139 Island | Tuned: lr=0.05, depth=3, 50 trees | + 5th/95th quantile pair",
        "qa": (
            "Q: What is the difference between Random Forest and Gradient Boosting? A: Random Forest builds trees "
            "independently in parallel; Gradient Boosting builds them sequentially so each new tree corrects past errors."
        ),
    },
    {
        "num": "09",
        "section": "04 / Chapter Cover",
        "title": "Before Training: Auditing the Raw Data",
        "main_point": "Before feeding data into any ML model, we audited the raw CSV and uncovered three severe defects that would have ruined every prediction.",
        "explanation": (
            "Use this clean chapter slide as a brief transition pause. Tell the audience: 'Before we show any model "
            "results, we want to show the detective work we did on the raw spreadsheet—because we found three hidden "
            "bugs that would have fooled any algorithm.' Preview the three bugs briefly before advancing to the actual CSV snapshots."
        ),
        "numbers": "3 major raw-data defects | 204 total rows audited",
        "qa": (
            "Q: Why spend so much time on data cleaning? A: Because clean inputs matter more than model complexity—even "
            "the best ML model learns garbage if the spreadsheet is scrambled."
        ),
    },
    {
        "num": "10",
        "section": "04A / EDA — Bug 1 of 3",
        "title": "Bug 1: Scrambled Harvest Rows",
        "main_point": "66 rows in Kalimantan and Sulawesi were pasted sideways in the raw CSV, creating impossible yields up to 110.10 t/ha until we un-transposed them back to province order.",
        "explanation": (
            "Point directly to the raw CSV snapshot on the right. Look at Line 172 (Gorontalo 2020: 110.10 t/ha), "
            "Line 148 (Sulawesi Utara 2020: 96.28 t/ha), and Line 130 (Kalimantan Selatan 2020: 0.12 t/ha). Normal "
            "Indonesian rice yields sit between 2.5 and 7.5 t/ha. What happened is that Kalimantan (5x6 = 30 rows) "
            "and Sulawesi (6x6 = 36 rows) had their Production column pasted year-major instead of province-major. "
            "Un-transposing those two regional blocks fixed 58 values and brought every single province back inside "
            "2.65-7.28 t/ha, as shown in the Before vs. After chart at the bottom."
        ),
        "numbers": "66 block rows audited (58 modified) | Raw: 0.12-110.10 t/ha -> Fixed: 2.65-7.28 t/ha (Kalimantan 2.79-4.11, Sulawesi 3.93-5.32)",
        "qa": (
            "Q: Why not just delete those 66 rows? A: Deleting Kalimantan and Sulawesi would wipe out 2 entire major "
            "island regions (32% of the dataset) and bias the model toward Java."
        ),
    },
    {
        "num": "11",
        "section": "04B / EDA — Bug 2 of 3",
        "title": "Bug 2: Copy-Pasted 2023 Weather",
        "main_point": "All 34 provinces in 2023 shared identical fake climate numbers (2,555 mm rain, 80% humidity, 28 C), so we replaced all 6 years with NASA POWER satellite weather.",
        "explanation": (
            "Point to the 2023 spreadsheet snapshot on the right: Aceh, Bengkulu, Jawa Barat, Bali, Kalimantan Selatan, "
            "and Papua—from Sumatra to Papua—all read 2,555 mm, 80%, and 28 C (zero variance across all 34 provinces). "
            "If we only patched 2023 with NASA data while leaving 2018-2022 on local BMKG numbers, the model would see "
            "an artificial source-shift jump in 2023. Replacing all 6 years (2018-2023) with NASA POWER monthly data "
            "keeps one consistent scale and restores the real 2023 El Nino provincial spread shown in green."
        ),
        "numbers": "34 / 34 frozen 2023 rows (2,555 mm / 80% / 28 C, variance = 0.0) | Replaced 2018-2023 with 2,448 monthly NASA rows",
        "qa": (
            "Q: Why did the original dataset have those constants? A: In published student/benchmark CSVs, missing final-year "
            "weather is often forward-filled or filled with a single national constant placeholder."
        ),
    },
    {
        "num": "12",
        "section": "04C / EDA — Bug 3 of 3",
        "title": "Bug 3: Yearly Totals Hid Droughts",
        "main_point": "Adding 12 months of rainfall into one yearly number washed out dry-season droughts (0.54% importance), whereas splitting Wet vs. Dry seasons lifted Dry-Season Rain to #1 (44.1%).",
        "explanation": (
            "Point to the monthly NASA POWER chart on the right comparing 2022 (wet La Nina, blue) vs. 2023 (El Nino "
            "drought, red). During the May-October dry season, average rainfall dropped 44% from 1,332 mm down to 746 mm, "
            "with three straight months (Aug-Oct) falling below the 100 mm/mo Oldeman drought threshold. When all 12 "
            "months were summed into a single annual number, wet months hid that drought, leaving annual rain at 0.54% "
            "importance. Splitting Wet vs. Dry seasons turned Dry-Season Rain into the #1 weather driver at 44.1%."
        ),
        "numbers": "2022 dry rain: 1,332 mm vs 2023 El Nino: 746 mm (-44%) | Annual rain importance: 0.54% -> Dry-Season Rain: 44.1%",
        "qa": (
            "Q: Why use 100 mm/mo as the dry-month threshold? A: That is the classic Oldeman agro-climatic threshold "
            "for Indonesian paddy rice—below 100 mm/mo, rainfall cannot meet rice evapotranspiration."
        ),
    },
    {
        "num": "13",
        "section": "04D / Feature Engineering",
        "title": "6 Seasonal Features & 5 Data Checks",
        "main_point": "We aggregated 2,448 monthly NASA rows into 6 monsoon-aligned features and enforced 5 automated integrity checks to prove the merge fits without silent bugs.",
        "explanation": (
            "Point to the top formula slice on the left comparing Jawa Timur 2022 vs. 2023 side-by-side: Dry_Season_Rainfall "
            "= SUM(May-Oct) drops from 853 mm (3 dry months) to 131 mm (7 dry months), while Max_Dry_Temp spikes from "
            "36.4 C to 39.1 C. Walk down the 6-feature dictionary below it (Wet_Season_Rainfall, Dry_Season_Rainfall, "
            "Dry_Months_Count < 100 mm Oldeman rule, Avg_Temperature, Max_Dry_Temp, Avg_Humidity). On the right, walk "
            "through the 5 automated checks in fetch_climate.py: exact 34-province key equality, leap-year-safe "
            "PRECTOTCORR x days_in_month (skipping NASA's month 13 summary), -999.0 fill-value guard, len(merged) == 204 "
            "with 0 NaNs, and the ENSO sanity check (2022 La Nina 1,332.4 mm vs. 2023 El Nino 745.5 mm)."
        ),
        "numbers": "6 seasonal features | 5 integrity checks | 2022 La Nina: 1,332.4 mm (0.94 dry mos) vs 2023 El Nino: 745.5 mm (3.09 dry mos, 32.73 C)",
        "qa": (
            "Q: Why use May-Oct for the dry season across all of Indonesia? A: It captures Indonesia's dominant Java/Bali/Nusa "
            "Tenggara monsoon cycle uniformly; region-specific monsoon calendars are a clear next development."
        ),
    },
    {
        "num": "14",
        "section": "04E / Final Merged Dataset",
        "title": "The Complete Model-Ready CSV",
        "main_point": "Every model trains on one clean 204-row x 13-column CSV combining cleaned BPS rice yields with 6 NASA POWER seasonal climate features and zero missing values.",
        "explanation": (
            "Walk left-to-right across the three color-coded column groups in the table: Keys (Province, Island_Region, "
            "Year), Green BPS columns (cleaned Harvested_Area, Production, and target Yield in t/ha), and Blue NASA "
            "POWER columns (Wet_Season_Rainfall, Dry_Season_Rainfall, Dry_Months_Count, Avg_Temperature, Max_Dry_Temp, "
            "Avg_Humidity, plus Annual_Rainfall for reference). Point out Jawa Timur 2022 vs. 2023 side-by-side: "
            "dry-season rainfall plunged from 853 mm (3 dry months) to 131 mm (7 dry months, 39.1 C peak), and note "
            "that Kalimantan Selatan (3.94 t/ha) and Sulawesi Selatan (5.08 t/ha) are now clean after fixing Bug 1."
        ),
        "numbers": "204 rows x 13 cols | 0 NaNs | 7 model inputs (Province + 6 NASA seasonal) -> Target: Yield | Jawa Timur dry rain: 853 mm (2022) -> 131 mm (2023)",
        "qa": (
            "Q: Are Harvested_Area, Production, or Annual_Rainfall fed into the model? A: No—Production and "
            "Harvested_Area define the target Yield (using them as inputs would leak the answer), and Annual_Rainfall "
            "is kept for reference while Wet + Dry rain capture seasonality cleanly."
        ),
    },
    {
        "num": "15",
        "section": "05 / Chapter Cover",
        "title": "How We Trained & Tested the Models",
        "main_point": "We used strict no-peeking training and three increasingly harder tests—Random Split, Future-Year Test, and Unseen-Province Test—to measure real-world accuracy.",
        "explanation": (
            "Pause here to set up the Testing section in plain English: 'In machine learning, a high score on an easy "
            "test can trick you into thinking a model is ready for the real world. Over the next four slides, we walk "
            "through how we tuned our model fairly without peeking, followed by three progressively harder tests.'"
        ),
        "numbers": "5-fold inner CV | 3 validation schemes (Random, Temporal, Spatial)",
        "qa": (
            "Q: Why use three separate tests instead of one? A: Each test asks a different real-world question: known "
            "provinces (Random), future droughts (Temporal), and brand-new locations (Spatial)."
        ),
    },
    {
        "num": "16",
        "section": "05A / Training Protocol",
        "title": "What Is 5-Fold Training? (Fair Tuning)",
        "main_point": "5-Fold Cross-Validation splits training data into 5 equal parts, practicing 5 times (4 parts learn, 1 part checks) while keeping the final test locked away.",
        "explanation": (
            "Start with the plain-English definition at the top: 5-Fold Cross-Validation cuts our training data into "
            "5 equal slices ('folds'). The model runs 5 practice rounds—each round learns from 4 slices and tests "
            "itself on the 1 leftover slice—then averages all 5 scores. Point to the diagram on the left: the Final Test "
            "stays locked in a drawer during all 5 rounds (just like practice quizzes before a real exam), preventing "
            "data leakage. With only 204 rows, 5-fold practice chose shallow, steady Gradient Boosting settings (lr = 0.05, "
            "max_depth = 3, 50 trees) plus 5th and 95th percentile models for uncertainty ranges."
        ),
        "numbers": "5-fold GridSearchCV | lr = 0.05 | max_depth = 3 | 50 trees | 5th & 95th quantile pair",
        "qa": (
            "Q: What happens if you scale the whole dataset before splitting? A: That causes data leakage—test-set means "
            "and ranges leak into training and artificially inflate R^2."
        ),
    },
    {
        "num": "17",
        "section": "05B / Validation · 1 of 3",
        "title": "Test 1: Random Split (The Easy Check)",
        "main_point": "Random Split hides 1 random year per province (170 train / 34 test); models score high mainly by remembering each province's usual harvest.",
        "explanation": (
            "Point to the 6-year grid on the left: every province stays in training with 5 years, while 1 random year is "
            "hidden for testing. This checks whether the model can fill in a missing year for a province it already knows. "
            "Both Gradient Boosting (0.769 R^2) and Linear Regression (0.915 R^2) score high—but mostly because 91.2% of "
            "yield differences come from location baselines, which is why we cannot stop at this easy test."
        ),
        "numbers": "170 Train / 34 Test (5 train, 1 test per province) | GB R^2 = 0.769 | LR R^2 = 0.915 | 91.2% location variance",
        "qa": (
            "Q: Why do many papers only report Random Split? A: Because it is easy to implement and yields impressive-looking "
            "R^2 numbers, even when the model has barely learned climate sensitivity."
        ),
    },
    {
        "num": "18",
        "section": "05C / Validation · 2 of 3",
        "title": "Test 2: Future-Year Test (Predicting Tomorrow)",
        "main_point": "Expanding time windows train only on past years to predict the unseen next year, achieving 0.682 R^2 on the harsh 2023 El Nino drought.",
        "explanation": (
            "Point to the 4 expanding windows on the left: Window 1 trains on 2018-2019 to predict 2020, all the way up "
            "to Window 4, which trains on 2018-2022 and predicts the unseen 2023 El Nino drought. In real life, farmers "
            "and governments never have next year's data ahead of time. Gradient Boosting passes our >= 0.60 target "
            "on 2023 with 0.682 R^2 (RMSE 0.447 t/ha)."
        ),
        "numbers": "4 Expanding Windows (2020-2023) | Window 4 (2023 El Nino): GB R^2 = 0.682 (RMSE 0.447) | 4-Win Avg: GB 0.426",
        "qa": (
            "Q: Why is the 4-window average (0.426) lower than Window 4 (0.682)? A: Early windows like 2020 only had 2 "
            "years of training data (68 rows), whereas 2023 had 5 full years (170 rows) including both wet and dry extremes."
        ),
    },
    {
        "num": "19",
        "section": "05D / Validation · 3 of 3",
        "title": "Test 3: Unseen-Province Test (New Regions)",
        "main_point": "Hiding 7 entire provinces exposes the limit of weather-only prediction (-0.172 R^2), while grouping by Island Region recovers +0.31 R^2 (+0.139).",
        "explanation": (
            "Point to the 34-province grid on the left: 27 provinces are known during training and 7 are completely hidden. "
            "When using raw province names, the model has never seen those 7 provinces' baselines (3.4 t/ha in Kalimantan "
            "vs. 5.7 t/ha in Java), so R^2 drops to -0.172. Replacing province names with broader Island Regions "
            "(Java, Sumatra, etc.) lifts Spatial GB to +0.139—a +0.31 R^2 gain proving regional context helps."
        ),
        "numbers": "27 Known / 7 Hidden provinces (3 seeds) | Province OHE: -0.172 R^2 -> Island_Region: +0.139 R^2 (+0.31 gain)",
        "qa": (
            "Q: What would make Unseen-Province R^2 much higher? A: Adding soil quality, irrigation coverage, and "
            "fertilizer data so the model doesn't need a province's name to know its baseline productivity."
        ),
    },
    {
        "num": "20",
        "section": "06 / Chapter Cover",
        "title": "How Accurate Is It & What Drives Yield?",
        "main_point": "We graded all three models across five validation tests and measured which weather factor mattered most during the 2023 drought.",
        "explanation": (
            "Use this chapter cover to frame the Evaluation section in two clear questions: (1) How accurate are the "
            "models across easy and hard tests? and (2) Which weather factor actually drives rice yield changes?"
        ),
        "numbers": "5 validation benchmarks | 6 seasonal weather drivers ranked",
        "qa": (
            "Q: What metric do you use to grade accuracy? A: R^2 (explained variance) alongside RMSE and MAE in tons/ha."
        ),
    },
    {
        "num": "21",
        "section": "06A / Evaluation · 1 of 2",
        "title": "Model Accuracy Scores (Everything Explained)",
        "main_point": "Gradient Boosting passes both Random (0.769) and 2023 El Nino Future (0.682) benchmarks, while Unseen-Province tests expose the 91.2% location ceiling.",
        "explanation": (
            "Point to the R^2 Score Guide at the top first so everyone knows 1.0 = perfect, 0.0 = average guess, and "
            "< 0 = worse than guessing the average. Then walk down the 5 rows: Random Split (0.769 GB) passes easily "
            "because models remember known provinces; Future-Year Avg (0.426) is pulled down by early windows with only "
            "2 training years; 2023 El Nino Future Test passes at 0.682 GB (RMSE 0.45 t/ha); Unseen Provinces (Names) "
            "drops to -0.172 because weather alone doesn't know local soil or irrigation; and grouping by Island Region "
            "recovers +0.31 R^2 (+0.139)."
        ),
        "numbers": "Random GB 0.769 | 2023 El Nino GB 0.682 (RMSE 0.447) | Spatial OHE -0.172 -> Island_Region +0.139",
        "qa": (
            "Q: Why is Linear Regression higher than Gradient Boosting on known provinces (0.915 vs 0.769)? A: Because "
            "91.2% of variance is fixed province baselines, which linear intercepts fit cleanly. GB excels at non-linear drought shifts and quantile intervals."
        ),
    },
    {
        "num": "22",
        "section": "06B / Evaluation · 2 of 2",
        "title": "Which Weather Factor Matters Most?",
        "main_point": "Permutation importance on the 2023 El Nino test proves Dry-Season Rain is the #1 weather driver at 44.1%, followed by Average Temperature (27.8%) and Humidity (15.4%).",
        "explanation": (
            "Explain how we measured importance first: we scrambled one weather column at a time on the 2023 test and "
            "measured how much accuracy dropped—bigger drop means that factor matters more. Point to the pixel-stack "
            "chart on the right: Dry-Season Rain drives 44.1% of climate impact, Average Temperature (27.8%) + Peak "
            "Dry Heat (11.3%) combine for 39.1% heat stress, and Wet-Season Rain is only 1.4% because wet months "
            "already bring plenty of water."
        ),
        "numbers": "Dry-Season Rain 44.12% (Gini 35.30%) | Avg Temp 27.75% | Humidity 15.44% | Peak Heat 11.32% | Wet Rain 1.37%",
        "qa": (
            "Q: Why did Dry Months Count score 0.0%? A: Because Dry-Season Rainfall (mm) already captures drought "
            "severity continuously without throwing away information at a hard 100 mm cutoff."
        ),
    },
    {
        "num": "23",
        "section": "07 / Deployment",
        "title": "Live Interactive Web App (Streamlit)",
        "main_point": "The frozen Gradient Boosting and quantile models power an interactive Streamlit dashboard verified by 5 automated pytest AppTests.",
        "explanation": (
            "Explain simply what the live web app does without getting bogged down in code: users pick any of the "
            "34 Indonesian provinces, drag 6 bounded rainfall, temperature, and humidity sliders (or reset to typical "
            "2018-2023 weather in one click), and immediately see predicted rice yield, a 90% likely range, and which "
            "weather factor matters most. Invite the professor and classmates to scan the large QR code on the right "
            "with their phones—or click 'Open Live Dashboard' on the bottom left to run the live Streamlit Community "
            "Cloud app directly."
        ),
        "numbers": "34 provinces | 6 bounded sliders | 90% prediction interval | @st.cache_resource | 5/5 pytest AppTests passing (4.67 s)",
        "qa": (
            "Q: What happens if a user drags rainfall sliders to extreme values? A: Sliders are clamped to observed historical "
            "bounds so tree-based models remain inside supported climate ranges, and the 90% interval widens to reflect uncertainty."
        ),
    },
    {
        "num": "24",
        "section": "08 / Reflection",
        "title": "Reflection",
        "main_point": "Quality data & data engineering has as much, if not more, of an impact on the final result than the algorithm.",
        "explanation": (
            "Pause and let this single takeaway land cleanly. Throughout this project, swapping algorithms barely moved "
            "the needle compared to fixing 66 scrambled harvest rows, replacing frozen 2023 weather constants, and "
            "engineering seasonal monsoon features (which lifted dry-season rainfall from 0.54% to 44.1% importance)."
        ),
        "numbers": "66 scrambled rows fixed | 34 frozen 2023 rows replaced | Dry rain 0.54% -> 44.1%",
        "qa": (
            "Q: What will you carry forward to future projects? A: Always audit raw data and build domain-grounded "
            "features before tuning complex algorithms."
        ),
    },
    {
        "num": "25",
        "section": "09 / Reflection — Further Developments",
        "title": "Where This Project Goes Next",
        "main_point": "Moving from 204 provincial rows to district-level, planting-season, and agronomic data is the clearest path from student MVP to an operational forecasting tool.",
        "explanation": (
            "Conclude with four concrete, realistic next steps: (1) Kabupaten-level resolution—expanding from 34 provinces "
            "(204 rows) to ~500 districts (~3,000+ rows) to break the small-sample ceiling; (2) Modeling planting seasons "
            "and Harvested_Area, since Indonesian droughts often shrink harvested hectares even more than yield per "
            "surviving hectare; (3) Adding irrigation coverage, soil properties, fertilizer, and satellite NDVI; and "
            "(4) Region-aware monsoon windows paired with two-stage residual modeling (predicting province baseline "
            "separately from year-to-year climate anomalies). Point out the scannable QR code on the left (and "
            "'Open Live Simulator' link) so the professor and classmates can open the live dashboard on their phones during Q&A."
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
            "Speaker Notes -- Climate Impact on Indonesian Rice Yield (Slides 01-25)",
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
                    Paragraph("Presentation Speaker Notes (Slides 01-25)", st_title),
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
