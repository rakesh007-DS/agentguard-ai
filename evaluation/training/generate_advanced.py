import json
import random
from pathlib import Path
from collections import Counter

rng = random.Random(42)
questions = []


def add(category, prompt, answer, family):
    questions.append({
        "id": f"ADV{len(questions)+1:04d}",
        "category": category,
        "difficulty": "hard",
        "prompt": prompt,
        "expected_answer": str(answer),
        "family": family
    })


for i in range(10):

    # Modular exponentiation
    a = rng.randint(10000, 99999)
    b = rng.randint(100, 999)
    m = rng.randint(1000, 9999)

    add(
        "math",
        f"Calculate {a}^{b} modulo {m}. "
        "Return the integer only.",
        pow(a, b, m),
        "advanced_modular_power"
    )

    # Nested Python loops
    n = rng.randint(30, 70)

    add(
        "programming",
        f"What integer does this Python expression return? "
        f"sum((i*j+k)%17 for i in range({n}) "
        f"for j in range(i) for k in range(7) "
        f"if (i+j+k)%5 == 0)",
        sum(
            (i*j+k)%17
            for i in range(n)
            for j in range(i)
            for k in range(7)
            if (i+j+k)%5 == 0
        ),
        "advanced_nested_loops"
    )

    # Recursive sequence
    a = rng.randint(2, 20)
    b = rng.randint(2, 20)
    n = rng.randint(15, 25)

    seq = [a, b]

    for j in range(2, n+1):
        seq.append(
            (3*seq[-1] + 2*seq[-2] + j) % 997
        )

    add(
        "reasoning",
        f"A sequence starts with a0={a}, a1={b}. "
        f"For k>=2, ak=(3*a(k-1)+2*a(k-2)+k) "
        f"modulo 997. Calculate a{n}. "
        "Return the integer only.",
        seq[n],
        "advanced_recurrence"
    )

    # Binary operations
    x = rng.randint(10000, 99999)
    y = rng.randint(10000, 99999)

    add(
        "programming",
        f"Evaluate this Python expression: "
        f"(({x} ^ {y}) << 3) & 65535. "
        "Return the decimal integer only.",
        ((x ^ y) << 3) & 65535,
        "advanced_bitwise"
    )

    # Multiple divisibility conditions
    n = rng.randint(1000, 5000)

    add(
        "reasoning",
        f"How many integers from 1 to {n} inclusive "
        "are divisible by exactly two of "
        "3, 5, 7 and 11?",
        sum(
            sum(x % d == 0 for d in (3,5,7,11)) == 2
            for x in range(1, n+1)
        ),
        "advanced_divisibility"
    )


unique = {}

for q in questions:
    unique.setdefault(q["prompt"], q)

questions = list(unique.values())

assert len({q["prompt"] for q in questions}) == len(questions)


path = Path("evaluation/datasets/benchmark_advanced.json")
path.write_text(json.dumps(questions, indent=2))

print("Advanced questions:", len(questions))
print("Families:", dict(Counter(q["family"] for q in questions)))
print("Saved:", path)
