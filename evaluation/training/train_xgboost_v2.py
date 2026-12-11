import json
import joblib
from pathlib import Path

from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_validate
)
from sklearn.metrics import make_scorer, recall_score
from xgboost import XGBClassifier

from backend.app.ml.features import PromptFeatures

root = Path("evaluation/datasets/splits_v3")

data = (
    json.loads((root / "train.json").read_text())
    + json.loads((root / "validation.json").read_text())
)

X = [q["prompt"] for q in data]
groups = [q["family"] for q in data]

encoder = LabelEncoder()
y = encoder.fit_transform(
    [q["difficulty"] for q in data]
)

model = Pipeline([
    ("features", FeatureUnion([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True
        )),
        ("structural", PromptFeatures())
    ])),
    ("classifier", XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        random_state=42,
        n_jobs=2
    ))
])

cv = StratifiedGroupKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

hard_label = encoder.transform(["hard"])[0]

scores = cross_validate(
    model,
    X,
    y,
    groups=groups,
    cv=cv,
    scoring={
        "accuracy": "accuracy",
        "f1": "f1_macro",
        "hard_recall": make_scorer(
            recall_score,
            labels=[hard_label],
            average="macro",
            zero_division=0
        )
    },
    error_score="raise"
)

print("Training samples:", len(X))
print("CV Accuracy:",
      round(scores["test_accuracy"].mean() * 100, 2))
print("CV Macro F1:",
      round(scores["test_f1"].mean(), 4))
print("CV Hard Recall:",
      round(scores["test_hard_recall"].mean() * 100, 2))

model.fit(X, y)

Path("models").mkdir(exist_ok=True)

joblib.dump({
    "model": model,
    "encoder": encoder
}, "models/xgboost_v2.joblib")

print("Improved XGBoost candidate saved")
