"""One experiment per chapter and one reproducible intervention per experiment."""
from . import foundations, machine_learning, deep_learning, advanced

CASES = foundations.CASES + machine_learning.CASES + deep_learning.CASES + advanced.CASES

# Each edit targets the original program. Never apply it to a learner's own draft.
EDITS = [
    ("80% short routes", "w = 0.5", "w = 0.8"),
    ("No offset", "offset = 10**9", "offset = 0"),
    ("One sign reversed", ", 1, -1]", ", 1, 1]"),
    ("Consistent estimate", '"A": 0, "B"', '"A": 4, "B"'),
    ("90% target", "coverage = 0.8", "coverage = 0.9"),
    ("One false alarm", "budget = 0", "budget = 1"),
    ("Prior weight 3", "brier(True, 1)", "brier(True, 3)"),
    ("Just above the tie", "unit_scale = 100", "unit_scale = 3.01"),
    ("Limit of 4", "limit = 2.0", "limit = 4.0"),
    ("Wider stripes", "[0, 1] * 4", "[0, 0, 1, 1] * 2"),
    ("Demand jump", "[16, 18, 20, 22]", "[16, 18, 30, 32]"),
    ("Four longer sequences", "batch = 1\ntokens = 4096", "batch = 4\ntokens = 6144"),
    ("Top result only", "depth = 3", "depth = 1"),
    ("Identical predictions", "conditioned = -0.5", "conditioned = empty"),
    ("Rare success", '("A", 0, .25)', '("A", 1, .25)'),
    ("1 ms between requests", "gap = 2", "gap = 1"),
]


def study(number):
    data = CASES[number - 1]
    name, before, after = EDITS[number - 1]
    if data["code"].count(before) != 1:
        raise ValueError(f"Ambiguous case study edit in {data['slug']}")
    return dict(data, edit=dict(name=name, before=before, after=after))
