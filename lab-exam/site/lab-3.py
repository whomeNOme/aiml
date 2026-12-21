import numpy as np
import matplotlib.pyplot as plt

# Target is a sine curve plus small Gaussian noise.
rng = np.random.default_rng(42)
x = np.linspace(0, 2 * np.pi, 200)
y = np.sin(x) + rng.normal(0, 0.15, size=x.size)
# Shuffle before splitting because x is sorted.
order = rng.permutation(x.size)
train, test = order[:160], order[160:]
y_train, y_test = y[train], y[test]
print(f'Train: {train.size}; test: {test.size}')

fig, ax = plt.subplots(figsize=(7, 3.4))
ax.scatter(x[train], y_train, s=12, label='Train')
ax.scatter(x[test], y_test, s=16, label='Test')
ax.set(xlabel='x (radians)', ylabel='y', title='Noisy sine data')
ax.legend()
fig.tight_layout()
plt.show()

# Next cell

# Standardize x first, then build powers t^1 ... t^9.
x_mean, x_scale = x[train].mean(), x[train].std()
powers = np.arange(1, 10)

def input_powers(values):
    t = (values - x_mean) / x_scale
    return t[:, None] ** powers  # One row per input, one column per power.

# Learn the mean and scale of each power from training data only.
train_powers = input_powers(x[train])
power_mean, power_scale = train_powers.mean(axis=0), train_powers.std(axis=0)

def design(values):
    scaled = (input_powers(values) - power_mean) / power_scale
    # Column 0 is the intercept (always 1); the rest are powers t^1 ... t^9.
    return np.column_stack((np.ones(values.size), scaled))

A_train, A_test = design(x[train]), design(x[test])
print('Design matrix shapes:', A_train.shape, A_test.shape)
print(f'Input mean = {x_mean:.6f}; input std = {x_scale:.6f}')
for j, (mean, scale) in enumerate(zip(power_mean, power_scale), start=1):
    print(f't^{j}: training mean = {mean:.6f}, training std = {scale:.6f}')

# Next cell

def mse(actual, predicted):
    return np.mean((predicted - actual) ** 2)

def fit_gd(A, y, steps=25_000):
    n, columns = A.shape
    rate = 1.0 / columns  # Conservative stable step for standardized columns.
    w = np.zeros(columns)
    for _ in range(steps):
        error = A @ w - y
        gradient = A.T @ error / n  # (1/n) * A^T * (prediction - actual)
        w = w - rate * gradient
    return w

# Degree M uses the first M+1 columns: intercept plus powers up to t^M.
weights, train_mse, test_mse = [], [], []
for degree in range(10):
    k = degree + 1
    w = fit_gd(A_train[:, :k], y_train)
    weights.append(w)
    train_mse.append(mse(y_train, A_train[:, :k] @ w))
    test_mse.append(mse(y_test, A_test[:, :k] @ w))
    terms = ', '.join(f'w{j}={value:+.6f}' for j, value in enumerate(w))
    print(f'Degree {degree}: {terms}')

print('\nw0 multiplies 1; wj multiplies standardized t^j for j >= 1.')

# Next cell

# Show all ten fitted curves on the same axes scale for comparison.
grid = np.linspace(x.min(), x.max(), 400)
A_grid = design(grid)
fig, axes = plt.subplots(2, 5, figsize=(13, 5.4), sharex=True, sharey=True)
for degree, (ax, w) in enumerate(zip(axes.flat, weights)):
    ax.scatter(x, y, s=7, alpha=0.35, color='gray', label='Original data')
    ax.plot(grid, A_grid[:, :degree + 1] @ w, color='tab:blue', label='GD fit')
    ax.set_title(f'Degree {degree}')
axes[0, 0].legend(fontsize=8)
fig.supxlabel('x (radians)')
fig.supylabel('y')
fig.suptitle('Polynomial GD fits on the original noisy sine data')
fig.tight_layout()
plt.show()

# Next cell

print(f'{"Degree":>6} {"Train MSE":>11} {"Test MSE":>11}')
for degree, (tr, te) in enumerate(zip(train_mse, test_mse)):
    print(f'{degree:6d} {tr:11.6f} {te:11.6f}')
# Rank on unseen rows: lowest and highest test MSE for this split.
best, worst = int(np.argmin(test_mse)), int(np.argmax(test_mse))
print(f'Best on this test split: degree {best} (MSE {test_mse[best]:.6f})')
print(f'Worst on this test split: degree {worst} (MSE {test_mse[worst]:.6f})')

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(range(10), train_mse, 'o-', label='Train MSE')
ax.plot(range(10), test_mse, 's-', label='Test MSE')
ax.set(xlabel='Polynomial degree', ylabel='Mean squared error',
       xticks=range(10), title='Error versus polynomial degree')
ax.legend()
fig.tight_layout()
plt.show()
