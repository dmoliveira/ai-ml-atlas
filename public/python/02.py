"""Compare gradient descent, least squares and SciPy on a tiny calibration problem."""

# %% Generate paired readings
# The target is a reference measurement. The two fitted parameters are slope and bias.
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(4)
x = np.linspace(-2, 2, 80)
y = 1.8 * x + 0.4 + rng.normal(0, 0.12, len(x))
X = np.column_stack((x, np.ones_like(x)))

def objective(w):
    return np.mean((X @ w - y) ** 2)

def gradient(w):
    return 2 * X.T @ (X @ w - y) / len(y)

# %% Check both partial derivatives
# Centered differences should agree before the optimizer can be trusted.
for point in [np.zeros(2), np.array([1.2, -0.4])]:
    h = 1e-5
    numeric = [(objective(point+h*e)-objective(point-h*e))/(2*h) for e in np.eye(2)]
    np.testing.assert_allclose(gradient(point), numeric, atol=1e-7)
    print("Analytic", gradient(point), "numerical", np.round(numeric, 5))

# %% Compare step sizes with two independent solvers
closed = np.linalg.lstsq(X, y, rcond=None)[0]
scipy_fit = minimize(objective, np.zeros(2), jac=gradient, method="BFGS")
np.testing.assert_allclose(scipy_fit.x, closed, atol=1e-4)
print("Least squares", closed, "SciPy", scipy_fit.x)
fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
for rate in [0.01, 0.2, 0.82]:
    w, curve = np.zeros(2), []
    for _ in range(60):
        curve.append(objective(w))
        w -= rate * gradient(w)
    print("Rate", rate, "parameters", w, "final MSE", objective(w))
    if rate == 0.2:
        np.testing.assert_allclose(w, closed, atol=1e-4)
    ax.semilogy(curve, label=f"step size {rate}")
ax.axhline(objective(closed), color="black", ls="--", label="Least squares")
ax.set(xlabel="Step", ylabel="Mean squared error (log scale)", title="A step can overshoot")
ax.legend()
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/02.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
