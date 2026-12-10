from backend.app.core.config import get_settings
from backend.app.providers.client import LLMProvider


def get_providers():
    settings = get_settings()

    return {
        "groq": LLMProvider(
            name="groq",
            base_url=settings.groq_base_url,
            api_key=settings.groq_api_key.get_secret_value()
        ),
        "openrouter": LLMProvider(
            name="openrouter",
            base_url=settings.openrouter_base_url,
            api_key=settings.openrouter_api_key.get_secret_value()
        )
    }
