from time import perf_counter

import httpx


class ProviderError(Exception):
    pass


class LLMProvider:

    def __init__(self, name: str, base_url: str, api_key: str):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    async def chat(self, model: str, messages: list[dict]):

        if not self.api_key:
            raise ProviderError(
                f"{self.name} API key is missing"
            )

        start = perf_counter()

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": messages,
                        "temperature": 0.2,
                        "max_tokens": 512
                    }
                )

                response.raise_for_status()
                data = response.json()

        except httpx.HTTPStatusError as error:
            raise ProviderError(
                f"{self.name}: HTTP {error.response.status_code}"
            ) from None

        except httpx.RequestError:
            raise ProviderError(
                f"{self.name}: connection failed"
            ) from None

        latency = round((perf_counter() - start) * 1000, 2)

        return {
            "provider": self.name,
            "model": data.get("model", model),
            "content": data["choices"][0]["message"]["content"],
            "usage": data.get("usage", {}),
            "latency_ms": latency
        }
