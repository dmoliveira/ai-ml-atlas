"""Compare hop count, uniform-cost search and A* on a weighted grid."""

# %% Construct a map
# Entering gravel is expensive. Every move costs at least one.
from heapq import heappop, heappush
from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

G = nx.grid_2d_graph(12, 9).to_directed()
start, goal = (0, 4), (11, 4)
gravel = {(x, y) for x in range(3, 9) for y in range(3, 6)}
for u, v in G.edges:
    G[u][v]["weight"] = 5 if v in gravel else 1

def distance(node):
    return abs(node[0]-goal[0]) + abs(node[1]-goal[1])

# %% Use one priority queue implementation for both cost-aware planners
# Tie-break on cost and position in both runs. Count non-goal nodes expanded.
def search(heuristic):
    best, parent, queue = {start: 0}, {}, [(heuristic(start), 0, start)]
    expanded = 0
    while queue:
        _, cost, u = heappop(queue)
        if cost != best[u]:
            continue
        if u == goal:
            path = [u]
            while path[-1] != start:
                path.append(parent[path[-1]])
            return path[::-1], expanded
        expanded += 1
        for v in G[u]:
            candidate = cost + G[u][v]["weight"]
            if candidate < best.get(v, float("inf")):
                parent[v], best[v] = u, candidate
                heappush(queue, (candidate + heuristic(v), candidate, v))
    raise ValueError("Goal unreachable")

# %% Verify with an independent shortest-path implementation
paths = {"Fewest hops": (nx.shortest_path(G, start, goal), None),
         "Uniform cost": search(lambda v: 0), "A*": search(distance)}
optimum = nx.shortest_path_length(G, start, goal, weight="weight")
fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained")
terrain = np.array([[(x, y) in gravel for x in range(12)] for y in range(9)])
for ax, (label, (path, count)) in zip(axes, paths.items()):
    cost = nx.path_weight(G, path, weight="weight")
    if count is not None:
        assert cost == optimum
    print(label, "cost", cost, "hops", len(path)-1, "expanded", count)
    ax.imshow(terrain, cmap="Oranges", alpha=0.5, origin="lower")
    ax.plot(*zip(*path), "o-", ms=4)
    ax.set(title=f"{label} · cost {cost}", xlabel="Column", ylabel="Row")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/04.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
