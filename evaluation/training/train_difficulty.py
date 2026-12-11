import json
import joblib
from pathlib import Path
from collections import Counter

from backend.app.ml.classifier import build_classifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.dummy import DummyClassifier

root = Path("evaluation/datasets/splits_v3")

train = json.loads(
    (root / "train.json").read_text()
)

validation = json.loads(
    (root / "validation.json").read_text()
)

X_train = [q["prompt"] for q in train]
y_train = [q["difficulty"] for q in train]

X_val = [q["prompt"] for q in validation]
y_val = [q["difficulty"] for q in validation]

print("Training samples:", len(train))
print("Validation samples:", len(validation))
print("Training classes:", Counter(y_train))
print("Validation classes:", Counter(y_val))

model = build_classifier()
model.fit(X_train, y_train)

predictions = model.predict(X_val)

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

print("\nBaseline accuracy:",
      accuracy_score(y_val, baseline.predict(X_val)))

print("Model accuracy:",
      accuracy_score(y_val, predictions))

labels = ["easy", "medium", "hard"]

print("\nClassification report:")
print(classification_report(
    y_val, predictions,
    labels=labels,
    zero_division=0
))

print("\nConfusion matrix:")
print(confusion_matrix(
    y_val, predictions,
    labels=labels
))

Path("models").mkdir(exist_ok=True)

joblib.dump(
    model,
    "models/difficulty_classifier.joblib"
)

print("\nModel saved successfully")
