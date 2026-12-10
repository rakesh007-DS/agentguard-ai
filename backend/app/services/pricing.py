from decimal import Decimal, InvalidOperation
import os

from dotenv import dotenv_values


def estimate_cost(provider, model, input_tokens, output_tokens):
    models = {
        ("groq", "openai/gpt-oss-20b"): "GPT_OSS_20B",
        ("groq", "openai/gpt-oss-120b"): "GPT_OSS_120B",
        ("openrouter", "recursive/flint-v1.1:free"): "FLINT"
    }

    prefix = models.get((provider, model))

    if prefix is None:
        return None

    config = dotenv_values(".env")

    input_price = os.getenv(
        f"{prefix}_INPUT_PRICE",
        config.get(f"{prefix}_INPUT_PRICE")
    )

    output_price = os.getenv(
        f"{prefix}_OUTPUT_PRICE",
        config.get(f"{prefix}_OUTPUT_PRICE")
    )

    if input_tokens is None or output_tokens is None:
        return None

    try:
        values = [
            Decimal(str(value))
            for value in (
                input_tokens, output_tokens,
                input_price, output_price
            )
        ]

        if any(not v.is_finite() or v < 0 for v in values):
            return None

        inputs, outputs, ip, op = values

        cost = (
            inputs * ip + outputs * op
        ) / Decimal("1000000")

        return float(round(cost, 10))

    except (InvalidOperation, ValueError, TypeError):
        return None
