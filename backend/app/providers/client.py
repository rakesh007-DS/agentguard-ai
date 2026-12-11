from time import perf_counter

import httpx


class ProviderError(Exception):
    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        retryable: bool = False
    ):
        super().__init__(message)
        self.status_code = status_code
        self.retryable = retryable


class LLMProvider:
    def __init__(
        self,
        name: str,
        base_url: str,
        api_key: str
    ):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    async def chat(
        self,
        model: str,
        messages: list[dict],
        max_tokens: int = 512,
        json_mode: bool = False
    ):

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
                        "max_tokens": max_tokens,
                        **(
                            {"response_format": {"type": "json_object"}}
                            if json_mode else {}
                        )
                    }
                )

                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]

        except httpx.HTTPStatusError as error:
            status = error.response.status_code

            raise ProviderError(
                f"{self.name}: HTTP {status}",
                status_code=status,
                retryable=status in {408, 429, 500, 502, 503, 504}
            ) from None

        except httpx.RequestError:
            raise ProviderError(
                f"{self.name}: connection failed",
                retryable=True
            ) from None

        except (ValueError, KeyError, IndexError, TypeError):
            raise ProviderError(
                f"{self.name}: invalid response"
            ) from None

        if not isinstance(content, str) or not content.strip():
            raise ProviderError(
                f"{self.name}: empty response "
                f"(finish_reason={data['choices'][0].get('finish_reason')}, "
                f"completion_tokens={data.get('usage', {}).get('completion_tokens')})"
            )

        return {
            "provider": self.name,
            "model": data.get("model", model),
            "content": content,
            "usage": data.get("usage", {}),
            "latency_ms": round(
                (perf_counter() - start) * 1000, 2
            )
        }
