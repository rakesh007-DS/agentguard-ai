from backend.app.services.cache import ResponseCache


def test_cache_hit():
    cache = ResponseCache()
    cache.set("question", {"answer": "Paris"})
    assert cache.get("question") == {"answer": "Paris"}


def test_cache_miss():
    cache = ResponseCache()
    assert cache.get("unknown") is None


def test_cache_eviction():
    cache = ResponseCache(max_entries=2)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)
    assert cache.get("a") is None


def test_cache_expiration(monkeypatch):
    cache = ResponseCache(ttl=5)
    cache.set("a", 1)

    monkeypatch.setattr(
        "backend.app.services.cache.monotonic",
        lambda: float("inf")
    )

    assert cache.get("a") is None


def test_different_models_have_different_keys():
    messages = [{"role": "user", "content": "Hello"}]

    first = ResponseCache.make_key(
        "groq", "model-a", messages
    )

    second = ResponseCache.make_key(
        "groq", "model-b", messages
    )

    assert first != second


def test_cache_clear():
    cache = ResponseCache()
    cache.set("a", 1)
    cache.clear()
    assert cache.get("a") is None


def test_cached_response_is_independent():
    cache = ResponseCache()
    cache.set("a", {"answer": "Paris"})

    result = cache.get("a")
    result["answer"] = "London"

    assert cache.get("a")["answer"] == "Paris"
