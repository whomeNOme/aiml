import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

# Binary labels: 0 or 1. Three informative features.
X, y = make_classification(n_samples=1000, n_features=3, n_informative=3,
                           n_redundant=0, n_clusters_per_class=1,
                           class_sep=1.2, flip_y=0.04, random_state=7)
# stratify=y keeps the same class mix in train and test.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)
n = X_train.shape[0]
print(f'Train: {X_train.shape}; test: {X_test.shape}; n = {n}')
print('Train class counts [0, 1]:', np.bincount(y_train))
print('Test class counts  [0, 1]:', np.bincount(y_test))

# Next cell

def sigmoid(z):
    # 1 / (1 + exp(-z)), written to avoid overflow for large |z|.
    return np.exp(-np.logaddexp(0.0, -z))

def bce(y, z):
    # Binary cross-entropy from raw scores; numerically stable log(1 + exp(...)).
    return np.logaddexp(0.0, (1 - 2 * y) * z).mean()

def fit_logistic(X, y, rate=0.2, steps=2500):
    m, features = X.shape
    mean, scale = X.mean(axis=0), X.std(axis=0)
    scale[scale == 0] = 1.0  # A constant feature centers to zero.
    A = (X - mean) / scale
    w, b = np.zeros(features), 0.0
    for _ in range(steps):
        # For sigmoid + BCE, the gradient of the loss is simply (p - y).
        residual = sigmoid(A @ w + b) - y
        w -= rate * (A.T @ residual / m)  # Average over m training rows.
        b -= rate * residual.mean()
    return mean, scale, w, b

def scores(X, model):
    # Apply the training normalization before computing the linear score.
    mean, scale, w, b = model
    return ((X - mean) / scale) @ w + b

model = fit_logistic(X_train, y_train)
z_train = scores(X_train, model)
print('Weights (standardized feature basis):', model[2])
print(f'Bias: {model[3]:+.4f}')
print(f'Train BCE: {np.log(2):.4f} at initialization -> {bce(y_train, z_train):.4f} after GD')

# Next cell

def predict(X, model, threshold=0.5):
    # Turn probabilities into 0/1 labels at the chosen threshold.
    return (sigmoid(scores(X, model)) >= threshold).astype(int)

def binary_metrics(y, pred):
    # Treat class 1 as positive; build the four outcome counts.
    positive, flagged = y == 1, pred == 1
    tp = np.count_nonzero(positive & flagged)
    fp = np.count_nonzero(~positive & flagged)
    fn = np.count_nonzero(positive & ~flagged)
    tn = np.count_nonzero(~positive & ~flagged)
    # Guard undefined fractions (no predicted positives / no actual positives).
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    return (tp + tn) / y.size, precision, recall, f1, (tp, fp, fn, tn)

train_pred = predict(X_train, model)
test_pred = predict(X_test, model)
accuracy, precision, recall, f1, counts = binary_metrics(y_test, test_pred)
print('First five test labels:     ', y_test[:5])
print('First five test predictions:', test_pred[:5])
print(f'Train accuracy: {np.mean(train_pred == y_train):.3f}')
print(f'Test accuracy={accuracy:.3f}, precision={precision:.3f}, '
      f'recall={recall:.3f}, F1={f1:.3f}')
print('Test counts (TP, FP, FN, TN):', counts)

# Next cell

# 10%, 20%, ..., 100% of training rows; keep the same test set each time.
sizes = np.arange(1, 11) * n // 10
f1_values = []
print(f'{"% of n":>6} {"Rows":>5} {"Class 1":>8} {"Test F1":>8}')
for tenth, m in enumerate(sizes, start=1):
    # Fit on a nested prefix; reuse the full model at 100%.
    subset_model = model if m == n else fit_logistic(X_train[:m], y_train[:m])
    labels = predict(X_test, subset_model)
    _, _, _, score, _ = binary_metrics(y_test, labels)
    f1_values.append(score)
    print(f'{10 * tenth:6d} {m:5d} {y_train[:m].sum():8d} {score:8.3f}')

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(sizes, f1_values, 'o-', label='Same 200 test rows')
ax.set(xlabel='Number of training examples (m)', ylabel='Test F1',
       xticks=sizes, title='Training size versus holdout F1')
ax.legend()
fig.tight_layout()
plt.show()
