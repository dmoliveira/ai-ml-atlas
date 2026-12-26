"""Compare shortest paths by hop count and walking time with NetworkX."""

# %% Attach travel times to a directed graph
import networkx as nx

campus = nx.DiGraph()
campus.add_weighted_edges_from([
    ("Lab", "Hill", 8), ("Hill", "Hall", 5),
    ("Lab", "Quad", 2), ("Quad", "Cafe", 2), ("Cafe", "Hall", 3),
], weight="minutes")
print(campus.number_of_nodes(), "places,", campus.number_of_edges(), "links")

# %% Ask two different shortest-path questions
fewest = nx.shortest_path(campus, "Lab", "Hall")
fastest = nx.shortest_path(campus, "Lab", "Hall", weight="minutes")

def duration(route):
    return nx.path_weight(campus, route, weight="minutes")

for route in (fewest, fastest):
    print(" → ".join(route), duration(route), "minutes")

# %% Refuse incomplete edge data
def check_times(graph):
    missing = [(u, v) for u, v, data in graph.edges(data=True)
               if "minutes" not in data or data["minutes"] < 0]
    if missing:
        raise ValueError(f"Check travel times on {missing}")

check_times(campus)
assert duration(fastest) == 7
broken = campus.copy()
del broken["Lab"]["Hill"]["minutes"]
try:
    check_times(broken)
except ValueError as error:
    print(error)
