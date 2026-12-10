from time import monotonic


class CircuitBreaker:

    def __init__(
        self,
        failure_threshold=3,
        recovery_timeout=30,
        clock=monotonic
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.clock = clock
        self.failures = 0
        self.opened_at = None
        self.probe_in_progress = False

    @property
    def state(self):
        if self.opened_at is None:
            return "closed"

        elapsed = self.clock() - self.opened_at

        if elapsed >= self.recovery_timeout:
            return "half-open"

        return "open"

    def allow_request(self):
        state = self.state

        if state == "closed":
            return True

        if state == "open":
            return False

        if self.probe_in_progress:
            return False

        self.probe_in_progress = True
        return True

    def record_success(self):
        self.failures = 0
        self.opened_at = None
        self.probe_in_progress = False

    def record_failure(self):
        self.failures += 1

        if (
            self.probe_in_progress
            or self.failures >= self.failure_threshold
        ):
            self.opened_at = self.clock()

        self.probe_in_progress = False

    def release_probe(self):
        self.probe_in_progress = False

    def status(self):
        return {
            "state": self.state,
            "failures": self.failures,
            "failure_threshold": self.failure_threshold,
            "recovery_timeout": self.recovery_timeout
        }


breakers = {
    "groq": CircuitBreaker(),
    "openrouter": CircuitBreaker()
}
