import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

X_train = np.array([[1,2],[2,3],[3,3],[4,5],[6,7],[7,8],[8,9],[9,10]], dtype=float)
y_train = np.array(['A','A','A','A','B','B','B','B'])
X_test = np.array([[5,6]], dtype=float)
k = 3

def euclidean(a, b):
    return np.sqrt(np.sum((a - b) ** 2, axis=1))

def knn_predict(X_train, y_train, x, k):
    dists = euclidean(X_train, x)
    idx = np.argsort(dists)[:k]
    votes = y_train[idx]
    return Counter(votes).most_common(1)[0][0]

prediction = knn_predict(X_train, y_train, X_test[0], k)
print("Prediction for (5,6):", prediction)

y_pred_train = np.array([knn_predict(X_train, y_train, x, k) for x in X_train])
accuracy = np.mean(y_pred_train == y_train)
print("Training accuracy:", accuracy)

plt.figure(figsize=(6,6))
for label, color in [('A','blue'), ('B','red')]:
    pts = X_train[y_train == label]
    plt.scatter(pts[:,0], pts[:,1], c=color, label=f"Class {label}")
plt.scatter(X_test[:,0], X_test[:,1], c='green', marker='*', s=200, label="Test (5,6)")
plt.xlabel("x1"); plt.ylabel("x2")
plt.title(f"KNN (k={k}) — prediction: {prediction}")
plt.legend(); plt.grid(True)
plt.show()
