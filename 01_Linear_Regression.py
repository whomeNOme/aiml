import matplotlib.pyplot as plt

x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
y = [2.1, 4.2, 6.1, 8.0, 10.2, 12.1, 14.2, 16.1, 18.2, 20.1]

n = len(x)
x_mean = sum(x) / n
y_mean = sum(y) / n

sxy = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
sxx = sum((xi - x_mean) ** 2 for xi in x)

slope = sxy / sxx
intercept = y_mean - slope * x_mean

y_pred = [slope * xi + intercept for xi in x]
mse = sum((yi - pi) ** 2 for yi, pi in zip(y, y_pred)) / n

pred_12 = slope * 12 + intercept

print(f"Slope:     {slope:.6f}")
print(f"Intercept: {intercept:.6f}")
print(f"MSE:       {mse:.6f}")
print(f"Prediction at x=12: {pred_12:.6f}")

plt.scatter(x, y, color="blue", label="Observed")
plt.plot(x, y_pred, color="red", label="Fitted line")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.title("Linear Regression")
plt.show()
