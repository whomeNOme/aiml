# %% 1. Enter student measurements
# Import the math tools for fitting bell curves and scoring in natural logs.
from math import exp, fsum, isfinite, log, pi, sqrt

# Use pd as a short name for pandas, the table library.
import pandas as pd

# Build a table from a list of rows; columns gives the headings in order.
train = pd.DataFrame([
    # Each tuple gives hours, attendance percentage, assignment score and result.
    (2.0, 60, 45, "Fail"),
    (2.5, 65, 50, "Fail"),
    (3.0, 68, 52, "Fail"),
    (3.5, 70, 55, "Fail"),
    # The next six students passed, so their measurements fit the Pass curves.
    (4.0, 72, 58, "Pass"),
    (5.0, 75, 65, "Pass"),
    (5.5, 80, 70, "Pass"),
    (6.0, 82, 75, "Pass"),
    (6.5, 85, 78, "Pass"),
    (7.0, 88, 82, "Pass"),
], columns=["Study Hours", "Attendance (%)", "Assignment Score", "Result"])
# Pair the new student's measurements with their names, leaving Result unknown.
test = {"Study Hours": 4.5, "Attendance (%)": 74, "Assignment Score": 62}

# %% 2. Fit class distributions and score a student
# Define a function that fits a bell curve to each input within each class.
def fit_gaussian(data):
    # shape[1] counts columns; we need at least one input and one target.
    if data.empty or data.shape[1] < 2 or not data.columns.is_unique:
        # Stop if the table is empty, too narrow or has duplicate names.
        raise ValueError("Need rows and unique columns: features, then target.")
    # The slice [:-1] keeps all column names except the last.
    features = list(data.columns[:-1])
    # Index -1 selects the last column name, Result.
    target = data.columns[-1]
    # isna marks missing labels; any checks whether at least one is missing.
    if data[target].isna().any():
        # Without a label we cannot assign the row to a class.
        raise ValueError("Class labels must not be missing.")

    # Start two dictionaries: one for class shares, one for curve parameters.
    priors, parameters = {}, {}
    # Visit each distinct result once, in order of first appearance.
    for label in data[target].unique():
        # == marks matching rows; the outer brackets keep just that class.
        rows = data[data[target] == label]
        # Divide class size by total rows, e.g. 4/10 for Fail.
        priors[label] = len(rows) / len(data)
        # Give this class its own dictionary of fitted curves.
        parameters[label] = {}
        # Fit hours, attendance and assignment scores separately.
        for name in features:
            # This list comprehension converts each measurement to a float.
            values = [float(value) for value in rows[name]]
            # all requires every value to be finite, ruling out NaN and infinity.
            if not all(isfinite(value) for value in values):
                # The f-string inserts the offending column name.
                raise ValueError(f"Training feature {name} must be finite.")
            # fsum adds the measurements accurately; divide by their count.
            mean = fsum(values) / len(values)
            # ** 2 squares each distance from the mean; average over the class.
            variance = fsum((value - mean) ** 2 for value in values) / len(values)
            # Store the pair under its class and feature for later lookup.
            parameters[label][name] = mean, variance
    # Return the column names and both fitted dictionaries as one tuple.
    return features, target, priors, parameters


# Find the natural log of the bell curve's height at measurement x.
def gaussian_log_density(x, mean, variance):
    # Keep positive variances; use one billionth for zero to avoid dividing by zero.
    variance = variance if variance > 0 else 1e-9
    # The square root gives the standard deviation; z counts these from the mean.
    z = (x - mean) / sqrt(variance)
    # The logs set the peak height in log units; moving away subtracts z²/2.
    return -0.5 * (log(2 * pi) + log(variance) + z * z)


# Use the fitted curves to score one new student under each result.
def predict_gaussian(model, sample):
    # Unpack the model; _ holds the unused target name.
    features, _, priors, parameters = model
    # Compare sets of names so the order of the test inputs doesn't matter.
    if set(sample) != set(features):
        # Stop if any feature is missing or extra.
        raise ValueError("Supply exactly the fitted features.")
    # Build a dictionary that pairs each feature name with a numeric value.
    values = {name: float(sample[name]) for name in features}
    # .values() gives the measurements rather than their names.
    if not all(isfinite(value) for value in values.values()):
        # NaN or infinity would make the score unreliable.
        raise ValueError("Test features must be finite.")

    # Keep individual feature contributions separate from the class totals.
    log_densities, log_scores = {}, {}
    # items() yields each class together with its share of training rows.
    for label, prior in priors.items():
        # Map each feature to its log density for this class.
        log_densities[label] = {
            # * unpacks the stored pair into the mean and variance arguments.
            name: gaussian_log_density(values[name], *parameters[label][name])
            # Evaluate every measurement on its own fitted curve.
            for name in features
        }
        # Adding logs replaces multiplication so tiny products don't round to zero.
        log_scores[label] = log(prior) + fsum(log_densities[label].values())
    # Compare classes by log score, keeping the first on ties; return the details too.
    return max(log_scores, key=log_scores.get), log_densities, log_scores

# %% 3. Compare densities and predict the result
# Fit the curves using only the ten students with known results.
model = fit_gaussian(train)
# Give each of the four returned parts its own name.
features, target, priors, parameters = model
# Show which columns supply the measurements.
print("Identified features:", features)
# list(priors) gives the dictionary keys, here Fail and Pass.
print("Class variable:", target, "| Class labels:", list(priors))
# Inspect each class and its prior together.
for label, prior in priors.items():
    # \n starts a new line; .6g shows up to six significant digits.
    print(f"\nClass: {label} | Prior: {prior:.6g}")
    # The inner parentheses unpack each feature's pair of curve parameters.
    for name, (mean, variance) in parameters[label].items():
        # Add a note only for zero variance; otherwise use an empty string.
        note = " (uses 1e-9 when scoring)" if variance == 0 else ""
        # Show the fitted variance before any substitution for scoring.
        print(f"  {name}: mean = {mean:.6g}, variance = {variance:.6g}{note}")

# Separate the new student's measurements from the training statistics.
print("\nTest instance:")
# Visit the inputs in training column order.
for name in features:
    # Look up the test measurement by its feature name.
    print(f"  {name} = {test[name]}")

# Collect the winner, each feature's contribution and each class total.
prediction, log_densities, log_scores = predict_gaussian(model, test)
# Read each candidate result and its total log score.
for label, log_score in log_scores.items():
    # Group the next few lines under the class they describe.
    print(f"\nClass: {label}")
    # Inspect one measurement at a time within this class.
    for name in features:
        # exp undoes the natural log to show the curve height at the test value.
        print(f"  Density({name}={test[name]} | {label}) = {exp(log_densities[label][name]):.6g}")
    # Show the raw score alongside the log score used for comparison.
    print(f"  Naïve Bayes score = {exp(log_score):.6g} | log-score = {log_score:.6g}")
# Report the class with the highest log score.
print("\nPredicted class:", prediction)

# %% 4. Plot the fitted bell curves
# Use plt as a short name for Matplotlib's plotting functions.
import matplotlib.pyplot as plt

# Pick one feature so we can compare its two curves on the same axes.
name = "Study Hours"
# Extend the horizontal range one hour beyond each end of the training data.
low, high = train[name].min() - 1, train[name].max() + 1
# range(201) gives 0 through 200, dividing the range into 200 equal steps.
xs = [low + (high - low) * i / 200 for i in range(201)]
# figsize sets the drawing area to 6 inches wide by 3 inches tall.
plt.figure(figsize=(6, 3))
# Take each class name and its dictionary of fitted curves.
for label, stats in parameters.items():
    # Plot hours against curve heights from exp; label names the class in the legend.
    plt.plot(xs, [exp(gaussian_log_density(x, *stats[name])) for x in xs], label=label)
# Mark 4.5 hours with a black vertical line; "--" makes it dashed.
plt.axvline(test[name], color="black", linestyle="--", label=f"Test: {test[name]:g} h")
# Label the horizontal axis with the measurement and its unit.
plt.xlabel("Study hours")
# The vertical axis shows density, not the probability of an exact hour value.
plt.ylabel("Probability density")
# Tell readers the curves compare study hours within each class.
plt.title("Study-hour density within each class")
# Use the line labels to identify both classes and the test marker.
plt.legend()
# Adjust margins so the title and axis labels fit.
plt.tight_layout()
# Display the finished plot.
plt.show()
