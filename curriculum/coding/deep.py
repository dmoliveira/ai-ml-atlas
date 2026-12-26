"""Year 3 · From a scalar gradient to masked language modeling."""
from . import task

EXERCISES = {
    "neuron": task(
        "relu_layer(x, weights, biases)",
        "Each row of weights describes one neuron. Return the vector after applying the affine layer and then ReLU. Add one bias per output.",
        "Pair each row with a bias. Form one dot product, add that bias and clamp negative results to zero.",
        """
        result = []
        for row, bias in zip(weights, biases):
            z = sum(a*b for a,b in zip(x, row)) + bias
            result.append(max(0, z))
        return result
        """,
        [([2, -1], [[1, 3], [1, -1]], [0, 0.5], [0, 3.5]),
         ([0], [[3], [2]], [4, -1], [4, 0]), ([1, 2], [[0, 1]], [-2], [0])]),
    "network-shapes": task(
        "count_parameters(widths)",
        "Given the input width followed by the width of each dense layer, count all matrix weights and one bias per output unit. Return zero when there are no layers.",
        "Each adjacent pair (a, b) contributes (a + 1) × b. Activations have no learned parameters here.",
        "return sum((a + 1) * b for a, b in zip(widths, widths[1:]))",
        [([2, 3, 1], 13), ([784, 10], 7850), ([8], 0)]),
    "backprop": task(
        "gradient(x, y, w, b)",
        "For a single example with prediction w × x + b and squared error, return [derivative with respect to w, derivative with respect to b].",
        "The derivative with respect to the prediction is twice its signed error. The local derivatives of the prediction are x and 1.",
        """
        delta = 2 * (w*x + b - y)
        return [delta*x, delta]
        """,
        [(2, 5, 1, 1, [-8, -4]), (0, 4, -2, 1, [0, -6]),
         (-3, 2, -1, -1, [0, 0])]),
    "minibatches": task(
        "batch_gradient(gradients)",
        "Each row gives the gradient vector for one observation. Return their elementwise mean for a nonempty minibatch.",
        "zip(*gradients) yields one tuple per parameter. Divide by the batch size.",
        "return [sum(col) / len(gradients) for col in zip(*gradients)]",
        [([[1, -2], [3, 6]], [2, 2]), ([[2, 7, 0]], [2, 7, 0]),
         ([[-1], [0], [2]], [1/3])]),
    "momentum": task(
        "optimize(w, gradients, rate, beta)",
        "Start with zero velocity. For every supplied gradient g, update v to beta × v + (1 − beta) × g. Then subtract rate × v from w. Return [final weight, final velocity].",
        "Use the new velocity for the weight update. There is no bias correction in this convention.",
        """
        v = 0
        for g in gradients:
            v = beta*v + (1-beta)*g
            w -= rate*v
        return [w, v]
        """,
        [(1, [2, 2], 0.1, 0.5, [0.75, 1.5]), (3, [-2, 1], 1, 0, [4, 1]),
         (-1, [], 0.3, 0.9, [-1, 0])]),
    "dropout": task(
        "dropout(values, mask, probability, training)",
        "Apply inverted dropout using the supplied binary keep mask. The drop probability is in [0, 1). At evaluation time, return the original activations unchanged.",
        "During training divide kept values by the probability of keeping a unit. A fixed mask makes this experiment reproducible.",
        """
        if not training:
            return list(values)
        return [x*m/(1-probability) for x,m in zip(values, mask)]
        """,
        [([1, 2, -1], [1, 0, 1], 0.5, True, [2, 0, -2]),
         ([1, 2], [0, 0], 0.9, False, [1, 2]), ([3, -6], [1, 1], 0.25, True, [4, -8])]),
    "pixel-tensors": task(
        "channels_first(image)",
        "An image has layout height × width × channels. Return a nested list in channels × height × width order. All three dimensions are nonempty.",
        "Build one plane per channel. Each plane should preserve the original row and column arrangement.",
        """
        return [[[pixel[c] for pixel in row] for row in image]
                for c in range(len(image[0][0]))]
        """,
        [([[[1, 2], [3, 4]]], [[[1, 3]], [[2, 4]]]),
         ([[[7]], [[5]]], [[[7], [5]]]), ([[[1, 2, 3]]], [[[1]], [[2]], [[3]]])]),
    "convolution": task(
        "correlate(image, kernel)",
        "Slide a rectangular kernel over a single-channel image with unit stride and no padding. Return the full matrix of valid cross-correlations. Keep the kernel orientation fixed.",
        "Each output sums pixel × weight over a window. With input width w and kernel width k there are w − k + 1 horizontal positions.",
        """
        h, w = len(kernel), len(kernel[0])
        def cell(r, c):
            return sum(image[r+i][c+j] * kernel[i][j]
                       for i in range(h) for j in range(w))
        return [[cell(r, c) for c in range(len(image[0])-w+1)]
                for r in range(len(image)-h+1)]
        """,
        [([[1, 3, 6], [4, 4, 2]], [[-1, 1]], [[2, 3], [0, -2]]),
         ([[1, 2], [3, 4]], [[1, 0], [0, -1]], [[-3]]),
         ([[1], [3], [8]], [[2], [1]], [[5], [14]])]),
    "stride-padding": task(
        "positions(width, kernel, stride, padding)",
        "Return the leftmost original-image coordinate for each full kernel placement after equal zero padding on both sides. The stride and kernel width are positive.",
        "Begin at −padding. Include the placement at width + padding − kernel if the stride lands on it.",
        "return list(range(-padding, width + padding - kernel + 1, stride))",
        [(5, 3, 2, 1, [-1, 1, 3]), (4, 2, 1, 0, [0, 1, 2]), (2, 4, 1, 0, [])]),
    "pooling": task(
        "receptive_field(layers)",
        "Return [receptive field width, spacing] after a chain of one-dimensional layers. Each layer is [kernel width, stride]. Assume no dilation. Both quantities start at 1.",
        "A kernel of width k adds (k − 1) times the incoming spacing to the field. Update spacing second.",
        """
        width = spacing = 1
        for kernel, stride in layers:
            width += (kernel - 1) * spacing
            spacing *= stride
        return [width, spacing]
        """,
        [([[3, 1], [2, 2], [3, 1]], [8, 2]), ([[2, 2], [2, 2]], [4, 4]), ([], [1, 1])]),
    "augmentation": task(
        "flip_boxes(boxes, width)",
        "Horizontally flip bounding boxes given as [left, top, right, bottom] with inclusive pixel indices. Preserve box order. Pixel indices run from 0 to width − 1.",
        "The old right edge maps to the new left edge. Top and bottom stay fixed.",
        "return [[width-1-r, t, width-1-l, b] for l,t,r,b in boxes]",
        [([[1, 3, 4, 5]], 8, [[3, 3, 6, 5]]),
         ([[0, 0, 0, 0], [0, 1, 5, 2]], 6, [[5, 0, 5, 0], [0, 1, 5, 2]]), ([], 16, [])]),
    "overlap": task(
        "iou(truth, prediction)",
        "For two flattened binary masks, return intersection divided by union. For this task define the score to be 1 if both masks are empty of positives.",
        "Count pixels where both masks are positive, then pixels where either is positive. True negatives never enlarge the union.",
        """
        shared = sum(a and b for a,b in zip(truth, prediction))
        union = sum(a or b for a,b in zip(truth, prediction))
        return shared / union if union else 1
        """,
        [([1, 1, 0, 0], [0, 1, 1, 0], 1/3), ([0, 0], [0, 0], 1),
         ([0, 1], [1, 0], 0)]),
    "time-windows": task(
        "windows(series, length, horizon)",
        "Return every [history, target] pair in chronological order. Each history has length observations. A horizon of one targets the next observation. Both settings are positive.",
        "For a window ending just before index end, the target is at end + horizon − 1.",
        """
        return [[series[end-length:end], series[end+horizon-1]]
                for end in range(length, len(series)-horizon+1)]
        """,
        [([1, 2, 3, 4], 2, 1, [[[1, 2], 3], [[2, 3], 4]]),
         ([0, 3, 7, 9], 2, 2, [[[0, 3], 9]]), ([1, 2], 2, 1, [])]),
    "seasonality": task(
        "seasonal(history, period, steps)",
        "Forecast a block from one fixed origin by repeating the last complete season. Return exactly steps predictions. The positive period fits in the history.",
        "Take history[-period:] once. Use modulo to wrap around for a horizon longer than the period.",
        """
        season = history[-period:]
        return [season[j % period] for j in range(steps)]
        """,
        [([9, 1, 2, 3], 3, 5, [1, 2, 3, 1, 2]), ([7], 1, 3, [7, 7, 7]),
         ([1, 2], 2, 0, [])]),
    "frequencies": task(
        "peak_frequency(power, sample_rate, n)",
        "A one-sided periodogram has at least two bins, beginning with DC at index zero. Return the frequency of the strongest non-DC bin in Hz. Take the lower index in a tie. n is the original sample count.",
        "Find the largest entry among indices 1 and higher. Bin spacing is sample_rate divided by n.",
        """
        peak = max(range(1, len(power)), key=power.__getitem__)
        return peak * sample_rate / n
        """,
        [([40, 1, 9, 3, 0], 100, 8, 25), ([0, 5, 5, 1], 6, 6, 1),
         ([12, 0, 4], 10, 5, 4)]),
    "rolling-origin": task(
        "eligible(label_times, origins)",
        "Each training example has a label availability time. For each forecast origin return the list of row indices whose labels are available by that time, preserving input order.",
        "Compare availability to each origin using ≤. The original rows may be out of order.",
        """
        return [[j for j,t in enumerate(label_times) if t <= origin]
                for origin in origins]
        """,
        [([4, 2, 7], [1, 2, 5], [[], [1], [0, 1]]),
         ([2, 2], [2], [[0, 1]]), ([1, 2, 3], [], [])]),
    "recurrent-state": task(
        "scan(inputs, memory, initial)",
        "Process the inputs sequentially with h = memory × h + input. Return the state after each update. Exclude the initial state.",
        "Append one new state per input. A negative memory coefficient can flip the sign on every step.",
        """
        states = []
        h = initial
        for x in inputs:
            h = memory * h + x
            states.append(h)
        return states
        """,
        [([1, 0, 2], 0.5, 0, [1, 0.5, 2.25]), ([1, 0], -1, 3, [-2, 2]), ([], 0.9, 1, [])]),
    "gated-memory": task(
        "gated(initial, gates, candidates)",
        "Return the final scalar memory. Each gate is the fraction of the previous state to keep. Use the rest of the weight on the current candidate.",
        "A gate of 1 copies the state and a gate of 0 replaces it completely. Iterate over paired values.",
        """
        state = initial
        for gate, candidate in zip(gates, candidates):
            state = gate*state + (1-gate)*candidate
        return state
        """,
        [(2, [1, 0], [5, 7], 7), (8, [0.5, 0.25], [0, 2], 2.5), (-1, [], [], -1)]),
    "tokenization": task(
        "merge(tokens, pair)",
        "Scan a token list from left to right. Replace each non-overlapping occurrence of the two strings in pair with their concatenation. Return the new list after this single pass.",
        "Advance by two only on a match. A newly merged token cannot participate in another merge in the same pass.",
        """
        result, j = [], 0
        while j < len(tokens):
            if tokens[j:j+2] == pair:
                result.append(''.join(pair))
                j += 2
            else:
                result.append(tokens[j])
                j += 1
        return result
        """,
        [(["a", "a", "a"], ["a", "a"], ["aa", "a"]),
         (["a", "b", "a", "b"], ["a", "b"], ["ab", "ab"]), ([], ["x", "y"], [])]),
    "embeddings": task(
        "embed(ids, token_table, positions)",
        "Look up each token ID and add its position embedding component by component. Return one vector per token. All vectors have the same width.",
        "Use the sequence index to select a positional vector and the token ID to select a token vector.",
        """
        return [[v + p for v,p in zip(token_table[t], positions[j])]
                for j,t in enumerate(ids)]
        """,
        [([1, 1], [[0, 0], [2, 3]], [[0, 0], [1, -1]], [[2, 3], [3, 2]]),
         ([1, 0], [[2], [3]], [[1], [0]], [[4], [2]]), ([], [[1]], [], [])]),
    "attention": task(
        "attend(query, keys, values)",
        "Compute single-query scaled dot-product attention. Keys have the same positive width as the query. Each corresponding value is a scalar. Return their softmax-weighted average.",
        "Divide scores by the square root of the key width. Subtract the largest score before exponentiating, then normalize.",
        """
        from math import exp, sqrt
        scores = [sum(a*b for a,b in zip(query,k)) / sqrt(len(query)) for k in keys]
        top = max(scores)
        weights = [exp(s-top) for s in scores]
        return sum(w*v for w,v in zip(weights,values)) / sum(weights)
        """,
        [([0], [[1], [5]], [2, 8], 5),
         ([1, 1], [[1, 1], [0, 0]], [1, 0], 0.8044296825),
         ([1], [[1000], [1001]], [0, 1], 0.73105857863)]),
    "causal-mask": task(
        "masked_average(values)",
        "All visible logits are equal. With a causal mask, return the attention output at every position. Each token can see itself and all earlier tokens.",
        "Equal logits give equal weights. Use a running sum to avoid recomputing every prefix.",
        """
        total, result = 0, []
        for n, value in enumerate(values, 1):
            total += value
            result.append(total / n)
        return result
        """,
        [([4, 2, 9], [4, 3, 5]), ([1, 1, 1, 100], [1, 1, 1, 25.75]), ([], [])]),
    "multihead": task(
        "budget(batch, heads, length, width)",
        "For positive inputs return [head width, bytes in one dense float32 attention score tensor]. Return None if model width cannot be divided equally among heads.",
        "Each batch element and head needs a length × length matrix. Each float32 value uses four bytes.",
        """
        if width % heads:
            return None
        return [width // heads, 4 * batch * heads * length**2]
        """,
        [(2, 4, 8, 32, [8, 2048]), (1, 3, 5, 32, None), (1, 8, 128, 512, [64, 524288])]),
    "language-loss": task(
        "perplexity(probabilities)",
        "Compute perplexity from the model probabilities of the observed tokens. Inputs are positive and the list is nonempty. Work in log space.",
        "Take the mean negative natural log, then exponentiate once. Avoid multiplying many probabilities together.",
        """
        from math import exp, log
        return exp(-sum(log(p) for p in probabilities) / len(probabilities))
        """,
        [([1, 0.25], 2), ([0.5, 0.5, 0.5], 2), ([0.5, 0.125], 4), ([1e-90] * 5, 1e90)]),
}
