import logging
from pathlib import Path
from functools import lru_cache

import joblib

logger = logging.getLogger(__name__)

MODEL_PATH = (
    Path(__file__).resolve().parents[3]
    / "models"
    / "xgboost_candidate.joblib"
)


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL_PATH)


def predict_difficulty(prompt: str) -> dict:
    try:
        artifact = load_model()

        model = artifact["model"]
        encoder = artifact["encoder"]

        probabilities = model.predict_proba([prompt])[0]

        labels = encoder.inverse_transform(model.classes_)

        scores = {
            str(label): round(float(probability), 4)
            for label, probability in zip(labels, probabilities)
        }

        difficulty = max(scores, key=scores.get)

        return {
            "available": True,
            "algorithm": "XGBoost",
            "mode": "shadow",
            "difficulty": difficulty,
            "confidence": scores[difficulty],
            "probabilities": scores,
            "suggested_model": (
                "openai/gpt-oss-20b"
                if difficulty == "easy"
                else "openai/gpt-oss-120b"
            )
        }

    except Exception:
        logger.warning("ML prediction unavailable")

        return {
            "available": False,
            "mode": "shadow"
        }
