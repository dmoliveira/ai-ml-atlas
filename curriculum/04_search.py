from curriculum import L

title = "Search & decisions"
summary = "Plan routes, satisfy constraints and choose moves against an opponent."
libraries = ["Python", "NetworkX", "Matplotlib"]
requires = [1, 2]
reading = [
    ["UC Berkeley · Informed search", "https://inst.eecs.berkeley.edu/~cs188/textbook/search/informed.html"],
    ["UC Berkeley · AI textbook", "https://inst.eecs.berkeley.edu/~cs188/textbook/"],
    ["NetworkX · Shortest paths", "https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html"],
]
project = "Route a delivery rover"
brief = "A rover can cross gravel or follow a longer paved corridor. Compare fewest hops, minimum travel cost and guided search on a weighted grid."
milestones = [
    "Draw a campus map. Verify the cost of the fewest-hop path by summing its edges.",
    "Compare expanded nodes for uniform cost and A* under the same tie rule. Check optimal cost against NetworkX.",
    "Close a corridor and replan. Give an argument for when Manhattan distance is a valid lower bound."
]
lessons = [
    L("state-space", "Model the state space",
      "A planner imagines the consequences of actions before taking one. To route a robot, first describe its state, the actions allowed there, their costs and the goal. A good state remembers enough to predict what each action does next.",
      "A grid position may suffice until the robot needs a key. Visiting a door before collecting the key and returning afterward lead to different options. Merging those states would discard a useful path. Recording irrelevant history makes search unnecessarily large.",
      "state = (row, column, has_key)",
      "On a two by three grid there are six positions. A Boolean key flag doubles the number of possible descriptions to twelve. Walls or the order of pickups can make some of them unreachable.",
      """from itertools import product
states = list(product(range(2), range(3), [False, True]))
door = (0, 2)
print("Descriptions:", len(states))
print("May exit:", [s for s in states if s[:2] == door and s[2]])""",
      "Add three possible battery levels. Require a positive level to exit. How many states can now finish?",
      ("Two histories should remain separate if they differ in what way?", "Which future actions are legal", "The color used to draw their paths", "The order of printed log lines", "Future consequences depend on the key. A path drawing or a log line need not affect the robot’s decisions."),
      [(f"There are {n} cells, two key states and {b} battery levels. How many state descriptions exist before checking reachability?", n*2*b, f"Combine the independent fields by multiplication. {n} × 2 × {b} = {n*2*b}.") for n,b in ((8,3),(9,2),(12,4),(5,1))]),

    L("breadth-first", "Breadth-first search",
      "When every move costs one step, explore the nearest states first. Breadth first search keeps a queue. New discoveries join the back, so states at the same depth are handled before the next layer takes over.",
      "Mark a state when you enqueue it to avoid duplicate work around cycles. The first discovery then uses the fewest edges in an unweighted graph. Store a parent pointer if you need the actual route. A wide frontier can still use a lot of memory.",
      "distance(child) = distance(parent) + 1",
      "From S, discover A and B at distance 1. Expanding A discovers G at distance 2. A later route from B through C reaches G in 3 moves, so it cannot improve that first distance.",
      """from collections import deque
edges = {"S": "AB", "A": "SG", "B": "C", "C": "G", "G": ""}
queue, dist = deque(["S"]), {"S": 0}
while queue:
    u = queue.popleft()
    for v in edges[u]:
        if v not in dist:
            dist[v] = dist[u] + 1
            queue.append(v)
print(dist)""",
      "Store a parent for every discovered state and trace the route backward from G. Reverse neighbor order and check what can change.",
      ("What does the queue guarantee with equal move costs?", "Expansion in nondecreasing depth", "The cheapest route with arbitrary edge costs", "A constant memory footprint", "New nodes join behind shallower ones. Replacing equal costs with varying weights breaks the link between depth and travel cost."),
      [(f"A full binary tree has a root at depth zero. How many nodes are exactly at depth {d}?", 2**d, f"Each layer doubles. Starting from one root gives 2 raised to {d}.") for d in (2,3,5,7)]),

    L("uniform-cost", "Uniform-cost search",
      "A path with fewer roads may take longer. Uniform cost search prioritizes the total cost paid so far. A priority queue returns the cheapest candidate, which might be several short roads away from the start.",
      "With nonnegative costs, the cheapest current route to a popped state is final once stale entries are skipped. A cheaper detour may still appear after a state is first discovered. Stop when the goal is removed from the queue at its best cost.",
      "candidate cost = best cost to u + edge cost from u to v",
      "S connects directly to G for 9. Going S to A costs 2 and A to G costs 3. The first discovery of G costs 9. Expanding A improves it to 5 before G is popped.",
      """from heapq import heappop, heappush
graph = {"S": [("G", 9), ("A", 2)], "A": [("G", 3)], "G": []}
best, q = {"S": 0}, [(0, "S")]
while q:
    cost, u = heappop(q)
    if cost != best[u]:
        continue
    for v, w in graph[u]:
        if cost+w < best.get(v, float("inf")):
            best[v] = cost+w
            heappush(q, (cost+w, v))
print(best)""",
      "Lower the direct edge cost to 4. Record every pop and identify the stale entry in the original run.",
      ("When can the search return an optimal goal with nonnegative costs?", "When the cheapest valid goal entry is popped", "When a goal is first discovered", "After visiting one neighbor", "A discovery is only an upper bound. Popping the least cost valid route rules out a cheaper unfinished path."),
      [(f"The direct edge costs {a}. The detour costs {b} then {c}. What is the minimum cost?", min(a,b+c), f"Compare the direct {a} with the sum {b+c}. Fewer edges do not necessarily win.") for a,b,c in ((8,2,4),(3,2,5),(10,3,4),(5,1,9))]),

    L("a-star", "Guide the frontier with A*",
      "A star search adds an estimate of the cost remaining to the cost already paid. An estimate that never exceeds the true cheapest remaining cost is admissible. It lets the planner aim toward the goal without ruling out a cheaper detour.",
      "On a four direction grid with unit moves, Manhattan distance ignores walls and is a lower bound. It is also consistent, meaning each move can reduce the estimate by at most its cost. An admissible but inconsistent estimate may require reopening previously expanded states.",
      "f(n) = g(n) + h(n)     •     h = |Δrow| + |Δcolumn|",
      "Candidate A has cost 3 and sits four steps from the goal by Manhattan distance. Candidate B cost 5 and sits one step away. Their priorities are 7 and 6, so B is expanded first.",
      """goal = (5, 4)
def h(pos):
    return sum(abs(a-b) for a,b in zip(goal, pos))

frontier = [((2, 3), 3), ((4, 4), 5)]
print(sorted((g+h(pos), pos) for pos,g in frontier))""",
      "Allow a diagonal step costing one. Find a nearby start where Manhattan distance overestimates. Replace the sum with a maximum and explain why it works.",
      ("Setting every estimate to zero gives which method?", "Uniform-cost search", "Depth-first search", "Greedy search on distance alone", "With no remaining estimate, the priority equals only the cost already paid."),
      [(f"At ({x}, {y}) with goal (6, 6), cost so far {g} and unit cardinal moves, what is the Manhattan A* priority?", g+12-x-y, f"The remaining estimate is {6-x} + {6-y}. Add the paid cost of {g}.") for x,y,g in ((1,4,2),(4,5,7),(2,2,1),(6,6,5))]),

    L("constraints", "Solve by constraint propagation",
      "A timetable is a search problem without a natural route. Give each class a set of possible times, then rule out combinations that violate a requirement. Narrowing those domains before branching can avoid a huge amount of trial and error.",
      "When two classes share a room, fixing one time removes that value from the other class. Propagate new singleton domains. If a domain becomes empty, undo the choice. Local consistency can leave a globally impossible assignment, so a full solver may still need backtracking.",
      "feasible assignments ⊆ D₁ × D₂ × … × Dₙ",
      "Three classes A, B, C each have slots 1 and 2. A differs from B and B differs from C. Fix A to 1. Then B must be 2 and C must be 1. Adding A different from C makes the problem impossible.",
      """from itertools import product
slots = [1, 2]
solutions = [(a,b,c) for a,b,c in product(slots, repeat=3)
             if a != b and b != c]
print(solutions)""",
      "Add a != c and try two slots, then three. Count how many candidates the exhaustive loop considers before filtering.",
      ("An unassigned variable loses every legal value. What now?", "Reject this branch and backtrack", "Declare every branch impossible", "Ignore one constraint silently", "This partial assignment has no extension. A different earlier choice may restore a legal domain."),
      [(f"Two classes each have {n} time slots and must differ. How many ordered assignments satisfy the rule?", n*(n-1), f"The first has {n} choices. Each leaves {n-1} for the second.") for n in (2,3,4,6)]),

    L("minimax", "Plan against an opponent",
      "In a two player zero sum game, a move is valuable only if it survives the reply. Minimax works backward from terminal payoffs. Your decision takes the largest value, while an optimal opponent chooses the smallest value for you.",
      "The model assumes alternating choices and known outcomes. Random events call for expectations at chance nodes. A depth limit replaces true terminal scores with estimates. Alpha beta pruning can skip branches that cannot affect the decision under the current bounds.",
      "value = max over moves of min over replies of payoff",
      "Move left offers payoffs 8 or 1 depending on the reply. Move right offers 4 or 5. A minimizing opponent leaves 1 on the left and 4 on the right. Choose right even though 8 is the highest leaf.",
      """moves = {"left": [8, 1], "right": [4, 5]}
worst = {m: min(v) for m, v in moves.items()}
print("Guarantees:", worst)
print("Choose:", max(worst, key=worst.get))""",
      "Compare the decision with one using equally likely replies. Change the 8 to 20. Explain precisely which assumption changes the preferred move.",
      ("Why can the highest leaf be misleading?", "The opponent can choose a different reply", "Every payoff must be positive", "The largest payoff is always unreachable", "A good outcome that depends on the opponent cooperating is a weak guarantee against optimal play."),
      [(f"Your two moves lead to reply payoffs [{a}, 9] and [{b}, {c}]. What minimax value can you guarantee?", max(min(a,9),min(b,c)), f"The opponent can force {min(a,9)} or {min(b,c)}. Choose the larger guarantee.") for a,b,c in ((2,4,6),(7,8,1),(0,-1,5),(-4,-2,-3))])
]
