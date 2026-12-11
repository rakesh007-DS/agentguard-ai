import json
import joblib
from pathlib import Path
from collections import Counter

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

root = Path("evaluation/datasets/splits_v3")

train = json.loads(
    (root / "train.json").read_text()
)

validation = json.loads(
    (root / "validation.json").read_text()
)

data = train + validation

X = [q["prompt"] for q in data]

encoder = LabelEncoder()
y = encoder.fit_transform(
    [q["difficulty"] for q in data]
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True
    )),
    ("classifier", XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        random_state=42,
        n_jobs=2
    ))
])

model.fit(X, y)

Path("models").mkdir(exist_ok=True)

joblib.dump({
    "model": model,
    "encoder": encoder
}, "models/xgboost_candidate.joblib")

print("Training samples:", len(X))
print("Classes:", encoder.classes_)
print("Distribution:", Counter(
    q["difficulty"] for q in data
))
print("XGBoost candidate saved successfully")
