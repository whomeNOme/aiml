import math

# Features: Study Hours, Attendance %, Assignment Score
# Class labels: Fail, Pass
data = [
    ([2.0, 60, 45], "Fail"), ([2.5, 65, 50], "Fail"),
    ([3.0, 68, 52], "Fail"), ([3.5, 70, 55], "Fail"),
    ([4.0, 72, 58], "Pass"), ([5.0, 75, 65], "Pass"),
    ([5.5, 80, 70], "Pass"), ([6.0, 82, 75], "Pass"),
    ([6.5, 85, 78], "Pass"), ([7.0, 88, 82], "Pass"),
]
test = [4.5, 74, 62]

classes = sorted(set(c for _, c in data))
priors, means, variances = {}, {}, {}

for c in classes:
    rows = [x for x, y in data if y == c]
    n = len(rows)
    priors[c] = n / len(data)
    means[c] = [sum(r[j] for r in rows) / n for j in range(3)]
    variances[c] = [sum((r[j] - means[c][j]) ** 2 for r in rows) / n for j in range(3)]

def gauss(x, mu, var):
    return math.exp(-((x - mu) ** 2) / (2 * var)) / math.sqrt(2 * math.pi * var)

log_scores = {}
for c in classes:
    log_p = math.log(priors[c])
    for j in range(3):
        log_p += math.log(gauss(test[j], means[c][j], variances[c][j]))
    log_scores[c] = log_p

total = sum(math.exp(v) for v in log_scores.values())
posteriors = {c: math.exp(v) / total for c, v in log_scores.items()}
pred = max(posteriors, key=posteriors.get)

print("Priors:", {c: round(priors[c], 4) for c in classes})
for c in classes:
    print(f"{c} means: {[round(m, 4) for m in means[c]]}")
    print(f"{c} variances: {[round(v, 4) for v in variances[c]]}")
for c in classes:
    print(f"{c} Gaussian likelihoods:",
          [round(gauss(test[j], means[c][j], variances[c][j]), 8) for j in range(3)])
print("Log scores:", {c: round(v, 4) for c, v in log_scores.items()})
print("Posteriors:", {c: round(p, 6) for c, p in posteriors.items()})
print("Predicted class:", pred)
