# A faster batch misses its response deadline
# Batching finishes eight predictions four milliseconds earlier, yet a user waits longer. Can the server meet an 11 ms p95 target?
# Time (ms)
# Set the arrival gap to 1 ms. Predict which policy now has the lower p95. Does either meet the same target?

from math import ceil

gap = 2
arrivals = [gap * i for i in range(8)]

def simulate(size, service):
    assert len(arrivals) % size == 0
    free = 0
    latencies = []
    for i in range(0, len(arrivals), size):
        group = arrivals[i:i + size]
        free = max(free, group[-1]) + service
        latencies.extend(free - t for t in group)
    rank = ceil(0.95 * len(latencies))
    return free, sorted(latencies)[rank - 1]

one, p1 = simulate(1, 3)
four, p4 = simulate(4, 6)
rows = [("Single finish", one), ("Batch finish", four),
        ("Single p95", p1), ("Batch p95", p4)]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
