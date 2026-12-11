import json
from pathlib import Path
from collections import Counter

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier
)
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_validate
)
from sklearn.metrics import make_scorer, recall_score, f1_score
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

ROOT = Path("evaluation/datasets/splits_v3")

train = json.loads((ROOT / "train.json").read_text())
validation = json.loads(
    (ROOT / "validation.json").read_text()
)

data = train + validation

X = [q["prompt"] for q in data]
groups = [q["family"] for q in data]

encoder = LabelEncoder()
y = encoder.fit_transform(
    [q["difficulty"] for q in data]
)

hard_label = encoder.transform(["hard"])[0]

models = {
    "Dummy": DummyClassifier(
        strategy="most_frequent"
    ),
    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),
    "SVM": SVC(
        kernel="linear",
        class_weight="balanced",
        random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42
    ),
    "Extra Trees": ExtraTreesClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42
    ),
    "XGBoost": XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        random_state=42,
        n_jobs=2
    )
}

cv = StratifiedGroupKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

splits = list(cv.split(X, y, groups))

for i, (tr, va) in enumerate(splits, 1):
    assert not (
        set(groups[j] for j in tr)
        & set(groups[j] for j in va)
    )
    print("Fold", i, "train:", Counter(y[tr]),
          "validation:", Counter(y[va]))

    if len(set(y[tr])) != len(encoder.classes_):
        raise ValueError("Training fold lacks a class")

scoring = {
    "accuracy": "accuracy",
    "f1_macro": make_scorer(
        f1_score,
        average="macro",
        labels=list(range(len(encoder.classes_))),
        zero_division=0
    ),
    "hard_recall": make_scorer(
        recall_score,
        labels=[hard_label],
        average="macro",
        zero_division=0
    )
}

results = []

print("\nDevelopment samples:", len(X))
print("Classes:", encoder.classes_)
print("Unique families:", len(set(groups)))

for name, classifier in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True
        )),
        ("classifier", classifier)
    ])

    scores = cross_validate(
        pipeline,
        X,
        y,
        cv=splits,
        scoring=scoring,
        error_score="raise"
    )

    result = {
        "model": name,
        "accuracy": float(
            scores["test_accuracy"].mean()
        ),
        "f1_macro": float(
            scores["test_f1_macro"].mean()
        ),
        "hard_recall": float(
            scores["test_hard_recall"].mean()
        )
    }

    results.append(result)

    print("\n", name)
    print("Accuracy:", round(result["accuracy"] * 100, 2))
    print("Macro F1:", round(result["f1_macro"], 4))
    print("Hard recall:", round(result["hard_recall"] * 100, 2))

results.sort(
    key=lambda r: (r["f1_macro"], r["hard_recall"]),
    reverse=True
)

print("\nMODEL RANKING")

for i, result in enumerate(results, 1):
    print(i, result)

print("\nBest candidate:", results[0]["model"])
