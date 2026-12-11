import json
import joblib
from pathlib import Path
from collections import Counter

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

model = joblib.load(
    "models/difficulty_classifier.joblib"
)

test = json.loads(
    Path(
        "evaluation/datasets/splits_v3/test.json"
    ).read_text()
)

X_test = [q["prompt"] for q in test]
y_test = [q["difficulty"] for q in test]

predictions = model.predict(X_test)

labels = ["easy", "medium", "hard"]

print("Test samples:", len(test))
print("Test classes:", Counter(y_test))

print("\nTest accuracy:",
      accuracy_score(y_test, predictions))

print("\nClassification report:")
print(classification_report(
    y_test,
    predictions,
    labels=labels,
    zero_division=0
))

print("\nConfusion matrix:")
print(confusion_matrix(
    y_test,
    predictions,
    labels=labels
))

print("\nIncorrect predictions:")

for q, predicted in zip(test, predictions):
    if q["difficulty"] != predicted:
        print(q["prompt"])
        print("Expected:", q["difficulty"])
        print("Predicted:", predicted)
