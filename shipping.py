"""Core data and delay-model logic (no LLM code here)."""
from functools import lru_cache
from pathlib import Path
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict

CSV = Path(__file__).parent / "data" / "Train.csv"
TARGET = "Reached.on.Time_Y.N"  # 1 = NOT on time, 0 = on time
DROP = ["ID", "late", "Gender"]  # Gender excluded (data privacy policy)

@lru_cache
def load():
    return pd.read_csv(CSV, encoding="utf-8-sig").rename(columns={TARGET: "late"})

def features():
    return pd.get_dummies(load().drop(columns=DROP))

def forest():
    return RandomForestClassifier(n_estimators=200, max_depth=6, random_state=0)

def folds():
    return StratifiedKFold(5, shuffle=True, random_state=0)

@lru_cache
def probabilities():
    """Out-of-fold probabilities: each row is scored by a model that never saw it."""
    return cross_val_predict(forest(), features(), load()["late"],
                             cv=folds(), method="predict_proba")[:, 1]

def find_row(shipment_id: int):
    d = load()
    idx = d.index[d.ID == shipment_id]
    return None if idx.empty else int(idx[0])

def risk_level(p: float) -> str:
    return "high" if p >= 0.7 else "medium" if p >= 0.4 else "low"
