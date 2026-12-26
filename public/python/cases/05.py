# Put an interval around a power forecast
# A model predicts a server will use 120 watts. A planner wants an interval with 80% marginal coverage. Which errors may be used to choose its width?
# Coverage (%)
# Raise the target to 90% and then 95%. Can nine calibration scores support a finite radius at both targets with this rule?

from math import ceil, inf

calibration = [1, 1, 2, 2, 2, 3, 3, 4, 7]
coverage = 0.8
rank = ceil((len(calibration) + 1) * coverage)
radius = (sorted(calibration)[rank - 1]
          if rank <= len(calibration) else inf)

def covered(errors):
    return 100 * sum(abs(e) <= radius for e in errors) / len(errors)

ordinary = [0, 2, -3, 4, 6]
hot = [2, 4, -5, 6, 8]
rows = [("Target", 100 * coverage), ("Ordinary", covered(ordinary)),
        ("Hot rack", covered(hot))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
