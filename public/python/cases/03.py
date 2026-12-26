# Do six machines support a model upgrade?
# Two fault detectors ran on the same six machines. The candidate missed ten fewer faults. Should duplicating the logs make that evidence stronger?
# Two-sided p-value
# Change the last difference from −1 to +1. Before running, count the sign patterns that can match the absolute sum of all positive differences.

from itertools import product

differences = [4, 3, 2, 1, 1, -1]

def exact_p(values):
    observed = abs(sum(values))
    extreme = 0
    for signs in product((-1, 1), repeat=len(values)):
        score = sum(s * d for s, d in zip(signs, values))
        extreme += abs(score) >= observed
    return extreme / (2 ** len(values))

rows = [("By machine", exact_p(differences)),
        ("Copies independent", exact_p(differences * 2)),
        ("Copies grouped", exact_p([2*d for d in differences]))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
