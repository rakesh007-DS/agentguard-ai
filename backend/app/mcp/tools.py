import math

from backend.app.services.analytics import get_analytics


def calculate(a: float, b: float, operation: str):
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("Invalid number")

    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        result = a / b
    else:
        raise ValueError("Unsupported operation")

    if not math.isfinite(result):
        raise ValueError("Result is not finite")

    return {"result": result}


def system_information():
    return {
        "name": "AgentGuard AI",
        "version": "0.1.0",
        "status": "running"
    }


def request_analytics():
    return get_analytics()
