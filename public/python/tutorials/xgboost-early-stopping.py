"""Inspect which boosting rounds XGBoost uses after early stopping."""
# %% Choose a validation set with a known optimum
import numpy as np
from xgboost import XGBRegressor

X = np.repeat([[0.0], [1.0]], repeats=4, axis=0)
y = 2 * X[:, 0]
X_valid = np.array([[0.0], [1.0]])
y_valid = np.array([0.25, 1.75])
print("Training targets", np.unique(y).tolist())

# %% Fit small trees and inspect the validation trace
model = XGBRegressor(
    booster="gbtree", objective="reg:squarederror", base_score=1.0,
    n_estimators=12, learning_rate=0.5, max_depth=1, reg_lambda=0,
    eval_metric="rmse", early_stopping_rounds=2, n_jobs=1, random_state=9,
)
model.fit(X, y, eval_set=[(X_valid, y_valid)], verbose=False)
trace = model.evals_result()["validation_0"]["rmse"]
print("Validation RMSE", [round(x, 4) for x in trace])
print("Best iteration", model.best_iteration)

# %% Verify which predictions use extra rounds
end = model.best_iteration + 1
auto = model.predict(X_valid)
chosen = model.predict(X_valid, iteration_range=(0, end))
last = model.predict(X_valid, iteration_range=(0, len(trace)))
print("Selected", auto.tolist())
print("All rounds", last.tolist())
assert np.allclose(chosen, auto) and np.allclose(auto, y_valid)
assert not np.allclose(auto, last)
