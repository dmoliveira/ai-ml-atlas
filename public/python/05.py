"""Predict power use and inspect polynomial extrapolation."""

# %% Make one training set and two unseen groups of machines
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(18)
machine = np.repeat(np.arange(12), 16)
offset = rng.normal(0, 1.5, 12)
load = rng.uniform(0, 80, len(machine))
power = 23 + 0.25*load + 0.009*load**2 + offset[machine] + rng.normal(0, 3, len(load))
X = load.reshape(-1, 1)
tr, va, te = machine < 8, (machine >= 8) & (machine < 10), machine >= 10
constant = np.full(va.sum(), power[tr].mean())
print("Constant validation RMSE", round(rmse(power[va], constant), 3))

# %% Select complexity on validation machines
# Scaling after feature expansion puts polynomial terms on comparable scales.
grid = np.linspace(0, 110, 300).reshape(-1, 1)
models = {}
for degree in (1, 2, 5, 10):
    for alpha in (1e-5, 0.1, 1.0):
        pipe = make_pipeline(PolynomialFeatures(degree, include_bias=False),
                             StandardScaler(), Ridge(alpha=alpha))
        pipe.fit(X[tr], power[tr])
        score = rmse(power[va], pipe.predict(X[va]))
        models[degree, alpha] = (score, pipe)
        print(degree, alpha, "validation RMSE", round(score, 3))
winner = min(models, key=lambda k: models[k][0])
best = models[winner][1]
test = rmse(power[te], best.predict(X[te]))
print("Chosen degree and alpha", winner, "test RMSE (watts)", round(test, 3))
assert np.isfinite(test)

# %% Extrapolate deliberately and label the unsupported region
fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
ax.scatter(load[tr], power[tr], s=9, color="#587081", label="Train")
for key in dict.fromkeys([(1, 0.1), winner, (10, 1e-5)]):
    pred = models[key][1].predict(grid)
    print("Degree and alpha", key, "at 110% simulated load", round(pred[-1], 1))
    ax.plot(grid[:, 0], pred, label=f"degree {key[0]}, α {key[1]}")
ax.axvspan(80, 110, color="orange", alpha=.13, label="Outside train range")
ax.set(xlabel="Load index (%)", ylabel="Power (watts)", ylim=(0, 210),
       title="High-degree predictions can leave the plotted range")
ax.legend(fontsize=8)
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/05.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
