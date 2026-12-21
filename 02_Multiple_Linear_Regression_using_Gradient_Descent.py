# %% 1. Generate and explore the three features
# Use plt for scatter plots and histograms.
import matplotlib.pyplot as plt
# Use np for array calculations across many rows at once.
import numpy as np
# Generate data with a known linear relationship plus random noise.
from sklearn.datasets import make_regression
# Use sklearn's least-squares fit as a check, not as our gradient descent.
from sklearn.linear_model import LinearRegression
# Split features and targets together so each row keeps its correct answer.
from sklearn.model_selection import train_test_split

# Generate 300 rows with three input columns, all three contributing to y.
X, y = make_regression(n_samples=300, n_features=3, n_informative=3,
                       # Add intercept 15 and noise with standard deviation 10; seed 7 repeats the data.
                       bias=15, noise=10, random_state=7)
# X.shape gives (rows, features); y has one target per row.
print("X shape:", X.shape, " y shape:", y.shape)

# Create a 2-row, 3-column grid of plots on a 10 by 5.4 inch figure.
fig, axes = plt.subplots(2, 3, figsize=(10, 5.4))
# Column indices start at zero, so j takes values 0, 1 and 2.
for j in range(3):
    # Top row: all values of feature j vs y; size 9 points² and 50% opacity show overlap.
    axes[0, j].scatter(X[:, j], y, s=9, alpha=0.5)
    # Add 1 to the zero-based index so the reader sees Feature 1, 2 or 3.
    axes[0, j].set(xlabel=f"Feature {j + 1}", ylabel="Target")
    # Bottom row: count the values in 16 equal-width intervals for this feature.
    axes[1, j].hist(X[:, j], bins=16)
    # Each bar's height is a count, not a target value.
    axes[1, j].set(xlabel=f"Feature {j + 1}", ylabel="Count")
# Adjust the gaps between panels so their labels do not overlap.
fig.tight_layout()
# Show the six feature plots together.
plt.show()

# Give the target distribution a separate 6 by 2.8 inch figure.
plt.figure(figsize=(6, 2.8))
# Divide the range of y into 16 bins and count rows in each.
plt.hist(y, bins=16)
# Label the horizontal axis with the quantity being grouped.
plt.xlabel("Target")
# Label the vertical axis with the number of samples per bin.
plt.ylabel("Count")
# Fit the labels inside the plot margins.
plt.tight_layout()
# Display the target histogram.
plt.show()

# %% 2. Split, standardize and fit with gradient descent
# Unpack the split into training and test inputs, then training and test answers.
X_train, X_test, y_train, y_test = train_test_split(
    # Reserve 20% for testing; seed 7 makes the shuffled split repeatable.
    X, y, test_size=0.2, random_state=7
)


# Allow each experiment to choose its own rows, learning rate and update count.
def fit_gd(X_fit, y_fit, rate, steps):
    # axis=0 combines rows, giving one training mean per feature column.
    mean = X_fit.mean(axis=0)
    # Measure each column's spread in its original units.
    scale = X_fit.std(axis=0)
    # Save the target's center so we can undo scaling later.
    y_mean = y_fit.mean()
    # The target has just one column, so its standard deviation is a single number.
    y_scale = y_fit.std()
    # NumPy subtracts and divides by the matching column statistics in every row.
    Z = (X_fit - mean) / scale
    # Measure each answer in standard deviations above or below its mean.
    target = (y_fit - y_mean) / y_scale

    # shape[1] counts columns; initialize one zero slope per feature.
    weights = np.zeros(Z.shape[1])
    # Begin with a zero intercept in standardized units.
    bias = 0.0
    # Save a history of the training objective for the convergence plot.
    losses = []
    # Run one update per iteration; _ means we don't use the iteration number.
    for _ in range(steps):
        # @ sums feature times weight per row; add the intercept and subtract the answer.
        error = Z @ weights + bias - target
        # Square each miss and average; dividing by 2 cancels the 2 in the derivative.
        losses.append(np.mean(error**2) / 2)
        # Z.T turns columns into rows; average each feature × error sum to get its slope update.
        weights = weights - rate * (Z.T @ error) / len(Z)
        # The intercept affects all predictions equally, so its gradient is the mean error.
        bias = bias - rate * error.mean()

    # Undo target and feature scaling to get slopes per original input unit.
    weights = y_scale * weights / scale
    # Restore the target mean and subtract the shift caused by centering the inputs.
    bias = y_mean + y_scale * bias - mean @ weights
    # Return the original-unit model plus the standardized loss history.
    return weights, bias, losses

# %% 3. Compare coefficients, learning rates and training sizes
# Define one error measure for comparing all the fitted models.
def mse(actual, predicted):
    # Square the misses so positive and negative errors cannot cancel.
    return np.mean((actual - predicted)**2)


# Fit with learning rate 0.1 for 300 updates and unpack the three results.
weights, bias, losses = fit_gd(X_train, y_train, 0.1, 300)
# Fit the library model on exactly the same training rows for a fair check.
library = LinearRegression().fit(X_train, y_train)
# Put both sets of coefficients under the same headings.
print("method         intercept    slopes")
# 9.3f aligns the intercept in width nine; round(3) rounds each slope for display.
print(f"gradient       {bias:9.3f}   {weights.round(3)}")
# sklearn stores the fitted constant in intercept_ and the slopes in coef_.
print(f"sklearn        {library.intercept_:9.3f}   {library.coef_.round(3)}")
# Predict on unscaled test rows using the converted slopes and intercept.
print("Test MSE:", round(mse(y_test, X_test @ weights + bias), 3))

# Put all four training curves on one 7 by 3.7 inch figure.
plt.figure(figsize=(7, 3.7))
# The table reports test MSE, while the plot tracks the training objective.
print("\nRate    Test MSE after 60 updates")
# Change only the step size to compare convergence speeds.
for rate in [0.01, 0.1, 0.5, 1.0]:
    # Each call starts from zero and gets the same budget of 60 updates.
    weights, bias, losses = fit_gd(X_train, y_train, rate, 60)
    # Show the rate with two decimals and the held-out MSE with three.
    print(f"{rate:4.2f}    {mse(y_test, X_test @ weights + bias):.3f}")
    # Use list indices as update numbers and label the curve by learning rate.
    plt.plot(losses, label=f"eta = {rate}")
# A log scale makes differences between small positive losses easier to see.
plt.yscale("log")
# Loss is recorded before each update, so the first point is at zero updates.
plt.xlabel("Updates completed")
# Distinguish half MSE on scaled training targets from test MSE in original units.
plt.ylabel("Training loss on standardized target")
# Identify each line using the labels supplied to plot.
plt.legend()
# Make space for axis labels.
plt.tight_layout()
# Display the learning-rate comparison.
plt.show()

# Keep the test data fixed to isolate the effect of training size.
print("Training rows    Test MSE (same holdout)")
# Increase the training sample count up to the full available training set.
for size in [30, 60, 120, len(X_train)]:
    # [:size] takes the first size entries, with matching slices for inputs and answers.
    weights, bias, losses = fit_gd(X_train[:size], y_train[:size], 0.1, 300)
    # Align the integer count in width 13 and report test error to three decimals.
    print(f"{size:13d}    {mse(y_test, X_test @ weights + bias):.3f}")
