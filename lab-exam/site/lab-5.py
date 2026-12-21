from fractions import Fraction
from math import prod

import pandas as pd

# Last column is the target (Risk); earlier columns are categorical features.
train = pd.DataFrame([
    ("Low",    "Low",  "Yes"),
    ("Low",    "High", "Yes"),
    ("Medium", "Low",  "Yes"),
    ("High",   "Low",  "Yes"),
    ("High",   "High", "No"),
    ("Medium", "Low",  "No"),
    ("Low",    "High", "No"),
    ("Low",    "Low",  "No"),
], columns=["Attendance", "Internal Marks", "Risk"])
test = {"Attendance": "Medium", "Internal Marks": "High"}

# Next cell

def fit_categorical(data):
    if data.empty or data.shape[1] < 2 or not data.columns.is_unique:
        raise ValueError("Need rows and unique columns: features, then target.")
    if data.isna().any().any():
        raise ValueError("Training data must not contain missing values.")

    features = list(data.columns[:-1])
    target = data.columns[-1]
    levels = {name: list(data[name].unique()) for name in features}
    priors, conditional = {}, {}
    for label in data[target].unique():
        rows = data[data[target] == label]  # Only training rows of this class.
        # Prior = how many rows belong to this class / total rows.
        priors[label] = Fraction(len(rows), len(data))
        conditional[label] = {}
        for name in features:
            counts = rows[name].value_counts()
            # Denominator is this class's row count, not the whole dataset.
            conditional[label][name] = {
                level: Fraction(int(counts.get(level, 0)), len(rows))
                for level in levels[name]
            }
    return features, target, levels, priors, conditional


def predict_categorical(model, sample):
    features, _, levels, priors, conditional = model
    if set(sample) != set(features):
        raise ValueError("Supply exactly the fitted features.")
    for name in features:
        # A level never seen in training has no fitted conditional probability.
        if sample[name] not in levels[name]:
            raise ValueError(f"Unseen level for {name}: {sample[name]!r}")
    # Naive assumption: multiply feature probabilities for each candidate class.
    scores = {
        label: prior * prod(conditional[label][name][sample[name]] for name in features)
        for label, prior in priors.items()
    }
    return max(scores, key=scores.get), scores  # Ties keep the first training class.

# Next cell

# Show what was learned: levels, priors, conditionals, scores and prediction.
model = fit_categorical(train)
features, target, levels, priors, conditional = model
print("Features and levels:", levels)
print("Target:", target, "| Classes:", list(priors))
print("Test:", test)
for label, prior in priors.items():
    print(f"\nP({label}) = {prior}")
    for name in features:
        for level, probability in conditional[label][name].items():
            print(f"  P({name}={level} | {label}) = {probability}")

prediction, scores = predict_categorical(model, test)
for label, score in scores.items():
    print(f"Score({label}) = {score} ({float(score):.5f})")
print("Predicted class:", prediction)
