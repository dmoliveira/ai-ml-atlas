"""Forecast a bike station. Run with Python 3.12 or as notebook cells."""

# %% Assemble a month of observations
# The first day is a Monday. Demand is known only after each day ends.
# The two missing temperatures are unknown readings, not freezing days.
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rng = np.random.default_rng(41)
day = np.arange(28)
weekend = day % 7 >= 5
temp = (19 + 4 * np.sin(day * 0.55)).round(1)
bikes = (41 - 16 * weekend + 0.55 * (temp - 19) + rng.normal(0, 2, len(day))).round()
temp[[5, 22]] = np.nan
frame = pd.DataFrame({"day": day + 1, "weekend": weekend, "temp": temp, "bikes": bikes})
print(frame.head())
print("Missing values", frame.isna().sum().to_dict())
assert frame["day"].is_unique and frame["bikes"].ge(0).all()

# %% Fit two baselines using only the first three weeks
# The weekend flag comes from the calendar. We have it before making the forecast.
train, test = frame.iloc[:21].copy(), frame.iloc[21:].copy()
test["constant"] = train["bikes"].mean()
means = train.groupby("weekend")["bikes"].mean()
test["calendar"] = test["weekend"].map(means)
for rule in ["constant", "calendar"]:
    residual = test["bikes"] - test[rule]
    print(rule, "MAE (bikes)", round(residual.abs().mean(), 2),
          "signed error", round(residual.mean(), 2))
assert len(test) == 7 and test["calendar"].notna().all()

# %% Inspect the error on each day
# Extension: make day 23 a holiday with only 15 checkouts. Re-evaluate both rules.
fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 5), layout="constrained")
top.plot(frame.day, frame.bikes, "o-", label="Observed")
for rule in ["constant", "calendar"]:
    top.plot(test.day, test[rule], label=rule)
top.axvline(21.5, color="gray", ls="--")
top.set(ylabel="Bikes", title="Train on three weeks, forecast the fourth")
top.legend(ncol=3)
bottom.bar(test.day, test.bikes - test.calendar)
bottom.axhline(0, color="black", lw=1)
bottom.set(xlabel="Day", ylabel="Observed − forecast")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/01.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
