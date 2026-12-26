"""Year 1 · From lists to graph frontiers."""
from . import task

EXERCISES = {
    "first-model": task(
        "forecast(history)",
        "Return the mean number of checkouts in a nonempty list. A forecast can be fractional. Return the number without printing it.",
        "Inside a function, return sends a value back to its caller. Use sum(history) and len(history).",
        "return sum(history) / len(history)",
        [([6, 8, 10], 8), ([7], 7), ([0, 1, 5, 8], 3.5)]),
    "python-loops": task(
        "convert(readings)",
        "Return a list of kilowatt readings. Convert each watt reading by dividing by 1000. Preserve None in its original position and keep zeros.",
        "Start with an empty result. Append either None or the converted value on each pass.",
        """
        result = []
        for value in readings:
            if value is None:
                result.append(None)
            else:
                result.append(value / 1000)
        return result
        """,
        [([500, None, 0], [0.5, None, 0]), ([], []), ([125, 4000], [0.125, 4])]),
    "rows-and-labels": task(
        "separate(rows)",
        "Each row holds one or more inputs followed by the label. Return [X, y], with X a list of input rows and y a flat list of labels. Keep row order.",
        "row[:-1] is a list. The expression row[-1] gives just the last element.",
        "return [[row[:-1] for row in rows], [row[-1] for row in rows]]",
        [([[2, 3, 9], [4, 5, 8]], [[[2, 3], [4, 5]], [9, 8]]),
         ([[7, 0]], [[[7]], [0]]), ([], [[], []])]),
    "missing-data": task(
        "fill(train, test)",
        "Replace missing test entries (None) with the median of the observed training values. Keep existing test values. If no training value is observed, leave missing entries as None.",
        "Filter with is not None. Call statistics.median only if the filtered list is nonempty.",
        """
        from statistics import median
        seen = [v for v in train if v is not None]
        middle = median(seen) if seen else None
        return [middle if v is None else v for v in test]
        """,
        [([2, None, 8, 9], [0, None, 50], [0, 8, 50]),
         ([0, 3, 8, 105], [None, 2], [5.5, 2]), ([None], [3, None], [3, None])]),
    "histograms": task(
        "histogram(values, edges)",
        "Return one count for each adjacent pair of increasing edges. Include the left edge and exclude the right one, even in the last bin. Ignore values outside the bins.",
        "zip(edges, edges[1:]) makes the pairs. A Boolean comparison adds one when true.",
        "return [sum(a <= v < b for v in values) for a, b in zip(edges, edges[1:])]",
        [([-1, 0, 1, 2, 4], [0, 2, 4], [2, 1]), ([1, 1, 1], [-3, 1, 2], [0, 3]),
         ([], [1, 4, 8, 20], [0, 0, 0])]),
    "baseline-error": task(
        "mae(actual, predicted)",
        "Return the mean absolute error for two equally long, nonempty lists. Each item is one observation. Report it in the original units.",
        "Take the absolute value of each difference before you average. Opposite signs must not cancel.",
        "return sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual)",
        [([2, 6], [4, 4], 2), ([1.5], [1.5], 0), ([0, 10, 20], [1, 6, 21], 2)]),
    "dot-product": task(
        "dot(x, w)",
        "Return the inner product of two equally long vectors. The empty product sum is zero.",
        "Multiply corresponding entries, then sum the products. Python’s zip creates pairs.",
        "return sum(a * b for a, b in zip(x, w))",
        [([2, -3], [4, 5], -7), ([0.25, 4, 1], [8, -1, 3], 1), ([], [], 0)]),
    "matrix-maps": task(
        "transform(matrix, x)",
        "Return the matrix-vector product as a flat list. The matrix is given as rows, each as long as x. It may be rectangular.",
        "Perform one dot product per row. The output length equals the number of rows.",
        "return [sum(a * b for a, b in zip(row, x)) for row in matrix]",
        [([[1, 2], [0, -1]], [3, 5], [13, -5]), ([[2], [3], [-4]], [2], [4, 6, -8]),
         ([[1, 0, 1]], [0.5, 9, 1.5], [2])]),
    "conditional-probability": task(
        "positive_given_alarm(labels, alarms)",
        "Labels and alarm flags are aligned binary lists. Return the fraction of alarms that correspond to a positive label. Return None when no alarm fired.",
        "Condition on the alarm first. The denominator is the number of alarms, including false alarms.",
        """
        selected = [label for label, alarm in zip(labels, alarms) if alarm]
        return sum(selected) / len(selected) if selected else None
        """,
        [([1, 1, 0, 1], [1, 0, 1, 0], 0.5), ([1, 1], [0, 0], None),
         ([0, 1, 1], [1, 1, 1], 2/3)]),
    "spread": task(
        "variance(values)",
        "Return the population variance of a nonempty list. Divide the squared deviations by the number of observations.",
        "Compute the mean once. A list with a single repeated value has zero variance.",
        """
        center = sum(values) / len(values)
        return sum((v - center) ** 2 for v in values) / len(values)
        """,
        [([2, 4, 6], 8/3), ([-5, 5], 25), ([9], 0)]),
    "derivatives": task(
        "slope(x, h)",
        "Approximate the derivative of f(t) = t³ − 2t at x using the centered difference with step h > 0. Return the finite-step estimate, including its approximation error.",
        "Evaluate f at x + h and x − h. The two points are 2h apart.",
        """
        def f(t):
            return t**3 - 2*t
        return (f(x + h) - f(x - h)) / (2*h)
        """,
        [(2, 0.5, 10.25), (0, 0.1, -1.99), (-1, 0.01, 1.0001)]),
    "gradient-descent": task(
        "descend(x, rate, steps)",
        "For loss (x − 3)², apply the specified number of gradient steps and return the final x. Use the current gradient at every step.",
        "The gradient is 2(x − 3). A rate of 0.5 reaches the minimum in one step.",
        """
        for _ in range(steps):
            x -= rate * 2 * (x - 3)
        return x
        """,
        [(9, 0.25, 2, 4.5), (-1, 0.5, 1, 3), (6, 1.2, 2, 8.88), (8, 0.1, 0, 8)]),
    "honest-splits": task(
        "overlap(train_ids, test_ids)",
        "Return the sorted list of unique device IDs shared between train and test. Each ID may appear on many rows.",
        "Intersect two sets before sorting. Duplicate readings do not create new devices.",
        "return sorted(set(train_ids) & set(test_ids))",
        [([5, 2, 2, 7], [7, 1, 2, 2], [2, 7]), ([4], [6], []), ([], [1], [])]),
    "pipeline": task(
        "rescale(train, test)",
        "Fit a min–max transform on a nonempty training list. Return the transformed test values without clipping. If all training values agree, return one zero per test observation.",
        "Use only the training extremes. Test values can legitimately fall outside [0, 1].",
        """
        lo, hi = min(train), max(train)
        if lo == hi:
            return [0] * len(test)
        return [(v - lo) / (hi - lo) for v in test]
        """,
        [([2, 4, 6], [0, 3, 10], [-0.5, 0.25, 2]), ([3, 3], [4, 3], [0, 0]),
         ([-3, -1], [-3, -2, -1], [0, 0.5, 1])]),
    "confusion": task(
        "counts(truth, guesses)",
        "Return the four counts [true negatives, false positives, false negatives, true positives], in that order. Both inputs are aligned binary lists.",
        "For truth t and guess g, 2*t + g indexes the requested count.",
        """
        result = [0, 0, 0, 0]
        for t, g in zip(truth, guesses):
            result[2*t + g] += 1
        return result
        """,
        [([0, 1, 1, 0], [1, 0, 1, 1], [0, 2, 1, 1]),
         ([0, 0], [0, 0], [2, 0, 0, 0]), ([1, 1, 1], [0, 1, 1], [0, 0, 1, 2])]),
    "thresholds": task(
        "cost(scores, truth, threshold, miss_cost)",
        "Predict positive at or above the threshold. Return the total cost of false positives at one unit each and false negatives at miss_cost each.",
        "Check equality at the cutoff. Only incorrect predictions contribute.",
        """
        total = 0
        for score, y in zip(scores, truth):
            if score >= threshold and not y:
                total += 1
            if score < threshold and y:
                total += miss_cost
        return total
        """,
        [([0.5, 0.3, 0.9], [0, 1, 1], 0.5, 4, 5),
         ([0.1, 0.2], [0, 1], 0.2, 9, 0), ([0.4, 0.2], [1, 1], 0.5, 3, 6)]),
    "cross-validation": task(
        "pooled_error(errors, sizes)",
        "Return the per-observation error across disjoint validation folds, given the mean loss and positive sample count of each fold. The lists are nonempty.",
        "Recover every fold’s total loss from its mean before pooling the samples.",
        "return sum(e * n for e, n in zip(errors, sizes)) / sum(sizes)",
        [([1, 3], [1, 3], 2.5), ([0.2, 0.4, 0.6], [2, 2, 2], 0.4),
         ([0.1, 0.9], [90, 10], 0.18)]),
    "calibration": task(
        "brier(probabilities, labels)",
        "For binary labels and predicted probabilities for class one, return the mean squared probability error. Use every probability directly.",
        "Do not threshold. Even a correct but uncertain prediction contributes squared error.",
        "return sum((p - y)**2 for p, y in zip(probabilities, labels)) / len(labels)",
        [([0.9, 0.2], [1, 0], 0.025), ([1, 0], [0, 1], 1), ([0.5] * 4, [1, 0, 1, 1], 0.25)]),
    "state-space": task(
        "moves(x, y, width, height)",
        "Return valid neighboring cells [x, y] on a zero-based rectangular grid, in this order: right, up, left, down. Up increases y. Return only in-bounds moves.",
        "Add four offsets to the current point. Check both bounds before appending.",
        """
        result = []
        for a, b in [(x+1, y), (x, y+1), (x-1, y), (x, y-1)]:
            if 0 <= a < width and 0 <= b < height:
                result.append([a, b])
        return result
        """,
        [(0, 0, 3, 3, [[1, 0], [0, 1]]), (1, 1, 3, 3, [[2, 1], [1, 2], [0, 1], [1, 0]]),
         (0, 0, 1, 1, [])]),
    "breadth-first": task(
        "hops(graph, start, goal)",
        "In a directed graph represented by adjacency lists, return the minimum number of edges from start to goal. Vertices are list indices. Return None if unreachable.",
        "Queue (vertex, distance) pairs and mark vertices when first enqueued. Check the start itself.",
        """
        from collections import deque
        queue, seen = deque([(start, 0)]), {start}
        while queue:
            u, distance = queue.popleft()
            if u == goal:
                return distance
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append((v, distance + 1))
        return None
        """,
        [([[1, 2], [3], [4], [4], []], 0, 4, 2), ([[1], [0], []], 0, 2, None), ([[]], 0, 0, 0)]),
    "uniform-cost": task(
        "cheapest(graph, start, goal)",
        "Each outgoing edge is [neighbor, nonnegative cost]. Return the minimum total cost to the goal, or None if unreachable. Use a priority queue.",
        "Push improved costs with heapq. Stop when the goal is removed at its best cost, even if an expensive route reached it earlier.",
        """
        import heapq
        queue, best = [(0, start)], {start: 0}
        while queue:
            cost, u = heapq.heappop(queue)
            if cost != best[u]:
                continue
            if u == goal:
                return cost
            for v, weight in graph[u]:
                new = cost + weight
                if new < best.get(v, float("inf")):
                    best[v] = new
                    heapq.heappush(queue, (new, v))
        return None
        """,
        [([[[1, 8], [2, 1]], [], [[1, 3]]], 0, 1, 4),
         ([[[1, 0]], [[0, 0]], []], 0, 2, None), ([[]], 0, 0, 0)]),
    "a-star": task(
        "priority(paid, here, goal, minimum_cost)",
        "Return the A* priority for a four-way grid. Each move costs at least minimum_cost. Use the Manhattan lower bound between two [x, y] coordinates.",
        "Multiply only the remaining distance by the minimum step cost. The paid cost is already in cost units.",
        """
        dx = abs(here[0] - goal[0])
        dy = abs(here[1] - goal[1])
        return paid + (dx + dy) * minimum_cost
        """,
        [(2, [0, 1], [3, 3], 2, 12), (7, [2, 2], [2, 2], 0.4, 7),
         (3, [4, 4], [1, 3], 0.5, 5)]),
    "constraints": task(
        "allowed(colors, edges)",
        "Color −1 means unassigned. Return True if no edge connects two assigned vertices of the same color, otherwise False. Edges are pairs of vertex indices.",
        "Skip edges incident to unassigned vertices. An unassigned pair is not a conflict.",
        """
        for a, b in edges:
            if colors[a] != -1 and colors[a] == colors[b]:
                return False
        return True
        """,
        [([0, 1, 0], [[0, 1], [1, 2]], True), ([-1, -1, 1], [[0, 1]], True),
         ([1, 0, 1], [[0, 2]], False)]),
    "minimax": task(
        "safe_action(rewards)",
        "Each nonempty row lists your rewards under all opponent responses to one action. The opponent minimizes your reward. Return the zero-based index of the best action, taking the first tie.",
        "Find the worst reward in each row. Choose the row with the highest worst reward.",
        """
        worst = [min(row) for row in rewards]
        return worst.index(max(worst))
        """,
        [([[9, -1], [3, 4], [2, 8]], 1), ([[-8, -1], [-4, -3]], 1),
         ([[5, 2], [2, 3]], 0)]),
}
