import logging
from pathlib import Path
from functools import lru_cache

import joblib

logger = logging.getLogger(__name__)

MODEL_PATH = (
    Path(__file__).resolve().parents[3]
    / "models"
    / "difficulty_classifier.joblib"
)


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL_PATH)


def predict_difficulty(prompt: str) -> dict:
    try:
        model = load_model()

        probabilities = model.predict_proba([prompt])[0]

        scores = {
            str(label): round(float(probability), 4)
            for label, probability in zip(
                model.classes_, probabilities
            )
        }

        difficulty = max(scores, key=scores.get)

        return {
            "available": True,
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
