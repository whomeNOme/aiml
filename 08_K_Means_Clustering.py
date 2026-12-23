import numpy as np
import matplotlib.pyplot as plt

X = np.array([[1,1.2],[1.3,0.8],[0.7,1],[1.1,1.6],[1.6,1.1],
              [5,5.1],[5.4,4.7],[4.6,5.2],[5.2,5.8],[5.8,5],
              [8.2,1],[8.7,1.4],[7.8,1.6],[8.4,0.6],[9,1.1]], dtype=float)
k = 3
centroids = X[[0, 5, 10]].copy()

for it in range(1, 100):
    dists = np.linalg.norm(X[:, None] - centroids[None], axis=2)
    labels = dists.argmin(axis=1)
    new_centroids = np.array([X[labels == j].mean(axis=0) if np.any(labels == j) else centroids[j] for j in range(k)])
    print(f"Iteration {it}: centroids =\n{new_centroids}")
    if np.allclose(new_centroids, centroids):
        break
    centroids = new_centroids

print("\nFinal centroids:\n", centroids)
print("Cluster sizes:", [int((labels == j).sum()) for j in range(k)])

colors = ['r', 'g', 'b']
for j in range(k):
    plt.scatter(X[labels == j, 0], X[labels == j, 1], c=colors[j], label=f'Cluster {j}')
plt.scatter(centroids[:, 0], centroids[:, 1], c='k', marker='X', s=200, label='Centroids')
plt.legend()
plt.title("K-Means (k=3)")
plt.show()
