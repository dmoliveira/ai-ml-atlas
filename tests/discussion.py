"""Check the arithmetic in each of the two public answers per chapter."""

from math import isclose
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curriculum import chapters
from curriculum.discussion.bank import QUESTIONS


def contains(n, first, second):
    pair = QUESTIONS[n]
    for field, tokens in (("reasoning", first), ("result", second)):
        for x in tokens:
            assert str(x) in pair[field], (n, field, x)


units = list(chapters())
assert len({q["title"] for q in QUESTIONS.values()}) == len(units) == 16
for c in units:
    q = QUESTIONS[c["id"]]
    assert q == c["discussion"]
    assert q["focus"] in [l["slug"] for l in c["lessons"]]
    assert all(q.values()) and q["title"].endswith("?")
    assert len(q["goal"]) <= 165

# Bounds on the missing count and a derivative after an input unit change.
total = sum([12, 18, 30])
contains(1, (total, total // 3), [(total + x) // 4 for x in (8, 16)])
w = 0.1 * 6 * 2
loss = 0.5 * (w * 2 - 6) ** 2
contains(2, [round(w, 1), round(loss, 2)], [round((w * 2) / (6 * 20**2), 3)])
# Compare A and B on the same validation cases.
cost_a = lambda m: 2 * m + 18
cost_b = lambda m: 5 * m + 3
ties = [m for m in range(100) if cost_a(m) == cost_b(m)]
assert ties == [5] and cost_a(6) < cost_b(6)
contains(3, ["m = " + str(ties[0])], [cost_a(8), cost_b(8)])


# The goal competes with the frontier, even if A is removed first.
def cost_at_pop(hb):
    assert 2 + 1 < 4 + hb
    return 2 + 6 if 2 + 6 < 4 + hb else 4 + 2


contains(4, ["Start, A, B, Goal", f"costing {cost_at_pop(2)}"], [f"returns {cost_at_pop(5)}"])

r = [y - yh for y, yh in zip([14, 16, 26, 44], [10, 20, 30, 40])]
assert sum(r) == 0
contains(5, [f"{sum(map(abs, r)) // 4} watts"], [sum((u - k) ** 2 for u in r) // 4 for k in (0, 2)])
dist = lambda scale: [(3 * scale) ** 2 + 1, scale**2 + 4]
contains(6, [*dist(1), "B wins"], [*dist(0.001), "A wins"])
leaf = lambda h, penalty: 6 / (h + penalty)
assert isclose(0.5 * leaf(2, 1), leaf(2, 4)) and not isclose(0.5 * leaf(8, 1), leaf(8, 4))
contains(7, [round(leaf(8, 1), 3)], ["B = 1/3", "B = 1/2"])
pump = [(-10, -1), (-10, 1), (10, -1), (10, 1)]
sx, sy = [sum(v * v for v in axis) for axis in zip(*pump)]
assert sum(x * y for x, y in pump) == 0
contains(8, [f"{100 * sx / (sx + sy):.2f}%"], ["half of the variation"])


# Finite differences independently check the negative branch.
def objective(weight, slope):
    z = 2 * weight - 3
    return (max(z, slope * z) - 5) ** 2 / 2


def grad(slope):
    return round((objective(1.001, slope) - objective(0.999, slope)) / 0.002, 2)


assert grad(0) == 0
contains(9, [objective(1, 0), "zero update"], [str(grad(0.1)).replace("-", "−")])
filters = lambda hidden: 2 * hidden * 3**2
contains(10, [f"9 to {9 - 2} to {9 - 4}"], [filters(1), filters(4), 5**2])
last = max(h for h in range(24) if h + 1.5 <= 12)
contains(11, [f"{last:02}:00", "16:30"], [f"{last - 3:02}:00", "11:30"])
weights, values = [2, 3, 5], [10, 20, 100]
num = sum(s * v for s, v in list(zip(weights, values))[:2])
contains(
    12, [f"= {num // sum(weights)}.", f"giving {num // sum(weights[:2])}."], ["denominator is zero"]
)

recall = lambda s, k: len(set(s[:k]) & set("PQ")) / 2
assert [recall(d, 3) for d in ("PXYQ", "XPQY")] == [0.5, 1]
assert all(recall(d, 2) == 0.5 for d in ("PXYQ", "XPQY"))
contains(13, ["recall 1/2", "recall 1."], ["recall 1/2", "omits Q"])
a = 1 / (1 + 4)
contains(14, [0.25, 1 - 0.25, "1/3"], [a, 4 * a, 8 * a])
targets = [2, 2 + 0.9 * 5]
contains(15, [targets[1]], [4 + 0.2 * (t - 4) for t in targets])
caught = [round(0.9 * x + 0.6 * (100 - x)) for x in [80, 30]]
contains(16, [*caught, f"{caught[0] - caught[1]} percentage points"], ["60%", "miss the criterion"])
print("Checked all 16 chapter goals, linked lessons and two rounds of discussion answers.")
