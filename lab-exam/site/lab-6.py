from math import exp, fsum, isfinite, log, pi, sqrt

import pandas as pd

# Last column is the class label; earlier columns are numeric features.
train = pd.DataFrame([
    (2.0, 60, 45, "Fail"),
    (2.5, 65, 50, "Fail"),
    (3.0, 68, 52, "Fail"),
    (3.5, 70, 55, "Fail"),
    (4.0, 72, 58, "Pass"),
    (5.0, 75, 65, "Pass"),
    (5.5, 80, 70, "Pass"),
    (6.0, 82, 75, "Pass"),
    (6.5, 85, 78, "Pass"),
    (7.0, 88, 82, "Pass"),
], columns=["Study Hours", "Attendance (%)", "Assignment Score", "Result"])
test = {"Study Hours": 4.5, "Attendance (%)": 74, "Assignment Score": 62}

# Next cell

def fit_gaussian(data):
    if data.empty or data.shape[1] < 2 or not data.columns.is_unique:
        raise ValueError("Need rows and unique columns: features, then target.")
    features = list(data.columns[:-1])
    target = data.columns[-1]
    if data[target].isna().any():
        raise ValueError("Class labels must not be missing.")

    priors, parameters = {}, {}
    for label in data[target].unique():
        rows = data[data[target] == label]  # Fit one Gaussian per feature per class.
        priors[label] = len(rows) / len(data)  # P(C).
        parameters[label] = {}
        for name in features:
            values = [float(value) for value in rows[name]]
            if not all(isfinite(value) for value in values):
                raise ValueError(f"Training feature {name} must be finite.")
            mean = fsum(values) / len(values)
            # Population variance (divide by n), matching the lab formula.
            variance = fsum((value - mean) ** 2 for value in values) / len(values)
            parameters[label][name] = mean, variance
    return features, target, priors, parameters


def gaussian_log_density(x, mean, variance):
    # log of the Gaussian density: avoids underflow from multiplying densities.
    variance = variance if variance > 0 else 1e-9  # Documented zero-variance guard.
    z = (x - mean) / sqrt(variance)
    return -0.5 * (log(2 * pi) + log(variance) + z * z)


def predict_gaussian(model, sample):
    features, _, priors, parameters = model
    if set(sample) != set(features):
        raise ValueError("Supply exactly the fitted features.")
    values = {name: float(sample[name]) for name in features}
    if not all(isfinite(value) for value in values.values()):
        raise ValueError("Test features must be finite.")

    log_densities, log_scores = {}, {}
    for label, prior in priors.items():
        # Evaluate every feature's Gaussian log-density under this class.
        log_densities[label] = {
            name: gaussian_log_density(values[name], *parameters[label][name])
            for name in features
        }
        # log(prior * product of densities) = log(prior) + sum(log densities).
        log_scores[label] = log(prior) + fsum(log_densities[label].values())
    return max(log_scores, key=log_scores.get), log_densities, log_scores

# Next cell

# Print the learned means/variances, the test densities, and the winning class.
model = fit_gaussian(train)
features, target, priors, parameters = model
print("Identified features:", features)
print("Class variable:", target, "| Class labels:", list(priors))
for label, prior in priors.items():
    print(f"\nClass: {label} | Prior: {prior:.6g}")
    for name, (mean, variance) in parameters[label].items():
        note = " (uses 1e-9 when scoring)" if variance == 0 else ""
        print(f"  {name}: mean = {mean:.6g}, variance = {variance:.6g}{note}")

print("\nTest instance:")
for name in features:
    print(f"  {name} = {test[name]}")

prediction, log_densities, log_scores = predict_gaussian(model, test)
for label, log_score in log_scores.items():
    print(f"\nClass: {label}")
    for name in features:
        print(f"  Density({name}={test[name]} | {label}) = {exp(log_densities[label][name]):.6g}")
    print(f"  Naïve Bayes score = {exp(log_score):.6g} | log-score = {log_score:.6g}")
print("\nPredicted class:", prediction)

# Next cell

import matplotlib.pyplot as plt

# Plot each class's fitted bell curve; the dashed line is the test value.
name = "Study Hours"
low, high = train[name].min() - 1, train[name].max() + 1
xs = [low + (high - low) * i / 200 for i in range(201)]
plt.figure(figsize=(6, 3))
for label, stats in parameters.items():
    plt.plot(xs, [exp(gaussian_log_density(x, *stats[name])) for x in xs], label=label)
plt.axvline(test[name], color="black", linestyle="--", label=f"Test: {test[name]:g} h")
plt.xlabel("Study hours")
plt.ylabel("Probability density")
plt.title("Study-hour density within each class")
plt.legend()
plt.tight_layout()
plt.show()
