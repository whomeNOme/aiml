import numpy as np
import matplotlib.pyplot as plt

# Dataset A: ages 21 through 45
ages = np.arange(21, 46)

# Dataset B: departments
departments = ['CSE', 'ECE', 'ME', 'CE', 'EE']
counts = [120, 90, 75, 65, 80]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Histogram for ages (one-year bins)
ax1.hist(ages, bins=np.arange(20.5, 46.5, 1), edgecolor='black')
ax1.set_title('Age Distribution (Histogram)')
ax1.set_xlabel('Age (years)')
ax1.set_ylabel('Frequency')

# Bar chart for departments
ax2.bar(departments, counts, edgecolor='black')
ax2.set_title('Students per Department (Bar Chart)')
ax2.set_xlabel('Department')
ax2.set_ylabel('Number of Students')

plt.tight_layout()
plt.show()

print(
    "Explanation:\n"
    "1. A histogram fits ages because age is a continuous numerical variable; the histogram\n"
    "   groups values into numeric ranges (bins) and shows how many fall in each range.\n"
    "   A bar chart fits departments because they are distinct categorical labels with no\n"
    "   numeric order or spacing between them.\n"
    "2. Bins are numeric intervals that continuous data falls into (e.g., ages 21-22, 22-23),\n"
    "   while categories are discrete, separate labels (CSE, ECE, ME) with no inherent range.\n"
    "3. Histogram bars are adjacent because the bins cover a continuous number line — the end\n"
    "   of one bin is the start of the next, so no gaps are drawn. Bar chart bars have gaps\n"
    "   because the categories are independent and not part of a continuous scale."
)
