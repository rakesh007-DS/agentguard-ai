import hashlib
import json

from collections import OrderedDict
from copy import deepcopy
from threading import Lock
from time import monotonic


class ResponseCache:

    def __init__(self, max_entries=1000, ttl=300):
        if max_entries < 1 or ttl <= 0:
            raise ValueError("Invalid cache configuration")

        self.max_entries = max_entries
        self.ttl = ttl
        self.entries = OrderedDict()
        self.lock = Lock()

    @staticmethod
    def make_key(provider, model, messages):
        payload = json.dumps(
            {
                "provider": provider,
                "model": model,
                "messages": messages
            },
            sort_keys=True,
            ensure_ascii=False
        )

        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()

    def get(self, key):
        with self.lock:
            entry = self.entries.get(key)

            if entry is None:
                return None

            expires_at, value = entry

            if monotonic() >= expires_at:
                del self.entries[key]
                return None

            self.entries.move_to_end(key)

            return deepcopy(value)

    def set(self, key, value):
        with self.lock:
            self.entries[key] = (
                monotonic() + self.ttl,
                deepcopy(value)
            )

            self.entries.move_to_end(key)

            while len(self.entries) > self.max_entries:
                self.entries.popitem(last=False)

    def clear(self):
        with self.lock:
            self.entries.clear()


response_cache = ResponseCache()
