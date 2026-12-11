import json
import random
from pathlib import Path
from math import gcd, comb

rng = random.Random(42)
questions = []


def add(category, difficulty, prompt, answer, family):

    questions.append({
        "id": f"ML{len(questions) + 1:04d}",
        "category": category,
        "difficulty": difficulty,
        "prompt": prompt,
        "expected_answer": str(answer),
        "family": family
    })


# General knowledge: 40 questions

facts = [
    ("Capital of France?", "Paris"),
    ("Capital of Japan?", "Tokyo"),
    ("Capital of Italy?", "Rome"),
    ("Capital of Germany?", "Berlin"),
    ("Capital of Spain?", "Madrid"),
    ("Capital of Canada?", "Ottawa"),
    ("Capital of India?", "New Delhi"),
    ("Capital of Australia?", "Canberra"),
    ("Capital of Portugal?", "Lisbon"),
    ("Capital of Greece?", "Athens"),
    ("Chemical symbol for oxygen?", "O"),
    ("Chemical symbol for hydrogen?", "H"),
    ("Chemical symbol for gold?", "Au"),
    ("Chemical symbol for silver?", "Ag"),
    ("Chemical symbol for iron?", "Fe"),
    ("Chemical symbol for carbon?", "C"),
    ("Chemical symbol for sodium?", "Na"),
    ("Chemical symbol for helium?", "He"),
    ("Chemical symbol for nitrogen?", "N"),
    ("Chemical symbol for potassium?", "K"),
    ("Largest planet in the solar system?", "Jupiter"),
    ("Closest planet to the Sun?", "Mercury"),
    ("Planet known as the Red Planet?", "Mars"),
    ("Natural satellite of Earth?", "Moon"),
    ("Number of planets in the solar system?", "8"),
    ("Number of sides in a hexagon?", "6"),
    ("Number of sides in an octagon?", "8"),
    ("Number of sides in a pentagon?", "5"),
    ("Number of degrees in a right angle?", "90"),
    ("Number of degrees in a full rotation?", "360"),
    ("Number of bits in a byte?", "8"),
    ("Number of seconds in one minute?", "60"),
    ("Number of minutes in one hour?", "60"),
    ("Number of hours in one day?", "24"),
    ("Number of days in a leap year?", "366"),
    ("Number of months in one year?", "12"),
    ("Number of centimeters in one meter?", "100"),
    ("Number of meters in one kilometer?", "1000"),
    ("Number of grams in one kilogram?", "1000"),
    ("Number of millimeters in one centimeter?", "10")
]

for i, (prompt, answer) in enumerate(facts):

    add(
        "general", "easy",
        prompt, answer,
        f"facts_{i // 5}"
    )


# Mathematics: 40 questions

for i in range(10):

    a = rng.randint(12, 99)
    b = rng.randint(12, 99)

    add(
        "math", "easy",
        f"Calculate {a} multiplied by {b}.",
        a * b, "multiplication"
    )

    x = rng.randint(2, 30)
    a = rng.randint(2, 12)
    b = rng.randint(1, 30)

    add(
        "math", "medium",
        f"Solve {a}x + {b} = {a*x+b}. Return x only.",
        x, "linear_equation"
    )

    a = rng.randint(100, 999)
    b = rng.randint(100, 999)

    add(
        "math", "hard",
        f"Find the greatest common divisor of {a} and {b}.",
        gcd(a, b), "gcd"
    )

    n = rng.randint(15, 30)
    k = rng.randint(4, 8)

    add(
        "math", "hard",
        f"How many ways can {k} objects be selected "
        f"from {n} distinct objects without replacement "
        f"when order does not matter?",
        comb(n, k), "combinations"
    )


# Programming: 40 questions

for i in range(10):

    n = rng.randint(5, 25)

    add(
        "programming", "easy",
        f"What is the output of Python len(range({n}))?",
        n, "python_range"
    )

    add(
        "programming", "medium",
        f"What is the output of Python sum(range({n}))?",
        sum(range(n)), "python_sum"
    )

    add(
        "programming", "medium",
        f"What is the output of Python "
        f"sum(x*x for x in range({n}) if x % 2 == 0)?",
        sum(x*x for x in range(n) if x % 2 == 0),
        "python_comprehension"
    )

    add(
        "programming", "hard",
        f"What integer does this Python expression return? "
        f"sum(i*j for i in range({n}) "
        f"for j in range(i) if (i+j)%3 == 0)",
        sum(i*j for i in range(n)
            for j in range(i) if (i+j)%3 == 0),
        "python_nested_loop"
    )


# Logical reasoning: 40 questions

for i in range(10):

    a = rng.randint(3, 30)
    b = rng.randint(2, 12)

    add(
        "reasoning", "easy",
        f"Find the next number: "
        f"{a}, {a+b}, {a+2*b}, {a+3*b}. "
        f"The sequence has a constant difference.",
        a+4*b, "arithmetic_sequence"
    )

    add(
        "reasoning", "medium",
        f"Find the next number in this geometric sequence: "
        f"{a}, {a*b}, {a*b*b}, {a*b*b*b}.",
        a*b**4, "geometric_sequence"
    )

    workers = rng.randint(2, 10)
    hours = rng.randint(2, 8)
    factor = rng.randint(2, 5)

    add(
        "reasoning", "medium",
        f"{workers} workers produce {workers} items "
        f"in {hours} hours. At the same individual rate, "
        f"how many hours do {workers*factor} workers need "
        f"to produce {workers*factor} items? "
        f"Return the number only.",
        hours, "worker_rate"
    )

    n = rng.randint(20, 100)

    add(
        "reasoning", "hard",
        f"How many integers from 1 to {n} inclusive "
        f"are divisible by 3 or 5?",
        sum(x % 3 == 0 or x % 5 == 0
            for x in range(1, n+1)),
        "inclusion_exclusion"
    )


# Complex problem solving: 40 questions

for i in range(10):

    n = rng.randint(10, 30)

    add(
        "complex", "hard",
        f"Calculate the sum of the squares of all "
        f"integers from 1 to {n} inclusive.",
        sum(x*x for x in range(1, n+1)),
        "sum_of_squares"
    )

    n = rng.randint(5, 12)

    add(
        "complex", "hard",
        f"How many shortest paths exist from (0,0) "
        f"to ({n},{n}) if each move is one unit "
        f"right or one unit up?",
        comb(2*n, n), "grid_paths"
    )

    a = rng.randint(100, 500)
    b = rng.randint(5, 15)
    c = rng.randint(2, 6)

    add(
        "complex", "hard",
        f"Calculate the remainder when {a} raised "
        f"to the power {b} is divided by {c+17}.",
        pow(a, b, c+17), "modular_arithmetic"
    )

    n = rng.randint(50, 150)

    add(
        "complex", "hard",
        f"Count the integers from 1 to {n} inclusive "
        f"that are divisible by exactly one of 2, 3 or 5.",
        sum(
            sum(x % d == 0 for d in (2, 3, 5)) == 1
            for x in range(1, n+1)
        ),
        "exclusive_divisibility"
    )


# Remove repeated prompts.

unique = {}

for question in questions:
    unique.setdefault(question["prompt"], question)

questions = list(unique.values())

path = Path("evaluation/datasets/benchmark_v2.json")
path.write_text(json.dumps(questions, indent=2))

print("Dataset generated:", path)
print("Generated candidates:", 200)
print("Unique questions:", len(questions))
