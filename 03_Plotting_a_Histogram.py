import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

marks = [45,52,67,71,55,48,62,73,81,59,66,74,88,91,53,69,77,84,61,58,72,65,49,56,63,78,86,92,70,68]

bins = [40,50,60,70,80,90,100]
labels = ["40-49","50-59","60-69","70-79","80-89","90-99"]

counts = pd.cut(marks, bins=bins, right=False, labels=labels).value_counts().sort_index()
print("Interval counts:")
print(counts)

max_interval = counts.idxmax()
min_interval = counts.idxmin()
print("Maximum interval:", max_interval, "with count", counts.max())
print("Minimum interval:", min_interval, "with count", counts.min())

arr = np.array(marks)
mean = arr.mean()
median = np.median(arr)
std = arr.std()
skewness = np.mean(((arr - mean) / std) ** 3)
print("Mean:", mean)
print("Median:", median)
print("Skewness:", skewness)

if abs(skewness) <= 0.5:
    print("Distribution is approximately symmetric")
elif skewness > 0.5:
    print("Distribution is positively skewed")
else:
    print("Distribution is negatively skewed")

plt.hist(marks, bins=bins, edgecolor="black", align="left")
plt.title("Distribution of Students Examination Marks")
plt.xlabel("Marks")
plt.ylabel("Number of Students")
plt.grid(True)
plt.show()
