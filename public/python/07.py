"""Benchmark a tree, random forest and XGBoost on a matched regression task."""

# %% Generate a nonlinear target with a known interaction and a noise feature
from pathlib import Path
from time import perf_counter
import numpy as np
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error as mae
from sklearn.inspection import permutation_importance
from xgboost import XGBRegressor

seed = 23
rng = np.random.default_rng(seed)
X = rng.uniform(-1, 1, (2400, 4))
names = ["Heat", "Rain", "Hour index", "Noise"]
y = (40 + 12*X[:, 0] - 7*X[:, 1] + 18*(X[:, 0]*X[:, 1] > .1)
     + 5*np.cos(4*X[:, 2]) + rng.normal(0, 2, len(X)))
tr, va, te = slice(0, 1500), slice(1500, 1950), slice(1950, None)
for split in [va, te]:
    print("Constant MAE", round(mae(y[split], np.full_like(y[split], y[tr].mean())), 3))

# %% Fit every method on the same rows and select depth on validation only
builders = {
    "Tree": lambda d: DecisionTreeRegressor(max_depth=d, random_state=seed),
    "Forest": lambda d: RandomForestRegressor(n_estimators=80, max_depth=d,
                                              n_jobs=1, random_state=seed),
    "XGBoost": lambda d: XGBRegressor(booster="gbtree", objective="reg:squarederror",
                                      n_estimators=80, max_depth=d, learning_rate=.08,
                                      n_jobs=1, random_state=seed, tree_method="hist"),
}
chosen = {}
for name, build in builders.items():
    candidates = []
    for depth in [3, 5, 8]:
        start = perf_counter()
        model = build(depth).fit(X[tr], y[tr])
        seconds = perf_counter() - start
        valid = mae(y[va], model.predict(X[va]))
        candidates.append((valid, depth, seconds, model))
    chosen[name] = min(candidates, key=lambda row: row[0])

# %% Score the locked models and shuffle one feature at a time
# Timing is a local observation, not a portable ranking. Repeat to measure variance.
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True, layout="constrained")
for ax, (name, (valid, depth, seconds, model)) in zip(axes, chosen.items()):
    test = mae(y[te], model.predict(X[te]))
    print(f"{name:8s} depth {depth} validation {valid:.3f} test {test:.3f} fit {seconds:.3f}s")
    p = permutation_importance(model, X[va], y[va], scoring="neg_mean_absolute_error",
                               n_repeats=5, random_state=seed, n_jobs=1)
    assert np.isfinite(p.importances).all()
    ax.bar(names, p.importances_mean, yerr=p.importances_std, color="#176e70")
    ax.tick_params(axis="x", rotation=26)
    ax.set(title=f"{name} · test MAE {test:.2f}")
axes[0].set_ylabel("Validation MAE increase")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/07.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
