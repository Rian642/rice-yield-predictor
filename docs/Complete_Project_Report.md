# Indonesian Rice Yield Predictor & Seasonal Climate Simulator
**A Complete, Novice-Friendly Start-to-Finish Project Report**

> **Who this report is for:** Anyone—even with zero Machine Learning (ML) background—who wants to understand **what** this project does, **how** it works under the hood, **every problem** we ran into along the way, **why** we made every decision, and **how** to explain it clearly to a professor or teammate.

---

## Part 1 — What This Project Is (The Big Picture)

### 1.1 Real-World Context
Rice is the staple food for over 270 million people in Indonesia. Extreme weather events—especially **El Niño droughts** (dry, hot seasons like 2019 and 2023) and **La Niña wet years** (2020–2022)—threaten harvests. Policymakers, researchers, and agricultural planners want to understand **how seasonal climate factors (rainfall, temperature, and humidity) affect rice productivity** across Indonesia's 34 provinces.

### 1.2 What We Built
We built an end-to-end **Machine Learning (ML) pipeline** and an interactive **Streamlit web dashboard** (`app.py`):
1. **Clean Agronomic Data (`src/clean_data.py`):** Audited and repaired the raw 2018–2023 provincial rice dataset (`204` rows: `34` provinces × `6` years).
2. **Real Seasonal Weather Data (`src/fetch_climate.py`):** Replaced broken/constant weather columns with real monthly satellite agroclimatology from **NASA POWER (`community=AG`)** and engineered `6` seasonal monsoon/drought features.
3. **Leakage-Free ML Training & Stress-Testing (`src/train_eval.py`):** Compared `LinearRegression`, `RandomForestRegressor`, and `GradientBoostingRegressor` across three rigorous validation schemes (Random, Temporal Expanding-Window, and Spatial), extracted Permutation & Impurity feature importance, and trained 90% quantile prediction interval models.
4. **Interactive Web App & Automated Tests (`app.py`, `tests/test_app.py`):** Deployed a fast, cached dashboard where users pick any of the 34 provinces, adjust 6 seasonal climate sliders, reset to historical averages, and inspect predicted yield with a 90% uncertainty interval and feature importance charts—verified by 5 automated `pytest` tests.

---

## Part 2 — Machine Learning From Absolute Zero

If you have never studied Machine Learning before, read this section slowly. Every concept used in our code is explained here without jargon.

### 2.1 Rows, Columns, Features (`X`), and Target (`y`)
A Machine Learning dataset is just a structured table:
- **Row:** One historical example (one province in one year). We have `204` rows (`34` provinces × `6` years).
- **Features (`X`):** The input columns the model is allowed to look at when making a prediction: `Province`, `Wet_Season_Rainfall`, `Dry_Season_Rainfall`, `Dry_Months_Count`, `Avg_Temperature`, `Max_Dry_Temp`, and `Avg_Humidity`.
- **Target (`y`):** The single output column we want the model to predict: `Yield` (tons per hectare).
- Note: `Year` is **not** given to the model as a feature. We only use `Year` to separate past years from future years during testing, so the dashboard predicts based on *climate*, not the calendar number.

Here are 3 real rows from our final dataset (`data/processed/rice_yield_2018_2023_seasonal.csv`):

| Province (`X`) | Year | Yield (`y`, t/ha) | Wet Rain (mm) | Dry Rain (mm) | Dry Mos | Avg T / Max Dry T | Avg Hum (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Jawa Barat | 2022 | **5.67** | 1,891.3 | 1,527.6 | 0 | 21.5 / 27.6 °C | 90.1 |
| Jawa Barat | 2023 | **5.75** | 1,740.8 | **527.1** | **4** | 21.8 / **30.2 °C** | 87.3 |
| Kalimantan Barat | 2023 | **3.08** | 1,911.6 | 1,343.4 | 0 | 26.7 / 32.2 °C | 90.0 |

### 2.2 Why We Predict `Yield` Instead of `Production`
In 2023, **Jawa Barat** harvested `1,580,873` hectares and produced `9,095,938` tons of rice, whereas **DKI Jakarta** harvested only `557` hectares and produced `2,803` tons. If we asked ML to predict total `Production`, it would mostly just memorize which provinces are physically large! Instead, we divide:

$$\text{Yield (tons/ha)} = \frac{\text{Production (tons)}}{\text{Harvested Area (ha)}}$$

That gives **5.75 t/ha** for Jawa Barat and **5.03 t/ha** for DKI Jakarta—putting every province on a fair productivity-per-hectare scale (`2.65 – 7.28 t/ha` across Indonesia).

### 2.3 Our Three ML Algorithms (With Everyday Analogies)
Because `Yield` is a continuous number (not a yes/no label), this task is called **Regression**. We compared three algorithms:

1. **Linear Regression — *"The Weighted Recipe"*:**
   - Assigns one fixed weight to each input and adds them up: `Yield = Base + w1*(Dry_Rain) + w2*(Avg_Temp) + ...`.
   - *Strength:* Fast, transparent, and great at giving each province its own exact baseline offset.
   - *Weakness:* Assumes straight-line effects forever; it struggles to learn curved rules like *"both severe drought and extreme flooding hurt yield."*
2. **Decision Tree & Random Forest — *"200 Agronomists Voting"*:**
   - A single **Decision Tree** is a flowchart of yes/no questions (e.g., *Is Province = Bali? → Is Dry_Season_Rainfall < 600 mm? → Predict 5.4 t/ha*).
   - One tree can easily memorize random noise, so **Random Forest** builds `100–200` independent trees on random subsets of the data and averages their votes.
3. **Gradient Boosting — *"A 50-Person Relay Team"*:**
   - Instead of building trees independently, **Gradient Boosting** builds small trees (`max_depth = 2 or 3`) *sequentially*. Tree #1 makes a rough guess; Tree #2 studies where Tree #1 was wrong and nudges the answer closer by a small step (`learning_rate = 0.05`); Tree #3 fixes Tree #2's remaining errors, and so on for 50 trees.

### 2.4 Preprocessing, Data Leakage & `Pipeline`
- **One-Hot Encoding (`OneHotEncoder`):** Computers cannot do math on province names like `"Aceh"`. If we numbered provinces `1..34`, Linear Regression would falsely think Riau (`4`) is "twice as much" as Sumatera Utara (`2`). Instead, One-Hot Encoding creates 34 binary yes/no switches (`1` for the matching province, `0` for all others).
- **StandardScaler:** `Wet_Season_Rainfall` ranges up to `3,035 mm` while `Avg_Temperature` is `~26 °C`. StandardScaler rescales every numerical column to mean `0` and standard deviation `1` so huge numbers don't drown out smaller-unit features.
- **Data Leakage & `Pipeline` (*"Don't Peek at the Exam"*):** If you compute StandardScaler averages using the *entire* 204-row table before splitting out the test set, information from the test set leaks into training—making test scores artificially optimistic. Wrapping `OneHotEncoder`, `StandardScaler`, and the model inside a `sklearn.pipeline.Pipeline` guarantees scaling and encoding are fit **only on the training rows** in every split.

### 2.5 Grading Metrics (`MAE`, `RMSE`, `R²`)
- **MAE (Mean Absolute Error):** Average miss in tons/ha (lower is better). Easy to read directly.
- **RMSE (Root Mean Squared Error):** Squares each error before averaging, then takes the square root (lower is better). Punishes large blunders more heavily than MAE.
- **R² (Coefficient of Determination):** Compares our model against a "dumb baseline" that ignores all inputs and guesses the average yield every time:
  - `R² = 1.0`: Perfect predictions.
  - `R² = 0.77`: Explains 77% of yield variation.
  - `R² = 0.0`: No better than guessing the average.
  - **Negative `R²` (e.g., `-0.17`):** Predictions are *worse* than just guessing the average.

### 2.6 Three Validation Schemes & Nested 5-Fold Cross-Validation
Most beginner tutorials only do one random split. Our project uses three distinct exams:
1. **Random Stratified Split (`170` train / `34` test):** Holds out 1 random year per province. Tests *interpolation* (filling in a missing year when the model already knows that province's other 5 years).
2. **Temporal Expanding-Window Split (4 windows):** Trains strictly on past years and tests on a future year (`2018–19 → 2020`, `2018–20 → 2021`, `2018–21 → 2022`, `2018–22 → 2023`). Tests *forecasting the future*.
3. **Spatial Split (3 seeds, `27` train / `7` test provinces):** Stratified by `Island_Region` (`Sumatra`, `Java`, `Kalimantan`, `Sulawesi`, `Other`). Tests *geographic transfer* to provinces the model has never seen.
- **Nested 5-Fold CV (`GridSearchCV`):** Tree models have dial settings (*hyperparameters* like `max_depth` and `n_estimators`). Instead of tuning them on the test set (cheating), `GridSearchCV` splits each *training* set into 5 internal practice folds, picks the best settings, and evaluates once on the untouched test set.

### 2.7 Feature Importance & 90% Prediction Intervals
- **Impurity (Gini) vs. Permutation Importance:** Training-set Gini impurity can be biased when features are correlated. **Permutation Importance** takes a trained model on the *held-out test set*, randomly shuffles one column (like shuffling a deck of cards so Aceh gets Papua's rainfall), and measures how much `R²` drops (`n_repeats=30`). Bigger drop = more important.
- **90% Prediction Intervals (Quantile Regression):** A single point prediction hides uncertainty. Alongside our main model, we trained two companion Gradient Boosting models with `loss="quantile"`: a "pessimist" (`alpha=0.05`) and an "optimist" (`alpha=0.95`), forming the 90% range `[pi_low, pi_high]`.

---

## Part 3 — Start-to-Finish Chronicle: Every Problem & Solution

### Problem 1: Corrupted `Production` Column in Kalimantan & Sulawesi (`66` of `204` rows)
- **What we found:** When we downloaded `Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv` (`204` rows, `0` missing cells) and computed `Yield = Production / Harvested Area`, we saw physically impossible numbers:
  - `Gorontalo 2020` (CSV Line 172): `48,686 ha` and `5,360,169 tons` → **`110.10 t/ha`**
  - `Sulawesi Utara 2020` (Line 148): `61,828 ha` and `5,952,616 tons` → **`96.28 t/ha`**
  - `Kalimantan Utara 2021` (Line 143): `8,881 ha` and `835,282 tons` → **`94.05 t/ha`**
  - `Sulawesi Selatan 2018` (Line 158): `1,185,484 ha` and `248,879 tons` → **`0.21 t/ha`**
  - `Kalimantan Barat 2022` (Line 120): `241,479 ha` and `45,064 tons` → **`0.19 t/ha`**
  - `Kalimantan Selatan 2020` (Line 130): `289,836 ha` and `33,574 tons` → **`0.12 t/ha`**
- **Why it happened:** BPS publishes wide tables (provinces as rows, years as columns). When the secondary CSV author flattened Kalimantan (`5×6 = 30` rows) and Sulawesi (`6×6 = 36` rows), they accidentally pasted values **year-by-year** instead of **province-by-province** (e.g., all 6 Sulawesi provinces in 2020 got Sulawesi Selatan's 2018–2023 production numbers). Because their paper predicted raw `Production`, nobody noticed.
- **Our solution (`src/clean_data.py`):** Programmatically reshaped both blocks back from `(6 years, N provinces)` to `(N provinces, 6 years)` (updating `58` misaligned rows). Every row immediately snapped into realistic Indonesian rice yields:
  - **Overall:** `0.1158 – 110.0967 t/ha` → **`2.6532 – 7.2793 t/ha`** (mean `4.5239`, SD `0.8660`)
  - **Kalimantan:** `0.1158 – 94.0527 t/ha` → **`2.7916 – 4.1087 t/ha`** (mean `3.4602`, SD `0.3718`)
  - **Sulawesi:** `0.2099 – 110.0967 t/ha` → **`3.9269 – 5.3227 t/ha`** (mean `4.6285`, SD `0.4235`)
- **Honest statistical note:** `src/clean_data.py` also checked for `±3 SD` per-province outliers and logged `0`. Mathematically, with only `n=6` years per province, the maximum possible sample z-score is $(6-1)/\sqrt{6} = 2.041$, so a `±3 SD` rule can never fire on `n=6`. Inspecting the extremes directly shows all 204 yields are plausible, with the highest being `DKI Jakarta 2018` (`7.28 t/ha` on `634 ha`, vs. `4.90–5.80 t/ha` in `2019–2023`).

### Problem 2: Identical Placeholder Climate Values in `2023` (All `34` Provinces)
- **What we found:** Every single row in `2023` had identical constants: `Rainfall = 2555`, `Humidity = 80`, `Temperature = 28` (zero variance across all of Indonesia).
- **Why it broke the proposal:** Our proposal's primary temporal test trains on `2018–2022` and tests on `2023`. Zero climate variance in `2023` made that test invalid and erased the real **2023 El Niño drought**.

### Problem 3: Annual Rainfall Totals Masked Droughts (`~0%` Importance)
- **What we found:** Even when we excluded `2023` and trained on clean `2018–2022` rows, annual `Rainfall` had **`0.54%` (Temporal)** and **`0.00%` (Random)** permutation importance.
- **Why (The Water-Drinking Analogy):** Drinking 2 liters a day keeps you healthy; drinking nothing for 5 days and 10 liters on day 6 makes you sick—even though the total is the same. A single annual rainfall sum cannot tell steady rain apart from a 5-month drought followed by a flood.
- **Our Solution — Option C (`src/fetch_climate.py`):**
  - We kept the **cleaned 34-province BPS yields (`2018–2023`)** (avoiding the 2023–2024 Papua `34 → 38` province administrative split) and replaced the climate columns across **all 6 years (`2018–2023`)** with consistent monthly agroclimatology from the **NASA POWER API (`community=AG`)**. Replacing all 6 years (not just 2023) avoids mixing BMKG station integers with NASA satellite reanalysis at the `2023` test boundary.
  - We converted `PRECTOTCORR` (`mm/day`) into monthly totals (`mm`) and engineered `6` seasonal features: `Wet_Season_Rainfall` (`Nov–Apr`), `Dry_Season_Rainfall` (`May–Oct`), `Dry_Months_Count` (months `< 100 mm`, Oldeman agroclimatic threshold), `Avg_Temperature`, `Max_Dry_Temp`, and `Avg_Humidity`.

| Year (ENSO Phase) | Mean Yield | Wet Rain (Nov–Apr) | Dry Rain (May–Oct) | Dry Mos (<100mm) | Avg / Max Dry Temp | Humidity |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 2018 (Moderate Dry) | 4.54 t/ha | 1,498.0 mm | 759.6 mm | 3.09 mos | 26.20 / 31.99 °C | 83.3% |
| 2019 (El Niño) | 4.43 t/ha | 1,351.9 mm | **621.7 mm** | **4.50 mos** | 26.46 / 32.36 °C | 81.9% |
| 2020 (La Niña) | 4.40 t/ha | 1,674.8 mm | 1,200.1 mm | 1.47 mos | 26.44 / 31.49 °C | 84.1% |
| 2021 (La Niña) | 4.59 t/ha | 1,760.3 mm | 1,186.0 mm | 1.26 mos | 26.17 / 31.38 °C | 84.7% |
| 2022 (La Niña) | 4.58 t/ha | 1,529.3 mm | **1,332.4 mm** | **0.94 mos** | 26.15 / 31.08 °C | 84.9% |
| 2023 (Strong El Niño) | 4.60 t/ha | 1,409.9 mm | **745.5 mm** | **3.09 mos** | 26.54 / **32.73 °C** | 83.3% |

### Data Merging, Feature Derivation & Automated Integrity Checks
Because NASA POWER provides **monthly** weather (`2,448` rows: `34` provinces × `6` years × `12` months, exported to `data/processed/nasa_power_monthly_2018_2023.csv`) while BPS provides **annual** yields (`204` rows), `src/fetch_climate.py` rolls up each province's 12 months into 1 row per `(Province, Year)`—using domain-specific operations rather than blindly averaging every column:

| Engineered Feature | Operation | Exact Derivation & Agronomic Reason |
| :--- | :---: | :--- |
| `Wet_Season_Rainfall` | **Sum** | Sum of `Monthly_Rainfall_mm` (`PRECTOTCORR × days_in_month`) for `Jan–Apr + Nov–Dec` (wet monsoon supply) |
| `Dry_Season_Rainfall` | **Sum** | Sum of `Monthly_Rainfall_mm` for `May–Oct` (dry-season drought stress) |
| `Dry_Months_Count` | **Count** | Number of months (`0–12`) with `< 100 mm` rain (Indonesian Oldeman dry-month rule) |
| `Avg_Temperature` | **Mean** | Average of all 12 monthly `T2M` values (°C) |
| `Max_Dry_Temp` | **Max** | Highest monthly `T2M_MAX` during `May–Oct` (°C, peak heatwave stress) |
| `Avg_Humidity` | **Mean** | Average of all 12 monthly `RH2M` values (%) |

**5 Automated Integrity Checks (Proving the Merge Wasn't Done Blindly):**
1. **Exact 34-Province Key Match:** Asserts `set(bps_provinces) == set(nasa_coords)` so zero provinces are dropped or mismatched due to spelling.
2. **Leap-Year & Summary-Row Handling:** Multiplies `PRECTOTCORR` (`mm/day`) by `calendar.monthrange(year, month)[1]` (29 days in Feb 2020) and skips NASA's annual summary key (month `13`).
3. **Missing-Value Sentinel Guard:** Rejects any NASA `-999.0` fill values immediately.
4. **1-to-1 Inner Join Verification:** Asserts `len(merged) == 204` and `0` `NaN`s after merging on `(Province, Year)`.
5. **Physical ENSO Cross-Check:** Verifies `2023` El Niño dry-season rain (`745.5 mm`) is sharply lower than `2022` La Niña (`1,332.4 mm`).

### Problem 4: Proposal vs. CSV Granularity Mismatches
- The proposal mentioned monthly interpolation (`≤ 2` months) and a `0–500 mm/month` slider, whereas the actual dataset is **annual** with `0` NaNs. We adapted the dashboard sliders to the true observed seasonal ranges (`Wet_Season_Rainfall: 200–4000 mm`, `Dry_Season_Rainfall: 20–3500 mm`, `Dry_Months_Count: 0–12`, `Avg_Temperature: 20–32 °C`, `Max_Dry_Temp: 24–40 °C`, `Avg_Humidity: 60–95%`).

### Problem 5: Validation Results & Why Linear Regression Beat Trees
Here is the full validation matrix from `artifacts/training_results.json` (`n = 204` seasonal rows):

| Validation Scheme | Linear Regression (R² / RMSE / MAE) | Random Forest (R² / RMSE / MAE) | Gradient Boosting (R² / RMSE / MAE) |
| :--- | :---: | :---: | :---: |
| **Random Stratified (170 / 34)** | **0.9152** / 0.2574 / 0.1952 | 0.6975 / 0.4861 / 0.3850 | **0.7685** / 0.4252 / 0.3371 |
| **Temporal Expanding (4 windows)** | **0.7976 ± 0.1087** / 0.3618 / 0.2695 | 0.3606 ± 0.2294 / 0.6489 / 0.5333 | 0.4257 ± 0.1718 / 0.6166 / 0.5273 |
| **Temporal Window 4 (`2018–22 → 2023`)** | 0.8149 | 0.6774 | **0.6822** |
| **Spatial Split — Province OHE (3 seeds)** | -0.0268 ± 0.2801 / 0.8745 / 0.7207 | -0.1734 ± 0.1562 / 0.9407 / 0.8054 | -0.1719 ± 0.0340 / 0.9398 / 0.7859 |
| **Spatial Ablation — `Island_Region` OHE** | -0.0228 ± 0.1284 / 0.8753 / 0.6609 | 0.1255 ± 0.2801 / 0.8036 / 0.6440 | **0.1388 ± 0.2397** / 0.7995 / 0.6395 |

- **Proposal Table 3 Scorecard (Gradient Boosting):** Random `R² = 0.7685` (**Passed** `≥ 0.75`); Temporal 4-window mean `0.4257` (**Failed** `≥ 0.60`, though the 2023 holdout with 5 training years passed at **`0.6822`**); Spatial `R² = -0.1719` (**Failed** `≥ 0.60`); Gain over LR `≥ 0.10` (**Failed**).
- **Why Linear Regression beat trees:** **91.2%** of all yield variance is *between provinces* (stable baselines from local soil, irrigation, and infrastructure), while only **8.8%** is year-to-year *within* a province. Linear Regression gives each of the 34 provinces a clean additive intercept, whereas trees fragment small `68–170` row training sets.
- **Why Spatial `R²` was negative (`-0.1719`):** Unseen provinces get all-zero OHE vectors, stripping away all geographic baseline knowledge. Replacing `Province` with `Island_Region` lifted Gradient Boosting Spatial `R²` to **`+0.1388`**.
- **Model Selection:** Between the two tree candidates, Gradient Boosting scored higher overall (`avg R² 0.3408` vs. Random Forest `0.2949`) and was retrained on all `204` rows (`learning_rate=0.05`, `max_depth=3`, `min_samples_leaf=1`, `n_estimators=50`) into `artifacts/best_model.joblib`.

### Problem 6: Removing Extra ENSO Preset Buttons for Demo Safety
We briefly added "El Niño Drought" and "La Niña Wet Year" one-click preset buttons to `app.py`, then tested what they actually predicted: because Gradient Boosting partly uses `Dry_Season_Rainfall` as a geographic proxy (Java/Bali have dry May–Oct seasons *and* high irrigated yields, whereas Kalimantan is wetter *and* lower-yielding), lowering dry-season rain via the El Niño button caused predicted yield to go **up** in `20` of `34` provinces. Rather than overcomplicating the ML architecture into a two-stage residual model, we removed those two extra buttons so `app.py` stays 100% faithful to the proposal (`Province` + 6 sliders + `"Reset to Historical Average"`).

---

## Part 4 — Feature Importance, Dashboard & Automated Tests

### 4.1 Feature Importance (`artifacts/feature_importance.json`)
| Feature | Random Split Perm `R²` Drop (Share) | Temporal 2023 Perm `R²` Drop (Share) | Temporal 2023 Impurity (Share) |
| :--- | :---: | :---: | :---: |
| **Province (Baseline)** | 0.5301 ± 0.1085 (—) | 0.3044 ± 0.0572 (—) | 0.3971 (—) |
| **Dry_Season_Rainfall** | 0.2452 ± 0.1106 (**31.00%**) | 0.2358 ± 0.0627 (**44.12%**) | 0.2128 (**35.30%**) |
| **Avg_Temperature** | 0.3141 ± 0.0889 (**39.71%**) | 0.1483 ± 0.0551 (**27.75%**) | 0.1617 (**26.81%**) |
| **Avg_Humidity** | 0.1529 ± 0.0447 (**19.33%**) | 0.0825 ± 0.0282 (**15.44%**) | 0.1371 (**22.75%**) |
| **Max_Dry_Temp** | 0.0542 ± 0.0214 (**6.85%**) | 0.0605 ± 0.0146 (**11.32%**) | 0.0749 (**12.42%**) |
| **Wet_Season_Rainfall** | 0.0109 ± 0.0122 (**1.38%**) | 0.0073 ± 0.0055 (**1.37%**) | 0.0151 (**2.50%**) |
| **Dry_Months_Count** | 0.0136 ± 0.0110 (**1.72%**) | -0.0014 ± 0.0013 (**0.00%**) | 0.0013 (**0.22%**) |

### 4.2 Dashboard (`app.py`) & Automated Tests (`tests/test_app.py`)
- `@st.cache_resource` loads `best_model.joblib`, `gb_quantile_05.joblib`, and `gb_quantile_95.joblib` once per session (`@st.cache_data` loads JSON metadata), keeping slider updates fast.
- All **5 automated `pytest` + `AppTest` checks passed in `3.34s`**: clean boot with 6 sliders, `< 500 ms` slider latency, Reset button restoring 2018–2023 means, simultaneous min/max/midpoint bounds, and rapid province switching.

---

## Part 5 — Honest Limitations, Presentation Q&A & Commands

### 5.1 Transparent Limitations
1. **Provincial Aggregation & Coordinates:** Each province uses one representative NASA POWER coordinate (e.g., Bandung for Jawa Barat at `21.6 °C` rather than coastal Pantura rice plains) and annual BPS totals.
2. **Seasonality Definition:** Hardcoding `May–Oct` as the dry season fits monsoonal Indonesia (Java/Bali/NTB/NTT), whereas 5 eastern/equatorial provinces (`Maluku`, `Maluku Utara`, `Kalimantan Timur`, `Sulawesi Barat`, `Sulawesi Tengah`) actually receive more rain in `May–Oct` than `Nov–Apr`.
3. **Omitted Non-Climatic Drivers:** Irrigation share, fertilizer, pests, and seed varieties are not in the dataset; predictions are climate-attributable estimates conditional on provincial baselines.
4. **Correlation vs. Causation & Wide Intervals:** With only 6 years, cross-province geography still influences tree splits, and quantile GB intervals are wide (`~2.3 t/ha` median width). Moreover, droughts in Indonesia often shrink **Harvested Area** even more than yield per surviving hectare.

### 5.2 Presentation Q&A Cheat Sheet
1. **Why did you modify the IEEE DataPort CSV?** *We proved Kalimantan (30 rows) and Sulawesi (36 rows) had transposed `Production` values (`0.12–110.10 t/ha`) and `2023` had constant placeholder weather (`2555/80/28`). Fixing the transposition and pulling NASA POWER monthly data made the dataset scientifically valid.*
2. **Why did Linear Regression beat Gradient Boosting?** *Because ~91% of yield variance is stable between-province baselines and we only have 6 years per province (`204` rows). Linear Regression fits per-province intercepts cleanly with 34 OHE columns, while trees fragment small datasets.*
3. **Why is Spatial `R²` negative (`-0.17`) on unseen provinces?** *Unseen provinces get all-zero OHE vectors, erasing local soil/irrigation baselines. Adding `Island_Region` lifted Gradient Boosting Spatial `R²` to `+0.14`.*
4. **Why does `Dry_Season_Rainfall` matter (`44.12%`) while annual rainfall was `0.54%`?** *Annual totals mask drought timing; splitting May–Oct dry-season rain exposes ENSO water stress.*
5. **Why did you remove the extra El Niño preset button?** *To stay aligned with the proposal and avoid the geographic-proxy artifact where lowering dry-season rain makes shallow trees confuse provinces with high-yield Java/Bali.*
6. **Can farmers use this to forecast next month's harvest?** *No—it is a provincial-level educational/exploratory MVP, not a field-level operational forecast.*

### 5.3 Reproduction Commands
```bash
cd /home/rian/rice-yield-predictor
python3 src/clean_data.py
.venv/bin/python src/fetch_climate.py
.venv/bin/python src/train_eval.py
.venv/bin/pytest -v tests/test_app.py
.venv/bin/streamlit run app.py
```
