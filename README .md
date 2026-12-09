# GlucoCare - AI-Powered Diabetes Risk Prediction

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MennatAllahNasrAhmed/Amit/blob/main/GlucoCare/notebooks/01_data_analysis_and_modeling.ipynb)

Graduation project of the **Digital Egypt Pioneers Initiative (DEPI) - Roaad Misr Digital Initiative**
(Artificial Intelligence & Data Science track).

> **Disclaimer:** GlucoCare is an **educational prototype**. It estimates risk from a **synthetic** dataset and is
> **not a medical diagnosis**. It must not replace professional medical advice, laboratory tests or clinical assessment.

---

## Overview

GlucoCare estimates an individual's diabetes risk from demographic, health, lifestyle and symptom information
using machine learning. The project covers data analysis, preprocessing, model training and comparison, a FastAPI model service, a Flask web app, monitoring and retraining, and documentation.

## Project status

| Milestone | Deliverable | Status |
|---|---|---|
| 1. Data & analysis | Analysis notebook, EDA figures, processed data | Completed: executed notebook, EDA report, figures and processed datasets saved |
| 2. Model training | Selected model, comparison table, evaluation | Completed: CV-based model selection, saved pipeline and evaluation artifacts |
| 3. API | Saved pipeline + FastAPI + tests | Implemented: `glucocare_api/` (`/predict`, `/health`, `/model/info`, `/predict/schema`) with pytest tests and a chatbot integration guide |
| 4. Web app & MLOps | Flask web app, experiment tracking, drift monitoring, retraining | Implemented: Flask app in `glucocare/web/` (Home, Risk Assessment, Dashboard, Data Exploration, Model Performance, About); MLflow tracking, drift/performance monitoring, alerts, retraining and gated promotion in `monitoring/` |
| 5. Final delivery | Report, presentation, demo video | Documentation in `docs/`, slides in `presentation/`; demo video to be added |
| Future work | Conversational chatbot, smartwatch integration | Not implemented. The API already exposes `/predict/schema` and `glucocare_api/chatbot_integration.py` describes how a chatbot should use it |

## Repository structure

```
GlucoCare/
├── README.md
├── requirements.txt               # notebook / analysis dependencies
├── .gitignore
├── data/                          # data dictionary + raw and processed CSVs
├── notebooks/
│   └── 01_data_analysis_and_modeling.ipynb
├── artifacts/                     # generated model, metrics, comparisons and figures
│   ├── diabetes_pipeline.joblib   # full pipeline + threshold + validation info
│   ├── reference_train_raw.csv    # reference distribution for drift monitoring
│   └── figures/
├── glucocare_api/                 # FastAPI model service (port 8000), models/, tests/
├── glucocare/                     # API + Flask web app run together
│   ├── api/                       #   copy of glucocare_api (see "Known cleanup")
│   └── web/                       #   Flask UI (port 5000), static assets, unit + browser tests
├── dashboard/glucocare_flask/     # standalone Flask dashboard (own copy of data and artifacts)
├── monitoring/                    # MLflow tracking, drift, performance, alerts, retraining, promotion
├── tests/                         # see tests/README.md for where each test suite lives
├── docs/                          # EDA report, model evaluation report, project documentation (PDF + Word)
└── presentation/                  # project slides (demo video link to be added)
```

> **Note on structure:** `glucocare_api/` is the source of truth for the model service: `monitoring/config.yaml`
> promotes new models into `glucocare_api/models/`. `glucocare/api/` is a copy of it kept so that `glucocare/`
> runs end to end on its own, and `dashboard/glucocare_flask/` is a self-contained dashboard with its own data and artifacts.

## Dataset

`data/raw/diabetes_risk_synthetic_dataset.csv` - **synthetic** data, 5,000 rows and 20 columns
(19 features and the target `diabetes`). See [`data/README.md`](data/README.md) for the data dictionary.

Key findings from the analysis:

- **Class imbalance:** about 79% no diabetes / 21% diabetes (20.74%), so Accuracy alone is misleading.
- **Missing values:** `glucose_mg_dl` is missing in 45.2% of rows and `hba1c_percent` in 60.1%.
  The missingness is **not related to the outcome** (chi-square p = 0.80 and 0.91; diabetes rate is about 21% in every measurement pattern).
- **Label definition:** the label is almost determined by two lab values - 96.3% of rows with glucose >= 126 mg/dL
  and 98.6% of rows with HbA1c >= 6.5 % are labelled diabetic (versus 5.7% and 4.4% below those cut-offs).
  Results on this dataset therefore **cannot be interpreted as clinical performance**.
- No duplicate rows and no impossible values; reported BMI matches weight / height^2.

## Modeling approach

- Same stratified 80/20 split (`random_state=42`) for every model.
- Baselines: Logistic Regression, Decision Tree, Random Forest, Gradient Boosting; then XGBoost (base, tuned with
  `RandomizedSearchCV`, class weighting with `scale_pos_weight`).
- Three missing-value strategies are compared by stratified 3-fold cross-validation on the training set only:
  median, median + missing indicators, native NaN.
- Model family and decision threshold chosen by cross-validation on the training set only; the hold-out test set is reserved for final reporting.
- Models are compared on **Recall, Precision, F1 and ROC-AUC** (not Accuracy alone). Selection rule: highest F1
  among models with Recall of at least 0.70.
- Preprocessing and model are saved together as one scikit-learn `Pipeline` so the API reuses exactly the same steps.

### Final results (current executed notebook, hold-out test split)

- Selected model: **XGBoost (tuned)**, selected using training-set cross-validation under the minimum recall target of 0.70.
- Missing-value strategy: **median + missing indicators** (highest mean CV F1 among the compared strategies).
- Decision threshold: **0.50**, selected using out-of-fold training probabilities.
- Test metrics: Accuracy **0.899**, Precision **0.785**, Recall **0.705**, F1 **0.743**, ROC-AUC **0.935**.
- Full comparisons: `artifacts/model_cv_comparison.csv` and `artifacts/model_comparison.csv`.

The hold-out test results are reporting only and were not used to choose the model or threshold. These metrics describe a synthetic dataset and do not establish clinical validity.
The final, reproducible numbers are written to `artifacts/model_comparison.csv`, `artifacts/model_cv_comparison.csv` and `artifacts/metrics.json` when the notebook is run.

## Getting started

```bash
git clone https://github.com/MennatAllahNasrAhmed/Amit.git
cd Amit/GlucoCare

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

jupyter notebook notebooks/01_data_analysis_and_modeling.ipynb
```

- **Locally:** run Jupyter from the repository root or open the notebook from `notebooks/`; it resolves the dataset at `data/raw/` automatically.
- **In Google Colab:** if the repository data path is unavailable, the notebook offers a CSV upload fallback.

Running the notebook creates the `artifacts/` content listed above.

### Run the web app (API + UI)

Use two terminals and a separate virtual environment. The API pins the same scikit-learn / xgboost versions the
model was saved with.

```bash
# terminal 1: prediction API (http://127.0.0.1:8000, Swagger at /docs)
cd glucocare_api
pip install -r requirements.txt
uvicorn app.main:app --port 8000

# terminal 2: web app (http://127.0.0.1:5000)
cd glucocare/web
pip install -r requirements.txt
python app.py
```

The browser talks only to the Flask app, which forwards predictions to the FastAPI service.
Details: [`glucocare/README.md`](glucocare/README.md) and [`glucocare_api/README.md`](glucocare_api/README.md).

### Monitoring and retraining

Run from the project root; see [`monitoring/README.md`](monitoring/README.md) for the full flow.

```bash
pip install -r monitoring/requirements.txt
python -m monitoring init
python -m monitoring demo-data --drift severe --rows 2500 --out monitoring/demo
python -m monitoring check --current monitoring/demo/current.csv --labels monitoring/demo/labels.csv
```

### Tests

```bash
cd glucocare_api && python -m pytest -q          # API tests (real model)
cd glucocare/web && python -m pytest -q          # Flask tests (API faked)
python -m pytest monitoring/tests -q             # monitoring tests
```

Browser end-to-end checks (Playwright) and client-side validation tests are described in `glucocare/README.md`.

## Ethics and limitations

- Synthetic data: results show a machine-learning workflow, not clinical effectiveness.
- The estimate is less reliable when neither glucose nor HbA1c is available (27% of rows); see
  `artifacts/performance_by_measurement_pattern.csv`.
- No personal health data is collected or stored; do not commit real patient data to this repository.
- Output is a risk estimate for educational purposes, never a diagnosis.

## Documentation

The full project documentation (Project Planning, Stakeholder Analysis, Database Design, UI/UX Design) is in
[`docs/GlucoCare_Documentation.pdf`](docs/GlucoCare_Documentation.pdf) (Word version also included).

## Team

| Member | Role |
|---|---|
| Menna T-Allah Nasr Ahmed | Team Leader, coordination and integration |
| Gehad Magdy Hosny | Data inspection and preprocessing |
| Mariam Ahmed Esmat | Exploratory data analysis |
| Hadeer Osama Sayed | Machine learning and evaluation |
| Shimaa Atef Mohamed | UI/UX and interface development |
| Rawan Gamal Helmey | Integration, testing and documentation |

## License

MIT - see the `LICENSE` file at the repository root.
