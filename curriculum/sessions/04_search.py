from . import session, explain, worked, experiment, problem


SESSIONS = {
    "state-space": session(
        "Represent a planning task as states and actions, then test whether two histories can safely share one state.",
        explain(
            "What must the planner remember?",
            "A search problem needs an initial state, a way to enumerate legal actions and their outcomes, a goal test and a cost for each transition. A path is a sequence of legal transitions. Decide what makes one solution better before choosing a search algorithm. The fewest moves and the least energy can pick different paths.",
            "Two histories may share a state if every future decision has the same legal choices, costs and outcomes from both histories. A rover’s location might suffice on an open grid. A locked door requires a key flag. A limited battery may require remaining charge. The cost already spent is usually recorded with the path so that search can compare two ways to reach the same state.",
            "A compact description can make a large problem tractable. Removing a necessary detail can remove the solution. Adding irrelevant history can prevent the search from recognizing repeated states. Test a proposed representation by trying to construct two histories with the same description and different legal next moves.",
        ),
        worked(
            "Return to the same place with a new capability",
            "A rover starts at S. Moving to K collects a key. It can return from K to S. A locked passage from S to G requires the key. Each move costs one.",
            [
                "The initial state is (S, False). The passage to G is unavailable. The only legal move is to K, which produces (K, True).",
                "Return to S. The new state is (S, True). The location repeats, but the action set now includes the passage to G.",
                "The path S → K → S → G costs three. A visited set that contains only positions would reject the second visit to S and report failure.",
                "There are six possible location and key combinations. Only four are reachable from this start. The rover can never stand at K without collecting the key, and reaching G requires it.",
            ],
            "When every state includes what the transition rule needs, you can generate successors without replaying the entire route. This is the same idea behind the Markov states used later in reinforcement learning.",
        ),
        experiment(
            "Does the visited set preserve a solution?",
            "Try two representations of the locked passage. The program counts distinct states removed from a queue through the first goal. Predict which version reaches G.",
            """from collections import deque

def search(remember):
    queue = deque([("S", False, 0)])
    seen = set()
    while queue:
        place, key, steps = queue.popleft()
        state = (place, key) if remember else place
        if state in seen:
            continue
        seen.add(state)
        if place == "G":
            return len(seen), steps
        if place == "K":
            queue.append(("S", True, steps + 1))
        else:
            queue.append(("K", True, steps + 1))
            if key:
                queue.append(("G", True, steps + 1))
    return len(seen), "None"

for rule, flag in [("Location", False), ("With key", True)]:
    print(rule, *search(flag), sep=" | ")""",
            ("Visited key", "States", "Moves"),
            [("Location", 2, "None"), ("With key", 4, 3)],
            "In the first run the rover can return to S in the queue, but the visited check discards that entry. In the second run (S, True) opens the door. The code uses a queue because all moves have equal cost. The representation problem exists even if you change the search order.",
            "Start with the key already in hand. Change the initial False to True and compare both versions. Add a direct passage that requires no key and explain why a successful search on that map is a weak test of the representation.",
        ),
        problem(
            "Plan with a battery constraint",
            "A rover starts at S with two units of charge. Every move uses one. It can go directly to A, or travel S → C → A. At C, a charger restores the battery to three units for free. From A the only route to G is A → B → G. Compare the two histories at A. Give a state representation and a cheapest feasible path when every move costs one.",
            "Count remaining charge at A for both paths, then count the moves still needed.",
            "The direct route reaches A with one unit, which cannot cover the two remaining moves. The route through C arrives at A with two units after charging. It can reach G with zero units left. The complete path S → C → A → B → G costs four moves.",
            "Use (location, remaining charge) as the visited key. The direct state at A costs less so far but has fewer future options. A location-only search that keeps the cheapest route to A would discard the feasible one. The charger rule belongs in the transition that enters C.",
        ),
    ),
    "breadth-first": session(
        "Trace a queue by distance, reconstruct a shortest path and identify the edge-cost assumption that makes first discovery safe.",
        explain(
            "The queue grows one layer at a time",
            "Breadth-first search starts with the source at distance zero. Remove the oldest queued vertex. For each unseen neighbor, assign distance one larger, store its parent and append it to the queue. Mark a vertex discovered when you enqueue it. A second incoming edge then cannot create a duplicate entry.",
            "All vertices at distance d are processed before any at d + 1. Suppose a vertex first receives distance d + 1 but has a shorter route. Its predecessor on that route would have been processed at distance at most d − 1 and would already have discovered it. This contradiction explains the shortest-path guarantee for unit-cost edges.",
            "The parent links are a compact representation of the discovered routes. Start at the goal and follow parents backward, then reverse the list. With adjacency lists each reachable vertex is queued once and each outgoing edge is examined once. The work is proportional to vertices plus edges, and the queue can become large on a wide layer.",
        ),
        worked(
            "Trace a graph with a cycle and two shortest routes",
            "Use outgoing neighbors S → A, B. A leads to C and S. B leads to C and D. Both C and D lead to G. Process each list from left to right.",
            [
                "Remove S. Discover A and B at distance 1 with parent S. The queue is [A, B].",
                "Remove A. Add C at distance 2. S is already known. The queue is [B, C]. Remove B. C is already known, so add only D. The queue is [C, D].",
                "Remove C. Discover G at distance 3 with parent C. The queue is [D, G]. D also reaches G but does not change its distance or its first parent.",
                "Follow G, C, A, S and reverse the order to get S → A → C → G. The path through B and D also has length three. The recorded parent tree selects one shortest route.",
            ],
            "To count all shortest routes, keep the number of ways to reach each vertex. When another parent offers the same shortest distance, add its count. Discard longer alternatives. In this graph there are three shortest routes because B can also reach C.",
        ),
        experiment(
            "Which parent wins a tie?",
            "Run the same directed graph twice with a different order at S. Predict what changes in the route to G and what stays fixed.",
            """from collections import deque

def visit(order):
    edges = {"S": order, "A": "CS", "B": "CD",
             "C": "G", "D": "G", "G": ""}
    queue = deque(["S"])
    distance, parent = {"S": 0}, {}
    while queue:
        u = queue.popleft()
        for v in edges[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                parent[v] = u
                queue.append(v)
    return distance["G"], parent["C"], parent["G"]

for order in ["AB", "BA"]:
    print(order, *visit(order), sep=" | ")""",
            ("Order", "Distance", "Parent of C", "Parent of G"),
            [("AB", 3, "A", "C"), ("BA", 3, "B", "C")],
            "The first parent of C changes while its distance stays two. C is ahead of D in both queues, so it remains the parent of G. The order determines the chosen explanation of how the search arrived. It does not affect the minimum number of edges.",
            "Change the B list to DC and start with BA. Trace the queue until G is discovered. Then remove both routes to G and handle an unreachable goal without indexing a missing dictionary key.",
        ),
        problem(
            "When does the shortest route cost more?",
            "A direct edge from S to G costs 10. The path S → A → B → G has costs 1, 2 and 3. Which route does breadth-first search choose? How can you recover a minimum-cost route using unit-cost edges, and what is the cost of that transformation?",
            "Compare edge counts first. A positive integer cost can be represented by a chain of unit edges with private intermediate vertices.",
            "Breadth-first search takes the direct edge because it uses one move. Its cost is 10. The three-edge path costs 6. The first-discovery proof compares number of moves, so it cannot establish minimum cost on this graph.",
            "Replace the direct edge by a chain of ten unit edges and the other three by chains of lengths one, two and three. The new shortest path uses six unit edges. The number of extra vertices grows with the numeric weights. A priority queue can handle the original weighted graph without that expansion.",
        ),
    ),
    "uniform-cost": session(
        "Use a priority queue to find a minimum-cost route and explain why a cheaper path can appear after a vertex is first discovered.",
        explain(
            "Order the frontier by paid cost",
            "Uniform-cost search maintains the lowest cost found so far for each state. When a path reaches a neighbor more cheaply, replace the recorded cost and parent. This operation is called relaxation. A priority queue removes the least expensive pending path first. Unlike a first-in, first-out queue, it can explore several cheap moves before an expensive direct move.",
            "Many Python implementations push a new pair into the heap instead of editing an old entry. The old pair stays there. On removal, compare its cost with the current best value and skip it if they differ. This keeps the implementation simple and prevents repeated expansion of obsolete routes.",
            "Nonnegative edge costs justify stopping when the goal is removed at its best known cost. If a cheaper route existed, its first unsettled vertex would have a prefix cost no greater than that route’s total. A settled predecessor would have offered that prefix to the queue. It would therefore come out before the more expensive goal.",
        ),
        worked(
            "Walk through two improvements to the goal",
            "Edges from S reach A for 4, B for 1 and G for 9. B reaches A for 1 and G for 7. A reaches G for 3. All edges are directed.",
            [
                "Remove S at cost 0. The heap now contains B at 1, A at 4 and G at 9. The first path to the goal is only a candidate.",
                "Remove B. The path through B improves A to cost 2 and G to cost 8. Record B as their current parent and push both new entries.",
                "Remove A at 2. The route via A improves G to 5. Its parent is now A. The entry for A at 4 is stale and can be skipped.",
                "Remove G at 5 and stop. Follow the parents back through A and B to S. The path costs 1 + 1 + 3 = 5. The entries for G at 8 and 9 were superseded.",
            ],
            "A queue with a tie rule can select different paths at the same minimum cost. When testing an implementation, compare the route cost and legality before insisting on one sequence of vertices.",
        ),
        experiment(
            "See the stale entries in a heap",
            "Run the weighted graph to exhaustion, including entries that a goal-directed search would leave in the heap. Predict which vertices will appear more than once.",
            """from heapq import heappop, heappush

edges = {"S": [("A", 4), ("B", 1), ("G", 9)],
         "A": [("G", 3)], "B": [("A", 1), ("G", 7)], "G": []}
best = {"S": 0}
heap = [(0, "S")]
while heap:
    cost, u = heappop(heap)
    fresh = cost == best[u]
    print(u, cost, "Use" if fresh else "Skip", sep=" | ")
    if not fresh:
        continue
    for v, weight in edges[u]:
        price = cost + weight
        if price < best.get(v, float("inf")):
            best[v] = price
            heappush(heap, (price, v))""",
            ("Node", "Cost", "Action"),
            [("S", 0, "Use"), ("B", 1, "Use"), ("A", 2, "Use"), ("A", 4, "Skip"),
             ("G", 5, "Use"), ("G", 8, "Skip"), ("G", 9, "Skip")],
            "Four removals expand a state and three discard an old cost. The three G entries are different tentative routes to the same destination. With a stopping rule at the first fresh G, the last two removals never happen.",
            "Increase the B → A cost to 5. Trace the final route and count the stale entries again. Then make S → G cost 5 and inspect the effect of the strict improvement test on ties.",
        ),
        problem(
            "Challenge the nonnegative-cost assumption",
            "A graph has S → G costing 2, S → A costing 5 and A → G costing −6. There are no cycles. What does early stopping return? Find the true minimum and explain exactly where the proof fails.",
            "The cost of the prefix ending at A can exceed the final cost of the same route when a later edge is negative.",
            "The queue removes G at cost 2 before A at cost 5, so early stopping returns 2. The two-edge path has total cost 5 − 6 = −1 and is cheaper.",
            "The prefix ending at A costs more than the whole route. It therefore need not be removed before a worse goal. For this acyclic graph, process vertices in an order that places every predecessor before its successors and relax all outgoing edges. This evaluates A before finalizing G.",
        ),
    ),
    "a-star": session(
        "Build a lower bound on the remaining cost and use it to explain the search order, the stopping rule and the risk of overestimation.",
        explain(
            "Estimate what remains without charging for it twice",
            "A* keeps the cost already paid, g, and a heuristic estimate of the remaining cost, h. It explores the smallest sum g + h first. The estimate guides search. The actual path cost still comes from the edges. When h is zero everywhere, the order becomes uniform-cost search.",
            "A heuristic is admissible when it never exceeds the cheapest remaining cost. For four-way movement on a grid, at least |Δx| + |Δy| steps are needed. Multiply that count by a lower bound on the cost of one step. Obstacles can add steps. A diagonal shortcut or a free teleport can invalidate the bound.",
            "Consistency asks that h(u) ≤ cost(u, v) + h(v) for every edge and h(goal) = 0. Along a path this makes g + h nondecreasing. With this condition, an expanded vertex need not be reopened. An admissible estimate can still be inconsistent. In that case a graph search may need to expand a state again after discovering a cheaper path.",
        ),
        worked(
            "Derive a bound on a weighted grid",
            "The rover is at (1, 2) and the goal is at (4, 4). Normal steps cost 2, gravel steps cost 5 and no diagonal moves are allowed. The rover has already paid 7.",
            [
                "The horizontal separation is 3 and the vertical separation is 2. Every path uses at least five moves. A lower bound is 5 × 2 = 10, giving the current priority 17.",
                "A normal move one cell right brings the separation down to four. The new cost is 9 and the estimate is 8, so the priority remains 17.",
                "A gravel move one cell up also reduces separation to four. The new cost is 12 and the estimate is 8, so the priority rises to 20. This illustrates consistency for the two moves.",
                "Consider another frontier path with g = 11 and h = 4. Its priority is 15. A* tries that path first despite its higher cost so far, because its lower bound on the entire route is smaller.",
            ],
            "Once the goal is at the front with h = 0, a cheaper unfinished route would have a frontier prefix with a lower bound below the goal cost. This argument assumes the search retains such prefixes, including improved paths that need reopening.",
        ),
        experiment(
            "When does a larger heuristic weight hide a cheaper path?",
            "Two paths reach the goal G. The costs are 2 then 6 through A, and 4 then 2 through B. Compare a perfect estimate at A with an underestimate of 1. Both versions use 2 at B. At equal priority choose the goal first, then A before B.",
            """from heapq import heapify, heappop, heappush

def first_goal(weight, estimate_a):
    # The second field breaks ties. G comes first.
    queue = [(2 + weight * estimate_a, 1, "A", 2),
             (4 + weight * 2, 2, "B", 4)]
    heapify(queue)
    while queue:
        _, _, node, paid = heappop(queue)
        if node == "G":
            return paid
        cost = paid + (6 if node == "A" else 2)
        heappush(queue, (cost, 0, "G", cost))

for w in [0, 0.5, 1, 2, 3]:
    print(w, first_goal(w, 6), first_goal(w, 1),
          sep=" | ")""",
            ("Weight", "Exact h", "Lower h at A"),
            [(0, 6, 6), (0.5, 6, 6), (1, 6, 6), (2, 6, 8), (3, 6, 8)],
            "With the lower estimate and weight one, A comes first at priority 3. Its goal costs 8, so B still gets a turn at priority 6. At weight two the priorities are 4 for A and 8 for B. The goal wins the tie, so the search returns 8 before exploring B. The weighted estimate at B is 4 for a remaining cost of 2.",
            "Try weights just below and above two. Then replace the estimate of 1 at A with 4. Explain why B now takes priority at large weights.",
        ),
        problem(
            "When a diagonal shortcut appears",
            "Move from (0, 0) to (3, 4). Horizontal and vertical moves cost 1. Diagonal moves now cost 1.5. Evaluate the Manhattan estimate, find the best path cost on an empty grid and give an admissible replacement.",
            "A diagonal can reduce both coordinate differences at once. Compare its cost with the two straight moves it replaces.",
            "Manhattan distance gives 7. Three diagonals plus one straight move cost 3 × 1.5 + 1 = 5.5, so the old estimate is too high. For a lower bound, let m be the number of moves and d the number of diagonals. The vertical displacement requires m ≥ 4. Each straight move changes one coordinate by one unit, while a diagonal changes two. The total displacement requires m + d ≥ 7.",
            "The cost is m + 0.5d = 0.5m + 0.5(m + d) ≥ 0.5 × 4 + 0.5 × 7 = 5.5. The exhibited path attains the bound. For any displacement, the same argument gives max(|Δx|, |Δy|) + 0.5 min(|Δx|, |Δy|). Obstacles can only increase the cost if the move prices stay fixed.",
        ),
    ),
    "constraints": session(
        "Model a scheduling problem with variables and domains, propagate a choice through the constraints and use backtracking when a domain becomes empty.",
        explain(
            "A schedule is a collection of compatible choices",
            "A constraint satisfaction problem gives each variable a set of possible values, its domain. A complete solution assigns every variable and satisfies every constraint. A schedule may require two classes to run at different times, a lab to use an equipped room and a lecturer to arrive before a session begins.",
            "A partial assignment can obey every checked constraint and still have no extension. Forward checking removes values from neighboring domains when a variable is assigned. If a neighbor has no remaining value, the current branch cannot succeed. Undo the assignment and restore the removed values before trying another branch.",
            "A common heuristic chooses the variable with the fewest remaining values. This exposes a bottleneck early. It changes the order of search. It does not remove any solution if the algorithm still tries all remaining values. More powerful propagation can inspect pairs of unassigned variables too.",
        ),
        worked(
            "Schedule three laboratories",
            "A and B each allow slots 1 and 2. C allows slots 2 and 3. Each pair of labs shares a technician, so all three slots must differ.",
            [
                "Try A = 1. Remove 1 from B. B now has only 2, while C still has 2 and 3. Choose B next because its domain is smaller.",
                "Assign B = 2. Remove 2 from C. Its only value is 3. The schedule (1, 2, 3) is feasible.",
                "Backtrack to A and try 2. Restore the old domains first. B now has only 1, and C only 3. This produces (2, 1, 3).",
                "If C loses access to slot 3, both branches fail. A and B must use 1 and 2 between them, leaving no slot for C. This also proves infeasibility without enumerating more schedules.",
            ],
            "An empty domain is a local certificate that one branch fails. A proof that the entire task is impossible needs to cover every branch or show a contradiction shared by all of them.",
        ),
        experiment(
            "Which added rule makes the timetable impossible?",
            "Enumerate the possible assignments for three labs. Compare the number tested with the number that satisfy all pairwise conflicts.",
            """from itertools import product
for label, c_slots in [("Original", [2, 3]), ("Only 2", [2]),
                       ("More slots", [1, 2, 3, 4])]:
    candidates = list(product([1, 2], [1, 2], c_slots))
    valid = [x for x in candidates if len(set(x)) == 3]
    print(label, len(candidates), len(valid), sep=" | ")""",
            ("C options", "Tested", "Valid"),
            [("Original", 8, 2), ("Only 2", 4, 0), ("More slots", 16, 4)],
            "The first two labs must occupy 1 and 2 in either order. In the last row, C can take 3 or 4, giving 2 × 2 = 4 solutions. Enumerating every combination is useful for checking a small instance. With many variables, the product of domain sizes grows rapidly.",
            "Replace the test with x[0] != x[1] and x[1] != x[2]. This allows A and C to share a slot. Before running, count the new solutions for the original case and identify the one you could not use before.",
        ),
        problem(
            "A locally valid choice blocks a later class",
            "Three tasks A, B and C need distinct machines. A can use machines 1 or 2. B can use 2 or 3. C can use only 2. A scheduler picks A = 2 because it has the lowest cost. Show why that branch fails and find all feasible assignments. What variable would you choose first?",
            "Start with the smallest domain. Remove its assigned value from both neighboring domains.",
            "The choice A = 2 leaves C with no option. The branch fails even if B can still take 3. Assign C = 2 first. Removing 2 from A leaves 1, and removing it from B leaves 3.",
            "The unique solution is A = 1, B = 3, C = 2. The smallest-domain rule finds it without a failed assignment. To minimize cost when several feasible schedules exist, define a separate objective and compare the feasible solutions or use a valid lower bound to prune expensive branches.",
        ),
    ),
    "minimax": session(
        "Back up values in a game tree, justify a pruning decision and explain how the choice changes under a different opponent model.",
        explain(
            "Whose turn determines the value?",
            "Consider a deterministic, two-player game with visible positions and opposite payoffs. Score terminal outcomes from one player’s perspective. That player maximizes the score and the opponent minimizes it. A node’s value assumes both will choose their best available move from that point.",
            "Start at the leaves. At a minimizing node, keep the smallest child value. At a maximizing node, keep the largest. This backward induction handles longer games by applying the same rule at each level. An evaluation function can stand in for a terminal score when search stops early. Its errors can change the chosen move.",
            "Alpha–beta pruning skips branches that cannot affect the root decision. The maximizing player remembers a lower bound α from a move already available. At a minimizing node, one reply at or below α is enough to make that branch unattractive. More replies can only lower its value. Good move ordering can save work while preserving the root value.",
        ),
        worked(
            "Prune a reply before evaluating it",
            "You can choose Left, Center or Right. An opponent then chooses a payoff from the corresponding row. In that order the rows are [6, 4], [2, 9] and [7, 5].",
            [
                "Evaluate both Left replies. The opponent can hold you to 4. You have a lower bound of 4 at the root.",
                "The first Center reply gives 2. The minimum of the row can be at most 2, so the second reply cannot make Center preferable to Left. Skip its evaluation.",
                "The first Right reply gives 7. The second could still reduce the value below 4, so check it. It gives 5, making the row minimum 5.",
                "Choose Right with guaranteed payoff 5. The procedure inspected five of six leaves. Starting with Right gives a stronger early bound, especially if each following row begins with a low payoff.",
            ],
            "The skipped leaf’s exact value is unknown to the algorithm. Pruning provides enough evidence for a decision. It need not calculate the precise value of every position along the way.",
        ),
        experiment(
            "How does move order change the amount of search?",
            "Use three rows with the worst reply first. Try three root orders. Predict which one will require fewer leaf evaluations.",
            """moves = {"L": [4, 6], "C": [2, 9], "R": [5, 7]}
for order in ["LCR", "RLC", "CLR"]:
    best, visits = float("-inf"), 0
    for move in order:
        bound = float("inf")
        for payoff in moves[move]:
            visits += 1
            bound = min(bound, payoff)
            if bound <= best:
                break
        if bound > best:
            choice, best = move, bound
    print(order, choice, best, visits, sep=" | ")""",
            ("Order", "Move", "Value", "Leaves"),
            [("LCR", "R", 5, 5), ("RLC", "R", 5, 4), ("CLR", "R", 5, 6)],
            "Right first gives an early guarantee of 5. Left and Center each fail it on their first reply. When Center comes first, every subsequent row can improve the current guarantee and needs both evaluations. A different order can break a tie between equally good moves.",
            "Reverse each reply list. Compare the number of leaves for RLC before and after the reversal. Replace the second Right payoff with 4 and find which move wins a tie under each order.",
        ),
        problem(
            "Play against an opponent who sometimes makes mistakes",
            "Action A offers payoffs 2 and 12. Action B offers 5 and 6. Find the minimax choice. Now assume the opponent chooses the smaller payoff with probability 0.6 on either row and the other payoff otherwise. Which action maximizes expected value? Find the probability where the actions tie.",
            "Let p be the probability of the smaller reply. Write the expected payoff of each action as a line in p.",
            "The guarantees are 2 for A and 5 for B, so minimax selects B. With the proposed probabilities A gives 0.6 × 2 + 0.4 × 12 = 6. B gives 0.6 × 5 + 0.4 × 6 = 5.4. The expected-payoff choice is A.",
            "The lines are 12 − 10p and 6 − p. They tie at p = 2/3. Above that point B has higher expected payoff. The new decision depends on a behavioral assumption. If the opponent adapts to exploit A, its worst outcome is still 2.",
        ),
    ),
}
