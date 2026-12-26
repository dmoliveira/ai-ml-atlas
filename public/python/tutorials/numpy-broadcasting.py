"""Find and fix a regression loss that mixes unrelated records with NumPy."""

# %% Inspect the axes before subtraction
import numpy as np

predicted = np.array([[2.0], [5.0], [9.0]])
observed = np.array([1.0, 5.0, 10.0])
print(predicted.shape, observed.shape)

# %% Reproduce the silent error
pairwise = predicted - observed
print(pairwise.astype(int).tolist())
print(f"All pairs MAE = {np.abs(pairwise).mean():.3f}")

# %% Enforce one residual per row
def aligned_mae(column, targets):
    values = np.squeeze(column, axis=1)
    if values.ndim != 1 or values.shape != targets.shape:
        raise ValueError("Expected one target for each prediction")
    return np.abs(values - targets).mean()

residual = predicted[:, 0] - observed
print("Residuals", residual.tolist())
print(f"Aligned MAE = {aligned_mae(predicted, observed):.3f}")
assert np.isclose(aligned_mae(predicted, observed), 2/3)
