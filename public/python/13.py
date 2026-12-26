"""Compare lexical relevance and approximate vector-search fidelity with FAISS."""

# %% Write the topic vocabulary and evaluation queries before building the index
from pathlib import Path
from time import perf_counter
import faiss
import matplotlib.pyplot as plt
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

faiss.omp_set_num_threads(1)
rng = np.random.default_rng(21)
topics = {
    "trees": "decision tree forest boosting splits leaves impurity ensemble",
    "attention": "token attention transformer language mask sequence position query",
    "vision": "image convolution filter pixel stride pooling edge camera",
    "planning": "graph path distance heuristic search frontier cost route",
    "metrics": "recall precision calibration threshold validation error score alarm",
    "clustering": "cluster centroid distance density groups projection variance inertia",
    "control": "reward policy action discount exploration state agent value",
    "training": "gradient loss optimizer training batch step update momentum",
}
queries = [("tree splits", "trees"), ("token mask", "attention"), ("camera pixel", "vision"),
           ("path search", "planning"), ("alarm threshold", "metrics"), ("groups density", "clustering"),
           ("action reward", "control"), ("optimizer update", "training"), ("distance", "clustering"),
           ("forest training", "trees"), ("cost value", "planning"), ("photograph borders", "vision")]

# %% Generate short course cards with mixed context, then fit document-only TF-IDF
docs, labels = [], []
for label, text in topics.items():
    for _ in range(100):
        primary = rng.choice(text.split(), 5, replace=False)
        extra = rng.choice(" ".join(topics.values()).split(), 3, replace=False)
        docs.append(" ".join([*primary, *extra]))
        labels.append(label)
vectorizer = TfidfVectorizer(norm="l2", dtype=np.float32)
X = np.ascontiguousarray(vectorizer.fit_transform(docs).toarray())
Q = np.ascontiguousarray(vectorizer.transform([text for text, _ in queries]).toarray())
known = np.linalg.norm(Q, axis=1) > 0
for i in np.flatnonzero(~known):
    print("Abstain, no known terms:", queries[i][0])
Q = Q[known]
relevant = np.array([label for _, label in queries])[known]
labels = np.array(labels)
assert len(Q) == len(relevant) and len(Q) > 0

# %% Build an exact reference and a coarse partition of the same normalized vectors
k, d, nlist = 5, X.shape[1], 16
flat = faiss.IndexFlatIP(d)
flat.add(X)
_, reference = flat.search(Q, k)
ivf = faiss.IndexIVFFlat(faiss.IndexFlatIP(d), d, nlist, faiss.METRIC_INNER_PRODUCT)
ivf.train(X)
ivf.add(X)
def precision(ids):
    return np.mean(labels[ids] == relevant[:, None])

print("Exact topic precision@5 among answered queries", round(precision(reference), 3))
print("Query coverage", round(known.mean(), 3))
for i in reference[0, :2]:
    print(labels[i], docs[i])

# %% Count top-k overlap separately from topic precision
# Tied distances can yield different but equally scored neighbors. Inspect ties too.
probes, fidelity, quality = [1, 2, 4, 8, 16], [], []
for n in probes:
    ivf.nprobe = n
    _, ids = ivf.search(Q, k)
    assert (ids >= 0).all()
    fidelity.append(np.mean([len(set(a) & set(b))/k for a,b in zip(ids, reference)]))
    quality.append(precision(ids))
    start = perf_counter()
    for _ in range(100):
        ivf.search(Q, k)
    us = 1e6 * (perf_counter()-start)/(100*len(Q))
    print(f"probes {n:2d} overlap {fidelity[-1]:.3f} precision {quality[-1]:.3f} μs/query {us:.1f}")
fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
ax.plot(probes, fidelity, "o-", label="Neighbor overlap@5")
ax.plot(probes, quality, "s-", label="Topic precision@5")
ax.set(xlabel="Lists probed", ylabel="Fraction", ylim=(0, 1.05), xticks=probes)
ax.legend()
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/13.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
