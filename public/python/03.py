"""Compare fault alarms when observations from the same machine are related."""

# %% Simulate repeated measurements
# Each device has a fixed signature and a different fault tendency.
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(11)
device = np.repeat(np.arange(60), 40)
signature = rng.normal(size=(60, 5))
prone = rng.random(60) < 0.35
y = (rng.random(len(device)) < np.where(prone[device], 0.85, 0.08)).astype(int)
X = np.column_stack((signature[device] + rng.normal(0, 0.04, (len(y), 5)),
                     0.72*y + rng.normal(size=len(y))))
train, valid, test = [np.where(mask)[0] for mask in
                      (device < 36, (device >= 36) & (device < 48), device >= 48)]
assert not set(device[train]) & set(device[test])

# %% Compare protocols without using the final test devices
# A random split asks about new clips, whereas a device split asks about new machines.
def fit(ids):
    pipeline = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=19))
    return pipeline.fit(X[ids], y[ids])

a, b = train_test_split(np.r_[train, valid], test_size=0.25, random_state=11)
for label, tr, va in [("random", a, b), ("grouped", train, valid)]:
    model = fit(tr)
    print(label, "shared devices", len(set(device[tr]) & set(device[va])),
          "accuracy", round(accuracy_score(y[va], model.predict(X[va])), 3))

# %% Select a threshold using validation costs
def audit(target, scores, cut):
    tn, fp, fn, tp = confusion_matrix(target, scores >= cut, labels=[0, 1]).ravel()
    return (5*fn + fp) * 100 / len(target), (tn, fp, fn, tp)

model = fit(train)
p = model.predict_proba(X[valid])[:, 1]
cuts = np.linspace(0, 1, 21)
costs = [audit(y[valid], p, c)[0] for c in cuts]
best = cuts[np.argmin(costs)]
print("Validation threshold", best)

# %% Freeze the rule and inspect one test result
test_cost, matrix = audit(y[test], model.predict_proba(X[test])[:, 1], best)
print("Test cost per 100", round(test_cost, 2), "TN, FP, FN, TP", tuple(map(int, matrix)))
assert sum(matrix) == len(test)
fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
ax.plot(cuts, costs, ".-")
ax.axvline(best, ls="--", color="orange")
ax.set(xlabel="Alarm threshold", ylabel="Cost per 100 readings", title="Choose on validation devices")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/03.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
