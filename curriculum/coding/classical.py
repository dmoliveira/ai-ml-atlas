"""Year 2 · Fitting, classification, ensembles and latent structure."""
from . import task

EXERCISES = {
    "residuals": task(
        "residuals(x, y, slope, intercept)",
        "Return the signed residuals of a line on corresponding inputs and targets. A positive residual means the line underestimates the target.",
        "Subtract the full fitted value from each observation. Keep the intercept inside parentheses.",
        "return [t - (slope * v + intercept) for v, t in zip(x, y)]",
        [([0, 1, 3], [1, 4, 5], 2, 1, [0, 1, -2]),
         ([-2, 4], [5, 0], -1, 2, [1, 2]), ([4], [0], 0.5, -1, [-1])]),
    "least-squares": task(
        "line(x, y)",
        "For nonempty paired observations, fit simple least squares with an intercept. Return [slope, intercept]. If x is constant, return the horizontal line at the mean of y.",
        "Center both lists. The slope is the sum of centered cross-products divided by the sum of squared centered inputs.",
        """
        mx, my = sum(x) / len(x), sum(y) / len(y)
        xx = sum((v - mx)**2 for v in x)
        xy = sum((v - mx)*(t - my) for v, t in zip(x, y))
        slope = xy / xx if xx else 0
        return [slope, my - slope*mx]
        """,
        [([0, 1, 2], [1, 3, 5], [2, 1]), ([4, 4], [0, 3], [0, 1.5]),
         ([1, 2, 3], [4, 1, 0], [-2, 17/3])]),
    "loss-functions": task(
        "errors(residuals)",
        "Return [MAE, RMSE] from a nonempty sequence of signed residuals. Avoid rounding intermediate results.",
        "Average absolute values for the first loss. Take one square root after averaging squares for the second.",
        """
        n = len(residuals)
        return [sum(abs(e) for e in residuals) / n,
                (sum(e*e for e in residuals) / n)**0.5]
        """,
        [([3, -4], [3.5, 12.5**0.5]), ([0, 0], [0, 0]), ([-6], [6, 6])]),
    "polynomials": task(
        "predict(coefficients, x)",
        "Coefficients are ordered from constant to highest power. Evaluate the polynomial at x using one pass in reverse order. Return zero for an empty model.",
        "Horner’s rule updates a running total with total * x + coefficient.",
        """
        total = 0
        for c in reversed(coefficients):
            total = total * x + c
        return total
        """,
        [([2, 3, -1], 4, -2), ([1, 0, 0, 2], -2, -15), ([], 3, 0)]),
    "regularization": task(
        "ridge_loss(residuals, parameters, penalty)",
        "Return the sum of squared residuals plus a ridge penalty. The first parameter is the intercept. Leave it unpenalized.",
        "Square every residual, then separately square parameters[1:]. The penalty multiplies only the second sum.",
        "return sum(e*e for e in residuals) + penalty * sum(w*w for w in parameters[1:])",
        [([1, -2], [10, 2, -1], 0.5, 7.5), ([0], [4], 6, 0),
         ([3, 4], [1, 1, 1], 0, 25)]),
    "logistic": task(
        "sigmoid(score)",
        "Return the positive-class probability for a real logit. Handle large scores of either sign without overflowing the exponential.",
        "For a negative score, multiply numerator and denominator by exp(score). Both branches can keep the exponential argument nonpositive.",
        """
        from math import exp
        if score >= 0:
            return 1 / (1 + exp(-score))
        e = exp(score)
        return e / (1 + e)
        """,
        [(0, 0.5), (1, 0.73105857863), (-1000, 0), (1000, 1)]),
    "neighbors": task(
        "vote(points, labels, query, k)",
        "Return the majority binary label among the k nearest vectors by Euclidean distance. k is valid and odd. Equal distances retain input order.",
        "Sort row indices by squared distance using a key function. The square root cannot change the ranking.",
        """
        def distance(i):
            return sum((a-b)**2 for a, b in zip(points[i], query))
        nearest = sorted(range(len(points)), key=distance)[:k]
        return int(sum(labels[i] for i in nearest) > k/2)
        """,
        [([[0], [3], [5]], [0, 1, 1], [1], 3, 1),
         ([[0, 2], [1, 1], [3, 0]], [0, 1, 0], [1, 0], 1, 1),
         ([[2], [-2]], [0, 1], [0], 1, 0)]),
    "scaling": task(
        "distance2(x, z, scales)",
        "Return squared Euclidean distance after dividing each coordinate difference by its training scale. Ignore constant dimensions with scale zero.",
        "Divide before squaring. Iterate over (x value, z value, scale) triples.",
        "return sum(((a-b)/s)**2 for a, b, s in zip(x, z, scales) if s > 0)",
        [([3, 40], [0, 0], [1, 10], 25), ([1, 7], [5, 7], [2, 0], 4),
         ([0.5, 0.5], [0, 1], [0.5, 0.5], 2)]),
    "naive-bayes": task(
        "word_distribution(counts, alpha)",
        "Given token counts for one class and positive smoothing alpha, return one smoothed probability per vocabulary item. The vocabulary is nonempty.",
        "The denominator includes one copy of alpha for each token type. The probabilities must sum to one even with no observations.",
        """
        total = sum(counts) + alpha * len(counts)
        return [(n + alpha) / total for n in counts]
        """,
        [([2, 0, 1], 1, [0.5, 1/6, 1/3]), ([0, 0], 0.5, [0.5, 0.5]),
         ([3, 1], 0.5, [0.7, 0.3])]),
    "margin": task(
        "hinge(labels, scores)",
        "Return a list of hinge losses for labels encoded as −1 and +1. Include one loss per score, even for correctly classified points.",
        "A correct prediction can still be inside the margin. Clamp 1 − label × score below at zero.",
        "return [max(0, 1 - y*s) for y, s in zip(labels, scores)]",
        [([-1, 1], [-2, 0.25], [0, 0.75]), ([1, -1], [-2, 3], [3, 4]), ([1, -1], [1, -1], [0, 0])]),
    "kernels": task(
        "rbf(x, z, gamma)",
        "Compute the Gaussian kernel exp(−gamma × squared distance) for two equal-length vectors. Return a scalar.",
        "Use math.exp with the negative exponent. Keep the distance squared.",
        """
        from math import exp
        return exp(-gamma * sum((a-b)**2 for a,b in zip(x,z)))
        """,
        [([3, 4], [0, 0], 0.04, 0.36787944117), ([1, 2], [1, 2], 50, 1),
         ([1], [-1], 0.5, 0.13533528324)]),
    "macro-micro": task(
        "recalls(hits, totals)",
        "Return [macro recall, micro recall] from counts per class. Exclude classes with zero support. At least one class has observations.",
        "Average class rates for macro. Pool hits and totals first for micro.",
        """
        rates = [h/t for h, t in zip(hits, totals) if t]
        return [sum(rates)/len(rates), sum(hits)/sum(totals)]
        """,
        [([9, 0], [10, 2], [0.45, 0.75]), ([1, 0, 4], [2, 0, 4], [0.75, 5/6]),
         ([3, 1], [4, 4], [0.5, 0.5])]),
    "tree-splits": task(
        "gain(left, right)",
        "Each child is a nonempty list of binary labels. Return the parent Gini impurity minus the size-weighted child impurities.",
        "For binary labels Gini is 2p(1 − p). The parent list is left + right.",
        """
        def gini(labels):
            p = sum(labels) / len(labels)
            return 2 * p * (1-p)
        parent = left + right
        children = len(left)*gini(left) + len(right)*gini(right)
        return gini(parent) - children / len(parent)
        """,
        [([0, 0], [1, 1], 0.5), ([0, 1], [0, 1], 0),
         ([0], [1, 0, 1], 1/6)]),
    "tree-depth": task(
        "choose_tree(losses, leaves, alpha)",
        "Return the index minimizing training loss plus alpha times leaf count. Break ties by fewer leaves and then lower index. Lists are nonempty and aligned.",
        "Python compares tuples left to right. Build (score, leaf count, index) tuples and take the smallest.",
        """
        return min((loss + alpha * size, size, j)
                   for j, (loss, size) in enumerate(zip(losses, leaves)))[2]
        """,
        [([0.4, 0.2], [2, 10], 0.1, 0), ([2, 3], [4, 2], 0.5, 1),
         ([2, 1, 1], [2, 4, 4], 0, 1)]),
    "forests": task(
        "out_of_bag(n, draws)",
        "Training rows are numbered 0 through n − 1. Return the sorted rows never included in the bootstrap draw, accounting for repeated indices.",
        "Subtract the set of sampled indices from all possible indices.",
        "return sorted(set(range(n)) - set(draws))",
        [(5, [0, 2, 2, 4, 0], [1, 3]), (3, [2, 0, 1], []), (4, [3, 3, 3, 3], [0, 1, 2])]),
    "boosting": task(
        "boost(initial, updates, eta)",
        "Start with a vector of predictions. Each row of updates holds one tree’s predictions on those same samples. Return the ensemble output after adding each row at learning rate eta.",
        "Update element by element. With no trees the initial prediction is the answer.",
        """
        result = list(initial)
        for tree in updates:
            result = [v + eta * delta for v, delta in zip(result, tree)]
        return result
        """,
        [([3, 3], [[2, -1], [-1, 2]], 0.5, [3.5, 3.5]), ([1, 2], [], 0.1, [1, 2]),
         ([0], [[-1], [1], [5]], 0.1, [0.5])]),
    "xgb-leaves": task(
        "leaf(gradients, hessians, regularizer)",
        "Compute the optimal constant leaf weight for a second-order tree objective with L2 regularization only. Assume the denominator is positive.",
        "Sum gradients and Hessians separately. Apply the minus sign to the gradient sum and add the penalty once per leaf.",
        "return -sum(gradients) / (sum(hessians) + regularizer)",
        [([-2, -4], [1, 1], 1, 2), ([-1, 1], [0.3, 0.2], 0, 0),
         ([1.5, 0.5], [0.5, 1.5], 2, -0.5)]),
    "permutation": task(
        "importance(baseline, shuffled)",
        "Given the unshuffled loss and one nonempty row of repeated shuffled losses per feature, return the average increase for each feature. Keep negative estimates.",
        "A smaller loss after shuffling produces a negative estimate. Average within each feature.",
        "return [sum(row)/len(row) - baseline for row in shuffled]",
        [(2, [[3, 4], [1, 2]], [1.5, -0.5]), (1, [[1, 1, 1]], [0]),
         (0.4, [[0.5], [0.3, 0.1]], [0.1, -0.2])]),
    "k-means": task(
        "assign_1d(values, centers)",
        "Assign each scalar value to the closest center index. Break distance ties by taking the first center. Centers are nonempty.",
        "Use min over center indices with a distance key. The absolute and squared differences rank the same way.",
        """
        return [min(range(len(centers)), key=lambda j: abs(v-centers[j]))
                for v in values]
        """,
        [([0, 4, 8], [1, 7], [0, 0, 1]), ([1, 8], [9, 0], [1, 0]), ([], [2], [])]),
    "density": task(
        "cores(values, epsilon, minimum)",
        "Return the indices of one-dimensional DBSCAN core points, in input order. Count each sample within distance epsilon, including itself and any duplicates.",
        "Use an inclusive radius. Core status is a count, independent of any cluster expansion order.",
        """
        result = []
        for j, x in enumerate(values):
            if sum(abs(y-x) <= epsilon for y in values) >= minimum:
                result.append(j)
        return result
        """,
        [([0, 1, 2, 7], 1, 3, [1]), ([2, 2, 5], 0, 2, [0, 1]),
         ([-2, 1, 8], 1, 2, [])]),
    "silhouette": task(
        "silhouette(within, other_groups)",
        "Compute the silhouette of one observation. within contains distances to other points in its cluster. Each nonempty row of other_groups contains distances to a different cluster. Return zero for a singleton or a zero denominator.",
        "Take the minimum of the other cluster means, rather than the smallest individual distance.",
        """
        if not within:
            return 0
        a = sum(within)/len(within)
        b = min(sum(row)/len(row) for row in other_groups)
        return (b-a)/max(a,b) if max(a,b) else 0
        """,
        [([1, 3], [[1, 9], [4, 4]], 0.5), ([4, 6], [[1, 3]], -0.6),
         ([], [[4]], 0), ([0], [[0]], 0)]),
    "principal-components": task(
        "reconstruct(x, center, unit)",
        "Project a point onto a single unit direction through the given center. Return its reconstruction in the original coordinate space.",
        "First subtract the center, then take a dot product with the unit direction. Restore the center after scaling the direction.",
        """
        score = sum((v-m)*u for v,m,u in zip(x,center,unit))
        return [m + score*u for m,u in zip(center,unit)]
        """,
        [([3, 5], [1, 1], [1, 0], [3, 1]), ([0, 5], [0, 0], [0.6, 0.8], [2.4, 3.2]),
         ([1, 2, 3], [7, 8, 9], [0, 0, -1], [7, 8, 3])]),
    "svd": task(
        "rank_for_energy(singular_values, fraction)",
        "The singular values are nonnegative and sorted largest first. Return the smallest rank retaining at least the requested fraction of squared energy. Return zero for a zero target.",
        "Compare cumulative squares with fraction times total squared energy. Check the empty prefix too.",
        """
        target = fraction * sum(s*s for s in singular_values)
        if target == 0:
            return 0
        used = 0
        for rank, s in enumerate(singular_values, 1):
            used += s*s
            if used >= target:
                return rank
        return len(singular_values)
        """,
        [([4, 3], 0.6, 1), ([4, 3], 0.8, 2), ([0, 0], 1, 0), ([4, 3, 0], 1, 2)]),
    "mixtures": task(
        "responsibilities(priors, densities)",
        "Return posterior component weights for one observation. Multiply corresponding mixing weights and densities before normalization. Return None if their total is zero.",
        "The components compete for a total probability of one. A density is allowed to be larger than one.",
        """
        scores = [p*d for p,d in zip(priors,densities)]
        total = sum(scores)
        return [s/total for s in scores] if total else None
        """,
        [([0.5, 0.5], [3, 1], [0.75, 0.25]), ([0.8, 0.2], [0.25, 1], [0.5, 0.5]),
         ([0.2, 0.8], [0, 0], None)]),
}
