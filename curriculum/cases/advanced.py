from . import case

CASES = [
    case(
        "reciprocal-rank-fusion", "When two search engines agree on second place", "Reciprocal rank fusion",
        "Fuse a keyword list and a vector search list without mixing their raw scores. Test how the rank constant and candidate depth change the winner.",
        ["ranking", "tf-idf"],
        "A student searches for a lab manual. The keyword and vector indexes return different top hits. Why might the document ranked second by both appear first?",
        "A keyword search returns A, B, C. The embedding search returns D, B, E. One engine scores documents by lexical evidence and the other by vector similarity. Their scales have no common unit. A team wants a simple fusion rule it can test before paying for a learned reranker.",
        "Reciprocal rank fusion gives each retrieved document a contribution based on its one-based rank in each list. A missing document earns zero from that list. Sum contributions with equal weight, then order by decreasing score. The positive constant k reduces the advantage of an early rank. For readability the chart multiplies each sum by 1,000.",
        "RRF(d) = sum of 1 / (k + rank of d) over lists containing d",
        """from collections import defaultdict

keyword = ["A", "B", "C"]
vector = ["D", "B", "E"]
k = 60
depth = 3
scores = defaultdict(float)

for ranking in [keyword, vector]:
    for rank, doc in enumerate(ranking[:depth], start=1):
        scores[doc] += 1 / (k + rank)

order = sorted(scores, key=lambda d: (-scores[d], d))
rows = [(doc, 1000 * scores[doc]) for doc in order]""",
        "Fusion score × 1,000", [("B", 32.2580645161), ("A", 16.393442623), ("D", 16.393442623), ("C", 15.873015873), ("E", 15.873015873)],
        "B gets 2/62, which beats the 1/61 earned by each solo winner. A and D tie, as do C and E. Sorting document IDs makes ties reproducible. No relevance judgments entered the calculation, so agreement alone cannot tell us whether the lab manual was found.",
        "Judge a sample of queries, including exact part numbers and paraphrases. Compare both original lists and the fused list at the same final cutoff. Track candidate depth and compute time separately. Deduplicate shared document IDs before counting independent evidence.",
        "A near-duplicate search engine can effectively give one signal more weight. Fusion also cannot recover a document missing from both candidate pools. An item below the cutoff receives the same zero as an item the engine could never retrieve.",
        "Change depth to 1. Then restore depth to 3 and try the mathematical boundary k = 0. Who ties in each run?",
        "At depth 1 only A and D survive and each gets 1/61. With full depth and k = 0, A and D each score 1 and B gets two halves. All three tie. Implementations may restrict the allowed rank constant, so this last run is a thought experiment about the formula.",
        ("Elastic · Reciprocal rank fusion", "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion"),
    ),
    case(
        "classifier-free-guidance", "What a guidance slider does to a denoising step", "Classifier-free guidance",
        "Combine conditional and unconditional noise predictions in one dimension. Reconstruct a clean value and see when guidance starts to extrapolate.",
        ["reverse-noise", "forward-noise"],
        "A diffusion demo labels a slider “guidance”. At twice the default scale the estimated clean value lies beyond both model estimates. Is that an arithmetic bug?",
        "Consider one scalar at a single diffusion timestep. Its noisy value is 1. The model predicts noise of 0.5 with an empty condition and −0.5 with a text condition. The cumulative signal coefficient ᾱ is 0.64, so the clean signal enters with weight 0.8 and noise enters with weight 0.6.",
        "Start from the unconditional prediction and take a fraction s of the difference toward the conditional prediction. Then solve the forward noising equation for the clean value. In this convention s = 1 uses the conditional prediction alone. In the paper’s expression (1 + w) times the conditional estimate minus w times the unconditional estimate, s equals 1 + w.",
        "ε̂ = εᵤ + s(ε꜀ − εᵤ)   ·   x̂₀ = (xₜ − √(1 − ᾱ) ε̂) / √ᾱ",
        """from math import sqrt

x_t = 1.0
alpha_bar = 0.64
empty = 0.5
conditioned = -0.5

def estimate(scale):
    noise = empty + scale * (conditioned - empty)
    return (x_t - sqrt(1 - alpha_bar) * noise) / sqrt(alpha_bar)

rows = [(f"Scale {s}", estimate(s)) for s in (0, 0.5, 1, 2)]""",
        "Estimated clean value", [("Scale 0", 0.875), ("Scale 0.5", 1.25), ("Scale 1", 1.625), ("Scale 2", 2.375)],
        "Scales 0 and 1 produce clean estimates 0.875 and 1.625. Halfway between them the noise predictions cancel, giving 1.25. At scale 2 the estimated noise is −1.5. Substituting it into the reconstruction gives 2.375. The final point is as far beyond the conditional estimate as that estimate is from the unconditional one.",
        "Record the precise scale convention in an experiment log. To investigate prompt adherence, hold the initial noise and sampler fixed when pairing runs. Repeat across seeds and judge both fidelity to the prompt and variety across outputs.",
        "This is a clean estimate at one step of an epsilon-prediction model. A sampler still has to choose the next state. Thresholding, a different prediction target and subsequent model calls can all change the final output. This scalar example measures no perceptual quality.",
        "Make conditioned equal to empty. Before running, explain what remains of the scale term. What if the two numbers differ only slightly?",
        "Every scale gives 0.875 because the difference is zero. With a small nonzero difference, each additional unit of scale moves the clean estimate by −0.75 times that difference at this timestep. Large scales can amplify even a small discrepancy.",
        ("Ho and Salimans · Classifier-free diffusion guidance", "https://arxiv.org/abs/2207.12598"),
    ),
    case(
        "off-policy-evaluation", "Can yesterday’s recommendations evaluate a new rule?", "Off-policy evaluation with IPS",
        "Estimate the value of a recommendation policy from logged actions. Compare a naive match rate with inverse propensity weighting and test overlap.",
        ["exploration", "conditional-probability"],
        "Three of the four students shown tutorial A completed it. Should we predict a 75% completion rate if everyone is shown A?",
        "A randomized service offered tutorial A or B to eight learners. Four arrived after a prerequisite lesson. In that group A was drawn with probability 0.75, and all three learners who saw it completed it. In the other group the probability was 0.25, and the one learner shown A did not finish. The target policy always shows A.",
        "Matching only the four A rows puts three quarters of the weight on the first group. Inverse propensity scoring (IPS) instead divides each matched reward by the probability that the logging system chose A for that learner. Rows where B was shown contribute zero but still count in the total number of decisions. Under randomized assignment with positive probabilities this corrects selection in expectation.",
        "estimated value = (1/n) × sum of 1[action = A] × reward / P(A | context)",
        """# Each row is (logged action, completion, probability of A).
logs = [("A", 1, .75)] * 3 + [("B", 0, .75)]
logs += [("A", 0, .25)] + [("B", 1, .25)] * 3

def evaluate(records):
    if any(not 0 < p <= 1 for _, _, p in records):
        raise ValueError("The target needs positive support for A")
    matches = [(r, p) for a, r, p in records if a == "A"]
    matched = sum(r for r, p in matches) / len(matches)
    ips = sum(r / p for r, p in matches) / len(records)
    return [("Matched rows", 100 * matched), ("IPS", 100 * ips)]

rows = evaluate(logs)""",
        "Estimated completions (%)", [("Matched rows", 75), ("IPS", 50)],
        "Each of the three first-group successes contributes 1/0.75 = 4/3. The second group’s match represents four learners but has a reward of zero. The weighted sum is 4 and the denominator is 8. The estimate is 50%. This single log cannot reveal the unobserved outcomes for learners who saw B.",
        "Inspect the logging probabilities, verify support for each action the target would choose and report uncertainty. The rare match can move the estimate dramatically. Use randomized evaluation before a broad change when feasible, and measure learning as well as completion.",
        "IPS can be noisy and its finite-sample estimate need not stay below 100%. These rows describe one decision per learner. Following a new policy for a whole trajectory changes the distribution of future states and requires additional reasoning.",
        "Change the only A reward at probability 0.25 from 0 to 1. What happens to both estimates? Then replace that entire group with four B rows at probability of A equal to zero.",
        "One more completion raises the matched rate by 25 points and IPS by 50 points. Both reach 100%. With no possibility of observing A in the second group, the estimator raises an error. Even infinitely many logs from that design would leave this group’s outcome under A unidentified without extra assumptions.",
        ("Dudík, Langford and Li · Doubly robust policy evaluation and learning", "https://arxiv.org/abs/1103.4601"),
    ),
    case(
        "batching-tail-latency", "A faster batch misses its response deadline", "Batching and tail latency",
        "Simulate an inference queue with eight requests. Measure completion time and p95 response latency as the batch size and arrival interval change.",
        ["release", "slice-audit"],
        "Batching finishes eight predictions four milliseconds earlier, yet a user waits longer. Can the server meet an 11 ms p95 target?",
        "One worker handles requests in arrival order. A single example takes 3 ms, while four together take 6 ms. Eight requests arrive 2 ms apart, beginning at time zero. A batch cannot start until the last member arrives and the worker is free. Every member receives its answer at the same completion time.",
        "Write a timeline. For each batch, take the later of the worker’s free time and the last arrival. Add service time, then subtract each request’s own arrival to get its latency. Keep the final finish time separate. Here the nearest-rank 95th percentile is observation ceil(0.95 × 8) in sorted order, so it equals the sample maximum.",
        "finish = max(previous finish, last arrival in batch) + service time",
        """from math import ceil

gap = 2
arrivals = [gap * i for i in range(8)]

def simulate(size, service):
    assert len(arrivals) % size == 0
    free = 0
    latencies = []
    for i in range(0, len(arrivals), size):
        group = arrivals[i:i + size]
        free = max(free, group[-1]) + service
        latencies.extend(free - t for t in group)
    rank = ceil(0.95 * len(latencies))
    return free, sorted(latencies)[rank - 1]

one, p1 = simulate(1, 3)
four, p4 = simulate(4, 6)
rows = [("Single finish", one), ("Batch finish", four),
        ("Single p95", p1), ("Batch p95", p4)]""",
        "Time (ms)", [("Single finish", 24), ("Batch finish", 20), ("Single p95", 10), ("Batch p95", 12)],
        "Single responses finish at 3, 6, …, 24 ms and wait times including service rise from 3 to 10 ms. The batches finish at 12 and 20 ms. In each batch the four latencies are 12, 10, 8 and 6 ms. The earliest arrival pays the full cost of filling a batch. Only the single-request policy meets this trace’s p95 target.",
        "For an interactive service, test a maximum wait before dispatching a partial batch. Measure the service time for each partial size. Replay realistic arrival bursts and record latency from the client’s perspective, including any queue before this worker.",
        "Eight samples illustrate the arithmetic of an order statistic. They cannot establish a production tail. This trace has no network delay, failures, memory contention or partial final batch. The two finish times also include different amounts of worker idle time.",
        "Set the arrival gap to 1 ms. Predict which policy now has the lower p95. Does either meet the same target?",
        "Single requests finish at 24 ms with p95 of 17 ms. The first batch finishes at 9 ms. The second group is ready at 7 ms but must wait for the first batch, so it finishes at 15 ms. Its first arrival was at 4 ms, making the largest latency 11 ms. The batch policy now meets the target exactly.",
        ("Dean and Barroso · The tail at scale", "https://research.google/pubs/the-tail-at-scale/"),
    ),
]
