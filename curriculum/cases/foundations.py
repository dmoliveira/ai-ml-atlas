from . import case

CASES = [
    case(
        "simpsons-paradox", "When every route improves but the total falls", "Simpson’s paradox",
        "Compare two dispatch rules under different traffic mixes. Reweight both to the same population and explain why the result reverses.",
        ["rows-and-labels", "macro-micro"],
        "A dispatcher improved on-time delivery on both short and long routes. Why did the overall rate fall from 87% to 72.5%?",
        "A campus courier service tried dispatch rule A in term one and rule B in term two. Under A, 810 of 900 short deliveries and 60 of 100 long deliveries arrived on time. Under B, the corresponding counts were 95 of 100 and 630 of 900. A new dormitory opened between terms. The team wants to know which rule to use next year.",
        "Start with the denominator. The pooled rate answers how often an actual parcel arrived on time in that term. A standardized comparison asks what would have happened to the reported rates if the proportions of short and long routes had been equal. Divide within each route type first. Then use the same weights for both rules. Sketch each rate as a straight line between its two endpoints as the short-route share changes.",
        "standardized rate = w × short-route rate + (1 − w) × long-route rate",
        """# Each pair is (on time, attempted). Keep the order short, long.
a = [(810, 900), (60, 100)]
b = [(95, 100), (630, 900)]
w = 0.5

def observed(counts):
    hits, total = zip(*counts)
    return 100 * sum(hits) / sum(total)

def fixed(counts, share):
    short, long = [s / n for s, n in counts]
    return 100 * (share * short + (1 - share) * long)

rows = [("A observed", observed(a)), ("B observed", observed(b)),
        ("A fixed mix", fixed(a, w)), ("B fixed mix", fixed(b, w))]""",
        "On-time deliveries (%)", [("A observed", 87), ("B observed", 72.5), ("A fixed mix", 75), ("B fixed mix", 82.5)],
        "Short-route performance rose from 90% to 95%. Long-route performance rose from 60% to 70%. But the share of long trips jumped from 10% to 90%. At a common 50–50 mix B is ahead by 7.5 percentage points. At any common mix its advantage lies between 5 and 10 points.",
        "Keep the observed rate for customer reporting. For next year’s planning, publish both route-level rates and a comparison weighted by the expected routes. Explain how the weights were chosen. A customer may care about the actual decline even when the standardized comparison favors B.",
        "These are different terms. Weather, staffing and the definition of a late arrival may also have changed. Standardizing by distance alone cannot establish the causal effect of dispatch software. A randomized comparison within route types would address a different question.",
        "Set w to 0.8. Predict both fixed-mix bars and the gap. Which two bars must stay unchanged?",
        "A becomes 0.8 × 90 + 0.2 × 60 = 84%. B becomes 90%. The gap is 6 points. The two observed rates depend only on recorded counts and therefore stay at 87% and 72.5%.",
        ("Stanford Encyclopedia of Philosophy · Simpson’s paradox", "https://plato.stanford.edu/entries/paradox-simpson/"),
    ),
    case(
        "stable-streaming-variance", "The sensor that lost its variance", "Streaming variance",
        "Reproduce cancellation in a variance calculation with a large offset. Compare a direct formula, a centered calculation and Welford’s online update.",
        ["spread", "missing-data"],
        "A vibration sensor still moves by two counts in either direction. After a firmware change its variance dashboard reads zero. Is the sensor stuck?",
        "Five consecutive readings differ from their center by −2, −1, 0, 1 and 2. The firmware now transmits a large counter offset along with the signal. Adding a constant cannot change mathematical variance. That invariance gives you a test without needing a second calibrated instrument.",
        "The direct identity subtracts a squared mean from a mean of squares. Around 10¹⁸, neighboring binary64 values are farther apart than the variance we want to measure. Once both large terms round to the same number the small difference is gone. Centering first keeps the intermediate values small. Welford’s method goes further by updating the mean and the running sum of squared deviations after each observation, without storing the window.",
        "δ = x − old mean   ·   new mean = old mean + δ/n\nM₂ ← M₂ + δ × (x − new mean)",
        """offset = 10**9
signal = [-2, -1, 0, 1, 2]
values = [offset + x for x in signal]
n = len(values)
mean = sum(values) / n
direct = sum(x*x for x in values) / n - mean**2
centered = sum((x - mean)**2 for x in values) / n

running = m2 = 0.0
for count, x in enumerate(values, 1):
    delta = x - running
    running += delta / count
    m2 += delta * (x - running)

rows = [("Direct", direct), ("Centered", centered),
        ("Streaming", m2 / n)]""",
        "Population variance (counts²)", [("Direct", 0), ("Centered", 2), ("Streaming", 2)],
        "The centered squared deviations sum to 10. Dividing by five gives 2. The direct result is zero even though the raw inputs are distinct. The integer products in this script are exact until division produces a floating-point mean of squares. That conversion is already enough to lose the difference.",
        "For a batch already in memory, use a tested variance implementation with an appropriate accumulator precision. For a stream, keep the count, running mean and M₂. Test both small and large offsets before replacing an existing monitor.",
        "The calculation treats these five values as the entire population. A sample-variance estimate using n − 1 would be 2.5. No downstream algorithm can recover variation that a sensor rounded away before transmission.",
        "Set offset to 0. Then increase it to 10**12. Which method changes, and why is clipping a negative result to zero a poor fix?",
        "All three estimates are 2 at zero offset. With the very large offset the direct difference can be nonsensical, even negative on some inputs. Clipping hides the numerical failure and still loses a real signal. The centered and streaming calculations retain 2 for this sequence.",
        ("John D. Cook · Accurately computing sample variance online", "https://www.johndcook.com/blog/standard_deviation/"),
    ),
    case(
        "paired-permutation-test", "Do six machines support a model upgrade?", "Paired permutation test",
        "Enumerate an exact paired test in Python and show how copying sensor records can create a misleading impression of evidence.",
        ["cross-validation", "honest-splits"],
        "Two fault detectors ran on the same six machines. The candidate missed ten fewer faults. Should duplicating the logs make that evidence stronger?",
        "For each machine record baseline misses minus candidate misses. The differences are 4, 3, 2, 1, 1 and −1. Positive values favor the candidate. The same conditions affected both detectors on each machine, so keep their measurements paired. Machines, rather than individual log lines, are the assumed independent units.",
        "Under a null hypothesis that allows the detector labels to be swapped independently within each machine, every sign pattern is equally plausible. There are only 2⁶ = 64 patterns. Count how often the absolute total is at least as large as the observed absolute total. The absolute value makes this a two-sided test. For the deliberately flawed comparison, duplicate every record and allow the two copies to swap independently.",
        "two-sided p = count(|signed sum| ≥ |observed sum|) / 2ⁿ",
        """from itertools import product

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
        ("Copies grouped", exact_p([2*d for d in differences]))]""",
        "Two-sided p-value", [("By machine", 0.125), ("Copies independent", 0.01171875), ("Copies grouped", 0.125)],
        "Eight of 64 valid sign patterns reach an absolute total of ten or more. Treating copies as independent gives 48 of 4,096 patterns, about 0.0117. That smaller number comes from imaginary independence. If each pair of copies must move together, both the observed and permuted totals double and the p-value returns to 0.125.",
        "Report the per-machine differences and the observed mean improvement of 10/6 misses alongside uncertainty. Before deployment, collect evidence across more independent machines or sites. A decision also needs a cost for the misses and any added false alerts.",
        "The test assumes exchangeability under the null. Equality of two population means alone does not imply that symmetry. The p-value is a tail probability under the assumed randomization, not the probability that the candidate is worse. Exact enumeration becomes expensive for large n.",
        "Change the last difference from −1 to +1. Before running, count the sign patterns that can match the absolute sum of all positive differences.",
        "Only the all-positive and all-negative patterns reach 12. The two-sided p-value becomes 2/64 = 0.03125. The sensitivity to one machine is an important part of the report.",
        ("SciPy · Permuting paired samples", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html"),
    ),
    case(
        "astar-reopening", "When A* must revisit a junction", "Inconsistent heuristics",
        "Trace a four-node A* search where a valid lower bound still produces a costly route if the algorithm permanently closes visited nodes.",
        ["a-star", "uniform-cost"],
        "A route planner never overestimates the cost to the goal. Why does it return a route costing 8 when a route costing 6 exists?",
        "The map has four vertices. From S, go directly to A for 4 or reach B for 1. Moving from B to A costs 1. The only edge into G goes from A and costs 4. The estimate at B is 5, exactly the cost from B to G. All other estimates are zero. Every estimate is admissible.",
        "Admissibility compares each estimate with the true remaining cost. Consistency is a condition across each edge. Along B → A the estimate falls by 5 even though the edge costs 1. A can leave the priority queue before the best path to it is known. Compare three implementations using identical edges. Only the estimate and the rule for reopening a node change.",
        "consistency requires h(u) ≤ edge_cost(u,v) + h(v) on every edge",
        """from heapq import heappop, heappush
edges = {"S": [("A", 4), ("B", 1)], "B": [("A", 1)], "A": [("G", 4)]}
h = {"S": 0, "A": 0, "B": 5, "G": 0}

def search(estimate, reopen):
    queue = [(estimate["S"], 0, "S")]
    seen, best = set(), {"S": 0}
    while queue:
        _, cost, u = heappop(queue)
        if cost != best[u] or (u in seen and not reopen):
            continue
        if u == "G":
            return cost
        seen.add(u)
        for v, price in edges[u]:
            total = cost + price
            if total < best.get(v, float("inf")):
                best[v] = total
                heappush(queue, (total + estimate[v], total, v))

rows = [("Closed once", search(h, False)), ("Reopen", search(h, True)),
        ("Zero heuristic", search(dict.fromkeys(h, 0), False))]""",
        "Route cost", [("Closed once", 8), ("Reopen", 6), ("Zero heuristic", 6)],
        "After S expands, A has priority 4 and B has priority 6. A first offers G at cost 8. B then finds a route to A at cost 2. If the new A entry is discarded just because A was expanded before, the old goal survives. Reopening A offers G at cost 6.",
        "Keep the best known cost for each state. Ignore stale queue entries, but allow an improved state to expand again unless you have established consistency. Compare the cost with uniform-cost search on small maps before trying a faster heuristic on a larger network.",
        "The graph is finite, edges are nonnegative and h(G) is zero. The example does not justify using the same stopping rule with negative costs. Matching costs on one map is a regression check, not a proof about every map.",
        "Set h(A) to 4 without changing h(B). Check every edge for consistency and predict what happens to the first run.",
        "The critical inequality becomes 5 ≤ 1 + 4. Now B has priority 6 and the initial A entry has priority 8. B reveals the better A before A expands, so all three searches return 6.",
        ("Red Blob Games · Implementing A* with a priority queue", "https://www.redblobgames.com/pathfinding/a-star/implementation.html"),
    ),
]
