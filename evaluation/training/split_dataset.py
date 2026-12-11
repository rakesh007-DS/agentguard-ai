import pandas as pd
from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit

df = pd.read_json(
    "evaluation/datasets/benchmark_v2.json"
)

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

development_idx, test_idx = next(
    splitter.split(df, groups=df["family"])
)

development = df.iloc[development_idx]
test = df.iloc[test_idx]

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.25,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(
        development,
        groups=development["family"]
    )
)

train = development.iloc[train_idx]
validation = development.iloc[val_idx]

train_groups = set(train["family"])
val_groups = set(validation["family"])
test_groups = set(test["family"])

assert not train_groups & val_groups
assert not train_groups & test_groups
assert not val_groups & test_groups

assert len(train) + len(validation) + len(test) == len(df)

output = Path("evaluation/datasets/splits")
output.mkdir(parents=True, exist_ok=True)

for name, data in [
    ("train", train),
    ("validation", validation),
    ("test", test)
]:

    data.to_json(
        output / f"{name}.json",
        orient="records",
        indent=2
    )

    print(name, ":", len(data), "questions")

print("\nQuestion family overlap: 0")
print("Data leakage checks passed")
