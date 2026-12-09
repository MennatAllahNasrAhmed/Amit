"""Shared ML helpers: feature building + prediction (used by training and by the Flask app)."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb

BASE_DIR = Path(__file__).resolve().parents[1]
MODELS_DIR = BASE_DIR / "models"
MODEL_FILE = "glucocare_models.joblib"


class ModelIntegrityError(RuntimeError):
    """Raised when the model file is missing or does not match MANIFEST.json."""


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

SYMPTOMS = [
    "frequent_urination", "excessive_thirst", "fatigue",
    "blurred_vision", "slow_healing", "unexplained_weight_loss",
]
LABS = ["glucose_mg_dl", "hba1c_percent"]

FEATURES_NO_LABS = [
    "age", "is_male", "height_cm", "weight_kg", "bmi",
    "systolic_bp", "diastolic_bp",
    "activity_level", "smoking_current", "smoking_former",
    "family_history", "pregnancy",
] + SYMPTOMS
FEATURES_WITH_LABS = FEATURES_NO_LABS + LABS

ACTIVITY_MAP = {"Low": 0, "Moderate": 1, "High": 2}

# Arabic names shown to the user for "top factors"
FEATURE_AR = {
    "age": "السن",
    "is_male": "النوع",
    "height_cm": "الطول",
    "weight_kg": "الوزن",
    "bmi": "مؤشر كتلة الجسم (BMI)",
    "systolic_bp": "ضغط الدم الانقباضي",
    "diastolic_bp": "ضغط الدم الانبساطي",
    "activity_level": "مستوى النشاط البدني",
    "smoking_current": "التدخين الحالي",
    "smoking_former": "التدخين السابق",
    "family_history": "التاريخ العائلي للسكر",
    "pregnancy": "الحمل",
    "frequent_urination": "كثرة التبول",
    "excessive_thirst": "العطش الشديد",
    "fatigue": "التعب",
    "blurred_vision": "زغللة النظر",
    "slow_healing": "بطء التئام الجروح",
    "unexplained_weight_loss": "نزول وزن بدون سبب",
    "glucose_mg_dl": "مستوى الجلوكوز",
    "hba1c_percent": "السكر التراكمي (HbA1c)",
}


FEATURE_EN = {
    "age": "Age", "is_male": "Sex", "height_cm": "Height", "weight_kg": "Weight",
    "bmi": "Body mass index (BMI)", "systolic_bp": "Systolic blood pressure",
    "diastolic_bp": "Diastolic blood pressure", "activity_level": "Physical activity level",
    "smoking_current": "Current smoking", "smoking_former": "Past smoking",
    "family_history": "Family history of diabetes", "pregnancy": "Pregnancy",
    "frequent_urination": "Frequent urination", "excessive_thirst": "Excessive thirst",
    "fatigue": "Fatigue", "blurred_vision": "Blurred vision", "slow_healing": "Slow wound healing",
    "unexplained_weight_loss": "Unexplained weight loss", "glucose_mg_dl": "Glucose level",
    "hba1c_percent": "HbA1c (long-term blood sugar)",
}


def feature_name(key: str, lang: str = "ar") -> str:
    return (FEATURE_EN if lang == "en" else FEATURE_AR)[key]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn raw dataset columns (or a raw user record) into model features."""
    out = pd.DataFrame(index=df.index)
    out["age"] = df["age"].astype(float)
    out["is_male"] = (df["gender"] == "Male").astype(float)
    out["height_cm"] = df["height_cm"].astype(float)
    out["weight_kg"] = df["weight_kg"].astype(float)
    out["bmi"] = df["bmi"].astype(float)
    out["systolic_bp"] = df["systolic_bp"].astype(float)
    out["diastolic_bp"] = df["diastolic_bp"].astype(float)
    out["activity_level"] = df["physical_activity"].map(ACTIVITY_MAP).astype(float)
    out["smoking_current"] = (df["smoking"] == "Current").astype(float)
    out["smoking_former"] = (df["smoking"] == "Former").astype(float)
    out["family_history"] = df["family_history"].astype(float)
    out["pregnancy"] = df["pregnancy"].astype(float)
    for c in SYMPTOMS:
        out[c] = df[c].astype(float)
    for c in LABS:
        out[c] = pd.to_numeric(df[c], errors="coerce") if c in df else np.nan
    return out


class RiskModel:
    """Loads the trained artifacts and predicts a risk level for one user record."""

    def __init__(self, models_dir: Path = MODELS_DIR):
        model_path = Path(models_dir) / MODEL_FILE
        manifest_path = Path(models_dir) / "MANIFEST.json"
        if not model_path.exists() or not manifest_path.exists():
            raise ModelIntegrityError(
                f"Model files not found in {models_dir}. Run `python train_model.py` first.")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        # joblib/pickle can execute code on load, so refuse any file that does not match the manifest.
        if sha256_of(model_path) != manifest.get("sha256"):
            raise ModelIntegrityError("Model file does not match MANIFEST.json (modified or corrupted).")
        art = joblib.load(model_path)
        self.modes = art["modes"]  # {"no_labs": {...}, "with_labs": {...}}
        self.meta = json.loads((Path(models_dir) / "metrics.json").read_text(encoding="utf-8"))
        self.manifest = manifest

    @property
    def roc_auc(self) -> dict:
        return {m: self.meta[m]["roc_auc"] for m in ("no_labs", "with_labs")}

    def predict(self, record: dict) -> dict:
        has_labs = any(record.get(c) is not None for c in LABS)
        mode = "with_labs" if has_labs else "no_labs"
        m = self.modes[mode]
        cols = FEATURES_WITH_LABS if has_labs else FEATURES_NO_LABS

        row = pd.DataFrame([{k: v for k, v in record.items() if not k.startswith("_")}])
        for c in LABS:
            if c not in row:
                row[c] = np.nan
        X = build_features(row)[cols]

        prob = float(m["calibrated"].predict_proba(X)[0, 1])
        if prob < m["t_low"]:
            level = "low"
        elif prob < m["t_high"]:
            level = "medium"
        else:
            level = "high"

        contribs = m["base"].get_booster().predict(xgb.DMatrix(X), pred_contribs=True)[0][:-1]
        factors = sorted(zip(cols, contribs, strict=True), key=lambda t: t[1], reverse=True)
        skip = set(record.get("_assumed_features", []))
        top = [f for f, v in factors if v > 0.05 and f not in skip][:3]

        return {
            "mode": mode,
            "probability": round(prob, 3),
            "level": level,
            "top_factor_keys": top,
        }
