from . import checkpoint, investigation, trace


STUDIES = {
    "state-space": investigation(
        "Plan a route that changes what a door allows",
        (
            "A warehouse robot starts in a hall H. The exit E is locked. A key is available in the storeroom K. To reach the exit, the robot must return to the hall after collecting the key. A search that marks only locations as visited will discard this return trip.",
            "Build the graph from the robot’s point of view. A state records a location and a Boolean key flag. On entering K the robot automatically picks up the key. It keeps the key for the rest of the tour. Entering E ends the task.",
            "Each move costs one. A blocked attempt is unavailable. The table gives every legal direction before the key condition is applied. Start with the robot in H without a key.",
        ),
        ("From", "To", "Condition"),
        [("H", "K", "Always"), ("K", "H", "Always"), ("H", "E", "Has key")],
        [
            checkpoint(
                "Count possible descriptions",
                "A state representation can describe combinations that never arise from the start. Counting the whole product gives an upper bound on how many different states the search could store.",
                "How many combinations of location and key flag exist before applying any reachability rules?",
                6,
                "There are three locations and two values of the key flag.",
                "The product has 3 × 2 = 6 descriptions. For example, it includes a robot at the exit with no key and a robot in the storeroom with no key.",
                "A program can represent those descriptions even though its transition rules never produce them. Allocate memory for reachable states when the full product becomes expensive.",
            ),
            checkpoint(
                "Discover the reachable states",
                "Start with the initial state and add each legal successor. A repeated description with the same key status need only be expanded once. Count the terminal state when it is discovered.",
                "How many distinct states can the robot actually reach, including its starting state?",
                4,
                "Entering K immediately sets the key flag. The hall can be visited with either flag.",
                "The states are (H, false), (K, true), (H, true) and (E, true). A second visit to K returns to an already known state. The other two descriptions are unreachable.",
                "The hall appears twice because the legal futures differ. The robot can leave through E from the second visit. This difference is the reason to keep the key flag.",
            ),
            checkpoint(
                "Measure the cost of a valid route",
                "A shortest route must satisfy the exit precondition. Try to construct a route with one fewer move than your candidate. If it is impossible, identify the required step it omits.",
                "How many moves does the shortest valid route take?",
                3,
                "The robot must visit K and return to H before entering E.",
                "The route is H → K → H → E. It costs three. The first two moves are unavoidable because K is the only source of the key and H is the only predecessor of E.",
                "A location-only search reaches K, checks H against its visited set and stops. Its failure comes from merging two states with different legal actions.",
            ),
        ],
        (
            "Add a one-time action",
            "A worker can now take the key from K once. Opening a different door consumes the key. Is a location and key flag still sufficient? Give a pair of histories that exposes the issue.",
            "Consider two visits to H without a key. In the first, the robot has never collected the key. In the second, it collected the key and spent it. The same move to K has different consequences in the two histories.",
            "Record whether the key is still available. Three values can describe the key’s status here, available, carried or spent. This avoids representing an impossible state where the same unique key is both available and carried.",
        ),
        """graph = {"H": ["K", "E"], "K": ["H"], "E": []}
start = ("H", False)
distance = {start: 0}
queue = [start]
for loc, key in queue:
    for dest in graph[loc]:
        if dest == "E" and not key:
            continue
        state = dest, key or dest == "K"
        if state not in distance:
            distance[state] = distance[loc, key] + 1
            queue.append(state)

answers = 2 * len(graph), len(distance), distance["E", True]""",
        trace(
            "Descriptions: 12\nMay exit: [(0, 2, True)]",
            "Add range(3) as the fourth factor and require s[3] > 0 in the exit condition. There are now 36 descriptions. Only (0, 2, True, 1) and (0, 2, True, 2) can exit. The product does not establish that either can be reached.",
            (2, "The product chooses one row, one column and one flag. The two row choices and three column choices give six positions. Each has two descriptions."),
            (3, "The door is a coordinate pair. A candidate state contains that pair as its first two entries, followed by the flag."),
            (5, "The slice s[:2] extracts the position. The final test uses the flag directly. Only one of the two states at the door has the key."),
        ),
    ),
    "breadth-first": investigation(
        "Count shortest paths without enumerating them",
        (
            "A campus map shows walkways with equal travel times. A search has already found a shortest route to the library G. The campus wants to offer equally short alternatives in case a walkway closes. Keeping only the first parent of each vertex would lose this information.",
            "Breadth-first search discovers the graph in layers of increasing distance from S. Every shortest route to a vertex of distance d arrives from a predecessor at distance d − 1. A later edge from the same layer might give an alternative path of equal length.",
            "The table describes directed walkways. Start with one empty path at S. For each discovered vertex, count all paths from the preceding layer that reach it. The graph is small enough to check your result by hand.",
        ),
        ("From", "Outgoing neighbors"),
        [("S", "A, B"), ("A", "C, D"), ("B", "C, D"), ("C", "G"), ("D", "G"), ("G", "None")],
        [
            checkpoint(
                "Find the first arrival layer",
                "Mark S at distance zero. Put each newly discovered neighbor into a first-in, first-out queue. The distance assigned to a neighbor is one more than the distance of the vertex being expanded.",
                "What is the shortest distance from S to G, measured in edges?",
                3,
                "List the vertices in successive layers. Stop at the first layer containing G.",
                "The layers are {S}, {A, B}, {C, D} and {G}. The library first appears at distance three. Every route must use one edge between each consecutive pair of layers.",
                "The first parent of G might be C or D, depending on queue order. The distance is the same in either case.",
            ),
            checkpoint(
                "Count paths through a shared vertex",
                "Give S a count of one. On the first discovery of a neighbor, copy the predecessor’s count. If another predecessor reaches that neighbor at the same distance, add its count.",
                "How many shortest paths reach C?",
                2,
                "Check both A and B. They are at the same distance from S.",
                "A and B each have one shortest path. Both reach C at distance two. The count is 1 + 1 = 2, from S → A → C and S → B → C.",
                "C needs only one queue entry. All paths to it from layer one are counted by the time C is expanded. This is where the order of breadth-first search helps.",
            ),
            checkpoint(
                "Combine the alternatives",
                "Reach G either through C or through D. Each path has a unique final edge. That lets us add the counts without counting the same path twice.",
                "How many shortest routes reach the library?",
                4,
                "The number of shortest routes through D is the same as the number through C.",
                "The counts at C and D are both two. G receives 2 + 2 = 4. Each route chooses one of A and B and one of C and D.",
                "A search that stops as soon as C first discovers G would record only two. For the full count, process every vertex at the preceding distance before stopping.",
            ),
        ],
        (
            "Close one walkway",
            "The edge A → D closes. Does the shortest distance change? How many shortest paths survive, and which paths disappear?",
            "S → A → D → G disappears. D now has one shortest path through B, while C still has two. Three routes survive and all still use three edges.",
            "For a larger network, keep the distance and count at each vertex. The work of scanning the adjacency lists grows with the number of edges, even when the number of shortest paths is much larger.",
        ),
        """from collections import deque

edges = {"S": "AB", "A": "CD", "B": "CD",
         "C": "G", "D": "G", "G": ""}
dist, ways = {"S": 0}, {"S": 1}
queue = deque(["S"])
while queue:
    u = queue.popleft()
    for v in edges[u]:
        if v not in dist:
            dist[v] = dist[u] + 1
            ways[v] = 0
            queue.append(v)
        if dist[v] == dist[u] + 1:
            ways[v] += ways[u]
answers = dist["G"], ways["C"], ways["G"]""",
        trace(
            "{'S': 0, 'A': 1, 'B': 1, 'G': 2, 'C': 2}",
            "Store parent[v] = u inside the discovery branch. G’s parent is A and A’s parent is S, so reverse the chain to obtain S → A → G. Reversing S’s neighbor order changes the order of discovery. It leaves this unique shortest route intact.",
            (3, "The strings in edges are neighbor lists with single-character names. The queue starts with S and the distance dictionary already marks it as discovered."),
            (6, "The first removal gives S. The loop scans A then B. When A is later removed, its first neighbor is S, which has already been recorded."),
            (9, "The membership test prevents revisiting S or adding G twice. G is first discovered from A at distance two. C finds G later through a longer route."),
            (10, "The dictionary prints in insertion order. G appears before C because A was expanded before B. Their equal distances do not impose a unique order."),
        ),
    ),
    "uniform-cost": investigation(
        "When is the cheapest known route final?",
        (
            "A delivery graph has two routes to a destination G. The direct route reaches G immediately but costs eleven. An indirect route may be cheaper. Uniform-cost search selects a path using its accumulated cost, so it can revise a tentative estimate even after the destination has been discovered.",
            "Use a priority queue of pairs (cost, state). When a cheaper path arrives, record its new cost and push another entry. The old entry can remain in the queue. A pair becomes stale when its cost differs from the latest recorded cost for that state.",
            "The graph is directed. Every edge has a nonnegative cost. Start at S and run the queue to exhaustion so that you can see both useful and stale removals. For a single destination, you could stop at the first fresh removal of G.",
        ),
        ("From", "To", "Cost"),
        [("S", "A", 5), ("S", "B", 2), ("S", "G", 11),
         ("B", "A", 1), ("B", "G", 7), ("A", "G", 3)],
        [
            checkpoint(
                "Revise a tentative distance",
                "Expanding S produces three candidates. B has the smallest cost, so it is expanded next. Compare the current cost to A with the cost through B.",
                "What is the new best cost to A after expanding B?",
                3,
                "Add the cost of reaching B to the edge cost from B to A.",
                "The direct cost is five. The path S → B → A costs 2 + 1 = 3, so the new entry for A has priority three. The older entry with cost five stays in the queue.",
                "The same expansion offers a path to G costing 2 + 7 = 9. This improves on eleven but can still be beaten by the new route through A.",
            ),
            checkpoint(
                "Find the first fresh destination",
                "The smallest entry is now the improved path to A. Its final edge reaches G for three more units. Compare this route with the earlier two candidates for G.",
                "What cost does the first fresh pop of G certify?",
                6,
                "Add three to the improved cost to A. Remove any smaller stale entry before reaching G.",
                "The route S → B → A → G costs 2 + 1 + 3 = 6. The queue first removes the stale A entry costing five, then G at six.",
                "Any as-yet unfinished route with cost below six would have a prefix of cost below six because all edges are nonnegative. Such a prefix would have been processed before G. This is the reason to stop on removal.",
            ),
            checkpoint(
                "Audit the priority queue",
                "Continue beyond the goal. A stale removal does no work on outgoing edges. Count all stale entries discarded during the complete run, including those before the goal.",
                "How many stale entries are removed in total?",
                3,
                "Write the queue removal sequence in ascending cost order. Compare each entry with the best recorded cost.",
                "The removal costs are 0, 2, 3, 5, 6, 9 and 11. A at five is stale. Both later G entries at nine and eleven are stale too. The total is three.",
                "The run performs seven removals but only four useful expansions. This difference is a cost of allowing multiple entries in a simple heap.",
            ),
        ],
        (
            "Change one edge and predict the new queue",
            "The direct edge S → G now costs four. Which route wins? How many stale entries remain if you run the queue to exhaustion?",
            "The direct path wins at four. A is still improved from five to three. Neither proposed detour to G improves on four, so no additional G entries are pushed. Only A at five is stale.",
            "A strict improvement test matters when two paths tie. If you also need every shortest path, store equal-cost predecessors separately. Repeatedly pushing equal-cost paths can fail to terminate on a zero-cost cycle.",
        ),
        """from heapq import heappush, heappop

graph = {"S": [("A", 5), ("B", 2), ("G", 11)],
         "B": [("A", 1), ("G", 7)], "A": [("G", 3)], "G": []}
best, queue = {"S": 0}, [(0, "S")]
stale = 0
while queue:
    cost, u = heappop(queue)
    if cost != best[u]:
        stale += 1
        continue
    for v, edge in graph[u]:
        new = cost + edge
        if new < best.get(v, float("inf")):
            best[v] = new
            heappush(queue, (new, v))
answers = best["A"], best["G"], stale""",
        trace(
            "{'S': 0, 'G': 5, 'A': 2}",
            "The original queue removes S at 0, A at 2, G at 5 and a stale G at 9. With the direct cost reduced to 4, the route through A costs 5 and fails the improvement test. The new removals are S at 0, A at 2 and G at 4.",
            (3, "The graph stores directed edges as destination and cost pairs. The heap starts with a cost of zero for S. The dictionary tracks the smallest cost seen for each state."),
            (7, "Each removal gives the lowest queued cost. A stale entry must be skipped because another route has already improved the record for the same state."),
            (11, "The first expansion pushes G at nine and A at two. Expanding A improves the cost to G to five. The heap still contains the old entry. An unseen vertex uses infinity as its initial comparison value."),
            (12, "The final dictionary keeps G before A because G was inserted first. Updating a value does not change the order of its key."),
        ),
    ),
    "a-star": investigation(
        "Reopen a state when a better path arrives",
        (
            "A* can expand a vertex before it has found the cheapest path to that vertex. This matters when a heuristic is admissible but inconsistent. Admissibility bounds the estimate of the remaining distance. Consistency also restricts how sharply that estimate can fall along a single edge.",
            "Consider the graph below. Each row gives an edge and the heuristic at its source. The goal G has estimate zero. The costs are nonnegative. Use the priority g + h, where g is the cost of the current path to the vertex.",
            "Start at S with cost zero. When a better cost appears, compare two search policies. One permanently closes expanded vertices. The other puts an improved vertex back on the frontier. Both stop when they remove a fresh goal entry.",
        ),
        ("From", "To", "Cost", "h at source"),
        [("S", "A", 3, 0), ("S", "B", 1, 0), ("B", "A", 1, 4), ("A", "G", 3, 0)],
        [
            checkpoint(
                "Find the inconsistency",
                "From A, the actual remaining cost is three. From B it is four through A. The heuristic never exceeds these values. Consistency requires h(B) ≤ cost(B, A) + h(A).",
                "By how much does the heuristic at B exceed this consistency bound?",
                3,
                "The right side of the inequality is one plus the estimate at A.",
                "The bound is 1 + 0 = 1. The estimate at B is 4, exceeding the bound by three. A path that extends from B to A can therefore have a lower priority number after paying an extra edge cost.",
                "The true distance from B is four, so that estimate is admissible. The underestimate at A creates the inconsistency across the edge.",
            ),
            checkpoint(
                "Follow a permanently closed search",
                "S offers A at priority 3 and B at priority 5 if h(B) is four. A is expanded first. It creates a goal entry at cost six. Next B is expanded and discovers a cheaper path to A.",
                "What cost does a search return if it discards every improvement to a closed vertex?",
                6,
                "The goal entry created by A is still in the queue. The new path to A is ignored.",
                "The path via B would reduce A’s cost from three to two. Because A is closed, the search cannot use the improvement. The only remaining goal candidate costs six.",
                "The distance estimate at B is exact, so the failure cannot be blamed on an overestimate of the final route cost. The closure policy has discarded its useful prefix.",
            ),
            checkpoint(
                "Allow improvements to propagate",
                "Instead, return A to the frontier when the path through B improves its cost. The new priority of A is two. The old goal candidate still costs six.",
                "What cost does the search with reopening return?",
                5,
                "Use the improved path S → B → A, then add the final edge.",
                "A is expanded a second time. It produces G at cost 1 + 1 + 3 = 5. This entry comes before the older candidate at six, so the search returns five.",
                "Reopening recovers the best path in this example. The price is an extra expansion of A. The next question is whether a different heuristic would allow a simpler search.",
            ),
        ],
        (
            "Repair the heuristic without changing the graph",
            "Keep the estimate at B equal to four. Can you change only the estimate at A to make the heuristic consistent and admissible? What is the resulting expansion order?",
            "Consistency on B → A requires h(A) ≥ 3. Admissibility requires h(A) ≤ 3. The only choice is three. This also satisfies the bound on A → G.",
            "After S, the priorities become six for A and five for B. B improves A before its first expansion. The search expands S, B, A and G in order and finds the cost of five without reopening.",
        ),
        """from heapq import heappush, heappop

graph = {"S": [("A", 3), ("B", 1)],
         "B": [("A", 1)], "A": [("G", 3)], "G": []}
h = {"S": 0, "A": 0, "B": 4, "G": 0}

def search(reopen):
    frontier = [(0, 0, "S")]
    best, closed = {"S": 0}, set()
    while frontier:
        _, cost, u = heappop(frontier)
        if best[u] != cost:
            continue
        if u == "G":
            return cost
        closed.add(u)
        for v, edge in graph[u]:
            new = cost + edge
            if v in closed and not reopen:
                continue
            if new < best.get(v, float("inf")):
                best[v] = new
                heappush(frontier, (new + h[v], new, v))

answers = h["B"] - 1 - h["A"], search(False), search(True)""",
        trace(
            "[(6, (4, 4)), (7, (2, 3))]",
            "From (4, 3) one diagonal reaches (5, 4), but the sum of coordinate differences is two. With unit-cost diagonal and straight moves, use the maximum difference. Every move can reduce either coordinate by at most one, and diagonals can reduce both together.",
            (3, "The heuristic sums the absolute row and column differences from the target. It assumes horizontal and vertical moves each cost one and that diagonal shortcuts are unavailable."),
            (5, "The first candidate costs three so far and has four grid steps left in the empty map. The second costs five so far and is one step away."),
            (6, "The priority pairs are (7, (2, 3)) and (6, (4, 4)). The second comes first after sorting. This is a frontier snapshot. It does not expand any new states."),
        ),
    ),
    "constraints": investigation(
        "Find a forced schedule before trying every assignment",
        (
            "Four laboratory jobs need distinct time slots. A and B can run only in the first two slots. C can use slots two or three. D can use slots three or four. A must run before B. The aim is to discover which choices are forced.",
            "A domain holds the remaining options for one variable. Constraints eliminate choices. If two jobs have only two slots between them, those slots must be reserved for them. Any third job that uses one of the two would leave too little capacity for the pair.",
            "The table gives the initial domains. Use each slot at most once. First ignore the ordering constraint to see what the distinctness rule forces. Then bring it back.",
        ),
        ("Job", "Eligible slots"),
        [("A", "1, 2"), ("B", "1, 2"), ("C", "2, 3"), ("D", "3, 4")],
        [
            checkpoint(
                "Count the unfiltered search space",
                "A brute-force method chooses one slot from each domain and tests the full tuple. It visits even those candidates where several jobs use the same slot.",
                "How many tuples does this method generate before any constraint checks?",
                16,
                "Each of the four jobs has two independent choices before filtering.",
                "The product is 2 × 2 × 2 × 2 = 16. An assignment such as (1, 1, 2, 3) is among them even though A and B collide.",
                "Four unrestricted jobs with four slots each would produce 4⁴ = 256 tuples. The initial domains already eliminate most of the possibilities.",
            ),
            checkpoint(
                "Reserve the first two slots",
                "Jobs A and B will occupy slots 1 and 2 in some order. Remove those two options from the domains of all other jobs. Continue removing any slot forced by the resulting singleton domains.",
                "Which slot is forced for D by the distinctness rule alone?",
                4,
                "Once C loses slot 2 it has exactly one choice left. Apply that choice to D.",
                "C must take slot 3. D then loses slot 3 and must take slot 4. The two assignments left are (1, 2, 3, 4) and (2, 1, 3, 4).",
                "A single pairwise check between A and C could still support C at two by choosing A at one. The joint restriction involving A and B removes that option.",
            ),
            checkpoint(
                "Apply the order constraint",
                "A must be earlier than B. Look at the two remaining schedules and test that condition. Verify the assignment against every original domain.",
                "How many complete schedules satisfy both constraints?",
                1,
                "Only one order of the first two jobs has A before B.",
                "The only valid schedule is (1, 2, 3, 4). Every slot is used once and the first job precedes the second. The other schedule fails the ordering test.",
                "Here propagation solves the whole problem. In a larger instance it may leave multiple possible values. You can branch on one choice and propagate again.",
            ),
        ],
        (
            "Detect a contradiction early",
            "D’s slot four becomes unavailable. Its only choice is now three. Explain why no solution exists without enumerating the complete assignments.",
            "The pair A and B still needs slots one and two. C must use three, which conflicts with D. Equivalently, four jobs now have only three available slots between them.",
            "This is a capacity certificate of infeasibility. A solver can stop as soon as it finds a set of jobs with fewer eligible slots than jobs, even if every individual domain is nonempty.",
        ),
        """from itertools import product

domains = [(1, 2), (1, 2), (2, 3), (3, 4)]
all_rows = list(product(*domains))
distinct = [row for row in all_rows if len(set(row)) == 4]
forced = {row[-1] for row in distinct}
assert len(forced) == 1
valid = [row for row in distinct if row[0] < row[1]]
answers = len(all_rows), forced.pop(), len(valid)""",
        trace(
            "[(1, 2, 1), (2, 1, 2)]",
            "Adding a != c makes all three choices distinct. Two slots give eight candidate tuples and no solution. Three slots give 27 tuples and six solutions. The first choice has three possibilities, the second two and the last only one.",
            (2, "The domain is the same for each of the three jobs. The product helper will choose independently from these two slots for each job."),
            (4, "The comprehension considers eight assignments. It discards equal neighbors but allows the first and last jobs to share a slot. The middle choice determines both remaining choices."),
            (5, "The two surviving assignments differ by a swap of the slot names. They are distinct schedules if the slots refer to different times."),
        ),
    ),
    "minimax": investigation(
        "Skip replies that cannot change the decision",
        (
            "In a two-player game you choose a move, then an opponent chooses a reply. The table gives your payoff after each reply. You want the highest payoff you can guarantee against an opponent who minimizes your score.",
            "Evaluating every reply is sufficient. A cheaper method uses the value of the best move already examined. Call it α. While evaluating a new move, the lowest payoff seen so far is an upper bound on what that move can guarantee. Unseen replies can only lower the minimum.",
            "Read the moves from top to bottom and the replies from left to right. Keep the first move on a tie. As soon as a candidate can do no better than α, stop examining its replies. This is the minimizing side of alpha–beta pruning.",
        ),
        ("Move", "Reply 1", "Reply 2", "Reply 3"),
        [("A", 6, 7, 5), ("B", 2, 9, 8), ("C", 8, 4, 7)],
        [
            checkpoint(
                "Establish a guaranteed payoff",
                "There is no previous candidate when evaluating A. Inspect all three replies. The opponent can always choose the lowest payoff in that row.",
                "What value of α do you have after evaluating move A?",
                5,
                "Use the minimum of the three payoffs for A.",
                "The three payoffs are 6, 7 and 5. The guarantee is five. This establishes a lower bound on the best guarantee across all the moves.",
                "A later move needs to beat five to replace A. A high score from just one reply is insufficient to do so.",
            ),
            checkpoint(
                "Stop on a decisive reply",
                "The first reply to B yields two. An opponent who chooses it can hold your payoff to two even if every other reply would be generous.",
                "How many replies to B must you evaluate before discarding it?",
                1,
                "Compare the first observed payoff with the current α.",
                "The first payoff gives an upper bound of two on B’s minimum. Since 2 ≤ 5, no later reply can rescue this move. One evaluation suffices.",
                "Pruning does not generally reveal the exact minimum of a skipped row. It certifies that the row cannot improve the decision. Here the unexamined replies happen to be larger.",
            ),
            checkpoint(
                "Count the work for the whole tree",
                "The first reply to C gives eight, which still leaves open the possibility of a better move. Its next reply gives four. Keep the same bound from A.",
                "How many payoffs are evaluated in total across all three moves?",
                6,
                "Add three for A, the number examined for B, and the number examined for C before its first cutoff.",
                "C is ruled out after two replies because four is below five. The total is 3 + 1 + 2 = 6 evaluations, three fewer than exhaustive search.",
                "The selected move is A with guarantee five. The result follows from the order of the replies and the opponent’s objective. A different order can change the work while preserving the guarantee.",
            ),
        ],
        (
            "Reverse the order of the moves",
            "Evaluate C, B and A in that order. Keep the replies in their original order. How many payoffs are read? Which move wins?",
            "C now requires all three replies and establishes a bound of four. B stops after one. A requires all three and improves the best guarantee to five. The total is seven.",
            "If you could order replies within each row, placing a low payoff first would often expose a weak move sooner. In a real search you need an inexpensive ordering heuristic, since the exact payoffs are what you are trying to discover.",
        ),
        """moves = [[6, 7, 5], [2, 9, 8], [8, 4, 7]]
alpha = -float("inf")
counts = []
for row in moves:
    bound = float("inf")
    visits = 0
    for payoff in row:
        visits += 1
        bound = min(bound, payoff)
        if bound <= alpha:
            break
    counts.append(visits)
    alpha = max(alpha, bound)
answers = min(moves[0]), counts[1], sum(counts)""",
        trace(
            "Guarantees: {'left': 1, 'right': 4}\nChoose: right",
            "With equally likely replies both moves average 4.5. Raising eight to twenty makes the left average 10.5 while the right stays at 4.5. The minimax choice remains right because the lower payoffs are unchanged.",
            (1, "Each dictionary entry is one move and its possible payoffs. The opponent sees the move before choosing a reply."),
            (2, "The minimum for left is one. The minimum for right is four. These are the payoffs a minimizing opponent can force."),
            (4, "The key function looks up each guarantee for comparison. The result of max is the move name, right. Without the key function Python would compare the names alphabetically."),
        ),
    ),
}
