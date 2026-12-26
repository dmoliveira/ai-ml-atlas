"""A release gate on synthetic equipment data, with counts and uncertainty."""

# %% Write the evaluation contract before fitting
# These demonstration limits are decisions for a fictional experiment.
from pathlib import Path
from statistics import NormalDist
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

features = ["vibration_mm_s", "temperature_C"]
seed = 64
min_recall, max_gap = .76, .15
rng = np.random.default_rng(seed)
def batch(n, shift=False):
    rare = rng.random(n) < .15
    fault = rng.random(n) < .35
    vibration = 4 + 2*fault + rng.normal(0, .8, n)
    heat = 30 + 5*fault + rng.normal(0, 2.5, n)
    if shift:
        # An altered sensor offset affects only the second device family.
        vibration -= 1.6*rare
        heat -= 3*rare
    return pd.DataFrame({"vibration_mm_s": vibration, "temperature_C": heat,
                         "device": np.where(rare, "B", "A"), "fault": fault})

train, reference, candidate = batch(2200), batch(850), batch(850, True)
model = make_pipeline(StandardScaler(), LogisticRegression(random_state=seed))
model.fit(train[features], train.fault)

# %% Quantify uncertainty with a Wilson interval for a binomial proportion
def interval(hit, total):
    if total == 0:
        return np.nan, np.nan
    z = NormalDist().inv_cdf(.975)
    p = hit/total
    center = p+z*z/(2*total)
    span = z*np.sqrt(p*(1-p)/total+z*z/(4*total**2))
    denom = 1+z*z/total
    return (center-span)/denom, (center+span)/denom

def audit(frame):
    assert list(frame[features].columns) == features
    assert np.isfinite(frame[features]).all().all()
    scored = frame.assign(pred=model.predict(frame[features]))
    report = []
    for group in ["A", "B"]:
        positives = scored[(scored.device == group) & scored.fault]
        total, hit = len(positives), int(positives.pred.sum())
        report.append([group, hit, total, hit/total if total else np.nan, *interval(hit,total)])
    return pd.DataFrame(report, columns=["group","hit","total","recall","low","high"])

# %% Compare input shift separately from outcome metrics, then apply both gates
fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
for name, frame, ax in zip(["Reference", "New factory"], [reference, candidate], axes):
    results = audit(frame)
    print(name, "feature means", frame[features].mean().round(2).to_dict())
    print(results.round(3).to_string(index=False))
    recall = results.recall
    release = (recall.notna().all() and recall.min() >= min_recall and
               recall.max()-recall.min() <= max_gap)
    accuracy = (model.predict(frame[features]) == frame.fault).mean()
    print("Accuracy", round(accuracy, 3), "always-negative accuracy", round((~frame.fault).mean(), 3))
    print("Proceed to monitored trial" if release else "HOLD and investigate")
    ax.errorbar(results.group, recall, yerr=[recall-results.low, results.high-recall],
                fmt="o", capsize=5, color="#166b79")
    ax.axhline(min_recall, color="orange", ls="--")
    ax.set(title=name, xlabel="Device family", ylabel="Recall with 95% interval",
           ylim=(0, 1.05), xlim=(-.5, 1.5))
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/16.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
