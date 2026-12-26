# The forecast that knows too much
# A team reports an error of two units per day. Its four-day inventory plan misses by five. Can both numbers be right?
# Mean absolute error (parts)
# Change future to [16, 18, 30, 32]. Which predictions should remain identical, and how much error does the jump add?

from statistics import mean

history = [10, 12, 14]
future = [16, 18, 20, 22]
last = history[-1]
slope = last - history[-2]

def mae(predictions):
    assert len(predictions) == len(future)
    return mean(abs(y - p) for y, p in zip(future, predictions))

plan = [last] * len(future)
daily = [last] + future[:-1]
drift = [last + h * slope for h in range(1, len(future) + 1)]
rows = [("Fixed persistence", mae(plan)), ("Daily persistence", mae(daily)),
        ("Fixed drift", mae(drift))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
