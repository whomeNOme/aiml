# %% 1. Quadratic descent and stopping tolerance
# Use plt as the short name for Matplotlib's plotting functions.
import matplotlib.pyplot as plt
# NumPy lets us evaluate a function at many x values at once.
import numpy as np


# Pass the derivative itself as slope so this loop works for either function.
def descent(slope, start, rate, steps):
    # Start a fresh run at the supplied x, independent of earlier runs.
    x = start
    # Store the start at index 0 so path[k] means x after k updates.
    path = [x]
    # Repeat exactly steps times; _ means we don't need the counter.
    for _ in range(steps):
        # Subtract the slope times the learning rate: a negative slope moves x right.
        x = x - rate * slope(x)
        # Append the new value without losing the earlier positions.
        path.append(x)
    # Return the entire history so we can inspect and plot it.
    return path


# Define the quadratic whose minimum we want to find.
def f(x):
    # ** means exponentiation; this expression also equals 3*(x-1)**2 + 5.
    return 3 * x**2 - 6 * x + 8


# Define the derivative, which tells us the local slope.
def df(x):
    # The power rule gives 6x from 3x², -6 from -6x and 0 from 8.
    return 6 * x - 6


# Compare two step sizes while keeping the initial x fixed.
for rate in [0.1, 0.01]:
    # Pass df without parentheses; descent will call it at each new x.
    path = descent(df, 0, rate, 300)
    # The f-string inserts rate into the heading; \n starts a new line.
    print(f"\nLearning rate = {rate}")
    # Label the update number, position and objective value.
    print("step       x        f(x)")
    # range(6) gives 0 through 5: the start plus five updates.
    for step in range(6):
        # Square brackets look up the saved position at this update.
        x = path[step]
        # 4d uses width 4 for the step; 9.6f and 10.6f show six decimals in widths 9 and 10.
        print(f"{step:4d} {x:9.6f} {f(x):10.6f}")
    # enumerate pairs each stored x with its step number, starting at zero.
    for step, x in enumerate(path):
        # Since the minimum is 5, stop within one millionth rather than testing equality.
        if f(x) - 5 <= 0.000001:
            # Report how many updates this rate needed.
            print("First step within tolerance:", step)
            # Exit the inner search immediately so we only report the first match.
            break

# %% 2. Compare four learning rates
# Make one row of two panels on a figure 10 inches wide and 3.4 inches tall.
fig, (stable, unstable) = plt.subplots(1, 2, figsize=(10, 3.4))
# Include both small rates and the two large rates from the question.
for rate in [0.01, 0.1, 0.5, 1.0]:
    # Start at zero each time and compare the same 25 updates.
    path = descent(df, 0, rate, 25)
    # A list comprehension converts each position x into its height f(x).
    values = [f(x) for x in path]
    # For positive rates, |1 - 6*rate| < 1 exactly when rate < 1/3.
    ax = stable if rate < 1 / 3 else unstable
    # With no x list, plot uses indices 0...25; label names the curve in the legend.
    ax.plot(values, label=f"eta = {rate}")
    # The multiplier tells how x-1 changes each step; a negative sign means crossing 1.
    print(f"eta={rate:4g}  error multiplier={1 - 6 * rate:5.2f}  "
          # Index 5 is the fifth update; .6g shows up to six significant digits.
          f"f(x) after 5 updates={values[5]:.6g}")

# Draw a gray dashed horizontal line at the exact minimum height, y=5.
stable.axhline(5, color="gray", linestyle="--", label="minimum")
# Title the left panel for runs whose errors shrink.
stable.set_title("Rates that converge")
# Tell the reader that the right panel uses a different vertical scale.
unstable.set_title("Rates that diverge (log y-axis)")
# Equal vertical steps now represent equal ratios, making huge values readable.
unstable.set_yscale("log")
# Apply the same labels and legend settings to both panels.
for ax in [stable, unstable]:
    # Horizontal position counts updates; vertical position shows function value.
    ax.set(xlabel="Update number", ylabel="f(x)")
    # Build a key from the label arguments on the lines.
    ax.legend()
# Adjust spacing so the panel labels fit inside the figure.
fig.tight_layout()
# Display the finished comparison.
plt.show()

# %% 3. Quartic descent from two starting points
# Switch to the second function without changing the descent algorithm.
def g(x):
    # Raise x to powers four and three before multiplying by coefficients.
    return x**4 - 3 * x**3 + 2


# Supply the new function's derivative to the same loop.
def dg(x):
    # Factoring this slope as x²(4x-9) gives stationary points 0 and 2.25.
    return 4 * x**3 - 9 * x**2


# Sample 400 evenly spaced positions from -1.2 to 2.7 to draw a smooth curve.
xs = np.linspace(-1.2, 2.7, 400)
# Make a fresh plotting area 7 inches wide and 3.6 inches tall.
plt.figure(figsize=(7, 3.6))
# NumPy evaluates g at all 400 positions; label supplies the legend entry.
plt.plot(xs, g(xs), label="g(x)")
# Change only the start to see why the runs end at different places.
for start in [-1, 2.5]:
    # Give both runs 5,000 small updates because the slope gets tiny near zero.
    path = descent(dg, start, 0.01, 5000)
    # Negative indices count from the end, so -1 gets the last saved x.
    end = path[-1]
    # Print the start compactly and show the final x and height to six decimals.
    print(f"start={start:4g}  end={end:.6f}  g(end)={g(end):.6f}")
    # Mark the starting coordinates with a cross; s is marker size in points squared.
    plt.scatter(start, g(start), marker="x", s=75, label=f"Start: {start}")
    # Mark the final coordinates with a smaller dot and identify its starting run.
    plt.scatter(end, g(end), s=42, label=f"End from {start}")
# Label the horizontal coordinate with the variable we update.
plt.xlabel("x")
# Label the vertical coordinate with the value being minimized.
plt.ylabel("g(x)")
# Arrange the curve and point labels in two columns to save vertical space.
plt.legend(ncol=2)
# Keep the axis labels inside the figure.
plt.tight_layout()
# Show both runs on the same curve.
plt.show()
