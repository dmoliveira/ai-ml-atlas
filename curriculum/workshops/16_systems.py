from . import workshop


WORKSHOPS = {
    "reproduction": workshop(
        "SciPy", "Test paired disagreements on the same evaluation cases",
        (
            "Two fault classifiers make predictions on the same 100 examples. The new model gets 90 right and the old one gets 83 right. The difference is seven percentage points. To assess the evidence, ask how often one model is right when the other is wrong.",
            "Consider three possible patterns of disagreement with those same totals. Count new-only wins and old-only wins. Under a null hypothesis of equal success rates, each independent disagreement has probability one half of favoring either model.",
            "Use binomtest for a two-sided exact test on the disagreements. This is the exact version of McNemar’s test for paired binary outcomes. The cases where both models agree on correctness contribute to the accuracies but drop out of this test.",
        ),
        ("New wins / old wins", "Disagreements", "Two-sided p-value"),
        [("7 / 0", 7, 0.0156), ("8 / 1", 9, 0.0391), ("10 / 3", 13, 0.0923)],
        (
            "Which disagreement pattern fails a prespecified 0.05 significance test despite the same accuracy gain?",
            "Subtract the old wins from the new wins in each row. Then compare how unusual that difference is under a fair coin model for the disagreements.",
            "10 / 3",
            "The 13 discordant cases split ten to three. Under the null the probability of ten or more wins, or three or fewer wins, is about 0.0923. This exceeds 0.05.",
            "In the seven-to-zero case all seven disagreements favor the same model. The probability of such an extreme split in either direction is 2/2⁷ = 0.015625. The two reported accuracies alone cannot tell you which pattern occurred.",
        ),
        (
            "For the eight-to-one pattern, reconstruct the number of cases both models get right and both get wrong.",
            "The old model gets 83 right, including one old-only win. Both models get 82 right. Nine cases are disagreements, leaving nine cases both miss. Save predictions with case IDs so that a reviewer can reconstruct this entire table.",
        ),
        """from scipy.stats import binomtest

rows = []
for wins, losses in [(7, 0), (8, 1), (10, 3)]:
    disagreements = wins + losses
    test = binomtest(wins, disagreements, p=0.5, alternative="two-sided")
    rows.append((f"{wins} / {losses}", disagreements, test.pvalue))""",
    ),
    "data-contracts": workshop(
        "pandas", "Enforce arrival time and freshness in a feature join",
        (
            "A monitoring model makes decisions at seconds 2, 4, 5 and 9. New sensor readings arrive at seconds 1, 5 and 8. A feature must be available by the decision time and at most two seconds old. A reading arriving exactly at the decision time is eligible.",
            "Use merge_asof with both tables sorted by time. A backward join chooses the most recent available record. A forward join can choose a later record. A tolerance limits the time difference and leaves a missing value if no candidate qualifies.",
            "Count matches that use a future arrival and rows with no match. Compute each matched row’s age as the decision time minus the arrival time. A feature contract can require an explicit missing value when the last available measurement has expired.",
        ),
        ("Join rule", "Future matches", "Missing features"),
        [("Forward", 2, 1), ("Backward", 0, 0), ("Backward, ≤ 2 s", 0, 1)],
        (
            "Which rule satisfies both the availability and freshness requirements?",
            "At second four the most recent arrival was at second one. The next arrival is one second in the future.",
            "Backward, ≤ 2 s",
            "The valid arrival times are one, missing, five and eight. At second four the available reading is three seconds old, so the tolerance rejects it. The exact match at second five is allowed.",
            "The unrestricted backward join fills every row, including the stale reading. The forward join uses future records for seconds two and four and cannot fill second nine. A complete feature column can hide an invalid join.",
        ),
        (
            "Set allow_exact_matches=False on the bounded backward join. How many rows become missing?",
            "There are now two missing rows. At second five the simultaneous arrival is excluded, leaving the reading at one, which is four seconds old. Make the ordering of simultaneous events explicit in the data contract.",
        ),
        """import pandas as pd

decisions = pd.DataFrame({"decision": [2, 4, 5, 9]})
readings = pd.DataFrame({"arrival": [1, 5, 8], "load": [0.2, 0.4, 0.6]})
rows = []
for name, direction, tolerance in [
    ("Forward", "forward", None), ("Backward", "backward", None),
    ("Backward, ≤ 2 s", "backward", 2),
]:
    joined = pd.merge_asof(decisions, readings, left_on="decision", right_on="arrival",
                           direction=direction, tolerance=tolerance)
    age = joined.decision - joined.arrival
    future = (age < 0).sum()
    rows.append((name, future, joined.load.isna().sum()))""",
    ),
    "slice-audit": workshop(
        "scikit-learn", "Tune a threshold against the lowest group recall",
        (
            "Two families of equipment each contribute four known faults and four healthy examples. The detector assigns a score to each example. A score at or above the chosen threshold triggers inspection.",
            "For every threshold, use recall_score separately on each family. Report the lower recall and the total number of false alarms across both groups. The maintenance team requires at least half of the known faults to be detected in each family.",
            "The examples are ordered with the four faults first in each group. Count true positives out of four for each family. A threshold that gives adequate recall on the combined data can still miss the target for one family.",
        ),
        ("Threshold", "Lowest recall", "Total false alarms"),
        [("0.3", 1, 4), ("0.5", 0.5, 2), ("0.7", 0.25, 0)],
        (
            "Which threshold meets both families’ recall targets with the fewest false alarms?",
            "At 0.5, family A detects three of its four faults and family B detects two of four. Check the healthy examples separately.",
            "0.5",
            "The recalls are 0.75 and 0.5. One healthy example in each group also passes, for two false alarms. Lowering the cutoff to 0.3 captures every fault but doubles the number of false alarms.",
            "At 0.7 there are no false alarms. Family B detects only one fault, so its recall is 0.25. Four known faults per group give a coarse estimate. Each additional detection changes a group’s recall by 25 percentage points.",
        ),
        (
            "Raise the recall requirement to 0.75 for each group. Try a cutoff of 0.4. Does it improve on the feasible choices in the table?",
            "Family A detects four faults and family B detects three. The healthy examples scoring 0.5 and 0.6 still trigger inspection, giving two false alarms. This cutoff meets the stricter target with fewer alarms than 0.3. Confirm it on an independent sample.",
        ),
        """import numpy as np
from sklearn.metrics import recall_score

truth = np.array([1, 1, 1, 1, 0, 0, 0, 0])
scores = np.array([[0.8, 0.7, 0.6, 0.4, 0.5, 0.35, 0.25, 0.1],
                   [0.9, 0.5, 0.4, 0.3, 0.6, 0.3, 0.2, 0.05]])
rows = []
for threshold in (0.3, 0.5, 0.7):
    flags = scores >= threshold
    recalls = [recall_score(truth, group) for group in flags]
    false_alarms = (flags & (truth == 0)).sum()
    rows.append((str(threshold), min(recalls), false_alarms))""",
    ),
    "causal": workshop(
        "scikit-learn", "Check whether a regression can express different treatment effects",
        (
            "A queueing system sometimes uses a new scheduler. Low-load jobs wait ten seconds under the old scheduler and eight under the new one. High-load jobs wait thirty seconds under the old scheduler and twenty-six under the new one.",
            "The new scheduler handles three high-load jobs and one low-load job. The old scheduler handles one high-load job and three low-load jobs. Fit three linear models of waiting time. Include the scheduler alone, add a load indicator, then add the product of the two indicators.",
            "At each load level predict the wait with the new scheduler and subtract the prediction with the old one. The product term lets the scheduler difference vary by load. These are fitted comparisons in a synthetic dataset.",
        ),
        ("Regression", "Low-load difference (s)", "High-load difference (s)"),
        [("Scheduler only", 6.5, 6.5), ("Add load", -3, -3), ("Add interaction", -2, -4)],
        (
            "Which specification recovers the observed scheduler difference at both load levels?",
            "The within-load differences are 8 − 10 and 26 − 30. A model with a single scheduler coefficient produces the same difference at both levels.",
            "Add interaction",
            "The interaction model estimates a two-second reduction at low load and a four-second reduction at high load. Its scheduler coefficient describes the difference at load zero. The product term changes that difference by another −2 at load one.",
            "The unadjusted average waits are 21.5 and 15 seconds for new and old. The new scheduler sees more high-load jobs. The additive model accounts for load but forces one common difference. Causal interpretation would also require credible assumptions about how jobs receive a scheduler.",
        ),
        (
            "Suppose 80% of future jobs will have high load. Use the interaction model to calculate the expected difference for this mix.",
            "The standardized difference is 0.2 × (−2) + 0.8 × (−4) = −3.6 seconds. This projection assumes the within-load comparisons transfer to the new population. A different mix changes the average even when both conditional differences stay fixed.",
        ),
        """import numpy as np
from sklearn.linear_model import LinearRegression

load = np.array([0, 0, 0, 0, 1, 1, 1, 1])
new = np.array([0, 0, 0, 1, 0, 1, 1, 1])
wait = [10, 10, 10, 8, 30, 26, 26, 26]
design = np.column_stack([new, load, new * load])
probes = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 1]])
rows = []
for width, name in enumerate(("Scheduler only", "Add load", "Add interaction"), 1):
    model = LinearRegression().fit(design[:, :width], wait)
    old_low, new_low, old_high, new_high = model.predict(probes[:, :width])
    rows.append((name, new_low - old_low, new_high - old_high))""",
    ),
    "distribution-shift": workshop(
        "SciPy", "Distinguish a small movement from a long jump in response time",
        (
            "A service reports response times of zero, one and ten seconds in proportions 0.4, 0.4 and 0.2. Compare two changes. One moves a tenth of the requests from zero to one second. The other moves the same fraction from zero to ten seconds.",
            "Total variation is half the sum of absolute changes in the three proportions. It measures how much probability moves. The one-dimensional Wasserstein distance also uses the distances between the possible response times.",
            "Supply the same support values and different probability weights to wasserstein_distance. Its result is the minimum average distance needed to move one distribution into the other, measured in seconds here.",
        ),
        ("Change", "Total variation", "Wasserstein distance (s)"),
        [("No shift", 0, 0), ("Move to 1 s", 0.1, 0.1), ("Move to 10 s", 0.1, 1)],
        (
            "Which change moves only 10% of the probability but raises the average response time by a full second?",
            "A tenth of the requests move ten seconds. Multiply the amount moved by the distance traveled.",
            "Move to 10 s",
            "The probability changes are −0.1, 0 and +0.1. Total variation is (0.1 + 0.1)/2 = 0.1. Moving that mass by ten seconds costs 0.1 × 10 = 1 second on average.",
            "The short move has the same total variation but costs only 0.1 seconds. Wasserstein distance captures the size of the jump. Here all the mass moves in one direction, so it also equals the change in the mean.",
        ),
        (
            "Express the same response times in milliseconds. How do the two measures change?",
            "The probabilities are identical, so total variation stays at 0.1 for either shift. The Wasserstein distances become 100 and 1,000 milliseconds. Record units with any distance threshold used for monitoring.",
        ),
        """import numpy as np
from scipy.stats import wasserstein_distance

seconds = [0, 1, 10]
before = np.array([0.4, 0.4, 0.2])
rows = []
for name, after in [
    ("No shift", before), ("Move to 1 s", [0.3, 0.5, 0.2]),
    ("Move to 10 s", [0.3, 0.4, 0.3]),
]:
    variation = np.abs(before - after).sum() / 2
    distance = wasserstein_distance(seconds, seconds, before, after)
    rows.append((name, variation, distance))""",
    ),
    "release": workshop(
        "NumPy", "Apply two latency gates to a release candidate",
        (
            "Three builds serve the same 100 test requests. A release requires the 95th percentile to be at most 90 milliseconds and the 99th percentile to be at most 150 milliseconds. The team uses nearest-rank percentiles.",
            "Compute both percentiles with np.quantile and method='inverted_cdf'. For this sample the results are the 95th and 99th sorted observations, counting from one. Other methods interpolate and can give different values near a large jump.",
            "Each build has a short list of response times and their counts. Expand them with np.repeat and check that every sample contains 100 requests. Compare the two gates before making a decision.",
        ),
        ("Build", "p95 (ms)", "p99 (ms)"),
        [("Baseline", 80, 140), ("Candidate A", 70, 160), ("Candidate B", 110, 110)],
        (
            "Which build clears both gates? Identify the gate that each candidate misses.",
            "The p95 gate admits two builds, and the p99 gate admits a different pair. Look for their intersection.",
            "Baseline",
            "The baseline has 96 requests at 80 milliseconds, three at 140 and one at 300. Its 95th request takes 80 and its 99th takes 140. Both clear their limits.",
            "Candidate A improves p95 to 70 but fails p99 at 160. Candidate B has seven requests at 110, so its p95 is already too high even though its p99 passes. A release needs evidence for both gates on the same build.",
        ),
        (
            "Change the baseline’s slowest request from 300 to 3,000 milliseconds. Does either percentile move?",
            "Both percentiles remain unchanged. The slowest request is at rank 100, outside the two selected ranks. The maximum grows tenfold. Add a separate limit on extreme delays if the service has a strict deadline for every request.",
        ),
        """import numpy as np

rows = []
for name, times, counts in [
    ("Baseline", [80, 140, 300], [96, 3, 1]),
    ("Candidate A", [70, 160, 400], [95, 4, 1]),
    ("Candidate B", [60, 110], [93, 7]),
]:
    latency = np.repeat(times, counts)
    assert len(latency) == 100
    p95, p99 = np.quantile(latency, [0.95, 0.99], method="inverted_cdf")
    rows.append((name, p95, p99))""",
    ),
}
