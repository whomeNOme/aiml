import csv
import math
import matplotlib.pyplot as plt

# ---------- Load data ----------
features = []
labels = []
with open("iris.csv") as f:
    reader = csv.reader(f)
    header = next(reader)
    for row in reader:
        if not row:
            continue
        features.append([float(x) for x in row[:4]])
        labels.append(row[4])

n = len(features)
d = 4

# ---------- Standardize ----------
means = [sum(f[i] for f in features) / n for i in range(d)]
stds = [math.sqrt(sum((f[i] - means[i]) ** 2 for f in features) / n) for i in range(d)]
data = [[(f[i] - means[i]) / stds[i] for i in range(d)] for f in features]

# ---------- Covariance matrix ----------
cov = [[0.0] * d for _ in range(d)]
for i in range(d):
    for j in range(d):
        cov[i][j] = sum(row[i] * row[j] for row in data) / (n - 1)

# ---------- Jacobi eigenvalue method ----------
A = [row[:] for row in cov]
V = [[1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]

for _ in range(100):
    # find largest off-diagonal element
    off_max, p, q = 0.0, 0, 1
    for i in range(d):
        for j in range(i + 1, d):
            if abs(A[i][j]) > off_max:
                off_max, p, q = abs(A[i][j]), i, j
    if off_max < 1e-12:
        break
    app, aqq, apq = A[p][p], A[q][q], A[p][q]
    theta = (aqq - app) / (2 * apq)
    t = (1 if theta >= 0 else -1) / (abs(theta) + math.sqrt(theta * theta + 1))
    c = 1 / math.sqrt(t * t + 1)
    s = t * c
    # rotate
    for k in range(d):
        akp = A[k][p]
        akq = A[k][q]
        A[k][p] = c * akp - s * akq
        A[k][q] = s * akp + c * akq
    for k in range(d):
        apk = A[p][k]
        aqk = A[q][k]
        A[p][k] = c * apk - s * aqk
        A[q][k] = s * apk + c * aqk
    for k in range(d):
        vkp = V[k][p]
        vkq = V[k][q]
        V[k][p] = c * vkp - s * vkq
        V[k][q] = s * vkp + c * vkq

eigenvalues = [A[i][i] for i in range(d)]
eigenvectors = [[V[i][j] for i in range(d)] for j in range(d)]  # rows = eigenvectors

# sort descending
order = sorted(range(d), key=lambda i: -eigenvalues[i])
eigenvalues = [eigenvalues[i] for i in order]
eigenvectors = [eigenvectors[i] for i in order]

# ---------- Explained variance ----------
total_var = sum(eigenvalues)
ratios = [ev / total_var for ev in eigenvalues]
retained = ratios[0] + ratios[1]

print("Eigenvalues:", [round(ev, 4) for ev in eigenvalues])
print("Explained variance ratios:", [round(r, 4) for r in ratios])
print("Total variance retained (PC1+PC2): %.4f" % retained)

# ---------- Project onto first two PCs ----------
pc1 = eigenvectors[0]
pc2 = eigenvectors[1]
proj = [[sum(row[k] * pc1[k] for k in range(d)),
         sum(row[k] * pc2[k] for k in range(d))] for row in data]

# ---------- Plot ----------
colors = {"setosa": "red", "versicolor": "green", "virginica": "blue"}
plt.figure(figsize=(8, 6))
for (x, y), label in zip(proj, labels):
    plt.scatter(x, y, c=colors.get(label, "gray"), s=30)
plt.xlabel("PC1 (%.2f%% variance)" % (ratios[0] * 100))
plt.ylabel("PC2 (%.2f%% variance)" % (ratios[1] * 100))
plt.title("PCA of Iris (from scratch)")
plt.legend(handles=[plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=c, label=s)
                    for s, c in colors.items()])
plt.grid(True)
plt.savefig("iris_pca.png")
plt.show()
