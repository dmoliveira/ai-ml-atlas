"""Estimate a paired improvement with a SciPy bootstrap on repeated scenes."""

# %% Define the difference and its sign
import numpy as np
from scipy.stats import bootstrap

old = np.array([8, 29, 17, 60, 25, 40, 10, 54], dtype=float)
new = np.array([7, 26, 17, 58, 21, 37, 11, 50], dtype=float)

def saving(a, b):
    return np.mean(a - b)

print("Differences", (old - new).astype(int).tolist())
print(f"Mean saving = {saving(old, new):.1f} ms")

# %% Resample matched scenes together
def interval(paired):
    return bootstrap(
        (old, new), saving, paired=paired, vectorized=False,
        confidence_level=0.95, method="percentile", n_resamples=5000,
        rng=np.random.default_rng(24)
    )

paired = interval(True)
lo, hi = paired.confidence_interval
print(f"Paired interval = {lo:.3f} to {hi:.3f} ms")
assert old.size == new.size

# %% Diagnose the effect of breaking the pairs
independent = interval(False)
print(f"Paired standard error = {paired.standard_error:.2f} ms")
print(f"Unpaired standard error = {independent.standard_error:.2f} ms")
assert paired.standard_error < independent.standard_error
