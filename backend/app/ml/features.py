import re
import numpy as np

from sklearn.base import BaseEstimator, TransformerMixin


class PromptFeatures(BaseEstimator, TransformerMixin):

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        rows = []

        keywords = [
            "analyze", "analyse", "derive", "prove",
            "optimize", "implement", "design",
            "algorithm", "architecture", "distributed",
            "complexity", "debug", "compare",
            "probability", "recursive", "matrix"
        ]

        for prompt in X:
            text = prompt.lower()
            words = text.split()

            rows.append([
                len(prompt),
                len(words),
                len(set(words)),
                len(re.findall(r"\d", text)),
                len(re.findall(r"[+\-*/=<>^]", text)),
                text.count("?"),
                text.count(","),
                text.count("\n"),
                text.count("```"),
                sum(
                    bool(re.search(
                        r"\b" + word + r"\b", text
                    ))
                    for word in keywords
                ),
                len(prompt) / max(len(words), 1)
            ])

        return np.asarray(rows, dtype=float)
