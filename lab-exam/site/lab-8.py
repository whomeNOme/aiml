# Put the downloaded glass.data beside this script.
# Use plt as a short name for Matplotlib's plotting tools.
import matplotlib.pyplot as plt
# Use pd to read and work with tables in pandas.
import pandas as pd
# Parentheses let us import several scoring tools across lines.
from sklearn.metrics import (
    # Draw the error table, score overall accuracy and count each actual/predicted pair.
    ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
    # Compute precision, recall, F1 and the number of examples per class.
    precision_recall_fscore_support,
)
# Split measurements and labels together so each row keeps its answer.
from sklearn.model_selection import train_test_split
# This classifier predicts by a vote among nearby training samples.
from sklearn.neighbors import KNeighborsClassifier
# Put measurements with different units on a common scale.
from sklearn.preprocessing import StandardScaler

# List the nine inputs in file order, leaving out the ID and the answer.
features = ["RI", "Na", "Mg", "Al", "Si", "K", "Ca", "Ba", "Fe"]
# The slice [1:] skips RI at position 0, leaving just the elements.
elements = features[1:]
# A dictionary maps each numeric code to its meaning, even for absent type 4.
types = {
    1: "building windows (float)",
    2: "building windows (non-float)",
    3: "vehicle windows (float)",
    4: "vehicle windows (non-float)",
    5: "containers", 6: "tableware", 7: "headlamps",
}
# The file has no header; *features inserts all nine names between Id and Type.
glass = pd.read_csv("glass.data", header=None, names=["Id", *features, "Type"])

# An f-string inserts counts in braces: rows, input names and distinct Type values.
print(f"Samples: {len(glass)}, input features: {len(features)}, observed classes: {glass.Type.nunique()}")
# \n starts a new line; head() takes five rows and index=False hides pandas row numbers.
print("\nFirst five records:\n", glass.head().to_string(index=False))
# Summarize the selected columns, flip (.T) to one row per feature and round to 5 places.
print("\nNumerical summary (predictors only):\n", glass[features].describe().T.round(5).to_string())
# Count rows per type, then sort by type code rather than frequency.
counts = glass.Type.value_counts().sort_index()
print("\nSamples by type:")
# .items() gives each code and name together, including codes missing from counts.
for label, name in types.items():
    # .get uses 0 for a missing code; :3 aligns counts in at least three spaces.
    print(f"  {label}: {counts.get(label, 0):3}  {name}")

print("\nElement extrema (all tied sample IDs included):")
# Take each element's column name in turn.
for col in elements:
    # glass[col] selects that column; unpack its two extremes into lo and hi.
    lo, hi = glass[col].min(), glass[col].max()
    # .loc[rows, column] takes the ID of every row equal to the minimum.
    min_ids = glass.loc[glass[col].eq(lo), "Id"].tolist()
    # Keep all ties at the maximum too, converting the IDs to a Python list.
    max_ids = glass.loc[glass[col].eq(hi), "Id"].tolist()
    # :g prints compact numbers without unnecessary trailing zeros.
    print(f"  {col}: min {lo:g} at IDs {min_ids}; max {hi:g} at IDs {max_ids}")

# Take the RI column of Pearson correlations, drop RI itself and sort high to low.
ri_corr = glass[features].corr()["RI"].drop("RI").sort_values(ascending=False)
# Round only the printed values, keeping full precision for the next comparison.
print("\nPearson correlations with RI:\n", ri_corr.round(3).to_string())
# .gt(0) keeps positive entries; join their index names with commas.
print("Elements with positive correlation:", ", ".join(ri_corr[ri_corr.gt(0)].index))

# Next cell

# A list of column names selects a table of just the original measurements.
X_raw = glass[features]
# isna marks missing cells True; sum counts each True as 1 down its column.
print("Missing entries per column:\n", glass.isna().sum().to_string())
# By default, duplicated marks later copies matching every column, including Id.
print("Exact repeated rows beyond first:", glass.duplicated().sum())
# Check IDs alone in case two different records use the same ID.
print("Repeated IDs beyond first:", glass.Id.duplicated().sum())
# Compare only inputs; keep=False marks every copy, even the first.
same_profile = glass.duplicated(features, keep=False)
# This counts rows, not groups of identical measurements.
print("Rows sharing a predictor profile (including first occurrence):", same_profile.sum())
# Show the matching records only if at least one row was flagged.
if same_profile.any():
    # Select flagged rows and put Id and Type first to make conflicts easy to spot.
    print(glass.loc[same_profile, ["Id", "Type", *features]].to_string(index=False))

# Find each feature's 25th and 75th percentiles.
q1, q3 = X_raw.quantile(0.25), X_raw.quantile(0.75)
# Their difference is the width of the middle 50% of values.
iqr = q3 - q1
# Flag values below the lower fence OR (|) above the upper fence for their column.
outside = X_raw.lt(q1 - 1.5 * iqr) | X_raw.gt(q3 + 1.5 * iqr)
# Count unusual values in each column without deleting them.
print("\nIQR flags per feature (retained):\n", outside.sum().to_string())
# axis=1 checks across columns, so a row with several flags counts just once.
print("Rows with any IQR flag:", outside.any(axis=1).sum())
# Flag rows with any element below 0% or above 100%; both endpoints are valid.
bad_percent = (glass[elements].lt(0) | glass[elements].gt(100)).any(axis=1)
# .le(1) flags RI at or below 1, unexpected for ordinary glass in visible light.
bad_ri = glass.RI.le(1)
# Count the rows failing each physical check separately.
print("Rows outside individual concentration bounds [0, 100]:", bad_percent.sum())
print("Rows with RI <= 1:", bad_ri.sum())

# Keep one row per combination of measurements and type, ignoring ID.
clean = glass.drop_duplicates([*features, "Type"])
# Any profiles still repeated now have different labels; mark all their rows.
conflicts = clean.duplicated(features, keep=False)
print("Conflicting labeled profiles (rows after deduplication):", conflicts.sum())
# ~ reverses True and False so .loc keeps only nonconflicting rows.
clean = clean.loc[~conflicts]
# Compare the number of rows left with the original sample count.
print(f"Records retained: {len(clean)} of {len(glass)}")

# X holds the inputs and y holds the matching type to predict for each row.
X, y = clean[features], clean.Type
# Unpack the train and test parts of X first, then the matching parts of y.
X_train, X_test, y_train, y_test = train_test_split(
    # Reserve 10% for testing, fix the shuffle with seed 42 and keep type ratios similar.
    X, y, test_size=0.10, random_state=42, stratify=y,
)
# Create a scaler to measure differences in standard deviations rather than raw units.
scaler = StandardScaler()
# Learn each training column's mean and scale, then subtract the mean and divide by the scale.
train_std = scaler.fit_transform(X_train)
# Reuse those training values so test rows cannot influence the scale.
test_std = scaler.transform(X_test)
# Sort observed codes once so all scores and matrix axes use the same class order.
labels = sorted(y.unique())
# len counts the actual rows assigned to each side of the split.
print(f"\n90:10 split after cleaning, rounded to whole rows: {len(X_train)} train, {len(X_test)} test")
# Count each type by test-index membership, renaming False to train and True to test.
print(pd.crosstab(y, y.index.isin(X_test.index)).rename(columns={False: "train", True: "test"}).to_string())

# Next cell

# Each pair sets the number of voters and whether to standardize the inputs.
trials = [(5, True), (5, False), (1, True), (3, True), (9, True)]
# Collect one tuple of scores per trial in this list.
rows = []
# enumerate starts numbering at 1; (k, scaled) unpacks each pair.
for trial, (k, scaled) in enumerate(trials, 1):
    # Choose both standardized tables if scaled is True, otherwise both raw tables.
    train_input, test_input = (train_std, test_std) if scaled else (X_train, X_test)
    # Use straight-line distance and give each of the k closest rows one vote.
    knn = KNeighborsClassifier(n_neighbors=k, weights="uniform", metric="euclidean")
    # Store training measurements and their labels for the neighbor search.
    knn.fit(train_input, y_train)
    # Predict one type per test row from the votes, without seeing y_test.
    pred = knn.predict(test_input)
    # Unpack precision, recall and F1; _ holds the unused fourth result.
    p, r, f1, _ = precision_recall_fscore_support(
        # Compare truth to predictions, averaging types equally and scoring undefined ratios as 0.
        y_test, pred, labels=labels, average="macro", zero_division=0,
    )
    # Save the settings, fraction of correct rows and three class-averaged scores.
    rows.append((k, scaled, accuracy_score(y_test, pred), p, r, f1))
    # The first trial is the standardized five-neighbor baseline.
    if trial == 1:
        # Keep its model and predictions before the next trial replaces knn and pred.
        baseline, baseline_pred = knn, pred

# Give each tuple position a matching column name in the results table.
results = pd.DataFrame(rows, columns=["k", "Scaled", "Accuracy", "Macro P", "Macro R", "Macro F1"])
# range excludes its stop, so add 1 to include the final trial number.
results.index = range(1, len(results) + 1)
# Label the row numbers so readers can refer to trials by number.
results.index.name = "Trial"
# lambda gives pandas a small function that prints each float to four decimal places.
print(results.to_string(float_format=lambda x: f"{x:.4f}"))

# Each dictionary key names a column in the sample-by-sample comparison.
comparison = pd.DataFrame({
    # Fetch IDs in test order so each prediction lines up with the correct glass sample.
    "Id": clean.loc[X_test.index, "Id"], "Actual": y_test, "Predicted": baseline_pred,
})
# .eq compares each pair; sum counts matches and int gives a Python integer.
corr = int(comparison.Actual.eq(comparison.Predicted).sum())
# Sort only the printed copy by ID, preserving test order for neighbor lookups.
print("\nBaseline predictions for every test sample:\n", comparison.sort_values("Id").to_string(index=False))
# Every test row not counted as correct is a mistake.
print(f"Baseline: {corr} correct, {len(comparison) - corr} incorrect")

# Next cell

# Count actual types by row and predictions by column; diagonal cells are correct.
cm = confusion_matrix(y_test, baseline_pred, labels=labels)
# Create a 5.6-by-4.5-inch figure (fig) with one plotting area (ax).
fig, ax = plt.subplots(figsize=(5.6, 4.5))
# Label both axes with type codes; draw on ax in shades of blue without a color scale bar.
ConfusionMatrixDisplay(cm, display_labels=labels).plot(ax=ax, cmap="Blues", colorbar=False)
# Identify the settings that produced these counts.
ax.set_title("Baseline confusion matrix: k=5, standardized")
# Adjust margins to leave room for the title and axis labels.
fig.tight_layout()
# Display the finished figure.
plt.show()

# Store each pair's total errors in both directions alongside its matrix positions.
pairs = [(cm[i, j] + cm[j, i], i, j)
         # Starting j after i skips the diagonal and counts each pair only once.
         for i in range(len(labels)) for j in range(i + 1, len(labels))]
# Find the largest total, ignoring the two positions with _.
most = max(total for total, _, _ in pairs)
# Keep every pair tied for that largest total.
top_pairs = [(i, j) for total, i, j in pairs if total == most]
print("Most confused baseline pair(s):")
# Unpack each pair into two zero-based positions.
for i, j in top_pairs:
    # Look up the actual codes because the list of types skips 4.
    a, b = labels[i], labels[j]
    # Look up each type's name and show the two directions separately.
    print(f"  {a} ({types[a]}) vs {b} ({types[b]}): {a} → {b}: {cm[i, j]}, {b} → {a}: {cm[j, i]}")

# .ne marks errors; nonzero()[0] finds their array positions and [:2] takes the first two.
mistakes = comparison.Actual.ne(comparison.Predicted).to_numpy().nonzero()[0][:2]
# For those scaled test rows, get distances and training positions nearest first.
distances, neighbors = baseline.kneighbors(test_std[mistakes])
# zip pairs each mistake's test position with its own distances and neighbors.
for position, dist, nn in zip(mistakes, distances, neighbors):
    # .iloc selects by position, not by the original pandas row label.
    row = comparison.iloc[position]
    # Use the same position to retrieve the test sample in its original units.
    test_sample = X_test.iloc[position]
    # nn[0] is the training position of the closest neighbor.
    near_sample = X_train.iloc[nn[0]]
    # Select all five training labels in distance order to reconstruct the vote.
    near_labels = y_train.iloc[nn].tolist()
    # Use the actual and predicted codes as dictionary keys to show both names.
    print(f"\nID {row.Id}: actual {row.Actual} ({types[row.Actual]}), predicted {row.Predicted} ({types[row.Predicted]})")
    print("  Five neighbor labels, nearest first:", near_labels)
    # Round the corresponding distances to three places for display.
    print("  Standardized distances:", dist.round(3).tolist())
    # Show the closest voter's type and join the feature comparisons with commas.
    print(f"  Sample vs nearest row (type {near_labels[0]}), selected raw features: " + ", ".join(
        # For each named feature, print the test value first and its neighbor's second.
        f"{col} {test_sample[col]:g} vs {near_sample[col]:g}" for col in ["RI", "Mg", "Al", "Ca"]
    ))

# Next cell

# .loc selects trial labels 1 and 2: same k, different scales.
scaled, raw = results.loc[1], results.loc[2]
# Squaring a difference twice as large makes its contribution four times as large.
print("1. Scaling: a feature difference enters squared, so large raw variations can dominate.")
# Compare overall correctness and the average of the per-type F1 scores separately.
for metric in ["Accuracy", "Macro F1"]:
    # Index each trial by the score name; a positive difference favors scaling.
    delta = scaled[metric] - raw[metric]
    # The nested if/else picks a word for a gain, loss or exact tie.
    direction = "raised" if delta > 0 else "lowered" if delta < 0 else "did not change"
    # Print the raw score first and scaled score second, both to four decimal places.
    print(f"   Scaling at k=5 {direction} {metric}: {raw[metric]:.4f} → {scaled[metric]:.4f}.")

print("\n2. Choice of k (standardized), accuracy / macro F1:")
# row[1] tests the scaling flag; sorted orders the surviving tuples by k first.
for k, _, acc, _, _, f1 in sorted(row for row in rows if row[1]):
    # The loop skips fields marked _ and displays the two scores side by side.
    print(f"   k={k}: {acc:.4f} / {f1:.4f}")
# Use the True/False Scaled column to select standardized trials from the table.
scaled_trials = results[results.Scaled]
# The best k may differ depending on which score we compare.
for metric in ["Accuracy", "Macro F1"]:
    # Select the k column for every row matching the maximum, including ties.
    ks = scaled_trials.loc[scaled_trials[metric].eq(scaled_trials[metric].max()), "k"].tolist()
    print(f"   Among standardized trials, best {metric} at k={ks}.")
# With one voter, even a single unusual training row can decide the result.
print("   k=1 is sensitive to one atypical neighbor (overfitting risk). Larger k")
print("   smooths the vote but can swamp a small local class (underfitting risk).")
print("   These test scores show the observed trade-off, not a diagnosis of either by themselves.")

print("\n3. Class imbalance: a common type can contribute more nearby votes.")
# Count training labels because only training samples can vote.
train_counts = y_train.value_counts()
# idxmax and idxmin return the type codes at the extremes, not their counts.
common, rare = train_counts.idxmax(), train_counts.idxmin()
# Compare one most frequent type with one least frequent type.
for label in (common, rare):
    # Convert the type code to its position in the matrix's ordered labels.
    j = labels.index(label)
    # Recall is correct predictions on the diagonal divided by all actual cases in that row.
    print(f"   Type {label}: {train_counts[label]} training samples; baseline found {cm[j, j]}/{cm[j].sum()} test samples.")
# Each type contributes one F1 score, while each sample contributes one accuracy vote.
print("   Macro F1 gives rare types the same weight as common ones; accuracy does not.")

print("\n4. Confusion: across its two directions, the leading pair was:")
# [0] takes the first leading pair if several pairs tied.
i, j = top_pairs[0]
# Add both row totals to count all test samples whose true type was either member.
print(f"   Types {labels[i]} and {labels[j]}: {most} swaps out of {cm[i].sum() + cm[j].sum()} test rows of these types.")
print("   Their measured profiles are not cleanly separated by this model's local votes.")

# Distance uses only the nine inputs, so two different types can look alike to KNN.
print("\n5. Limitations: close profiles get similar neighbors, even when their labels differ.")
print("   If chemistry and RI overlap across types, a majority of neighbors may carry the other label.")
print("   The glass's use or manufacturing history is not a feature the model can inspect.")

print("\n6. Selection: prefer macro F1 if finding every type matters, even at some cost in accuracy.")
# Compare all trials this time, including the unscaled one.
for metric in ["Accuracy", "Macro F1"]:
    # Find the highest value in the current score column before rounding.
    best = results[metric].max()
    # Filter the row index by equality to list all winning trial numbers.
    print(f"   Highest {metric}: {best:.4f}, trial(s) {results.index[results[metric].eq(best)].tolist()}.")
# Cross-validation (CV) compares settings on held-out portions of the training data.
print("   Choose among near ties on a validation set or via stratified CV on training data;")
print("   do not call the test score of the test-selected winner an independent estimate.")
