import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_regression
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# Synthetic data: three informative features and a noisy numeric target.
X, y = make_regression(n_samples=300, n_features=3, n_informative=3,
                       bias=15, noise=10, random_state=7)
print("X shape:", X.shape, " y shape:", y.shape)

# Top row: feature vs target. Bottom row: histogram of each feature.
fig, axes = plt.subplots(2, 3, figsize=(10, 5.4))
for j in range(3):
    axes[0, j].scatter(X[:, j], y, s=9, alpha=0.5)
    axes[0, j].set(xlabel=f"Feature {j + 1}", ylabel="Target")
    axes[1, j].hist(X[:, j], bins=16)
    axes[1, j].set(xlabel=f"Feature {j + 1}", ylabel="Count")
fig.tight_layout()
plt.show()

plt.figure(figsize=(6, 2.8))
plt.hist(y, bins=16)
plt.xlabel("Target")
plt.ylabel("Count")
plt.tight_layout()
plt.show()

# Next cell

# Hold out 20% so we can check predictions on rows not used for fitting.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=7
)


def fit_gd(X_fit, y_fit, rate, steps):
    # Compute normalization from training rows only.
    mean = X_fit.mean(axis=0)
    scale = X_fit.std(axis=0)
    y_mean = y_fit.mean()
    y_scale = y_fit.std()
    Z = (X_fit - mean) / scale
    target = (y_fit - y_mean) / y_scale

    # Start with zero slopes and zero intercept.
    weights = np.zeros(Z.shape[1])
    bias = 0.0
    losses = []
    for _ in range(steps):
        error = Z @ weights + bias - target  # Prediction minus actual.
        losses.append(np.mean(error**2) / 2)  # Half MSE avoids a factor of 2.
        # Batch gradient: average each feature's (feature * error), and the error.
        weights = weights - rate * (Z.T @ error) / len(Z)
        bias = bias - rate * error.mean()

    # Convert from standardized units back to the original units.
    weights = y_scale * weights / scale
    bias = y_mean + y_scale * bias - mean @ weights
    return weights, bias, losses

# Next cell

def mse(actual, predicted):
    return np.mean((actual - predicted)**2)  # Squared misses, averaged over rows.


# Compare our gradient-descent coefficients with sklearn fitted on the same rows.
weights, bias, losses = fit_gd(X_train, y_train, 0.1, 300)
library = LinearRegression().fit(X_train, y_train)
print("method         intercept    slopes")
print(f"gradient       {bias:9.3f}   {weights.round(3)}")
print(f"sklearn        {library.intercept_:9.3f}   {library.coef_.round(3)}")
print("Test MSE:", round(mse(y_test, X_test @ weights + bias), 3))

# Try different learning rates with the same data and iteration budget.
plt.figure(figsize=(7, 3.7))
print("\nRate    Test MSE after 60 updates")
for rate in [0.01, 0.1, 0.5, 1.0]:
    weights, bias, losses = fit_gd(X_train, y_train, rate, 60)
    print(f"{rate:4.2f}    {mse(y_test, X_test @ weights + bias):.3f}")
    plt.plot(losses, label=f"eta = {rate}")
plt.yscale("log")
plt.xlabel("Updates completed")
plt.ylabel("Training loss on standardized target")
plt.legend()
plt.tight_layout()
plt.show()

# Train on larger prefixes of the training set; always test on the same holdout.
print("Training rows    Test MSE (same holdout)")
for size in [30, 60, 120, len(X_train)]:
    weights, bias, losses = fit_gd(X_train[:size], y_train[:size], 0.1, 300)
    print(f"{size:13d}    {mse(y_test, X_test @ weights + bias):.3f}")
