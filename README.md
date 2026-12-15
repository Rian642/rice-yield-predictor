# Indonesian Rice Yield Predictor & Seasonal Climate Simulator

A reproducible Machine Learning pipeline and Streamlit MVP dashboard for analyzing the impact of seasonal climate factors on provincial rice yields (`tons/ha`) across all 34 Indonesian provinces (`2018–2023`).

## Data Sources
- **Agronomic Data (`2018–2023`):** Cleaned provincial rice production and harvested area derived from BPS Statistics Indonesia via Erlin et al. (2024), IEEE DataPort (`Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv`), after correcting a 66-row year-major transposition in Kalimantan and Sulawesi.
- **Climate Data (`2018–2023`):** Monthly agroclimatology (`PRECTOTCORR`, `T2M`, `T2M_MAX`, `RH2M`) fetched from the **NASA POWER API (`community=AG`)** and aggregated into 6 seasonal features (`Wet_Season_Rainfall`, `Dry_Season_Rainfall`, `Dry_Months_Count`, `Avg_Temperature`, `Max_Dry_Temp`, `Avg_Humidity`).

## Project Structure
```text
rice-yield-predictor/
├── data/
│   ├── raw/                  # Original Erlin CSV & cached NASA POWER JSON
│   └── processed/            # Cleaned, monthly NASA (2,448 rows) & seasonal CSVs (204 rows)
├── src/
│   ├── clean_data.py         # Un-transposes Kalimantan/Sulawesi & audits yields
│   ├── fetch_climate.py      # Fetches NASA POWER monthly data & builds seasonal features
│   ├── config.py             # Paths, seeds, feature lists, CV grids, thresholds
│   ├── splits.py             # Random, Temporal Expanding-Window, and Spatial splitters
│   └── train_eval.py         # Nested 5-fold CV training, evaluation, importance & artifacts
├── artifacts/                # Serialized models (.joblib), metrics, and province stats
├── presentation/             # Minimalist 11-slide PPTX deck & Speaker_Notes.pdf
├── tests/
│   └── test_app.py           # Automated Streamlit AppTest suite
├── docs/
│   ├── Complete_Project_Report.md
│   ├── Complete_Project_Report.pdf
│   ├── Dataset_Audit_Evidence.pdf
│   └── Project_Walkthrough_From_Zero.pdf
├── app.py                    # Streamlit MVP dashboard
└── requirements.txt
```

## Setup & Reproduction
```bash
# 1. Create virtual environment & install dependencies
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Clean raw agronomic data & fetch NASA POWER seasonal climate
python3 src/clean_data.py
.venv/bin/python src/fetch_climate.py

# 3. Train, tune, and evaluate all models (Random, Temporal, Spatial)
.venv/bin/python src/train_eval.py

# 4. Run automated dashboard tests
.venv/bin/pytest -v tests/test_app.py

# 5. Launch the Streamlit dashboard
.venv/bin/streamlit run app.py
```

## Documentation
- **Complete Start-to-Finish Report (Novice-Friendly):** [docs/Complete_Project_Report.pdf](docs/Complete_Project_Report.pdf) & [docs/Complete_Project_Report.md](docs/Complete_Project_Report.md)
- **ML Theory Reference (From Scratch, 11 Chapters):** [docs/ML_Theory_Reference.pdf](docs/ML_Theory_Reference.pdf) & [docs/ML_Theory_Reference.md](docs/ML_Theory_Reference.md)
- **Dataset Audit & Evidence Brief:** [docs/Dataset_Audit_Evidence.pdf](docs/Dataset_Audit_Evidence.pdf)
