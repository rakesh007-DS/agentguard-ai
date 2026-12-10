from decimal import Decimal
import os


def estimate_cost(provider, model, input_tokens, output_tokens):
    models = {
        ("groq", "openai/gpt-oss-20b"): "GPT_OSS_20B",
        ("groq", "openai/gpt-oss-120b"): "GPT_OSS_120B",
        ("openrouter", "recursive/flint-v1.1:free"): "FLINT"
    }

    prefix = models.get((provider, model))

    if prefix is None:
        return None

    input_price = os.getenv(f"{prefix}_INPUT_PRICE")
    output_price = os.getenv(f"{prefix}_OUTPUT_PRICE")

    if input_price is None or output_price is None:
        return None

    if input_tokens is None or output_tokens is None:
        return None

    cost = (
        Decimal(str(input_tokens)) * Decimal(input_price)
        + Decimal(str(output_tokens)) * Decimal(output_price)
    ) / Decimal("1000000")

    return float(round(cost, 10))
