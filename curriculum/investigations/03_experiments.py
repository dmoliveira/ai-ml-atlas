from . import checkpoint, investigation, trace


STUDIES = {
    "honest-splits": investigation(
        "Will a fault detector work on a new machine?",
        (
            "A factory collects short vibration clips from four machines. Each machine has a characteristic background hum. If clips from the same machine appear in training and testing, a model can recognize the hum and use the machine’s previous fault frequency to make a prediction.",
            "Consider a deliberately simple classifier. When a machine has appeared in training, predict its most common training label. For an unseen machine predict healthy. This is a diagnostic baseline for memorization. It ignores the vibration signal entirely.",
            "Each row lists the training labels and two test labels. A one means faulty and a zero means healthy. The deployment question is whether the model works on a machine it has never seen. Both protocols below score exactly the same eight test clips.",
        ),
        ("Machine", "Training labels", "Test labels"),
        [("A", "1, 1, 1", "1, 1"), ("B", "0, 0, 0", "0, 0"),
         ("C", "1, 1, 0", "1, 0"), ("D", "0, 0, 1", "0, 0")],
        [
            checkpoint(
                "Score familiar machines",
                "The first protocol allows the four machine IDs in both sets. Each test prediction is made using the majority of that machine’s three training labels.",
                "How many of the eight test clips does the ID-based classifier get right?",
                7,
                "Write one prediction per machine, then compare it with both test labels in its row.",
                "The predictions for A, B, C and D are 1, 0, 1 and 0. They produce 2, 2, 1 and 2 correct classifications. The total is seven, or 87.5% accuracy.",
                "The high accuracy requires no analysis of vibration. A good score on this test can come from a property of the split and the distribution of labels by machine.",
            ),
            checkpoint(
                "Hold out the entire machine",
                "Now run four evaluations. Each time remove every training clip of the machine being scored. The classifier has no majority label for that machine and must use its specified fallback.",
                "How many of the same eight clips does the classifier get right when the test machine is always unseen?",
                5,
                "The fallback predicts zero. Count the healthy test clips.",
                "The unseen-machine predictions are all zero. The correct counts are 0 for A, 2 for B, 1 for C and 2 for D. That gives five correct out of eight, or 62.5%.",
                "The five correct cases are exactly the healthy clips. This baseline catches none of the faults in the grouped evaluation. A meaningful detector should demonstrate additional evidence from the signal.",
            ),
            checkpoint(
                "Estimate the size of the split effect",
                "For this comparison both protocols use the same scoring set. The only change is which training information is available for each test prediction.",
                "How many percentage points of accuracy disappear under the grouped protocol?",
                25,
                "Convert the change of two correct clips into a proportion of eight.",
                "The gap is 100 × (7 − 5)/8 = 25 percentage points. The relative reduction from the original accuracy is 2/7 ≈ 28.6%. These two quantities have different denominators.",
                "A 25-point gap is a finding about this specific classifier and dataset. It does not tell us how much another detector would lose. Refit and evaluate each candidate under the target protocol.",
            ),
        ],
        (
            "Change the deployment question",
            "The factory now wants to predict faults on the same four machines next month. Is grouping by machine still the best test? Design a split and name one potential leak.",
            "For known machines, earlier observations from each machine may be useful. Train on earlier dates and test on a later period. Fit any thresholds and scalers using data available before that period.",
            "Avoid cutting two overlapping windows from the same original recording into different sets. If the target uses the next hour of data, leave enough separation for the last training label to be available before the first test prediction.",
        ),
        """machines = [
    ([1, 1, 1], [1, 1]), ([0, 0, 0], [0, 0]),
    ([1, 1, 0], [1, 0]), ([0, 0, 1], [0, 0]),
]
known = sum(int(sum(train) > len(train)/2) == y
            for train, test in machines for y in test)
new = sum(y == 0 for _, test in machines for y in test)
n = sum(len(test) for _, test in machines)
answers = known, new, 100 * (known - new) / n""",
        trace(
            "Shared after alternating: ['A', 'B', 'C']\nShared after grouping: []",
            "With two clips each from A, B, C and D, use ids[:4], ids[4:6] and ids[6:] for training, validation and test. The ID sets are {A, B}, {C} and {D}. Check all three pairwise intersections. A shuffled input requires grouping by ID before slicing.",
            (2, "The stride of two takes positions 0, 2 and 4 for training and positions 1, 3 and 5 for testing. Each list contains one clip from every machine."),
            (3, "Converting both lists to sets drops duplicate identifiers. Their intersection still contains all three machines. Sorting makes the printed order reproducible."),
            (4, "The first four clips contain only A and B. The last two contain only C. The empty intersection verifies the grouping property for this particular ordering."),
        ),
    ),
    "pipeline": investigation(
        "Make one prediction independent of its neighbors",
        (
            "A service estimates whether a motor reading is unusually high. It subtracts a training mean, divides by a training standard deviation and sends the standardized value to a threshold rule. The same reading should give the same decision whether it arrives alone or in a batch.",
            "A preprocessing pipeline has two kinds of operations. Fitting estimates quantities from the available training data. Transforming applies those quantities to a new row. In a production model, the stored center and scale belong to the same version as the classifier.",
            "The original model uses population standard deviation and flags a row when its standardized value is at least two. A later request contains three values. Compare the trained rule with an implementation that recomputes its scaling on that request.",
        ),
        ("Position", "Training", "Request"),
        [("1", 2, 9), ("2", 4, 12), ("3", 6, 15)],
        [
            checkpoint(
                "Fit the transformation",
                "Use only the training column to estimate the scale. The values are equally spaced, so the mean lies at the middle observation. The two outer values contribute equally to the variance.",
                "What is the population standard deviation of the training readings?",
                (8 / 3) ** 0.5,
                "The differences from the mean are −2, 0 and 2. Square them, divide their sum by three and take the square root.",
                "The training mean is 4. The variance is (4 + 0 + 4)/3 = 8/3. The standard deviation is √(8/3) ≈ 1.633.",
                "The model’s threshold corresponds to an original reading of 4 + 2 × √(8/3) ≈ 7.266. Saving this boundary gives you a simple check on a more complex pipeline.",
            ),
            checkpoint(
                "Transform a request using the fitted values",
                "The request’s middle value is 12. The model should produce the same score if the other two request entries are removed.",
                "What standardized score does the trained pipeline assign to 12?",
                8 / (8 / 3) ** 0.5,
                "Subtract the training mean of four and divide by the training standard deviation. Keep the unrounded scale.",
                "The score is (12 − 4)/√(8/3) = √24 ≈ 4.899. It exceeds the threshold of two. The other two readings also exceed the original-unit boundary.",
                "Every new row can now be transformed independently. A batch is useful for computation, but the prediction rule here has no reason to depend on its other members.",
            ),
            checkpoint(
                "Identify a serving bug",
                "The buggy implementation fits on the three request values instead. Their center is 12. Their standard deviation is √6, because the deviations are −3, 0 and 3.",
                "How many of the three alert decisions change under request-based scaling?",
                3,
                "The largest request score under the new scaling is 3/√6. Compare it with the threshold.",
                "The three scores are approximately −1.225, 0 and 1.225. None reaches two. The original rule flagged all three, giving three changed decisions.",
                "With a single incoming reading the new standard deviation would be zero. The problem is broader than a different alert count. A new batch composition has silently become part of the model.",
            ),
        ],
        (
            "Design a regression test for the pipeline",
            "The team can send 12 alone, send it with 9 and 15 or send it with two extreme values. What should the tests check? When might a genuine change be legitimate?",
            "Run the same fitted transformer on all three requests. Locate the row that contains 12 and compare its score with √24 and its alert with true. Also check the feature order and the saved preprocessing version.",
            "A deliberate refit on a newer training period can change the expected score. In that case rerun the evaluation and record the new reference values. A test for batch independence still applies within each version.",
        ),
        """from statistics import mean, pstdev

train = [2, 4, 6]
request = [9, 12, 15]

def values(reference):
    mu, sd = mean(reference), pstdev(reference)
    return [(x - mu) / sd for x in request]

fixed = values(train)
refitted = values(request)
different = sum((a >= 2) != (b >= 2)
                for a, b in zip(fixed, refitted))
answers = pstdev(train), fixed[1], different""",
        trace(
            "Training center: 3\nTransformed: [9]\nLeaky center: 6",
            "With valid = [12, 120], the training center is still 3 and the transformed observations are [9, 117]. The combined mean becomes 138/4 = 34.5. Using that center would change the first transformed value from 6 to −22.5 solely because a different row arrived.",
            (3, "The fitted center is the mean of two training readings. It depends only on the values 2 and 4, whose sum is six."),
            (5, "The list comprehension subtracts the same stored center from each validation reading. The only reading, 12, becomes 9. The actual validation list stays unchanged."),
            (6, "The combined list contains three values with sum 18. Its center is 6. Subtracting it would map the validation value to 6 and use information from the evaluation set during fitting."),
        ),
    ),
    "confusion": investigation(
        "Recover an entire confusion matrix from a shift report",
        (
            "A camera inspects 200 packages. It marks some for review and lets the rest pass. Later, a complete audit identifies the damaged packages. The supervisor receives only summary counts and wants to know how much work came from unnecessary alerts.",
            "A confusion matrix cross-tabulates what actually happened with the system’s prediction. Use one row per actual condition and one column per predicted condition. The four cells must be nonnegative, sum to the number inspected and agree with both sets of totals.",
            "The report gives three totals and their overlap. The overlap is the number of damaged packages among alerts. Use this cell as an anchor. Each other cell can be found by subtraction.",
        ),
        ("Reported count", "Packages"),
        [("Inspected", 200), ("Damaged", 30), ("Flagged", 40), ("Damaged and flagged", 24)],
        [
            checkpoint(
                "Fill the false-positive cell",
                "Every flagged package is either damaged or sound. A false positive is a sound package flagged for inspection. This is the part of the queue that could be avoided by a perfect detector.",
                "How many of the 40 alerts were false positives?",
                16,
                "Subtract the true positives from the total number of alerts.",
                "There are 24 true positives and 40 alerts. The remaining 16 are false positives. Precision is 24/40 = 0.6.",
                "Forty percent of the alerts are false. The false positive rate uses the 170 sound packages as its denominator and is 16/170 ≈ 9.41%. The two rates describe different operational problems.",
            ),
            checkpoint(
                "Count correctly cleared packages",
                "The unflagged column contains the missed faults and the true negatives. First locate the damaged packages that did not enter the review queue.",
                "How many sound packages correctly passed without an alert?",
                154,
                "There are 30 damaged packages, of which 24 are flagged. Remove the missed ones from the 160 unflagged packages.",
                "The false negatives are 30 − 24 = 6. Of the 160 unflagged packages, 154 are therefore sound. The two rows of the matrix are [24, 6] and [16, 154] when alerts come first.",
                "The column totals are 40 and 160. The row totals are 30 and 170. Checking both catches a common mistake where a false negative is subtracted from the wrong group.",
            ),
            checkpoint(
                "Compare with a trivial policy",
                "A detector that never flags anything would be correct on all sound packages. Calculate its accuracy before treating the camera’s accuracy as evidence of improvement.",
                "How many percentage points of accuracy does the camera gain over always predicting sound?",
                4,
                "Compare 24 + 154 correct classifications with the 170 sound packages.",
                "The camera gets 178 of 200 correct, or 89%. The trivial policy gets 170 of 200 correct, or 85%. The gain is four percentage points.",
                "The camera also catches 24 of 30 faults, giving 80% recall. The trivial policy has zero recall. This difference matters when a miss is more costly than a false alarm.",
            ),
        ],
        (
            "Check the report for impossible counts",
            "The next report lists 200 inspected, 30 damaged, 40 flagged and 34 damaged among the alerts. Which constraint fails? What is the possible range for that overlap if the three totals are fixed?",
            "An overlap of 34 would require more damaged packages than the audit found. It yields a negative false-negative count. At most 30 alerts can concern damaged packages.",
            "The minimum is zero because the 170 sound packages can fill the entire flagged queue. In general the overlap is at least the sum of the two group sizes minus the total, or zero if that difference is negative.",
        ),
        """n, damaged, flagged, tp = 200, 30, 40, 24
fp = flagged - tp
fn = damaged - tp
tn = n - flagged - fn
assert min(tp, fp, fn, tn) >= 0
gain = 100 * (tp + tn - (n - damaged)) / n
answers = fp, tn, gain""",
        trace(
            "Precision: 0.5\nRecall: 0.6666666666666666",
            "Flagging all six yields precision 3/6 and recall 3/3. Flagging none gives undefined precision and zero recall. A safe helper can return None when the denominator is zero. An undefined precision should be reported alongside the empty queue size.",
            (2, "The arrays line up by package. The first three packages are damaged. The alarm flags the first, third, fourth and sixth positions."),
            (3, "For binary inputs, multiplying the two flags gives one only when both are one. The products are [1, 0, 1, 0, 0, 0]. The sum counts two true positives."),
            (5, "The same numerator is divided by four alerts for precision and three damaged packages for recall. The long decimal comes from printing a floating-point approximation to two thirds."),
        ),
    ),
    "thresholds": investigation(
        "Set an alert threshold with a limited inspection queue",
        (
            "A team can inspect three parts per shift. Its detector ranks six parts by a score between zero and one. A missed fault costs five points. Reviewing a sound part costs two. The detector is fixed. You are deciding where to place a cutoff.",
            "A threshold policy flags all scores at or above the cutoff. For a fixed batch, the queue changes only when you cross an observed score. Tied scores enter together. Looking at every distinct score and the empty queue covers all possible decisions of this kind.",
            "The audit labels below are known for this validation batch. One means faulty. The costs are deliberately asymmetric. Use them to compare the policies, then consider how to use the validation result on a new shift.",
        ),
        ("Part", "Score", "Fault"),
        [("A", 0.95, 1), ("B", 0.8, 0), ("C", 0.8, 1), ("D", 0.6, 0), ("E", 0.3, 1), ("F", 0.1, 0)],
        [
            checkpoint(
                "Price a single policy",
                "Start with a cutoff of 0.8. The empty queue would miss all three faults. Every new true alert removes a missed-fault cost and every new false alert adds an unnecessary inspection.",
                "What is the total cost in points at a cutoff of 0.8?",
                7,
                "Include both scores equal to the threshold. The missed fault is in part E.",
                "Parts A, B and C go to inspection. B is a false alert, costing two. E is the only missed fault, costing five. The total is seven.",
                "This policy fills the queue exactly. A strict comparison using scores greater than 0.8 would select only A and would incur ten points of missed-fault cost.",
            ),
            checkpoint(
                "Remove the capacity constraint",
                "Consider what happens when the team can inspect as many parts as it wants. Scan the candidates in order. Moving the threshold down past D adds a false alert. Moving it down past E catches a fault.",
                "What is the smallest attainable cost in points with no limit on inspections?",
                4,
                "Include the empty queue and compare the costs at the five distinct observed scores.",
                "The costs at cutoffs 1, 0.95, 0.8, 0.6, 0.3 and 0.1 are 15, 10, 7, 9, 4 and 6. At 0.3 the detector catches all faults and sends two sound parts to inspection. The best cost is four.",
                "The best policy sends five parts. A procedure that stops as soon as adding one more part increases the cost would miss this solution.",
            ),
            checkpoint(
                "Find the value of more capacity",
                "Under the original three-slot limit the feasible costs are 15, 10 and 7. A fourth slot can accept D, but that would raise the cost. A fifth slot allows both D and E to enter.",
                "How many points does increasing capacity from three to five save under the best feasible policies?",
                3,
                "Subtract the best unrestricted cost from the best cost with three slots.",
                "The cost goes from seven to four, saving three points across this validation shift. The fourth slot alone provides no saving. The value of the extra slots depends on the ordering of the cases.",
                "If a staffing change costs more than three points per shift, this sample alone would not justify it. Check the benefit on more shifts, including changes in the frequency of faults.",
            ),
        ],
        (
            "Protect the queue on a new shift",
            "A future shift receives six scores above 0.8. The queue still has three slots. How can you guarantee a capacity limit? What changes about the evaluation?",
            "Use a ranking policy that takes at most the three largest scores, with a predefined tie rule. If you also require a minimum score, take at most three among the eligible parts.",
            "The cutoff is now partly determined by the other requests in the shift. Validate the complete ranking policy on held-out shifts. A score from a fixed cutoff on pooled rows cannot establish the cost of this new policy.",
        ),
        """batch = [(0.95, 1), (0.8, 0), (0.8, 1),
         (0.6, 0), (0.3, 1), (0.1, 0)]

def policy(cut):
    flags = [s >= cut for s, _ in batch]
    cost = sum(5 if y else 2 for (_, y), flag
               in zip(batch, flags) if flag != y)
    return sum(flags), cost

options = [policy(t) for t in [1, 0.95, 0.8, 0.6, 0.3, 0.1]]
best = min(cost for n, cost in options)
limited = min(cost for n, cost in options if n <= 3)
answers = policy(0.8)[1], best, limited - best""",
        trace(
            "0.3 cost 1\n0.5 cost 6\n0.8 cost 5",
            "With a false alarm cost of eight the three costs are 8, 13 and 5. Cutoff 0.8 wins among those candidates. At exactly 0.4 both positive cases are flagged, along with the negative case at 0.6. That policy costs eight.",
            (2, "Pair each score with its true label by position. The two positives have scores 0.4 and 0.9. The case at 0.6 is a potential false alarm."),
            (4, "At cutoff 0.5, the positive case at 0.4 falls below the boundary. The sum counts one miss. The strict comparison keeps a positive case at exactly the cutoff out of the miss count."),
            (6, "The negative case at 0.6 meets the cutoff, so one false alarm adds one point to the five-point miss. Only the highest threshold clears both negative cases in this sweep."),
        ),
    ),
    "cross-validation": investigation(
        "Choose a model without spending the test set",
        (
            "A team tunes a classifier on three folds. It tries a small, a medium and a large model. The smallest validation loss is tempting to report as the final score. That number helped choose the model, so it may reflect good luck on the particular validation folds.",
            "Nested cross-validation puts the choice inside a larger evaluation. First hold out an outer fold. Use only the remaining data to run the inner comparison. Refit the winner on all the outer training data and evaluate it on the untouched outer fold. Repeat the entire selection for each outer fold.",
            "The table shows the mean inner validation loss for each setting in three outer runs. The final column gives the outer error of the chosen setting only. Each outer test fold has the same size. All losses use the same units and smaller is better.",
        ),
        ("Outer fold", "Small", "Medium", "Large", "Outer loss"),
        [("A", 4, 3, 5, 4.5), ("B", 2, 3, 4, 3.5), ("C", 4, 5, 3, 6)],
        [
            checkpoint(
                "Reconstruct the choices",
                "The process can choose a different model in each outer run. That is acceptable. We want to evaluate the procedure that selects a model from the training data available at the time.",
                "What is the mean of the three winning inner losses?",
                8 / 3,
                "Find the minimum within each row of the first three loss columns. Ignore the outer column for selection.",
                "The medium model wins A with 3. The small model wins B with 2. The large model wins C with 3. The average winning inner loss is 8/3 ≈ 2.667.",
                "The winners vary across folds. This suggests the selection may be sensitive to which examples are available. A fixed final model needs its own selection procedure using the full training set.",
            ),
            checkpoint(
                "Estimate performance on new data",
                "The outer scores come from observations excluded from both fitting and tuning within their run. Equal test fold sizes give each of these means the same weight.",
                "What mean loss should the team report for the nested selection procedure?",
                14 / 3,
                "Average the three numbers in the final column.",
                "The outer losses sum to 4.5 + 3.5 + 6 = 14. The reported mean is 14/3 ≈ 4.667. The inner winners’ mean is two loss units smaller.",
                "The difference is descriptive. Sampling variation, smaller inner training sets and selection all affect the comparison. The three numbers cannot establish a universal adjustment to future validation scores.",
            ),
            checkpoint(
                "Budget the computation",
                "Suppose each inner comparison uses four folds per setting. One training fit is needed for every combination of setting and inner fold. Refit one winning model in each outer run.",
                "How many total fits are needed for the three outer runs, including the three refits?",
                39,
                "Count the three settings times four inner folds, then add one refit per outer run.",
                "Each outer run requires 3 × 4 = 12 candidate fits and one refit. The three runs require 3 × 13 = 39 fits. Scoring the outer folds needs predictions from those refits.",
                "A later search on the full dataset would cost additional fits. For each fit, estimate the preprocessing transformations from its own training portion.",
            ),
        ],
        (
            "Will the largest model be deployed?",
            "A manager proposes the medium model because it wins the first row. Can you rank the three settings by their outer generalization performance using this report?",
            "The outer column evaluates three different winners on three different subsets. It does not give a matched comparison between fixed settings. For a ranking, each setting would need to be tested on the same held-out examples.",
            "To deploy a model, repeat the predetermined inner selection procedure on the full training set and refit the selected setting. Keep an independent final test if the team will use the nested results to redesign the search.",
        ),
        """losses = [(4, 3, 5, 4.5), (2, 3, 4, 3.5), (4, 5, 3, 6)]
n = len(losses)
inner = sum(min(row[:-1]) for row in losses) / n
outer = sum(row[-1] for row in losses) / n
fits = n * (3 * 4 + 1)
answers = inner, outer, fits""",
        trace(
            "Gains: [2, -1, 5]\nMean gain: 2 points",
            "Changing the last B score to 75 gives paired gains [2, −1, −7]. The average falls to −2 points. Fold three accounts for the reversal. Inspect its examples for a population difference before generalizing.",
            (2, "The two score lists must refer to the same folds in the same order. Higher scores are better in this example. A loss comparison would need the direction interpreted differently."),
            (3, "The comprehension subtracts A from B for each pair. The first fold improves by two points, the second declines by one, and the third improves by five."),
            (5, "The mean gives each fold equal weight. The denominator is three, so (2 − 1 + 5)/3 = 2. With unequal fold sizes, use a weighted average when the goal is the average per-example gain."),
        ),
    ),
    "calibration": investigation(
        "Discover what a Brier score hides",
        (
            "Two risk models make predictions for twenty machines. One always predicts the overall fault frequency. The other gives different predictions to two groups. Both may agree with observed frequencies at their own score levels. How can we tell which one provides more information?",
            "For binary outcomes the Brier score averages squared errors between the probability and the observed zero or one. Within a group with predicted probability p and observed rate r, the mean squared error is r(1 − p)² + (1 − r)p². Expand it to get r(1 − r) + (p − r)².",
            "The first term describes variation in the outcomes within the group. The second measures the cost of a probability that disagrees with the group’s observed rate. Use the table to separate these contributions. The predictions are fixed before the audit.",
        ),
        ("Group", "Machines", "Faults", "Prediction"),
        [("Low", 10, 2, 0.1), ("High", 10, 8, 0.9)],
        [
            checkpoint(
                "Construct a constant baseline",
                "The pooled fault frequency gives the best constant probability for this particular sample. It treats all machines as equally risky.",
                "What Brier score does the constant probability of 0.5 achieve on all twenty machines?",
                0.25,
                "For an outcome of either zero or one, the distance from 0.5 has magnitude 0.5.",
                "Every squared error is 0.25. Averaging twenty identical values gives 0.25. The observed overall rate is 10/20 = 0.5, so the constant matches the pooled rate.",
                "A score that matches the pooled rate can still be unhelpful for prioritizing inspections. The constant gives no information about which machines are in the higher-risk group.",
            ),
            checkpoint(
                "Measure the cost of overconfidence",
                "For the low group the predicted risk is 0.1 and the observed frequency is 0.2. For the high group the prediction is 0.9 and the frequency is 0.8. The two errors have opposite signs.",
                "What is the mean squared calibration gap across these two equally sized groups?",
                0.01,
                "Square each difference p − r before averaging. Use decimal probabilities.",
                "The differences are −0.1 and +0.1. The average of their squares is 0.01. The overall mean prediction is 0.5, which agrees with the overall frequency despite the group errors.",
                "In each group the outcome variation r(1 − r) is 0.16. Adding the calibration gap gives a Brier score of 0.17. The model improves on the constant even though the extremes are too confident.",
            ),
            checkpoint(
                "Recalibrate the two groups",
                "Suppose we replace the two predictions with their observed frequencies. In this sample the squared calibration gaps vanish. The remaining error reflects the variation of the individual outcomes within each group.",
                "What Brier score results from predictions of 0.2 and 0.8?",
                0.16,
                "Use the group identity with p = r. Both groups have the same value of r(1 − r).",
                "Each group contributes 0.2 × 0.8 = 0.16, so the weighted mean is 0.16. The constant’s 0.25 falls by 0.09 when the two groups are distinguished. This gain measures how much the group rates vary around 0.5.",
                "Only 0.01 of the original group model’s error is attributable to the calibration gaps here. The rest would remain even if the sample frequencies were predicted exactly.",
            ),
        ],
        (
            "Will recalibration improve the next report?",
            "The next batch has ten low-risk machines with one fault and ten high-risk machines with nine faults. Which pair of predictions wins on that batch?",
            "The original predictions now match the observed rates. Their Brier score is 0.1 × 0.9 = 0.09. The recalibrated pair has a squared gap of 0.01 in each group, giving a score of 0.10.",
            "A small sample can make the empirical rates unstable. Estimate calibration on a separate validation sample and compare both versions on fresh data. Include counts alongside a reliability plot.",
        ),
        """groups = [(10, 2, 0.1), (10, 8, 0.9)]
n = sum(count for count, _, _ in groups)
rates = [hits / count for count, hits, _ in groups]
constant = sum(count * 0.25 for count, _, _ in groups) / n
gap = sum(count * (p - r)**2
          for (count, _, p), r in zip(groups, rates)) / n
corrected = sum(count * r * (1-r)
                for (count, _, _), r in zip(groups, rates)) / n
answers = constant, gap, corrected""",
        trace(
            "Gap: 0.3\nBrier: 0.34",
            "Both proposed pairs have mean probability 0.5, so their overall gaps are zero. The constant pair has Brier score 0.25. The pair [0.9, 0.1] scores 0.01 because the higher probability belongs to the positive example. A single bin loses that distinction.",
            (2, "The same probability 0.8 is assigned to a positive and a negative case. The observed frequency is one half. Treat the labels as the numbers one and zero."),
            (3, "The gap compares two averages. Here 0.8 − 0.5 = 0.3. Signed deviations can cancel when you pool groups."),
            (4, "The Brier computation squares each individual error first. The terms are 0.04 and 0.64, so their average is 0.34. Squaring the overall gap would give just 0.09."),
        ),
    ),
}
