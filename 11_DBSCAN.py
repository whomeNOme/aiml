import numpy as np
import matplotlib.pyplot as plt

points = np.array([[0,0],[0.2,0.1],[0.1,-0.1],[5,5],[5.1,5.2],[5.2,4.9],[10,10]], dtype=float)
eps, min_samples = 1.0, 2
n = len(points)

dist = np.sqrt(((points[:, None] - points[None, :]) ** 2).sum(-1))
neighbors = [np.where(dist[i] <= eps)[0] for i in range(n)]

labels = np.full(n, -2)  # -2 unvisited, -1 noise
cluster = 0
for i in range(n):
    if labels[i] != -2:
        continue
    if len(neighbors[i]) < min_samples:
        labels[i] = -1
        continue
    labels[i] = cluster
    queue = list(neighbors[i])
    j = 0
    while j < len(queue):
        p = queue[j]; j += 1
        if labels[p] == -1:
            labels[p] = cluster  # border point
        if labels[p] != -2:
            continue
        labels[p] = cluster
        if len(neighbors[p]) >= min_samples:
            queue.extend(neighbors[p])
    cluster += 1

core = [i for i in range(n) if len(neighbors[i]) >= min_samples]
border = [i for i in range(n) if labels[i] != -1 and len(neighbors[i]) < min_samples]
noise = [i for i in range(n) if labels[i] == -1]

print("Core points:", [points[i].tolist() for i in core])
print("Border points:", [points[i].tolist() for i in border])
print("Noise points:", [points[i].tolist() for i in noise])
for i in range(n):
    print(f"Point {points[i]} -> cluster {labels[i]}")
print("Number of clusters:", cluster)

colors = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red']
for c in range(cluster):
    plt.scatter(*points[labels == c].T, color=colors[c % 4], label=f'Cluster {c}')
plt.scatter(*points[labels == -1].T, color='k', marker='x', label='Noise')
plt.legend(); plt.title("DBSCAN (eps=1.0, min_samples=2)")
plt.show()
