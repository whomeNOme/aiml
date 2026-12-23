import numpy as np
import matplotlib.pyplot as plt

scores = np.array([32,38,41,45,47,49,51,52,53,54,55,56,57,58,59,60,61,62,63,64,
                   65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,81,84,88,92,97])

bin_edges = np.arange(30, 101, 10)

# Bin counts
counts, edges = np.histogram(scores, bins=bin_edges)
print("Bin edges:", edges)
print("Bin counts:", counts)

# Mean, median
mean = np.mean(scores)
median = np.median(scores)
print("Mean:", mean)
print("Median:", median)

# Moment skewness
std = np.std(scores, ddof=0)
skewness = np.mean(((scores - mean) / std) ** 3)
print("Moment skewness:", skewness)

# Gaps where consecutive sorted scores differ by more than 1
sorted_scores = np.sort(scores)
gaps = [(sorted_scores[i], sorted_scores[i+1], sorted_scores[i+1] - sorted_scores[i])
        for i in range(len(sorted_scores) - 1) if sorted_scores[i+1] - sorted_scores[i] > 1]
print("Gaps > 1 (a, b, b-a):", gaps)

# IQR fences and outliers
q1 = np.percentile(scores, 25)
q3 = np.percentile(scores, 75)
iqr = q3 - q1
lower_fence = q1 - 1.5 * iqr
upper_fence = q3 + 1.5 * iqr
outliers = scores[(scores < lower_fence) | (scores > upper_fence)]
print("Q1:", q1, "Q3:", q3, "IQR:", iqr)
print("Lower fence:", lower_fence, "Upper fence:", upper_fence)
print("Outliers:", outliers)

# Shape
if abs(skewness) <= 0.3:
    print("Shape: approximately symmetric")
elif skewness > 0:
    print("Shape: right-skewed")
else:
    print("Shape: left-skewed")

# Histogram
plt.hist(scores, bins=bin_edges, edgecolor='black')
plt.xlabel("Score")
plt.ylabel("Frequency")
plt.title("Histogram of Scores")
plt.show()
