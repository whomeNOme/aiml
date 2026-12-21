# %% 1. Generate and split noisy sine data
# Use np as a short name for NumPy's array and math tools.
import numpy as np
# Use plt to create and display plots.
import matplotlib.pyplot as plt

# Seed 42 makes the noise and shuffle repeatable.
rng = np.random.default_rng(42)
# Space 200 inputs evenly across one sine cycle, including both ends.
x = np.linspace(0, 2 * np.pi, 200)
# Add one random offset per input, with mean 0 and standard deviation 0.15.
y = np.sin(x) + rng.normal(0, 0.15, size=x.size)
# Shuffle row numbers so the test set isn't just the end of the cycle.
order = rng.permutation(x.size)
# [:160] takes the first 160 indices; [160:] takes the remaining 40.
train, test = order[:160], order[160:]
# Use those indices to keep each target paired with its input.
y_train, y_test = y[train], y[test]
# An f-string inserts each array's element count inside the braces.
print(f'Train: {train.size}; test: {test.size}')

# Create a 7 by 3.4 inch figure and one plotting area.
fig, ax = plt.subplots(figsize=(7, 3.4))
# Plot training pairs as dots; s sets area in square points.
ax.scatter(x[train], y_train, s=12, label='Train')
# Use slightly larger dots for the fewer test points.
ax.scatter(x[test], y_test, s=16, label='Test')
# Name both axes and show that x is measured in radians.
ax.set(xlabel='x (radians)', ylabel='y', title='Noisy sine data')
# Match each dot color to its label.
ax.legend()
# Adjust margins to fit the axis labels and title.
fig.tight_layout()
# Display the finished scatter plot.
plt.show()

# %% 2. Build and normalize the power columns
# Learn the input center and standard deviation from training rows only.
x_mean, x_scale = x[train].mean(), x[train].std()
# arange excludes 10, giving exponents 1 through 9.
powers = np.arange(1, 10)

# Define how to turn a list of input values into nine power columns.
def input_powers(values):
    # Express each input's distance from the mean in standard deviations.
    t = (values - x_mean) / x_scale
    # None makes t a column so ** applies all nine exponents to each row.
    return t[:, None] ** powers

# Build the columns before measuring how much each power varies.
train_powers = input_powers(x[train])
# axis=0 works down the rows, giving one mean and spread per power.
power_mean, power_scale = train_powers.mean(axis=0), train_powers.std(axis=0)

# Use the same feature recipe for training, testing and plotting.
def design(values):
    # Scale each power separately so large powers don't dominate the updates.
    scaled = (input_powers(values) - power_mean) / power_scale
    # Put ones first so the first weight adds a constant to every prediction.
    return np.column_stack((np.ones(values.size), scaled))

# Apply the training scales to both sets of inputs.
A_train, A_test = design(x[train]), design(x[test])
# Each shape is (number of rows, number of columns).
print('Design matrix shapes:', A_train.shape, A_test.shape)
# :.6f displays six digits after the decimal point.
print(f'Input mean = {x_mean:.6f}; input std = {x_scale:.6f}')
# zip pairs each mean with its spread; enumerate numbers powers from 1.
for j, (mean, scale) in enumerate(zip(power_mean, power_scale), start=1):
    # Show the training statistics used to scale this power.
    print(f't^{j}: training mean = {mean:.6f}, training std = {scale:.6f}')

# %% 3. Fit degrees 0 through 9
# Define one error measure for both training and test predictions.
def mse(actual, predicted):
    # Square each miss before averaging so opposite signs can't cancel.
    return np.mean((predicted - actual) ** 2)

# Default to 25,000 updates; the underscore just separates digits.
def fit_gd(A, y, steps=25_000):
    # Unpack the matrix dimensions into row and feature counts.
    n, columns = A.shape
    # Take smaller steps as more standardized columns contribute.
    rate = 1.0 / columns
    # Start with one zero weight per column, including the intercept.
    w = np.zeros(columns)
    # Repeat the update; _ means we don't need the step number.
    for _ in range(steps):
        # @ sums each row's weighted features; subtract its actual target.
        error = A @ w - y
        # A.T turns columns into rows to average feature times error per weight.
        gradient = A.T @ error / n
        # Move opposite the gradient to reduce half the mean squared error.
        w = w - rate * gradient
    # Give the caller the final weights.
    return w

# Keep separate lists of coefficients and errors, indexed by degree.
weights, train_mse, test_mse = [], [], []
# range(10) tries degrees 0 through 9.
for degree in range(10):
    # Count the constant column as well as the powers.
    k = degree + 1
    # [:, :k] keeps every row but only the first k columns.
    w = fit_gd(A_train[:, :k], y_train)
    # Save this degree's weights for drawing its curve later.
    weights.append(w)
    # Measure the fit on the rows that determined the weights.
    train_mse.append(mse(y_train, A_train[:, :k] @ w))
    # Reuse those weights on unseen rows without fitting again.
    test_mse.append(mse(y_test, A_test[:, :k] @ w))
    # Number the weights from 0 and join signed six-decimal values with commas.
    terms = ', '.join(f'w{j}={value:+.6f}' for j, value in enumerate(w))
    # Print one coefficient list per degree.
    print(f'Degree {degree}: {terms}')

# Start a new line to explain which feature each coefficient multiplies.
print('\nw0 multiplies 1; wj multiplies standardized t^j for j >= 1.')

# %% 4. Plot all ten fitted curves
# Predict at 400 ordered inputs so connected points trace a smooth curve.
grid = np.linspace(x.min(), x.max(), 400)
# Compute all nine powers once using the training scales.
A_grid = design(grid)
# Arrange 2 rows of 5 panels on a 13 by 5.4 inch figure with matching scales.
fig, axes = plt.subplots(2, 5, figsize=(13, 5.4), sharex=True, sharey=True)
# Pair panels in row order with saved weights, numbering degrees from 0.
for degree, (ax, w) in enumerate(zip(axes.flat, weights)):
    # Small gray dots at 35% opacity keep the fitted curve visible.
    ax.scatter(x, y, s=7, alpha=0.35, color='gray', label='Original data')
    # Use only this degree's columns and connect its predictions in blue.
    ax.plot(grid, A_grid[:, :degree + 1] @ w, color='tab:blue', label='GD fit')
    # Identify the model above its panel.
    ax.set_title(f'Degree {degree}')
# Put one 8-point legend in the top-left panel.
axes[0, 0].legend(fontsize=8)
# Label the shared horizontal axis below all panels.
fig.supxlabel('x (radians)')
# Place one vertical label beside the whole grid.
fig.supylabel('y')
# Give all ten fits a common title.
fig.suptitle('Polynomial GD fits on the original noisy sine data')
# Leave room between panels for their titles.
fig.tight_layout()
# Display the ten fits together.
plt.show()

# %% 5. Compare training and test errors
# > right-aligns headings in fields 6, 11 and 11 characters wide.
print(f'{"Degree":>6} {"Train MSE":>11} {"Test MSE":>11}')
# Pair training and test errors and use their list index as the degree.
for degree, (tr, te) in enumerate(zip(train_mse, test_mse)):
    # Print an integer degree and both errors to six decimal places.
    print(f'{degree:6d} {tr:11.6f} {te:11.6f}')
# argmin and argmax locate the smallest and largest test errors by index.
best, worst = int(np.argmin(test_mse)), int(np.argmax(test_mse))
# Look up the lowest error using its degree.
print(f'Best on this test split: degree {best} (MSE {test_mse[best]:.6f})')
# Report the other extreme on the same test rows.
print(f'Worst on this test split: degree {worst} (MSE {test_mse[worst]:.6f})')

# Use one 7 by 3.5 inch figure to compare both error series.
fig, ax = plt.subplots(figsize=(7, 3.5))
# 'o-' connects circular training markers with a solid line.
ax.plot(range(10), train_mse, 'o-', label='Train MSE')
# 's-' uses squares to distinguish the test errors.
ax.plot(range(10), test_mse, 's-', label='Test MSE')
# Put model degree on the horizontal axis and error on the vertical axis.
ax.set(xlabel='Polynomial degree', ylabel='Mean squared error',
       # Mark every integer degree from 0 to 9 and title the comparison.
       xticks=range(10), title='Error versus polynomial degree')
# Identify the two lines by their labels.
ax.legend()
# Fit the tick labels and titles within the figure.
fig.tight_layout()
# Display the error comparison.
plt.show()
