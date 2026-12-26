"""Year 4 · Retrieval, generation, decisions and responsible deployment."""
from . import task

EXERCISES = {
    "tf-idf": task(
        "idf(documents, token)",
        "Return the smoothed inverse document frequency of a token using ln((1 + N) / (1 + df)) + 1. Documents are lists of tokens. Count each matching document once.",
        "Check membership in each document. Repetition inside the same document does not change df.",
        """
        from math import log
        df = sum(token in doc for doc in documents)
        return log((1 + len(documents)) / (1 + df)) + 1
        """,
        [([["a", "a"], ["b"], []], "a", 1.69314718056),
         ([["a"], ["a", "b"]], "a", 1), ([["z"], []], "x", 2.09861228867)]),
    "cosine": task(
        "cosine(x, y)",
        "Return the cosine similarity of two equal-length vectors. Return None when a zero vector makes the direction undefined.",
        "Compute the product of the two Euclidean lengths. Check it before dividing the dot product.",
        """
        from math import sqrt
        norm = sqrt(sum(a*a for a in x) * sum(b*b for b in y))
        return sum(a*b for a,b in zip(x,y)) / norm if norm else None
        """,
        [([2, 0], [-1, 0], -1), ([1, 0], [3, 4], 0.6), ([0, 0], [1, 0], None)]),
    "flat-index": task(
        "exact(query, documents, k)",
        "Search every document vector by inner product. Return up to k document indices, highest score first. Prefer lower indices for tied scores. k is nonnegative.",
        "Sort indices by negative dot product. Equal keys retain their input order in Python.",
        """
        def score(j):
            return sum(x*y for x,y in zip(query, documents[j]))
        return sorted(range(len(documents)), key=lambda j: -score(j))[:k]
        """,
        [([1, 2], [[2, 0], [0, 2], [1, 1]], 2, [1, 2]),
         ([1], [[-3], [-2], [-2]], 5, [1, 2, 0]), ([1], [[4]], 0, [])]),
    "approximate-search": task(
        "index_recall(reference, found, k)",
        "Compare the first k returned IDs with k distinct exact neighbor IDs. Count an ID only once. Divide by k, even if the search returns fewer than k results. k is positive.",
        "Take the prefixes before forming sets. An exact neighbor at rank k+1 does not count.",
        "return len(set(reference[:k]) & set(found[:k])) / k",
        [([3, 2, 1], [3, 3, 9, 2], 3, 1/3), ([5, 4, 3], [4, 5], 2, 1),
         ([7, 8], [], 2, 0)]),
    "ranking": task(
        "evaluate_rank(ranked, relevant, k)",
        "Return [reciprocal rank over the whole list, relevance recall at k]. Use zero reciprocal rank if there is no hit. The relevant set is nonempty. Count duplicate hits only once for recall.",
        "Use one-based positions for reciprocal rank. The recall denominator is the number of relevant IDs, independent of k.",
        """
        targets = set(relevant)
        rr = next((1/j for j,v in enumerate(ranked,1) if v in targets), 0)
        hits = targets.intersection(ranked[:k])
        return [rr, len(hits) / len(targets)]
        """,
        [(["a", "b", "c"], ["b", "c"], 2, [0.5, 0.5]),
         ([1, 4, 5], [5], 2, [1/3, 0]), ([1, 2], [8, 9], 3, [0, 0]),
         ([3, 3], [3, 8], 2, [1, 0.5])]),
    "rag": task(
        "pack(lengths, limit, reserved)",
        "Return indices of passages that fit in the remaining context, in retrieval order. Try each passage once. If it is too long, skip it and continue. All passage lengths include their formatting cost.",
        "Subtract the reserved instruction, query and output budget first. Only accepted passages reduce the remaining space.",
        """
        left, indices = limit - reserved, []
        for j, size in enumerate(lengths):
            if size <= left:
                indices.append(j)
                left -= size
        return indices
        """,
        [([8, 5, 3, 2], 15, 5, [0, 3]), ([99, 6, 4], 12, 2, [1, 2]),
         ([1, 3], 5, 5, [])]),
    "temperature": task(
        "distribution(logits, temperature)",
        "For a nonempty list of logits and positive temperature, return normalized sampling probabilities in input order. Avoid overflow on a large shared offset.",
        "Subtract the maximum logit before scaling by the temperature. Normalize the exponentials by their sum.",
        """
        from math import exp
        peak = max(logits)
        weights = [exp((x-peak)/temperature) for x in logits]
        total = sum(weights)
        return [w/total for w in weights]
        """,
        [([9, 9, 9], 0.1, [1/3] * 3), ([1000, 1002], 2, [0.26894142137, 0.73105857863]),
         ([0, 1], 0.5, [0.11920292202, 0.88079707798])]),
    "nucleus": task(
        "nucleus(probabilities, p)",
        "Return the original indices of the smallest descending probability prefix whose sum reaches p. Keep lower indices first on ties. Include the token that crosses the threshold. Assume 0 < p ≤ 1.",
        "Sort indices, then accumulate probability. Allow a tiny tolerance for floating-point sums near the boundary.",
        """
        order = sorted(range(len(probabilities)), key=lambda j: -probabilities[j])
        kept, total = [], 0
        for j in order:
            kept.append(j)
            total += probabilities[j]
            if total >= p - 1e-12:
                break
        return kept
        """,
        [([0.1, 0.6, 0.3], 0.7, [1, 2]), ([0.5, 0.25, 0.25], 0.75, [0, 1]),
         ([0.2, 0.8], 0.5, [1])]),
    "latent-variables": task(
        "sample(mu, log_variance, noise)",
        "Return one Gaussian latent vector from the given mean, log variance and a fixed standard-normal noise vector. Treat dimensions independently.",
        "The scale multiplying noise is the standard deviation. Halve the log variance before applying exp.",
        """
        from math import exp
        return [m + exp(lv/2)*z for m,lv,z in zip(mu,log_variance,noise)]
        """,
        [([1, 3], [0, 0], [-1, 0.5], [0, 3.5]),
         ([2], [1.38629436112], [3], [8]), ([0], [-1.38629436112], [-4], [-2])]),
    "adversarial": task(
        "coverage(samples, modes)",
        "Samples are labeled with integer mode IDs. Return the fraction of known modes represented at least once. Ignore any samples with an unknown mode. modes is a nonempty list of known IDs.",
        "Use sets. Repeating the same sample many times must not improve coverage.",
        "return len(set(samples) & set(modes)) / len(set(modes))",
        [([1, 1, 1, 4], [1, 2, 3], 1/3), ([2, 3, 1, 3], [1, 2, 3], 1),
         ([], [0, 1], 0)]),
    "forward-noise": task(
        "corrupt(clean, noise, retained)",
        "Mix a clean vector and a supplied noise vector using the cumulative signal fraction retained, between 0 and 1 inclusive. Return the noisy vector.",
        "The coefficients are square roots of variance fractions. At the two extremes exactly one input survives.",
        """
        a, b = retained**0.5, (1-retained)**0.5
        return [a*x + b*z for x,z in zip(clean,noise)]
        """,
        [([3, 4], [1, -2], 0.36, [2.6, 0.8]), ([2], [9], 1, [2]), ([2], [-1], 0, [-1])]),
    "reverse-noise": task(
        "recover(noisy, estimate, retained)",
        "Estimate the clean vector given a noisy vector, predicted noise and a positive cumulative signal fraction at most 1. Invert the single forward-noising equation.",
        "Remove the scaled noise estimate before dividing by the signal amplitude.",
        """
        a, b = retained**0.5, (1-retained)**0.5
        return [(v-b*z)/a for v,z in zip(noisy,estimate)]
        """,
        [([2.6, 0.8], [1, -2], 0.36, [3, 4]), ([1], [0], 0.01, [10]),
         ([-5, 2], [8, 9], 1, [-5, 2])]),
    "mdp": task(
        "best_expected(actions)",
        "Each action is a list of [probability, immediate reward] pairs. Return [index, expected reward] for the best action. Choose the lowest index on ties.",
        "Weight reward by probability within each action, then compare the expectations.",
        """
        values = [sum(p*r for p,r in outcomes) for outcomes in actions]
        best = max(values)
        return [values.index(best), best]
        """,
        [([[[0.5, 10], [0.5, -6]], [[1, 3]]], [1, 3]),
         ([[[1, -3]], [[1, -4]]], [0, -3]), ([[[1, 0]], [[0.5, -1], [0.5, 1]]], [0, 0])]),
    "discounted-return": task(
        "returns(rewards, gamma)",
        "Return every reward-to-go, including the reward at its own index. The terminal value after the last reward is zero. Compute all returns in one backward pass.",
        "Carry G backward. The new G is the current reward plus gamma times the old G. Return the results in chronological order.",
        """
        result, g = [], 0
        for r in reversed(rewards):
            g = r + gamma*g
            result.append(g)
        return result[::-1]
        """,
        [([1, 2, 4], 0.5, [3, 4, 4]), ([-1, 0, 10], 1, [9, 10, 10]), ([], 0.9, [])]),
    "bellman": task(
        "backup(actions, values, gamma)",
        "Return one optimal state-value backup. Each action lists [probability, reward, next state] outcomes. A next state of None is terminal. values is indexed by state.",
        "For each action average reward plus discounted continuation over its outcomes. Choose the action only after forming those expectations.",
        """
        def expected(outcomes):
            return sum(p*(r + (0 if s is None else gamma*values[s]))
                       for p,r,s in outcomes)
        return max(expected(outcomes) for outcomes in actions)
        """,
        [([[[1, -1, 0]], [[1, 3, None]]], [10], 0.5, 4),
         ([[[0.5, 1, 0], [0.5, -1, 1]], [[1, 2, None]]], [6, 2], 0.75, 3),
         ([[[1, -5, None]]], [100], 1, -5)]),
    "td": task(
        "td_step(value, reward, following, gamma, rate, terminal)",
        "Return the updated state value after one TD(0) step. A true terminal transition has no continuation value. Treat any nonterminal time limit as a continuing state.",
        "Form the target, subtract the current value and add back only rate times that error.",
        """
        target = reward if terminal else reward + gamma*following
        return value + rate*(target-value)
        """,
        [(4, 2, 10, 0.9, 0.5, False, 7.5), (4, 2, 10, 0.9, 0.5, True, 3),
         (1, 1, 0, 0.5, 0, False, 1)]),
    "q-learning": task(
        "q_step(old, reward, next_values, gamma, rate)",
        "Update a single state-action value using Q-learning. The future action values may all be negative. An empty list indicates a terminal transition.",
        "Use the maximum available action value when the next state exists. A zero fallback applies only to the empty list.",
        """
        future = max(next_values, default=0)
        return old + rate*(reward + gamma*future - old)
        """,
        [(2, 1, [2, 6], 0.5, 0.5, 3), (3, -1, [], 0.9, 1, -1),
         (0, 1, [-4, -2], 0.75, 1, -0.5)]),
    "exploration": task(
        "epsilon_greedy(values, epsilon)",
        "Return a probability per action. Exploration is uniform over all actions. Exploitation is uniform among the maximum-valued actions. Handle ties exactly.",
        "Every action receives epsilon divided by the action count. Divide the remaining mass equally among maximizers.",
        """
        high = max(values)
        base = epsilon / len(values)
        bonus = (1-epsilon) / values.count(high)
        return [base + (bonus if v == high else 0) for v in values]
        """,
        [([1, 5, 2], 0.3, [0.1, 0.8, 0.1]), ([4, 4, 1], 0.3, [0.45, 0.45, 0.1]),
         ([0, 2], 1, [0.5, 0.5])]),
    "reproduction": task(
        "paired_delta(ids_a, losses_a, ids_b, losses_b)",
        "Each run lists a unique ID and loss for every example. Return the mean paired difference B minus A after aligning IDs. Return None if the sets differ or are empty.",
        "Build two dictionaries with zip. Require identical key sets before comparing.",
        """
        a, b = dict(zip(ids_a, losses_a)), dict(zip(ids_b, losses_b))
        if not a or a.keys() != b.keys():
            return None
        return sum(b[k]-a[k] for k in a) / len(a)
        """,
        [([1, 2], [3, 8], [2, 1], [6, 1], -2), ([1], [1], [2], [1], None),
         ([], [], [], [], None), ([4], [2], [4], [3.5], 1.5)]),
    "data-contracts": task(
        "invalid(rows)",
        "Return indices that violate a load-fraction contract. Only numbers in the closed interval [0, 1] are valid. Reject booleans, missing records and numeric strings.",
        "bool is a subclass of int. Check type(v) in (int, float) before comparing bounds.",
        """
        return [i for i,v in enumerate(rows)
                if type(v) not in (int, float) or not 0 <= v <= 1]
        """,
        [([0, 1, 0.5, 1.01, -2], [3, 4]), ([True, False, "0.5", None, 0], [0, 1, 2, 3]),
         ([], [])]),
    "slice-audit": task(
        "recall_gap(groups)",
        "Each group gives [hits, known positives]. Return the largest recall minus the smallest recall in percentage points. Return None if any group lacks positives or there are fewer than two groups.",
        "Unobserved recall is undefined. Check denominators before computing the range.",
        """
        if len(groups) < 2 or any(n == 0 for _,n in groups):
            return None
        rates = [hits/n for hits,n in groups]
        return 100 * (max(rates) - min(rates))
        """,
        [([[90, 100], [6, 10]], 30), ([[0, 0], [2, 3]], None),
         ([[1, 4], [6, 8], [3, 6]], 50), ([[1, 1]], None)]),
    "causal": task(
        "standardize(treated, comparison, weights)",
        "Return the standardized difference in outcome rates, treated minus comparison. Inputs follow the same strata. Weights are nonnegative counts with a positive sum.",
        "Compute the within-stratum differences and use a single common target distribution. Normalize counts by their sum.",
        "return sum((t-c)*w for t,c,w in zip(treated,comparison,weights)) / sum(weights)",
        [([0.8, 0.3], [0.7, 0.5], [1, 3], -0.125), ([1], [0.3], [5], 0.7),
         ([0.4, 0.9], [0.3, 1], [5, 5], 0)]),
    "distribution-shift": task(
        "variation(reference, current)",
        "Return total variation distance between two histograms on aligned bins. Inputs are counts, with a positive total for each histogram. The sample sizes can differ.",
        "Normalize each side separately before summing absolute differences. Divide that sum by two.",
        """
        a, b = sum(reference), sum(current)
        return sum(abs(x/a-y/b) for x,y in zip(reference,current)) / 2
        """,
        [([1, 1], [50, 50], 0), ([10, 0], [0, 3], 1),
         ([10, 20, 70], [4, 2, 4], 0.3)]),
    "release": task(
        "release(latencies, recalls, limit, minimum)",
        "Return True only when the nearest-rank p95 latency is at most limit and every group recall is at least minimum. Missing evidence, including None recalls or an empty list, means hold.",
        "Sort the latencies. Convert ceil(0.95 × n) to a zero-based index. Check for empty evidence before using all().",
        """
        from math import ceil
        if not latencies or not recalls:
            return False
        p95 = sorted(latencies)[ceil(0.95*len(latencies))-1]
        return p95 <= limit and all(r is not None and r >= minimum for r in recalls)
        """,
        [([1000] + [20]*19, [0.85, 0.9], 20, 0.85, True),
         ([1000] + [20]*18, [0.9], 20, 0.8, False),
         ([5, 6], [0.9, None], 10, 0.8, False), ([6], [], 10, 0.8, False)]),
}
