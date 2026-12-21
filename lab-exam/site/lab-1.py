import matplotlib.pyplot as plt
import numpy as np


def descent(slope, start, rate, steps):
    x = start
    path = [x]  # Index 0 is the starting point; each later index is one update.
    for _ in range(steps):
        x = x - rate * slope(x)  # Move against the slope.
        path.append(x)
    return path


def f(x):
    return 3 * x**2 - 6 * x + 8  # Minimum is at x = 1, f(1) = 5.


def df(x):
    return 6 * x - 6  # Derivative of f(x).


for rate in [0.1, 0.01]:
    path = descent(df, 0, rate, 300)  # Run plenty of steps to see convergence.
    print(f"\nLearning rate = {rate}")
    print("step       x        f(x)")
    for step in range(6):
        x = path[step]
        print(f"{step:4d} {x:9.6f} {f(x):10.6f}")
    # Finite arithmetic never reaches 5 exactly; count steps to a small tolerance.
    for step, x in enumerate(path):
        if f(x) - 5 <= 0.000001:
            print("First step within tolerance:", step)
            break

# Next cell

# The error shrinks only while |1 - 6*eta| < 1, so eta < 1/3.
fig, (stable, unstable) = plt.subplots(1, 2, figsize=(10, 3.4))
for rate in [0.01, 0.1, 0.5, 1.0]:
    path = descent(df, 0, rate, 25)
    values = [f(x) for x in path]
    ax = stable if rate < 1 / 3 else unstable
    ax.plot(values, label=f"eta = {rate}")
    print(f"eta={rate:4g}  error multiplier={1 - 6 * rate:5.2f}  "
          f"f(x) after 5 updates={values[5]:.6g}")

stable.axhline(5, color="gray", linestyle="--", label="minimum")
stable.set_title("Rates that converge")
unstable.set_title("Rates that diverge (log y-axis)")
unstable.set_yscale("log")
for ax in [stable, unstable]:
    ax.set(xlabel="Update number", ylabel="f(x)")
    ax.legend()
fig.tight_layout()
plt.show()

# Next cell

def g(x):
    return x**4 - 3 * x**3 + 2


def dg(x):
    return 4 * x**3 - 9 * x**2  # Zero at x = 0 (flat inflection) and 2.25 (minimum).


xs = np.linspace(-1.2, 2.7, 400)
plt.figure(figsize=(7, 3.6))
plt.plot(xs, g(xs), label="g(x)")
# Starting on the left of the flat point stalls near 0; starting on the right finds 2.25.
for start in [-1, 2.5]:
    path = descent(dg, start, 0.01, 5000)
    end = path[-1]
    print(f"start={start:4g}  end={end:.6f}  g(end)={g(end):.6f}")
    plt.scatter(start, g(start), marker="x", s=75, label=f"Start: {start}")
    plt.scatter(end, g(end), s=42, label=f"End from {start}")
plt.xlabel("x")
plt.ylabel("g(x)")
plt.legend(ncol=2)
plt.tight_layout()
plt.show()
