from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


def build_classifier():

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        )
    ])


def train_classifier(prompts, labels):

    if len(prompts) != len(labels):
        raise ValueError("Mismatched prompts and labels")

    if set(labels) != {0, 1}:
        raise ValueError(
            "Training requires both binary classes"
        )

    model = build_classifier()

    model.fit(prompts, labels)

    return model


def predict_success(model, prompt):

    probabilities = model.predict_proba([prompt])[0]

    index = list(model.classes_).index(1)

    return float(probabilities[index])
