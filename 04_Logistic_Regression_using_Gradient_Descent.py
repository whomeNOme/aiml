# %% 1. Create the binary dataset and split it
# Use np for NumPy's array operations and math functions.
import numpy as np
# Use plt to draw the training-size comparison.
import matplotlib.pyplot as plt
# Import a generator for labeled examples, not a fitted classifier.
from sklearn.datasets import make_classification
# Import a splitter that keeps feature rows paired with their labels.
from sklearn.model_selection import train_test_split

# Generate 1,000 rows of three informative features (X) and binary labels (y).
X, y = make_classification(n_samples=1000, n_features=3, n_informative=3,
                           # Add no redundant features; use one cluster per class.
                           n_redundant=0, n_clusters_per_class=1,
                           # Widen separation, randomly reassign 4% of labels on average, and seed the draw.
                           class_sep=1.2, flip_y=0.04, random_state=7)
# Unpack the two feature tables and their matching label arrays.
X_train, X_test, y_train, y_test = train_test_split(
    # Reserve 20%, keep class proportions similar and repeat the split with seed 42.
    X, y, test_size=0.2, stratify=y, random_state=42
)
# The first dimension counts training rows, not features.
n = X_train.shape[0]
# Insert each (rows, features) shape and the training count into the string.
print(f'Train: {X_train.shape}; test: {X_test.shape}; n = {n}')
# bincount counts zeros in slot 0 and ones in slot 1.
print('Train class counts [0, 1]:', np.bincount(y_train))
# Compare the test class mix with the training mix.
print('Test class counts  [0, 1]:', np.bincount(y_test))

# %% 2. Fit sigmoid probabilities with gradient descent
# Convert each raw score z into a probability for class 1.
def sigmoid(z):
    # Taking the log of the denominator first avoids overflow in 1 / (1 + exp(-z)).
    return np.exp(-np.logaddexp(0.0, -z))

# Measure how much probability the model gives the correct labels.
def bce(y, z):
    # Use +z for label 0 and -z for label 1, then average log(1 + exp(signed score)).
    return np.logaddexp(0.0, (1 - 2 * y) * z).mean()

# Unless overridden, take 2,500 gradient steps at learning rate 0.2.
def fit_logistic(X, y, rate=0.2, steps=2500):
    # Count only the rows and columns passed to this fit.
    m, features = X.shape
    # axis=0 computes a mean and standard deviation down each column.
    mean, scale = X.mean(axis=0), X.std(axis=0)
    # Replace zero scales with 1 so a constant column stays zero after centering.
    scale[scale == 0] = 1.0
    # Express each feature's distance from its mean in standard deviations.
    A = (X - mean) / scale
    # Zero weights and bias give every row a starting probability of 0.5.
    w, b = np.zeros(features), 0.0
    # Repeat the updates; _ means the step number isn't needed.
    for _ in range(steps):
        # @ forms weighted sums; probability minus label gives the loss slope per score.
        residual = sigmoid(A @ w + b) - y
        # A.T groups values by feature; -= subtracts the scaled mean gradient.
        w -= rate * (A.T @ residual / m)
        # The bias adds equally to every score, so just average the same residuals.
        b -= rate * residual.mean()
    # Save the training scales alongside the fitted weights and bias.
    return mean, scale, w, b

# Compute raw scores for any rows using a fitted model.
def scores(X, model):
    # Unpack the four values in the order returned by fit_logistic.
    mean, scale, w, b = model
    # Reuse the training scales before multiplying by weights and adding bias.
    return ((X - mean) / scale) @ w + b

# Fit on all training rows without using any test labels.
model = fit_logistic(X_train, y_train)
# Recompute scores with the final weights for the loss comparison.
z_train = scores(X_train, model)
# Index 2 selects the third returned value, the weight vector.
print('Weights (standardized feature basis):', model[2])
# +.4f shows the bias sign and four decimal places.
print(f'Bias: {model[3]:+.4f}')
# At probability 0.5 either label costs log(2); compare with the fitted loss.
print(f'Train BCE: {np.log(2):.4f} at initialization -> {bce(y_train, z_train):.4f} after GD')

# %% 3. Predict labels and calculate metrics
# Default to predicting class 1 at probabilities of 0.5 or higher.
def predict(X, model, threshold=0.5):
    # >= tests each probability; astype(int) turns True into 1 and False into 0.
    return (sigmoid(scores(X, model)) >= threshold).astype(int)

# Compare the true and predicted labels row by row.
def binary_metrics(y, pred):
    # == makes two True/False arrays: actual positives and predicted positives.
    positive, flagged = y == 1, pred == 1
    # & requires both conditions; count the positives correctly flagged.
    tp = np.count_nonzero(positive & flagged)
    # ~ reverses True and False, so these flags are false alarms.
    fp = np.count_nonzero(~positive & flagged)
    # Count actual positives the model missed.
    fn = np.count_nonzero(positive & ~flagged)
    # Count negatives the model correctly left unflagged.
    tn = np.count_nonzero(~positive & ~flagged)
    # What fraction of flags were right? Use 0 if there were no flags.
    precision = tp / (tp + fp) if tp + fp else 0.0
    # What fraction of actual positives were found? Use 0 if none existed.
    recall = tp / (tp + fn) if tp + fn else 0.0
    # Compute the harmonic mean from counts, avoiding division by zero.
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    # Accuracy counts both kinds of correct answers; group the four counts last.
    return (tp + tn) / y.size, precision, recall, f1, (tp, fp, fn, tn)

# Predict on familiar rows to measure training accuracy.
train_pred = predict(X_train, model)
# Use the same model and cutoff on unseen rows.
test_pred = predict(X_test, model)
# Unpack the four test metrics and the tuple of outcome counts.
accuracy, precision, recall, f1, counts = binary_metrics(y_test, test_pred)
# [:5] selects positions 0 through 4.
print('First five test labels:     ', y_test[:5])
# Show predictions in matching order for a direct comparison.
print('First five test predictions:', test_pred[:5])
# Averaging True (1) and False (0) gives the fraction correct.
print(f'Train accuracy: {np.mean(train_pred == y_train):.3f}')
# :.3f rounds each displayed metric to three decimal places.
print(f'Test accuracy={accuracy:.3f}, precision={precision:.3f}, '
      # Python joins adjacent strings so all four metrics print on one line.
      f'recall={recall:.3f}, F1={f1:.3f}')
# Show the counts behind the reported fractions.
print('Test counts (TP, FP, FN, TN):', counts)

# %% 4. Compare ten training sizes
# Multiply n by 1 through 10, then use integer division to get whole row counts.
sizes = np.arange(1, 11) * n // 10
# Collect one test F1 per training size for the plot.
f1_values = []
# > right-aligns each heading in a field of the given width.
print(f'{"% of n":>6} {"Rows":>5} {"Class 1":>8} {"Test F1":>8}')
# Number the sizes from 1 so each step represents another tenth of n.
for tenth, m in enumerate(sizes, start=1):
    # Reuse the full fit at n; otherwise train from scratch on the first m pairs.
    subset_model = model if m == n else fit_logistic(X_train[:m], y_train[:m])
    # Keep the test rows fixed so only the training sample changes.
    labels = predict(X_test, subset_model)
    # Keep the fourth result, F1; _ marks values we won't use.
    _, _, _, score, _ = binary_metrics(y_test, labels)
    # Append in size order so each score matches its x-coordinate.
    f1_values.append(score)
    # Summing 0/1 labels counts class 1 among these m rows.
    print(f'{10 * tenth:6d} {m:5d} {y_train[:m].sum():8d} {score:8.3f}')

# Create a 7 by 3.5 inch figure with one plotting area.
fig, ax = plt.subplots(figsize=(7, 3.5))
# 'o-' marks each measured F1 with a circle and connects them with a solid line.
ax.plot(sizes, f1_values, 'o-', label='Same 200 test rows')
# Put training count on the horizontal axis and test F1 on the vertical axis.
ax.set(xlabel='Number of training examples (m)', ylabel='Test F1',
       # Mark exactly the ten sizes used and title the comparison.
       xticks=sizes, title='Training size versus holdout F1')
# Use the line's label to identify the shared test set.
ax.legend()
# Adjust margins so the labels fit.
fig.tight_layout()
# Display the training-size curve.
plt.show()
