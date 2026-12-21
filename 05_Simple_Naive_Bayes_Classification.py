# %% 1. Enter the categorical training and test data
# Fraction keeps ratios exact so rounding cannot break a tie.
from fractions import Fraction
# prod multiplies all the numbers it receives.
from math import prod

# Use pd as a short name for pandas, the table library.
import pandas as pd

# Build a table from a list of rows; columns names the entries in order.
train = pd.DataFrame([
    # Each tuple gives attendance, marks and risk for one student.
    ("Low",    "Low",  "Yes"),
    ("Low",    "High", "Yes"),
    ("Medium", "Low",  "Yes"),
    ("High",   "Low",  "Yes"),
    # The next four students have Risk = No.
    ("High",   "High", "No"),
    ("Medium", "Low",  "No"),
    ("Low",    "High", "No"),
    ("Low",    "Low",  "No"),
], columns=["Attendance", "Internal Marks", "Risk"])
# A dictionary pairs each input name with its value; Risk is unknown.
test = {"Attendance": "Medium", "Internal Marks": "High"}

# %% 2. Count probabilities and score each class
# Define a function that learns probabilities from a labelled table.
def fit_categorical(data):
    # shape[1] counts columns; we need at least one input and one target.
    if data.empty or data.shape[1] < 2 or not data.columns.is_unique:
        # Stop if the table is empty, too narrow or has duplicate names.
        raise ValueError("Need rows and unique columns: features, then target.")
    # isna marks missing cells; the two any calls check each column, then all columns.
    if data.isna().any().any():
        # A missing entry would leave a row out of the category counts.
        raise ValueError("Training data must not contain missing values.")

    # The slice [:-1] takes every column name except the last.
    features = list(data.columns[:-1])
    # Index -1 selects the last name, Risk.
    target = data.columns[-1]
    # Map each feature to its distinct values across all classes.
    levels = {name: list(data[name].unique()) for name in features}
    # Start separate dictionaries for class and within-class probabilities.
    priors, conditional = {}, {}
    # unique() visits each class once, in order of first appearance.
    for label in data[target].unique():
        # == marks matching rows; the outer brackets keep only those rows.
        rows = data[data[target] == label]
        # The prior is this class's share of all rows, e.g. 4/8 for Yes.
        priors[label] = Fraction(len(rows), len(data))
        # Give this class its own dictionary of feature probabilities.
        conditional[label] = {}
        # Count attendance and marks separately within this class.
        for name in features:
            # Count how often each category occurs in this column.
            counts = rows[name].value_counts()
            # Build a lookup by class, then feature, then category.
            conditional[label][name] = {
                # Divide matches by class size; get uses 0 if the category is absent.
                level: Fraction(int(counts.get(level, 0)), len(rows))
                # Include even categories seen only in other classes.
                for level in levels[name]
            }
    # Return the five parts of the fitted model together as a tuple.
    return features, target, levels, priors, conditional


# Score one new student using the probabilities learned above.
def predict_categorical(model, sample):
    # Unpack the tuple; _ holds the target name we won't need here.
    features, _, levels, priors, conditional = model
    # Sets compare the dictionary keys with the feature names in any order.
    if set(sample) != set(features):
        # Reject both missing and extra inputs.
        raise ValueError("Supply exactly the fitted features.")
    # Check each input before looking up its probability.
    for name in features:
        # A category absent from all training rows has no table entry.
        if sample[name] not in levels[name]:
            # The f-string inserts the name; !r shows quotes around text values.
            raise ValueError(f"Unseen level for {name}: {sample[name]!r}")
    # Build a dictionary mapping each possible class to its score.
    scores = {
        # Multiply the prior by the within-class probabilities of the test values.
        label: prior * prod(conditional[label][name][sample[name]] for name in features)
        # items() supplies each class and its prior as a pair.
        for label, prior in priors.items()
    }
    # Compare labels by score, keeping the first on ties; return all scores too.
    return max(scores, key=scores.get), scores

# %% 3. Inspect probabilities and predict risk
# Learn from the eight labelled rows, leaving the test student out.
model = fit_categorical(train)
# Assign each returned part to a name in the same order.
features, target, levels, priors, conditional = model
# Show which categories the model knows for each input.
print("Features and levels:", levels)
# list(priors) gives the dictionary keys, here Yes and No.
print("Target:", target, "| Classes:", list(priors))
# Show the values whose probabilities will enter the scores.
print("Test:", test)
# Read one class and its prior at a time.
for label, prior in priors.items():
    # \n starts a new line before the class probability.
    print(f"\nP({label}) = {prior}")
    # Within this class, visit each input column.
    for name in features:
        # Read the category and its fraction of this class's rows.
        for level, probability in conditional[label][name].items():
            # Read | as "given": how common is this value given the class?
            print(f"  P({name}={level} | {label}) = {probability}")

# Collect both the winning class and the scores used to choose it.
prediction, scores = predict_categorical(model, test)
# Pair each candidate class with its score for this student.
for label, score in scores.items():
    # Show the exact fraction, then its decimal to five places with .5f.
    print(f"Score({label}) = {score} ({float(score):.5f})")
# The larger score decides the predicted Risk.
print("Predicted class:", prediction)
