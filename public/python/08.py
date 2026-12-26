"""Compress handwritten digit images and cluster without using their labels."""

# Data: E. Alpaydin and C. Kaynak (1998), Optical Recognition of Handwritten Digits.
# https://doi.org/10.24432/C50P49 (CC BY 4.0), via scikit-learn.
# %% Hide class labels while fitting a low dimensional representation
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score

digits = load_digits()
X = digits.data.astype(float) / 16
order = np.random.default_rng(72).permutation(len(X))
tr, te = order[:1300], order[1300:]
pca = PCA(n_components=32, svd_solver="full").fit(X[tr])
train, test = pca.transform(X[tr]), pca.transform(X[te])

# %% Reconstruct held-out images with successively more components
fig, axes = plt.subplots(4, 6, figsize=(8, 5.8), layout="constrained")
rows = [("Original", X[te])]
for k in [3, 12, 32]:
    reconstruction = test[:, :k] @ pca.components_[:k] + pca.mean_
    error = np.mean((X[te]-reconstruction)**2)
    rows.append((f"k = {k}", reconstruction))
    print("Components", k, "pixel MSE", round(error, 5))
for row, (label, images) in zip(axes, rows):
    for ax, image in zip(row, images[:6]):
        ax.imshow(image.reshape(8, 8), cmap="magma", vmin=0, vmax=1)
        ax.set(xticks=[], yticks=[])
    row[0].set_ylabel(label)
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/08.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()

# %% Compare clusterings without matching arbitrary cluster numbers to class names
# The labels are revealed only to report external agreement. Inspect the count table.
for seed in [3, 7, 12]:
    estimator = KMeans(n_clusters=10, n_init=1, random_state=seed).fit(train[:, :12])
    cluster = estimator.predict(test[:, :12])
    score = adjusted_rand_score(digits.target[te], cluster)
    print("Seed", seed, "train inertia", round(estimator.inertia_, 1), "test ARI", round(score, 3))
counts = np.zeros((10, 10), dtype=int)
np.add.at(counts, (cluster, digits.target[te]), 1)
print("Rows: last run clusters. Columns: actual digits.\n", counts)
assert counts.sum() == len(te)
