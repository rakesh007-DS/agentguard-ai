from backend.app.services.circuit_breaker import CircuitBreaker


def test_initial_state():
    breaker = CircuitBreaker()

    assert breaker.state == "closed"
    assert breaker.allow_request() is True


def test_circuit_opens():
    breaker = CircuitBreaker()

    for _ in range(3):
        breaker.record_failure()

    assert breaker.state == "open"
    assert breaker.allow_request() is False


def test_success_resets_failures():
    breaker = CircuitBreaker()

    breaker.record_failure()
    breaker.record_success()

    assert breaker.failures == 0
    assert breaker.state == "closed"


def test_recovery():
    now = [0]

    breaker = CircuitBreaker(
        recovery_timeout=30,
        clock=lambda: now[0]
    )

    for _ in range(3):
        breaker.record_failure()

    now[0] = 31

    assert breaker.state == "half-open"
    assert breaker.allow_request() is True
    assert breaker.allow_request() is False

    breaker.record_success()

    assert breaker.state == "closed"


def test_failed_recovery():
    now = [0]

    breaker = CircuitBreaker(
        clock=lambda: now[0]
    )

    for _ in range(3):
        breaker.record_failure()

    now[0] = 31

    assert breaker.allow_request() is True

    breaker.record_failure()

    assert breaker.state == "open"
    assert breaker.allow_request() is False
