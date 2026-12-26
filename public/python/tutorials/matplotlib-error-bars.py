"""Draw and check asymmetric error bars for three estimates."""

# %% Start from the interval endpoints
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

names = ["Linear", "Tree", "Ensemble"]
center = np.array([10, 8, 7])
lower = np.array([8, 7, 5])
upper = np.array([13, 12, 8])
print("Tree interval", lower[1], "to", upper[1], "ms")

# %% Convert endpoints to distances
errors = np.vstack([center - lower, upper - center])
print("Lower errors", errors[0].tolist())
print("Upper errors", errors[1].tolist())
assert (errors >= 0).all()
assert np.array_equal(center - errors[0], lower)
assert np.array_equal(center + errors[1], upper)

# %% Plot the intervals and inspect the drawn segment
fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
_, _, bars = ax.errorbar(names, center, yerr=errors, fmt="o",
                         color="#006e63", capsize=6, linewidth=2)
ax.set(ylabel="Latency (ms)", title="Median and central 90% of requests",
       ylim=(0, 15))
ax.grid(axis="y", alpha=0.25)
tree = bars[0].get_segments()[1][:, 1]
print("Drawn endpoints", tree.tolist())
assert np.allclose(tree, [lower[1], upper[1]])
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/latency.png", dpi=150)
plt.close(fig)
