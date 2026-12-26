# When A* must revisit a junction
# A route planner never overestimates the cost to the goal. Why does it return a route costing 8 when a route costing 6 exists?
# Route cost
# Set h(A) to 4 without changing h(B). Check every edge for consistency and predict what happens to the first run.

from heapq import heappop, heappush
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
        ("Zero heuristic", search(dict.fromkeys(h, 0), False))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
