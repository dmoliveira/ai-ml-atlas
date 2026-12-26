"""Measure what changes when validation holds out entire machines."""
# %% Give each machine three repeated measurements
import numpy as np
from sklearn.model_selection import GroupKFold, KFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

machine = np.tile(np.arange(6), 3)
X = machine.reshape(-1, 1)
y = machine % 2
model = KNeighborsClassifier(n_neighbors=1)
print("Rows", len(y), "machines", len(np.unique(machine)))

# %% Validate on rows from familiar machines
row_splits = list(KFold(n_splits=6).split(X))
train, test = row_splits[0]
print("Shared machines", np.intersect1d(machine[train], machine[test]).tolist())
scores = cross_val_score(model, X, y, cv=row_splits, scoring="accuracy")
print(f"Row accuracy = {scores.mean():.2f}")

# %% Isolate a new machine in each fold
folds = GroupKFold(n_splits=6)
group_splits = list(folds.split(X, y, groups=machine))
for train, test in group_splits:
    assert set(machine[train]).isdisjoint(machine[test])
scores = cross_val_score(model, X, y, cv=group_splits, scoring="accuracy")
print("Group accuracies", scores.tolist())
print(f"Group accuracy = {scores.mean():.2f}")
assert np.all(scores == 0)
