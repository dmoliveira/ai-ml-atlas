"""Compare nonlinear decision rules with one fixed split."""

# %% Generate interleaving curves with noise
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.svm import SVC

X, y = make_moons(n_samples=650, noise=.23, random_state=2)
tr, va, te = slice(0, 350), slice(350, 500), slice(500, None)
families = {
    "Linear": [(0, LogisticRegression())],
    "Neighbors": [(k, KNeighborsClassifier(n_neighbors=k)) for k in [1, 9, 25]],
    "RBF": [(g, SVC(C=2, gamma=g)) for g in [0.1, 1, 10]],
}

# %% Compare settings on validation, with a controlled unit change
# Use the same rows throughout. All fitted transformations see training rows only.
def choose(options, values, scale=True):
    choices = []
    for setting, estimator in options:
        from sklearn.base import clone
        model = clone(estimator)
        if scale:
            model = make_pipeline(StandardScaler(), model)
        model.fit(values[tr], y[tr])
        choices.append((model.score(values[va], y[va]), setting, model))
    return max(choices, key=lambda row: row[0])

changed = X * [1, 100]
for name, options in families.items():
    print(name, "validation accuracy: raw change, standardized change, standardized original",
          [round(choose(options, x, std)[0], 3) for x, std in
           [(changed, False), (changed, True), (X, True)]])

# %% Inspect the chosen boundaries
fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained")
u, v = np.meshgrid(np.linspace(-2, 3, 160), np.linspace(-1.6, 2, 115))
for ax, (name, options) in zip(axes, families.items()):
    score, setting, model = choose(options, X)
    accuracy = model.score(X[te], y[te])
    print(name, "chosen", setting, "test accuracy", round(accuracy, 3))
    pred = model.predict(np.c_[u.ravel(), v.ravel()]).reshape(u.shape)
    ax.contourf(u, v, pred, levels=[-.5, .5, 1.5], cmap="coolwarm", alpha=.22)
    ax.scatter(*X[te].T, c=y[te], cmap="coolwarm", edgecolor="white", lw=.5, s=18)
    ax.set(title=f"{name} · {accuracy:.1%} test", xlabel="Feature 1", ylabel="Feature 2")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/06.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
