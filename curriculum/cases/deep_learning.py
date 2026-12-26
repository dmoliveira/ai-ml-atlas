from . import case

CASES = [
    case(
        "gradient-clipping", "Which way does a clipped gradient point?", "Gradient clipping by norm",
        "Trace a two-parameter update. Compare global norm clipping with clamping individual coordinates and check the direction of each step.",
        ["backprop", "momentum"],
        "A training loop promises to keep the gradient norm at most 2. Why does the log show 2.83 after clipping?",
        "The two gradients in a small recurrent network happen to be 3 and 4. A teammate clips each coordinate to the interval from −2 to 2. Another teammate treats the two numbers as one vector and shrinks its length. Both patches use the same threshold. The optimizer takes a plain gradient step with learning rate 0.1.",
        "Draw the square that bounds each coordinate. Now draw a circle of radius 2 centered at the origin. The corner of the square sits outside the circle. Clipping the norm multiplies both components by one factor so the result lies on the original ray. To check direction without a plot, compare the second component divided by the first.",
        "g′ = g × min(1, limit / ‖g‖₂)   for a nonzero gradient",
        """from math import hypot

g = (3.0, 4.0)
limit = 2.0

def clip_norm(vector, bound):
    norm = hypot(*vector)
    factor = bound / norm if norm > bound else 1.0
    return tuple(x * factor for x in vector)

clamped = tuple(max(-limit, min(x, limit)) for x in g)
scaled = clip_norm(g, limit)
rows = [("Original", hypot(*g)), ("By coordinate", hypot(*clamped)),
        ("By norm", hypot(*scaled))]""",
        "Gradient length (L2)", [("Original", 5), ("By coordinate", 2.8284271247), ("By norm", 2)],
        "The coordinate rule gives (2, 2), with slope 1 and length √8. The norm rule multiplies by 2/5 and gives (1.2, 1.6), preserving the slope 4/3. The actual parameter changes for plain gradient descent are (−0.2, −0.2) and (−0.12, −0.16). Only the latter step has length 0.2.",
        "If the goal is to preserve direction while limiting the gradient length, compute the norm across the full set of gradients. Log both the norm before clipping and the fraction of steps that needed clipping. A threshold that fires on every batch deserves investigation.",
        "Momentum and adaptive optimizers can change the eventual step direction and magnitude. A bound on the raw gradient alone gives no such guarantee for their updates. With mixed precision, unscale gradients before measuring their size.",
        "Set limit to 4. Predict the new coordinates and explain why one of the two rules will do nothing. Then test g = (0, 0).",
        "Both original components already lie in the allowed interval, so the clamped vector still has length 5. Norm clipping gives (2.4, 3.2) with length 4. The zero vector stays zero because the branch avoids dividing by its norm.",
        ("Pascanu, Mikolov and Bengio · On the difficulty of training recurrent neural networks", "https://arxiv.org/abs/1211.5063"),
    ),
    case(
        "shift-invariance", "A one-pixel shift changes the whole feature map", "Aliasing in strided sampling",
        "Shift a striped image by one pixel and measure the change after downsampling. See when a two-pixel average helps and what detail it discards.",
        ["stride-padding", "frequencies"],
        "A camera moves by one pixel. A row of alternating stripes now produces the opposite output at every sampled location. Can a small filter help?",
        "Use one horizontal scan line as a miniature image. The dark pixels have value 0 and the bright ones have value 1. A stride of two keeps the even locations. Wrap the last pixel around to the start when shifting, so border padding cannot explain the difference. A fixed detector reads the output at the same four positions after either input.",
        "Compare the original and shifted rows after two different operations. First take every second value. Then try a two-point box filter followed by the same sampling. The average absolute difference measures sensitivity at those fixed output coordinates. It does not reward preservation of useful detail.",
        "filtered[i] = (x[2i] + x[2i + 1]) / 2",
        """from statistics import mean

signal = [0, 1] * 4
shifted = signal[-1:] + signal[:-1]

def sample(x):
    return x[::2]

def blur_sample(x):
    return [(a + b) / 2 for a, b in zip(x[::2], x[1::2])]

def change(transform):
    a, b = transform(signal), transform(shifted)
    return mean(abs(u - v) for u, v in zip(a, b))

rows = [("Stride 2", change(sample)),
        ("Average then stride", change(blur_sample))]""",
        "Mean absolute change", [("Stride 2", 1), ("Average then stride", 0)],
        "Direct sampling turns the stripes into four zeros. The shifted input becomes four ones. The two observations appear to be different constant images. Averaging pairs produces four halves in both cases. It removes this particular high-frequency pattern entirely, including the evidence that there were stripes.",
        "Before changing a vision model, measure task accuracy together with sensitivity to small translations. If distinguishing striped from solid objects matters, compare a higher-resolution representation. A feature extractor that always outputs a constant would also score zero change.",
        "This is a circular one-dimensional example. A short box filter does not remove every frequency that can alias. In localization tasks the output should often move with the input, so comparing fixed output positions may penalize exactly the motion you want.",
        "Change the signal to [0, 0, 1, 1] * 2. Predict both rows. Does the average guarantee invariance?",
        "The directly sampled outputs alternate between 0 and 1 with opposite phases. The difference stays 1. After averaging, one output alternates while the other is all 0.5. The mean change is 0.5, so the filter helps without making the two outputs identical.",
        ("Zhang · Making convolutional networks shift-invariant again", "https://arxiv.org/abs/1904.11486"),
    ),
    case(
        "multi-step-forecasting", "The forecast that knows too much", "Multi-step forecast evaluation",
        "Score a four-day plan and a daily forecast on the same dates. Track how much of a falling error comes from access to newer measurements.",
        ["rolling-origin", "seasonality"],
        "A team reports an error of two units per day. Its four-day inventory plan misses by five. Can both numbers be right?",
        "A lab orders parts at the end of day three. Demand has been 10, 12 and 14. The order must cover days four through seven, with no revisions. The evaluation notebook instead predicts each day from the last observed day, then incorporates the actual demand before predicting again. Both approaches use a persistence model that repeats its last measurement.",
        "Write the time of each decision above its prediction. A fixed-origin plan repeats 14 for all four days. A rolling one-step forecast can use each new observation as it arrives. A third model projects the last observed daily increase, using only the first three days. Compare mean absolute error on the same four targets.",
        "MAE = sum of absolute errors across the four target days / 4",
        """from statistics import mean

history = [10, 12, 14]
future = [16, 18, 20, 22]
last = history[-1]
slope = last - history[-2]

def mae(predictions):
    assert len(predictions) == len(future)
    return mean(abs(y - p) for y, p in zip(future, predictions))

plan = [last] * len(future)
daily = [last] + future[:-1]
drift = [last + h * slope for h in range(1, len(future) + 1)]
rows = [("Fixed persistence", mae(plan)), ("Daily persistence", mae(daily)),
        ("Fixed drift", mae(drift))]""",
        "Mean absolute error (parts)", [("Fixed persistence", 5), ("Daily persistence", 2), ("Fixed drift", 0)],
        "The fixed plan misses by 2, 4, 6 and 8. The daily forecast misses by 2 on each date because it receives three measurements the planner cannot use. The drift forecast happens to extrapolate this short straight line exactly. It is the only competing forecast here that could have been submitted with the original order.",
        "Compare fixed persistence and fixed drift for the purchasing decision. For a delivery service that revises its order daily, test both as daily forecasts. In a longer series, repeat the exercise at many historical origins and report error by horizon.",
        "This example selects a perfectly linear stretch. Even a small change in trend can undo the apparent advantage. The absolute error of each daily prediction also differs from the cost of running out of inventory over the entire order period.",
        "Change future to [16, 18, 30, 32]. Which predictions should remain identical, and how much error does the jump add?",
        "Both fixed forecasts stay identical because neither sees the jump when planning. Their new errors average 10 and 5. The daily predictions become 14, 16, 18 and 30. Their average error rises to 4.5. The last daily prediction benefits from seeing 30.",
        ("Hyndman and Athanasopoulos · Time series cross-validation", "https://otexts.com/fpp3/tscv.html"),
    ),
    case(
        "kv-cache-memory", "Will a longer context fit in memory?", "Transformer KV cache memory",
        "Calculate the memory used by attention keys and values. Compare multi-head, grouped-query and multi-query attention at the same sequence length.",
        ["multihead", "causal-mask"],
        "A decoder has 32 query heads and 32 layers. With 3 GiB reserved for cached keys and values, can it serve four 4,096-token sequences?",
        "During autoregressive decoding, a transformer can keep past keys and values so each new token can attend to earlier ones without rebuilding those projections. Every cached token occupies space in each layer. Here each key or value head has 128 elements stored at two bytes each. Start with a batch of one and count payload bytes only.",
        "In ordinary multi-head attention each query head has a corresponding key and value head. Grouped-query attention lets several queries share each pair. Multi-query attention shares a single pair. Keep 32 query heads in all three designs. Count the stored key/value heads separately from the queries, and divide bytes by 2²⁰ for mebibytes.",
        "bytes = 2 × layers × batch × tokens × KV heads × head width × bytes per element",
        """batch = 1
tokens = 4096
layers = 32
width = 128
element_bytes = 2

def cache_mib(kv_heads):
    elements = 2 * layers * batch * tokens * kv_heads * width
    return elements * element_bytes / (2 ** 20)

rows = [("32 KV heads", cache_mib(32)), ("8 KV heads", cache_mib(8)),
        ("1 KV head", cache_mib(1))]""",
        "Cache payload (MiB)", [("32 KV heads", 2048), ("8 KV heads", 512), ("1 KV head", 64)],
        "One sequence with 32 KV heads uses 2,048 MiB. Each token adds 512 KiB across all layers. Eight KV heads cut both figures to a quarter. With four sequences, payloads become 8,192, 2,048 and 256 MiB. The latter two fit the 3,072 MiB cache budget on paper.",
        "Read the architecture configuration before reserving capacity. Include generated tokens in the expected peak length. Benchmark the candidate checkpoint at the intended concurrency and measure its peak allocation. Sharing KV heads is an architectural choice that can affect quality.",
        "The formula assumes dense, equally long, unshared sequences with full attention at every layer. It excludes model weights, activations, temporary buffers, page rounding and cache metadata. A sliding window or shared prefix changes the number of stored tokens.",
        "Set batch to 4 and tokens to 6144, including the generated continuation. Which design now lands exactly on the cache budget? Would you promise that capacity?",
        "The three payloads are 12,288, 3,072 and 384 MiB. Eight KV heads consume every budgeted byte before any allocation overhead. Reserve headroom or reduce concurrency and measure actual memory before promising service capacity.",
        ("Ainslie et al. · Training generalized multi-query transformer models", "https://arxiv.org/abs/2305.13245"),
    ),
]
