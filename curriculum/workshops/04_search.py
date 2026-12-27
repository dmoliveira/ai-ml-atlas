from . import workshop


WORKSHOPS = {
    "state-space": workshop(
        "NetworkX", "Size a battery for a route with one charging stop",
        (
            "A rover must travel from S to B, then to C and finally to G. These legs consume two, one and two units of energy. A charger at B can refill the battery to capacity in one action. The rover starts fully charged.",
            "Represent a state as (location, remaining charge). A travel edge exists only when the current charge covers its cost. A charging edge changes the stored energy while leaving the location fixed.",
            "Construct the directed graph of legal states and use descendants to find those reachable from the start. Include the start in the count. For each capacity, report how many distinct states are reachable and whether any of them is at G.",
        ),
        ("Capacity", "Reachable states", "Goal reachable"),
        [("2 units", 4, 0), ("3 units", 6, 1), ("5 units", 7, 1)],
        (
            "What is the smallest listed battery that lets the rover complete the route?",
            "After leaving B, the rover needs enough charge to cover both remaining legs. There is no charger at C.",
            "3 units",
            "With capacity two, the rover can reach B empty, recharge and arrive at C with one unit. The last leg needs two. With capacity three, the rover reaches B with one, charges to three, then reaches C with two and G with zero.",
            "A battery of five also works. It can reach G with zero charge by skipping the charger or with two by stopping at B. Those two arrivals count as distinct states even though both represent the same place.",
        ),
        (
            "Remove the charger at B. Which capacities can still reach G? How many reachable states does the largest battery have?",
            "The rover now needs five units at departure. Only the largest battery qualifies. Its four reachable states are (S, 5), (B, 3), (C, 2) and (G, 0). A change to the available actions changes the graph even when the map is identical.",
        ),
        """import networkx as nx

legs = [("S", "B", 2), ("B", "C", 1), ("C", "G", 2)]
rows = []
for capacity in (2, 3, 5):
    graph = nx.DiGraph()
    for a, b, cost in legs:
        for charge in range(cost, capacity + 1):
            graph.add_edge((a, charge), (b, charge-cost))
    for charge in range(capacity):
        graph.add_edge(("B", charge), ("B", capacity))
    start = ("S", capacity)
    reached = {start} | nx.descendants(graph, start)
    success = any(place == "G" for place, charge in reached)
    rows.append((f"{capacity} units", len(reached), int(success)))""",
    ),
    "breadth-first": workshop(
        "NetworkX", "Place help desks using a multi-source search",
        (
            "Seven rooms form a corridor numbered zero through six. Adjacent rooms are one step apart. The building manager wants to minimize the maximum distance a student must walk to reach a help desk.",
            "A breadth-first search can start from several sources at once. Each desk begins at distance zero. The first time a room is reached, its distance is the number of steps to the closest desk. This works because every edge has the same cost.",
            "NetworkX’s multi-source shortest-path routine with unit weights computes these same distances. Compare one desk at the entrance, two desks at opposite ends and two desks just inside the ends. Count every room, including those with a desk.",
        ),
        ("Desk locations", "Longest walk", "Total steps"),
        [("0", 6, 21), ("0 and 6", 3, 9), ("1 and 5", 2, 6)],
        (
            "Which arrangement guarantees that every room is within two steps of a desk?",
            "The middle room is three steps from either end. Moving both desks one step inward changes its distance.",
            "1 and 5",
            "For desks at the ends, the distances are [0, 1, 2, 3, 2, 1, 0]. The middle room still requires three steps. With desks at one and five, the distances are [1, 0, 1, 2, 1, 0, 1].",
            "The worst walk falls to two and the total falls to six. There is a trade-off at the entrances, where the walk increases from zero to one. A service goal based on the worst case favors the interior placement.",
        ),
        (
            "Try desks at rooms two and four. Does the worst walk improve? Compare the total distance with the previous arrangement.",
            "The distances become [2, 1, 0, 1, 0, 1, 2]. The worst walk is still two, but the total is seven. Two layouts can tie on the worst case while differing on average. A second criterion can break that tie.",
        ),
        """import networkx as nx

corridor = nx.path_graph(7)
rows = []
for label, desks in [("0", [0]), ("0 and 6", [0, 6]), ("1 and 5", [1, 5])]:
    distance = nx.multi_source_dijkstra_path_length(corridor, desks, weight=None)
    rows.append((label, max(distance.values()), sum(distance.values())))""",
    ),
    "uniform-cost": workshop(
        "NetworkX", "Find when a toll changes the cheapest route",
        (
            "A shuttle can take a short bridge route or a longer ground route. The bridge has a variable toll. The route planner must compare total costs after the toll changes, even though the number of edges stays fixed.",
            "The bridge uses two edges, each with a base cost of one. The ground route uses three edges with costs two, one and two. The bridge toll is added once to the second edge. Use a directed graph and nonnegative costs.",
            "Dijkstra’s algorithm returns both the length and the path. Here length means the sum of the selected edge weights. Measure the number of hops separately by subtracting one from the number of vertices on the returned path.",
        ),
        ("Toll", "Minimum cost", "Hops"),
        [("0", 2, 2), ("2", 4, 2), ("4", 5, 3)],
        (
            "At which listed toll does the lowest-cost path first use the three-edge ground route?",
            "Compare the bridge cost of 2 + toll with the ground cost of five.",
            "4",
            "At toll zero the bridge costs two. At toll two it costs four. Both are cheaper than the ground route. At toll four the bridge costs six and the three-edge route wins at five.",
            "The edge count grows from two to three. The cost-aware algorithm is responding to the new price. A breadth-first search still finds the two-hop route first because the toll has no effect on the unweighted graph.",
        ),
        (
            "Try a bridge toll of exactly three. Can you infer a unique best path from the minimum cost?",
            "Both paths cost five. There are two optimal routes. Use all_shortest_paths with the weight attribute to inspect them. To prefer fewer stops in a tie, specify that as a second criterion instead of relying on the order in which the graph was built.",
        ),
        """import networkx as nx

roads = nx.DiGraph()
roads.add_weighted_edges_from([
    ("S", "Bridge", 1), ("Bridge", "G", 1),
    ("S", "Park", 2), ("Park", "Hill", 1), ("Hill", "G", 2),
])
rows = []
for toll in (0, 2, 4):
    roads["Bridge"]["G"]["weight"] = 1 + toll
    cost, path = nx.single_source_dijkstra(roads, "S", target="G")
    rows.append((str(toll), cost, len(path)-1))""",
    ),
    "a-star": workshop(
        "NetworkX", "Build a lower bound from a landmark",
        (
            "A route planner knows the distance from every station to one landmark. Can those distances help it estimate the remaining cost to a destination without computing a full shortest-path solution for every query?",
            "In an undirected graph the triangle inequality implies d(v, G) ≥ |d(L, v) − d(L, G)|. The right side is a lower bound for A* using landmark L. You can precompute one distance table per landmark.",
            "Use streets S–A of cost two, A–G of cost three, S–B of cost two, B–C of cost one and C–G of cost seven. Compare landmarks S, B and C. For this teaching audit, compute the exact distances too. Measure the bound at C and the sum of the gaps to the true distances across all five stations.",
        ),
        ("Landmark", "Lower bound at C", "Total gap"),
        [("S", 2, 9), ("B", 6, 1), ("C", 7, 3)],
        (
            "Which landmark gives the smallest total gap across all five stations?",
            "The strongest bound at C alone need not give the best bounds across the whole graph.",
            "B",
            "From B the distances to S, A, B, C and G are 2, 4, 0, 1 and 7. Subtracting the distance to G and taking absolute values gives 5, 3, 7, 6 and 0. The true distances to G are 5, 3, 7, 7 and 0.",
            "The B landmark misses by one at C and is exact elsewhere. Using C gives an exact bound at C but underestimates three other stations by one each. The sum of gaps scores heuristic quality here. Actual search effort also depends on the start and the order of equal priorities.",
        ),
        (
            "Store both B and C and take the larger lower bound at each station. What happens to the total gap?",
            "The B bound is exact at every station except C, and the C bound is exact there. Their maximum is exact everywhere, so the total gap is zero. Taking a maximum preserves the lower-bound property because neither estimate exceeds the true cost.",
        ),
        """import networkx as nx

graph = nx.Graph()
graph.add_weighted_edges_from([
    ("S", "A", 2), ("A", "G", 3), ("S", "B", 2),
    ("B", "C", 1), ("C", "G", 7),
])
truth = nx.single_source_dijkstra_path_length(graph, "G")
rows = []
for landmark in ("S", "B", "C"):
    d = nx.single_source_dijkstra_path_length(graph, landmark)
    bound = {v: abs(d[v] - d["G"]) for v in graph}
    gap = sum(truth[v] - bound[v] for v in graph)
    assert all(bound[v] <= truth[v] for v in graph)
    rows.append((landmark, bound["C"], gap))""",
    ),
    "constraints": workshop(
        "SciPy", "Assign three jobs without double-booking a machine",
        (
            "Three jobs must run on three different machines. The fastest machine for the first job is also the fastest for the second. A greedy allocation can force a later job into an expensive slot.",
            "The cost matrix has jobs as rows and machines as columns. The rows are [2, 4, 7], [1, 8, 6] and [6, 2, 3]. Each job takes one machine. Each machine accepts one job. The objective is the sum of costs.",
            "Compare two orders for a greedy assignment with SciPy’s linear_sum_assignment. Report the total cost and the largest individual cost. The library optimizes the sum under the one-to-one constraint.",
        ),
        ("Assignment", "Total cost", "Largest job cost"),
        [("Greedy 1–2–3", 10, 6), ("Greedy 2–3–1", 10, 7), ("Minimum sum", 8, 4)],
        (
            "Which method finds the lowest total cost for these three jobs?",
            "Job two benefits most from machine one. Try assigning job one to machine two instead.",
            "Minimum sum",
            "Assign job one to machine two for four, job two to machine one for one and job three to machine three for three. The sum is eight. The alternative with job one on machine three costs 7 + 1 + 2 = 10.",
            "The first greedy order assigns machines one, three and two to jobs one, two and three. The second greedy order gives machine three to job one. An early local choice changes the feasible choices for later jobs.",
        ),
        (
            "Machine two becomes unavailable to job one. Set that matrix entry to positive infinity. What is the new optimum?",
            "Job two keeps machine one, job three takes machine two and job one takes machine three. The new cost is ten. If the forbidden assignments leave no complete matching, the solver reports an infeasible problem. Check that each job has a legal assignment in the returned solution.",
        ),
        """import numpy as np
from scipy.optimize import linear_sum_assignment

cost = np.array([[2, 4, 7], [1, 8, 6], [6, 2, 3]], dtype=float)

def greedy(order):
    free = set(range(3))
    selected = []
    for job in order:
        machine = min(free, key=lambda m: cost[job, m])
        free.remove(machine)
        selected.append(cost[job, machine])
    return selected

jobs, machines = linear_sum_assignment(cost)
assignments = {
    "Greedy 1–2–3": greedy([0, 1, 2]),
    "Greedy 2–3–1": greedy([1, 2, 0]),
    "Minimum sum": cost[jobs, machines],
}
rows = [(name, sum(values), max(values)) for name, values in assignments.items()]""",
    ),
    "minimax": workshop(
        "NumPy", "Improve a worst-case payoff with a randomized move",
        (
            "Two players choose simultaneously. Your rows are moves A and B. The opponent’s columns are left and right. Your payoffs for A are three and zero. Your payoffs for B are one and two.",
            "Suppose the opponent knows your strategy but cannot observe the particular draw before replying. With probability p of playing A, your expected payoff against left is 3p + 1(1 − p). Against right it is 2(1 − p).",
            "A mixed strategy protects its smaller expected payoff across the two replies. Compare the two pure moves with two randomization policies. The code multiplies the probability vector by the payoff matrix to obtain the expected payoff against each column.",
        ),
        ("Chance of A", "Against left", "Against right"),
        [("0%", 1, 2), ("25%", 1.5, 1.5), ("50%", 2, 1), ("100%", 3, 0)],
        (
            "Which policy has the largest guaranteed expected payoff against an opponent choosing the less favorable column?",
            "Find the smaller number in each row. Compare those minima.",
            "25%",
            "The pure moves guarantee one and zero. Playing A half the time guarantees one. At p = 0.25 the two expected payoffs are equal at 1.5, so neither reply can lower the expected value.",
            "The left payoff increases with p and the right payoff decreases. Their intersection solves 1 + 2p = 2 − 2p, yielding p = 0.25. This maximizes the smaller payoff over the entire interval.",
        ),
        (
            "Change the move order so the opponent sees your realized move before choosing a reply. What is the best guarantee now?",
            "The opponent can answer A with right for zero and B with left for one. The expected payoff of a mixture is then 1 − p. Always choosing B guarantees one. The earlier benefit depended on concealing the realized move until both decisions were made.",
        ),
        """import numpy as np

payoff = np.array([[3., 0.], [1., 2.]])
rows = []
for p in (0, .25, .5, 1):
    policy = np.array([p, 1-p])
    left, right = policy @ payoff
    rows.append((f"{100*p:g}%", left, right))""",
    ),
}
