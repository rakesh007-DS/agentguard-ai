import json
import joblib
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

artifact = joblib.load("models/xgboost_candidate.joblib")

model = artifact["model"]
encoder = artifact["encoder"]

root = Path("evaluation/datasets/splits_v3")

train = json.loads((root / "train.json").read_text())
validation = json.loads((root / "validation.json").read_text())
test = json.loads((root / "test.json").read_text())

development = train + validation

assert not (
    {q["family"] for q in development}
    & {q["family"] for q in test}
)

assert not (
    {q["prompt"].strip().lower() for q in development}
    & {q["prompt"].strip().lower() for q in test}
)

X_test = [q["prompt"] for q in test]
y_test = [q["difficulty"] for q in test]

predictions = encoder.inverse_transform(
    model.predict(X_test)
)

labels = ["easy", "medium", "hard"]

print("Leakage checks: PASSED")
print("Test samples:", len(test))

print("\nAccuracy:",
      round(accuracy_score(y_test, predictions) * 100, 2))

print("Macro F1:",
      round(f1_score(y_test, predictions,
                     average="macro"), 4))

print("\nClassification report:")
print(classification_report(
    y_test, predictions,
    labels=labels,
    zero_division=0
))

print("\nConfusion matrix:")
print(confusion_matrix(
    y_test, predictions,
    labels=labels
))
