# Can yesterday’s recommendations evaluate a new rule?
# Three of the four students shown tutorial A completed it. Should we predict a 75% completion rate if everyone is shown A?
# Estimated completions (%)
# Change the only A reward at probability 0.25 from 0 to 1. What happens to both estimates? Then replace that entire group with four B rows at probability of A equal to zero.

# Each row is (logged action, completion, probability of A).
logs = [("A", 1, .75)] * 3 + [("B", 0, .75)]
logs += [("A", 0, .25)] + [("B", 1, .25)] * 3

def evaluate(records):
    if any(not 0 < p <= 1 for _, _, p in records):
        raise ValueError("The target needs positive support for A")
    matches = [(r, p) for a, r, p in records if a == "A"]
    matched = sum(r for r, p in matches) / len(matches)
    ips = sum(r / p for r, p in matches) / len(records)
    return [("Matched rows", 100 * matched), ("IPS", 100 * ips)]

rows = evaluate(logs)

for label, value in rows:
    print(f"{label}\t{value:.10g}")
