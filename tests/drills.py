"""Recompute numerical answers using the actual information shown to students.

Each rule receives numbers extracted in reading order from the question, never
the stored answer, explanation or generator parameters. Update rules if a
question's units or presentation change.
"""
from itertools import permutations
from math import dist, exp, fsum, isclose, log
from pathlib import Path
import re
from statistics import mean, median, pvariance
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curriculum import chapters


def average(*numbers):
    return mean(numbers)


def count_bin(*numbers):
    *samples, left, right = numbers
    return sum(left <= x < right for x in samples)


def matmul(m, n, k, d):
    assert n == k
    return m * d


def derivative(center, x):
    # Central differences are exact on this quadratic.
    def f(t):
        return (t - center) ** 2
    return (f(x + 1) - f(x - 1)) / 2


def nearby(radius, low, high, center, include):
    assert include == center
    return sum(abs(p - center) <= radius for p in range(int(low), int(high) + 1))


solve = {
    "first-model": average,
    "python-loops": lambda watts: watts / 1000,
    "rows-and-labels": lambda rows, cols: rows * cols - rows,
    "missing-data": lambda *xs: median(xs),
    "histograms": count_bin,
    "baseline-error": lambda *errors: mean(map(abs, errors)),
    "dot-product": lambda a, b, c, d: a * c + b * d,
    "matrix-maps": matmul,
    "conditional-probability": lambda total, hits, rest: 100 * hits / (hits + rest),
    "spread": lambda *xs: pvariance(xs),
    "derivatives": derivative,
    "gradient-descent": lambda w, gradient, rate: w - rate * gradient,
    "honest-splits": lambda devices, clips, val, test: (devices - val - test) * clips,
    "pipeline": lambda a, b, x: x - mean([a, b]),
    "confusion": lambda caught, actual, false: 100 * caught / actual,
    "thresholds": lambda a, b, fn, fp: a * fn + b * fp,
    "cross-validation": average,
    "calibration": lambda label, p: (label - p) ** 2,
    "state-space": lambda cells, batteries: cells * 2 * batteries,
    "breadth-first": lambda depth: 2 ** depth,
    "uniform-cost": lambda direct, a, b: min(direct, a + b),
    "a-star": lambda x, y, a, b, g: abs(x - a) + abs(y - b) + g,
    "constraints": lambda n: sum(1 for _ in permutations(range(int(n)), 2)),
    "minimax": lambda a, b, c, d: max(min(a, b), min(c, d)),
    "residuals": lambda b, w, x, y: y - (b + w * x),
    "least-squares": lambda xy, xx: xy / xx,
    "loss-functions": lambda *es: mean(e ** 2 for e in es),
    "polynomials": lambda b, w, x: b + x * (x + w),
    "regularization": lambda xy, xx, penalty: xy / (xx + penalty),
    "logistic": lambda a, b: 100 * a / (a + b),
    "neighbors": lambda a, b: dist((0, 0), (a, b)) ** 2,
    "scaling": lambda a, b, s, t: dist((0, 0), (a / s, b / t)) ** 2,
    "naive-bayes": lambda n, size, alpha, count: (count + alpha) / (n + size * alpha),
    "margin": lambda y, score: max(0, 1 - y * score),
    "kernels": lambda gamma, distance: -gamma * distance ** 2,
    "macro-micro": average,
    "tree-splits": lambda a, b: 1 - (a ** 2 + b ** 2) / (a + b) ** 2,
    "tree-depth": lambda loss, alpha, leaves: loss + alpha * leaves,
    "forests": average,
    "boosting": lambda score, increment, eta: score + eta * increment,
    "xgb-leaves": lambda g, h, penalty: -g / (h + penalty),
    "permutation": lambda base, *scores: mean(scores) - base,
    "k-means": average,
    "density": nearby,
    "silhouette": lambda a, b: (b - a) / max(a, b),
    "principal-components": lambda x, y: dist((x, y), (x, 0)) ** 2,
    "svd": lambda first, *remaining: fsum(x * x for x in remaining),
    "mixtures": lambda a, b: a / (a + b),
    "neuron": lambda x, w, b: max(0, w * x + b),
    "network-shapes": lambda d, n: (d + 1) * n,
    "backprop": lambda x, w, y: (((w + 1) * x - y) ** 2 - ((w - 1) * x - y) ** 2) / 2,
    "minibatches": lambda m, a, n, b: mean([a] * int(m) + [b] * int(n)),
    "momentum": lambda beta, old, g: g + beta * (old - g),
    "dropout": lambda x, keep: x / keep,
    "pixel-tensors": lambda n, w, h: n * w * h * 3,
    "convolution": lambda a, b, c, x, y, z: a * x + b * y + c * z,
    "stride-padding": lambda w, k, s, p, d: len(range(0, int(w + 2*p - d*(k-1)), int(s))),
    "pooling": lambda span, step: span + 2 * step,
    "augmentation": lambda width, index: list(reversed(range(int(width))))[int(index)],
    "overlap": lambda a, b, intersection: intersection / (a + b - intersection),
    "time-windows": lambda n, history, horizon: sum(i + history + horizon <= n for i in range(int(n))),
    "seasonality": lambda period, index: index - period,
    "frequencies": lambda n, hz, k: k / (n / hz),
    "rolling-origin": lambda start, n: n - start,
    "recurrent-state": lambda h, decay: decay * (decay * h),
    "gated-memory": lambda old, candidate, z: candidate + z * (old - candidate),
    "tokenization": lambda n, pairs: n - 2 * pairs + pairs,
    "embeddings": lambda size, width: size * width,
    "attention": lambda a, b, x, y: a * x + b * y,
    "causal-mask": lambda n: sum(range(1, int(n) + 1)),
    "multihead": lambda heads, n: heads * n * n,
    "language-loss": lambda a, b: exp(-log(a / b)),
    "tf-idf": lambda df, size, idf, count: (1 + log((1 + size) / (1 + df))) * count,
    "cosine": lambda dot, a, b: dot / (a * b),
    "flat-index": lambda dot: 1 + 1 - 2 * dot,
    "approximate-search": lambda k, overlap: overlap / k,
    "ranking": lambda rank: 1 / rank,
    "rag": lambda budget, overhead, answer, size: (budget - overhead - answer) // size,
    "temperature": lambda a, b, start, end: exp(log(a / b) * start / end),
    "nucleus": lambda *xs: next(i for i in range(1, len(xs)) if fsum(xs[:i]) >= xs[-1]),
    "latent-variables": lambda mu, sigma, epsilon: mu + sigma * epsilon,
    "adversarial": lambda n, hits: 100 * hits / n,
    "forward-noise": lambda retained, variance: (1 - retained) * variance,
    "reverse-noise": lambda a, b, x, eps: (x - b * eps) / a,
    "mdp": lambda reward, prob: prob * reward,
    "discounted-return": lambda a, b, gamma: a + gamma * (0 + gamma * b),
    "bellman": lambda stop, move, future, gamma: max(stop, move + gamma * future),
    "td": lambda v, r, future, gamma: r + gamma * future - v,
    "q-learning": lambda q, target, alpha: (1 - alpha) * q + alpha * target,
    "exploration": lambda epsilon, n: 1 - epsilon * (n - 1) / n,
    "reproduction": lambda models, folds, seeds: models * seeds * folds,
    "data-contracts": lambda n, failed: 100 * failed / n,
    "slice-audit": lambda a, b: abs(a - b),
    "causal": average,
    "distribution-shift": lambda a, b, x, y: (abs(a - x) + abs(b - y)) / 2,
    "release": lambda p, n: next(rank for rank in range(1, int(n) + 1) if rank * 100 >= p * n),
}


def verify():
    count, errors, covered = 0, [], set()
    for unit in chapters():
        for lesson in unit["lessons"]:
            slug = lesson["slug"]
            covered.add(slug)
            for prompt, stored, reason in lesson["drills"]:
                normalized = prompt.replace("−", "-").replace("L2", "L₂").replace("size-", "size ")
                values = list(map(float, re.findall(r'[-+]?\d+(?:\.\d+)?', normalized)))
                try:
                    result = solve[slug](*values)
                    if not isclose(stored, result, abs_tol=1e-9):
                        raise ValueError(f"stored {stored}, computed {result}")
                    count += 1
                except Exception as error:
                    errors.append(f"{slug} | {prompt} | {values} | {error}")
    assert not errors, "\n" + "\n".join(errors)
    assert set(solve) == covered
    print(f"Recalculated {count} numerical answers from the displayed prompts.")


if __name__ == "__main__":
    verify()
