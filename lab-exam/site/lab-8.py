# Put the downloaded glass.data beside this script.
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

# Columns 1-9 are numeric chemistry/optics features; Id is excluded from features.
features = ["RI", "Na", "Mg", "Al", "Si", "K", "Ca", "Ba", "Fe"]
elements = features[1:]
types = {
    1: "building windows (float)",
    2: "building windows (non-float)",
    3: "vehicle windows (float)",
    4: "vehicle windows (non-float)",
    5: "containers", 6: "tableware", 7: "headlamps",
}
glass = pd.read_csv("glass.data", header=None, names=["Id", *features, "Type"])

print(f"Samples: {len(glass)}, input features: {len(features)}, observed classes: {glass.Type.nunique()}")
print("\nFirst five records:\n", glass.head().to_string(index=False))
print("\nNumerical summary (predictors only):\n", glass[features].describe().T.round(5).to_string())
counts = glass.Type.value_counts().sort_index()
print("\nSamples by type:")
for label, name in types.items():
    print(f"  {label}: {counts.get(label, 0):3}  {name}")

print("\nElement extrema (all tied sample IDs included):")
for col in elements:
    lo, hi = glass[col].min(), glass[col].max()
    min_ids = glass.loc[glass[col].eq(lo), "Id"].tolist()
    max_ids = glass.loc[glass[col].eq(hi), "Id"].tolist()
    print(f"  {col}: min {lo:g} at IDs {min_ids}; max {hi:g} at IDs {max_ids}")

# Pearson correlation: which elements move together with refractive index?
ri_corr = glass[features].corr()["RI"].drop("RI").sort_values(ascending=False)
print("\nPearson correlations with RI:\n", ri_corr.round(3).to_string())
print("Elements with positive correlation:", ", ".join(ri_corr[ri_corr.gt(0)].index))

# Next cell

X_raw = glass[features]
# Check missing values, repeated rows, and duplicate predictor profiles separately.
print("Missing entries per column:\n", glass.isna().sum().to_string())
print("Exact repeated rows beyond first:", glass.duplicated().sum())
print("Repeated IDs beyond first:", glass.Id.duplicated().sum())
same_profile = glass.duplicated(features, keep=False)
print("Rows sharing a predictor profile (including first occurrence):", same_profile.sum())
if same_profile.any():
    print(glass.loc[same_profile, ["Id", "Type", *features]].to_string(index=False))

# IQR flags are inspected and retained: valid glass extremes are not necessarily errors.
q1, q3 = X_raw.quantile(0.25), X_raw.quantile(0.75)
iqr = q3 - q1
outside = X_raw.lt(q1 - 1.5 * iqr) | X_raw.gt(q3 + 1.5 * iqr)
print("\nIQR flags per feature (retained):\n", outside.sum().to_string())
print("Rows with any IQR flag:", outside.any(axis=1).sum())
bad_percent = (glass[elements].lt(0) | glass[elements].gt(100)).any(axis=1)
bad_ri = glass.RI.le(1)  # conventional glass, visible light
print("Rows outside individual concentration bounds [0, 100]:", bad_percent.sum())
print("Rows with RI <= 1:", bad_ri.sum())

# Remove exact duplicate profiles with the same label; exclude conflicting profiles.
clean = glass.drop_duplicates([*features, "Type"])
conflicts = clean.duplicated(features, keep=False)
print("Conflicting labeled profiles (rows after deduplication):", conflicts.sum())
clean = clean.loc[~conflicts]
print(f"Records retained: {len(clean)} of {len(glass)}")

X, y = clean[features], clean.Type
# One fixed 90:10 stratified split, shared by every experiment.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.10, random_state=42, stratify=y,
)
scaler = StandardScaler()
train_std = scaler.fit_transform(X_train)  # Learn mean/std from training rows only.
test_std = scaler.transform(X_test)  # Apply the same transformation to test rows.
labels = sorted(y.unique())
print(f"\n90:10 split after cleaning, rounded to whole rows: {len(X_train)} train, {len(X_test)} test")
print(pd.crosstab(y, y.index.isin(X_test.index)).rename(columns={False: "train", True: "test"}).to_string())

# Next cell

# Each trial is (k, use standardized features). All share the same split.
trials = [(5, True), (5, False), (1, True), (3, True), (9, True)]
rows = []
for trial, (k, scaled) in enumerate(trials, 1):
    train_input, test_input = (train_std, test_std) if scaled else (X_train, X_test)
    # KNN votes only: no training of weights, just find the k nearest training rows.
    knn = KNeighborsClassifier(n_neighbors=k, weights="uniform", metric="euclidean")
    knn.fit(train_input, y_train)
    pred = knn.predict(test_input)
    # Macro averages each glass type's precision/recall/F1 with equal weight.
    p, r, f1, _ = precision_recall_fscore_support(
        y_test, pred, labels=labels, average="macro", zero_division=0,
    )
    rows.append((k, scaled, accuracy_score(y_test, pred), p, r, f1))
    if trial == 1:
        baseline, baseline_pred = knn, pred

results = pd.DataFrame(rows, columns=["k", "Scaled", "Accuracy", "Macro P", "Macro R", "Macro F1"])
results.index = range(1, len(results) + 1)
results.index.name = "Trial"
print(results.to_string(float_format=lambda x: f"{x:.4f}"))

comparison = pd.DataFrame({
    "Id": clean.loc[X_test.index, "Id"], "Actual": y_test, "Predicted": baseline_pred,
})
corr = int(comparison.Actual.eq(comparison.Predicted).sum())
print("\nBaseline predictions for every test sample:\n", comparison.sort_values("Id").to_string(index=False))
print(f"Baseline: {corr} correct, {len(comparison) - corr} incorrect")

# Next cell

# Rows = actual class, columns = predicted class; diagonal is correct.
cm = confusion_matrix(y_test, baseline_pred, labels=labels)
fig, ax = plt.subplots(figsize=(5.6, 4.5))
ConfusionMatrixDisplay(cm, display_labels=labels).plot(ax=ax, cmap="Blues", colorbar=False)
ax.set_title("Baseline confusion matrix: k=5, standardized")
fig.tight_layout()
plt.show()

# Combine both directions of each pair to find the most confused pair.
pairs = [(cm[i, j] + cm[j, i], i, j)
         for i in range(len(labels)) for j in range(i + 1, len(labels))]
most = max(total for total, _, _ in pairs)
top_pairs = [(i, j) for total, i, j in pairs if total == most]
print("Most confused baseline pair(s):")
for i, j in top_pairs:
    a, b = labels[i], labels[j]
    print(f"  {a} ({types[a]}) vs {b} ({types[b]}): {a} → {b}: {cm[i, j]}, {b} → {a}: {cm[j, i]}")

# Inspect two actual mistakes: their five nearest neighbors and distances.
mistakes = comparison.Actual.ne(comparison.Predicted).to_numpy().nonzero()[0][:2]
distances, neighbors = baseline.kneighbors(test_std[mistakes])
for position, dist, nn in zip(mistakes, distances, neighbors):
    row = comparison.iloc[position]
    test_sample = X_test.iloc[position]
    near_sample = X_train.iloc[nn[0]]
    near_labels = y_train.iloc[nn].tolist()
    print(f"\nID {row.Id}: actual {row.Actual} ({types[row.Actual]}), predicted {row.Predicted} ({types[row.Predicted]})")
    print("  Five neighbor labels, nearest first:", near_labels)
    print("  Standardized distances:", dist.round(3).tolist())
    print(f"  Sample vs nearest row (type {near_labels[0]}), selected raw features: " + ", ".join(
        f"{col} {test_sample[col]:g} vs {near_sample[col]:g}" for col in ["RI", "Mg", "Al", "Ca"]
    ))

# Next cell

# Answers below are derived from the values above; rerun after changing k or scaling.
scaled, raw = results.loc[1], results.loc[2]
print("1. Scaling: a feature difference enters squared, so large raw variations can dominate.")
for metric in ["Accuracy", "Macro F1"]:
    delta = scaled[metric] - raw[metric]
    direction = "raised" if delta > 0 else "lowered" if delta < 0 else "did not change"
    print(f"   Scaling at k=5 {direction} {metric}: {raw[metric]:.4f} → {scaled[metric]:.4f}.")

print("\n2. Choice of k (standardized), accuracy / macro F1:")
for k, _, acc, _, _, f1 in sorted(row for row in rows if row[1]):
    print(f"   k={k}: {acc:.4f} / {f1:.4f}")
scaled_trials = results[results.Scaled]
for metric in ["Accuracy", "Macro F1"]:
    ks = scaled_trials.loc[scaled_trials[metric].eq(scaled_trials[metric].max()), "k"].tolist()
    print(f"   Among standardized trials, best {metric} at k={ks}.")
print("   k=1 is sensitive to one atypical neighbor (overfitting risk). Larger k")
print("   smooths the vote but can swamp a small local class (underfitting risk).")
print("   These test scores show the observed trade-off, not a diagnosis of either by themselves.")

print("\n3. Class imbalance: a common type can contribute more nearby votes.")
train_counts = y_train.value_counts()
common, rare = train_counts.idxmax(), train_counts.idxmin()
for label in (common, rare):
    j = labels.index(label)
    print(f"   Type {label}: {train_counts[label]} training samples; baseline found {cm[j, j]}/{cm[j].sum()} test samples.")
print("   Macro F1 gives rare types the same weight as common ones; accuracy does not.")

print("\n4. Confusion: across its two directions, the leading pair was:")
i, j = top_pairs[0]
print(f"   Types {labels[i]} and {labels[j]}: {most} swaps out of {cm[i].sum() + cm[j].sum()} test rows of these types.")
print("   Their measured profiles are not cleanly separated by this model's local votes.")

print("\n5. Limitations: close profiles get similar neighbors, even when their labels differ.")
print("   If chemistry and RI overlap across types, a majority of neighbors may carry the other label.")
print("   The glass's use or manufacturing history is not a feature the model can inspect.")

print("\n6. Selection: prefer macro F1 if finding every type matters, even at some cost in accuracy.")
for metric in ["Accuracy", "Macro F1"]:
    best = results[metric].max()
    print(f"   Highest {metric}: {best:.4f}, trial(s) {results.index[results[metric].eq(best)].tolist()}.")
print("   Choose among near ties on a validation set or via stratified CV on training data;")
print("   do not call the test score of the test-selected winner an independent estimate.")
