import numpy as np
import matplotlib.pyplot as plt

salaries = np.array([18,20,22,23,25,26,27,28,29,30,31,32,33,34,35,35,36,37,38,39,
                     40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,58,60,62,
                     65,68,70,72,75,80,85,95,120,150])

mean = np.mean(salaries)
median = np.median(salaries)
q1 = np.percentile(salaries, 25)
q3 = np.percentile(salaries, 75)
iqr = q3 - q1
lower_fence = q1 - 1.5 * iqr
upper_fence = q3 + 1.5 * iqr
outliers = salaries[(salaries < lower_fence) | (salaries > upper_fence)]

print(f"Mean: {mean:.2f}")
print(f"Median: {median:.2f}")
print(f"Q1: {q1:.2f}")
print(f"Q3: {q3:.2f}")
print(f"IQR: {iqr:.2f}")
print(f"Lower fence: {lower_fence:.2f}")
print(f"Upper fence: {upper_fence:.2f}")
print(f"IQR outliers: {outliers}")
print("Shape: right-skewed (positively skewed)")
print("The mean differs from the median because the distribution is right-skewed:")
print("high salaries (e.g., 120, 150) pull the mean upward, while the median is robust to them.")
print("Better measure of a typical salary: the median, since it is not distorted by outliers/skew.")

plt.figure(figsize=(10, 6))
plt.hist(salaries, bins=np.arange(15, 165, 15), edgecolor='black')
plt.axvline(mean, color='red', linestyle='--', linewidth=2, label=f'Mean = {mean:.1f}')
plt.axvline(median, color='green', linestyle='-', linewidth=2, label=f'Median = {median:.1f}')
plt.xlabel('Salary')
plt.ylabel('Frequency')
plt.title('Salary Distribution')
plt.legend()
plt.show()
