import numpy as np
import matplotlib.pyplot as plt

def rbf(A, B, gamma=1.0):
    A2 = np.sum(A**2, axis=1)[:, None]
    B2 = np.sum(B**2, axis=1)[None, :]
    return np.exp(-gamma * (A2 + B2 - 2 * A @ B.T))

class KernelPerceptron:
    def __init__(self, gamma=1.0, epochs=50):
        self.gamma = gamma
        self.epochs = epochs

    def fit(self, X, y):
        self.X = X
        self.y = y.astype(float)
        n = len(X)
        self.alpha = np.zeros(n)
        K = rbf(X, X, self.gamma)
        for _ in range(self.epochs):
            errors = 0
            for i in range(n):
                pred = np.sign(self.alpha @ (K[:, i] * self.y) + 1e-12)
                if pred != self.y[i]:
                    self.alpha[i] += 1
                    errors += 1
            if errors == 0:
                break
        return self

    def decision_function(self, X_train, X_query):
        K = rbf(X_query, X_train, self.gamma)
        return K @ (self.alpha * self.y)

def make_circles(n=300):
    r1 = np.random.uniform(0.0, 1.0, n // 2)
    r2 = np.random.uniform(2.0, 3.0, n // 2)
    a1 = np.random.uniform(0, 2 * np.pi, n // 2)
    a2 = np.random.uniform(0, 2 * np.pi, n // 2)
    X = np.vstack([np.c_[r1 * np.cos(a1), r1 * np.sin(a1)],
                   np.c_[r2 * np.cos(a2), r2 * np.sin(a2)]])
    y = np.array([-1] * (n // 2) + [1] * (n // 2))
    return X, y

def make_xor(n=300):
    X = np.random.uniform(-3, 3, (n, 2))
    y = np.where(X[:, 0] * X[:, 1] > 0, 1, -1)
    return X, y

def plot(model, X, y, title, ax):
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 200),
                         np.linspace(y_min, y_max, 200))
    grid = np.c_[xx.ravel(), yy.ravel()]
    Z = model.decision_function(X, grid).reshape(xx.shape)
    ax.contourf(xx, yy, Z, levels=50, cmap="coolwarm", alpha=0.6)
    ax.contour(xx, yy, Z, levels=[0], colors="k", linewidths=2)
    ax.scatter(X[:, 0], X[:, 1], c=y, cmap="coolwarm", edgecolors="k", s=25)
    ax.set_title(title)

np.random.seed(0)
datasets = [("Concentric Circles", *make_circles()),
            ("XOR", *make_xor())]

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (name, X, y) in zip(axes, datasets):
    model = KernelPerceptron(gamma=1.0, epochs=50).fit(X, y)
    acc = np.mean(np.sign(model.decision_function(X, X)) == y)
    plot(model, X, y, f"{name} (acc={acc:.2f})", ax)
plt.tight_layout()
plt.show()
