from . import checkpoint, investigation, trace


STUDIES = {
    "reproduction": investigation(
        "Quantify the uncertainty in a paired benchmark",
        (
            "Two classifiers ran on exactly the same held-out examples. The candidate wins by ten percentage points. A reviewer asks whether that gain is large relative to the variation in which examples each model gets right.",
            "For a matched comparison, assign each example a difference of +1 if only the candidate is correct, −1 if only the baseline is correct and zero if they agree in correctness. The average difference equals the accuracy gap.",
            "The table summarizes 100 independent examples. For this exercise, use a paired bootstrap that samples 100 example IDs with replacement, carrying both model results together. You can derive the spread of its mean without simulation.",
        ),
        ("Outcome", "Count", "Candidate minus baseline"),
        [("Both correct", 70, 0), ("Candidate only", 15, 1),
         ("Baseline only", 5, -1), ("Both wrong", 10, 0)],
        [
            checkpoint(
                "Reproduce the reported gain",
                "Both systems receive credit for the 70 shared successes. The candidate has 15 additional successes, compared with five for the baseline.",
                "What is the accuracy gain in percentage points?",
                10,
                "Compute 100 times the sum of the paired differences divided by 100 examples.",
                "The candidate gets 85 correct and the baseline gets 75. The gain is 85% − 75% = 10 percentage points. The 20 disagreements determine the difference.",
                "The two systems agree on 80 examples. A comparison should retain those examples as well, because the reported accuracy gap uses the entire evaluation set as its denominator.",
            ),
            checkpoint(
                "Compute the variance of a resampled difference",
                "One bootstrap draw picks a difference of +1 with probability 0.15, −1 with probability 0.05 and zero otherwise. Its variance is the expected squared difference minus the square of the mean difference.",
                "What is the variance of a single resampled difference on the −1 to +1 scale?",
                0.19,
                "The expected squared difference is 0.15 + 0.05. The mean difference is 0.10.",
                "The variance is 0.20 − 0.10² = 0.19. Both kinds of disagreement contribute positively to the second moment.",
                "Two benchmarks could report the same ten-point gain with different numbers of disagreements. More disagreement at the same mean increases the variation of the paired difference.",
            ),
            checkpoint(
                "Find the spread of the resampled mean",
                "The 100 draws within a bootstrap replicate are independent conditional on the observed dataset. The variance of their mean is the single-draw variance divided by 100. Convert the resulting standard deviation to percentage points.",
                "What is the bootstrap standard deviation of the accuracy gain in percentage points?",
                100 * (0.19 / 100)**0.5,
                "Take the square root of 0.19/100 and multiply by 100.",
                "The standard deviation is √0.0019 ≈ 0.04359 on the fraction scale, or about 4.359 percentage points. This is the theoretical spread under the stated resampling rule.",
                "Repeated bootstrap draws can approximate this quantity. A finite simulation adds its own sampling variation. Report the resampling unit and the number of replicates alongside any estimated interval.",
            ),
        ],
        (
            "Check whether the examples are independent",
            "Suppose the 100 rows come from ten devices with ten recordings each. How should you adapt the bootstrap if recordings from a device tend to share errors?",
            "Sample ten device identifiers with replacement. For each selected device, include all of its recordings and both systems’ results. Recompute the paired gap on that resampled set.",
            "The four counts alone cannot recover the device-level uncertainty. Preserve row identifiers, group identifiers and per-row predictions. These records let another analyst reproduce the comparison with the correct resampling unit.",
        ),
        """from statistics import mean, pvariance

outcomes = [(70, 0), (15, 1), (5, -1), (10, 0)]
differences = [d for count, d in outcomes for _ in range(count)]
variance = pvariance(differences)
spread = (variance / len(differences))**0.5
answers = 100 * mean(differences), variance, 100 * spread""",
        trace(
            "[9, 0, 1, 7, 8, 10, 4, 11] [2, 3, 5, 6] True",
            "Reverse the initial list before shuffling. The first selected ID changes from nine to two because the same permutation now acts on different input positions. Saving the actual training and test IDs preserves membership when the source order changes.",
            (5, "The function constructs an ordered list of 12 identifiers, shuffles a fresh copy with the given seed and slices it into eight training IDs and four test IDs."),
            (8, "The assertion verifies that no ID belongs to both sets. For repeated observations, an additional check would need to enforce separation of their group IDs."),
            (9, "The last comparison replays the split on the same source order. The printed True confirms that this particular permutation is reproducible under those conditions."),
        ),
    ),
    "data-contracts": investigation(
        "Make a feature correct under retries and late arrivals",
        (
            "A service uses the number of distinct machine faults reported in the last ten minutes. A network retry can deliver the same event twice. A delayed event can also enter the database after the prediction was made.",
            "A feature contract specifies the time boundary, the availability rule and the key used for deduplication. Here an event is eligible if its event time is in the half-open interval [T − 10, T) and its arrival time is at most T. Count each eligible event ID once.",
            "All times are minutes on the same clock. The table contains one machine’s messages, including a retry of event B. Reconstruct the feature at decision time T = 20. Then compare it with an incorrect historical replay.",
        ),
        ("Event ID", "Event minute", "Arrival minute"),
        [("A", 9, 9), ("B", 10, 11), ("B", 10, 14),
         ("C", 15, 21), ("D", 19, 20), ("E", 20, 20)],
        [
            checkpoint(
                "Select events by their occurrence time",
                "The window at T = 20 begins at ten and excludes minute 20. First count the messages using event time alone. Retain duplicate messages for this intermediate diagnostic.",
                "How many rows have an event time in the required window?",
                4,
                "Both copies of B are at the lower boundary. E is at the excluded upper boundary.",
                "The eligible event-time rows are B, B, C and D. A is too early and E is exactly at the end. The intermediate row count is four.",
                "Half-open boundaries make adjacent windows partition time without double counting an event at their shared boundary. Specify the endpoints rather than relying on an implementation’s default comparison.",
            ),
            checkpoint(
                "Replay only the information that was available",
                "Filter the four rows by arrival time. C arrives at minute 21. D arrives exactly at the decision and is available under the specified convention.",
                "How many messages are eligible before deduplication at minute 20?",
                3,
                "Drop C but keep both copies of B and the message for D.",
                "Three messages are available. A replay using the eventual database would incorrectly include C. Its event time is inside the window, but the service did not yet know about it.",
                "Store arrival timestamps or equivalent availability information. A final event table alone may be insufficient to reconstruct the inputs used by a historical prediction.",
            ),
            checkpoint(
                "Count stable event identifiers",
                "Now apply the uniqueness rule. The two B messages contain the same ID and event time. They represent one fault, even though they have different delivery times.",
                "What feature value should the model receive at minute 20?",
                2,
                "The eligible set of IDs contains B and D.",
                "The feature is two. Repeating the same delivery cannot change this count. A historical replay that deduplicated but ignored arrival times would produce three because it would include C.",
                "A stable identifier makes the count idempotent under retries. If an ID can refer to different events, the source needs a stronger key or an explicit correction policy.",
            ),
        ],
        (
            "Advance the decision by one minute",
            "Recompute the feature at T = 21. Which events leave the window and which become visible?",
            "The new interval is [11, 21). B leaves the window. C arrives at minute 21 and becomes available. D stays eligible. E now lies inside the interval.",
            "The distinct IDs are C, D and E, giving three. A regression test should cover both decisions because testing only the later one could miss the historical availability error.",
        ),
        """messages = [
    ("A", 9, 9), ("B", 10, 11), ("B", 10, 14),
    ("C", 15, 21), ("D", 19, 20), ("E", 20, 20),
]
decision, width = 20, 10
window = [row for row in messages if decision-width <= row[1] < decision]
available = [row for row in window if row[2] <= decision]
unique = {row[0] for row in available}
answers = len(window), len(available), len(unique)""",
        trace(
            "Invalid positions: [1, 2, 4, 5]",
            "The values zero and one pass. The string '0.8' and positive infinity fail. For a source explicitly declared to use percent units, first validate finite numeric values in [0, 100] and then divide by 100. A value of one from that source means 0.01.",
            (3, "The predicate checks the exact numeric type, finiteness and inclusive range. Checking the type first prevents invalid objects from reaching the numeric comparisons."),
            (5, "The batch contains a percentage-like value, a missing value, a Boolean and a nonfinite value. The exact type check rejects True even though it behaves like one in some arithmetic expressions."),
            (6, "The list comprehension reports zero-based positions. The two valid probabilities are at indices zero and three."),
        ),
    ),
    "slice-audit": investigation(
        "Reconstruct recall when only some outcomes are reviewed",
        (
            "A fault detector sends alerts for manual review. The review team checks every alert and a random sample of the unflagged items. The review rate for unflagged items differs between two production lines. A dashboard computes recall directly from reviewed items.",
            "Recall requires a denominator containing all true faults, including missed ones. When verification is sampled, estimate the number of missed faults by weighting each observed miss by the inverse of its review probability.",
            "Assume review is random within each line’s unflagged items and the labels are accurate. Every flagged fault has been verified. The table reports verified true positives, observed missed faults and the sampling rate for unflagged items.",
        ),
        ("Line", "Verified true positives", "Observed misses", "Unflagged review rate"),
        [("A", 80, 4, "20%"), ("B", 40, 1, "5%")],
        [
            checkpoint(
                "Read the naïve recall for line B",
                "The dashboard uses only verified faults. For B its denominator contains the 40 detected faults and the one observed miss.",
                "What recall does the dashboard report for B? Use a number between zero and one.",
                40 / 41,
                "Divide the verified true positives by all verified faults in B.",
                "The dashboard reports 40/41 ≈ 0.976. Its denominator contains almost no missed faults because the team inspects just 5% of unflagged items.",
                "The observed labels are selected by the model’s own behavior. Evaluating recall on this subset overrepresents items that the model flagged.",
            ),
            checkpoint(
                "Estimate the number of missed faults",
                "Every unflagged fault on B had a probability of 0.05 of being checked. Give the observed miss a weight of 1/0.05. Apply the same reasoning to the four observed misses on A.",
                "How many missed faults does the weighted estimate give for B?",
                20,
                "Divide one by 0.05.",
                "The estimate is 20 missed faults on B. On A the estimate is 4/0.20 = 20. The different observed counts are consistent with the different sampling rates.",
                "These are estimated totals. A single observed miss in B carries a large weight, so the estimate can vary substantially if another sample is drawn.",
            ),
            checkpoint(
                "Compare adjusted recall across the two lines",
                "Compute estimated recall as verified true positives divided by verified true positives plus estimated misses. Express the difference between A and B in percentage points.",
                "How many percentage points higher is the adjusted recall on A than on B?",
                100 * (80 / 100 - 40 / 60),
                "The adjusted denominators are 100 for A and 60 for B.",
                "A has estimated recall 80/100 = 0.8. B has 40/60 ≈ 0.667. The gap is about 13.333 percentage points in favor of A.",
                "The unadjusted calculation made B appear better. The weighted comparison reverses that ordering. Report the sampling design, counts and uncertainty before drawing a strong conclusion from a single review cycle.",
            ),
        ],
        (
            "Check the sensitivity to one additional miss",
            "The review team finds one more missed fault in the sampled unflagged items from B. How much does its adjusted recall change? What would improve the next audit?",
            "Two observed misses imply an estimated 2/0.05 = 40 misses. B’s adjusted recall falls to 40/(40 + 40) = 0.5, a change of about 16.7 percentage points.",
            "Increase the random review coverage for B and record the sampling probabilities for every selection rule. If reviewers preferentially select suspicious items, a uniform 5% weight no longer describes the design.",
        ),
        """lines = [(80, 4, 0.20), (40, 1, 0.05)]
missed = [miss / probability for _, miss, probability in lines]
recalls = [tp/(tp+fn) for (tp, _, _), fn in zip(lines, missed)]
tp_b, observed_b, _ = lines[1]
naive = tp_b / (tp_b + observed_b)
answers = naive, missed[1], 100 * (recalls[0] - recalls[1])""",
        trace(
            "{'A': 0.9, 'B': 0.6}\nPoint gap: 30.0",
            "Change B to (7, 10). Its recall rises by ten percentage points and the gap falls to 20. Changing A alone to (91, 100) raises its recall by one point and the gap becomes 31. The smaller denominator makes the estimate more sensitive to individual outcomes.",
            (1, "Each pair gives detected positive examples and the total number of actual positives. Group A has ten times as many positives as B."),
            (2, "The dictionary comprehension computes recall for groups with a nonzero denominator. A group without positive examples needs an explicit missing-data label in a report."),
            (4, "The recalls are 0.9 and 0.6. Subtracting and multiplying by 100 yields a 30-point gap. These are point estimates from the observed sample."),
        ),
    ),
    "causal": investigation(
        "Evaluate an intervention when some people decline it",
        (
            "A training platform randomly offers half of its students a practice session. Some invited students decline. The team wants to estimate the effect of sending an invitation and the effect of actually taking part. These are different questions.",
            "Random assignment makes the invited and uninvited groups comparable in expectation. Participation after assignment can depend on motivation or available time. A direct comparison of participants with nonparticipants can therefore mix the program effect with selection.",
            "Both groups contain 100 students. Only invited students can participate. The outcome is completion of the next exercise. Use the assignment groups as the starting point for the analysis.",
        ),
        ("Assignment", "Participation", "Students", "Completed next exercise"),
        [("Invited", "Attended", 60, 42), ("Invited", "Declined", 40, 18),
         ("Uninvited", "No access", 100, 48)],
        [
            checkpoint(
                "Estimate the effect of sending an invitation",
                "Count everyone according to the group they were originally assigned. Add the invited students who attended and those who declined. Compare the resulting completion rate with the uninvited rate.",
                "What is the invited minus uninvited completion difference in percentage points?",
                12,
                "There were 42 + 18 completions among 100 invited students.",
                "The invited group completed at 60%. The uninvited group completed at 48%. The difference is 12 percentage points. This is the estimated intention-to-treat effect of the invitation.",
                "Keeping decliners in the invited group preserves the randomized comparison. The result answers a policy question about offering the session to students under the observed uptake conditions.",
            ),
            checkpoint(
                "Measure the change in participation",
                "The invitation changes the rate at which students attend the practice session. The uninvited group has no access and the invited group has 60 participants out of 100.",
                "What is the difference in participation rates as a fraction from zero to one?",
                0.6,
                "Subtract the participation rate of zero from 60/100.",
                "The difference is 0.6. This is the first-stage effect of invitation on participation. For the outcome difference, the corresponding fraction is 0.12.",
                "The completion rate among participants is 70%. Comparing that with 48% in the uninvited group gives 22 points. Students who chose to participate may differ from the full uninvited group.",
            ),
            checkpoint(
                "Estimate the effect among students who take up the offer",
                "Assume the invitation affects completion only through participation, that assignment is random and that students’ outcomes do not depend on other students’ invitations. No one can attend without an invitation. Under these assumptions the ratio of the two assignment effects estimates the participation effect for students who take up the offer.",
                "What is this estimated effect in percentage points?",
                20,
                "Divide the outcome difference of 0.12 by the participation difference of 0.6, then multiply by 100.",
                "The ratio is 0.12/0.6 = 0.20, or 20 percentage points. This is the estimated effect for students whose participation is changed by the invitation.",
                "The ratio uses random assignment as an instrument for participation. It depends on the assumptions stated above. The invitation effect of 12 points remains the directly randomized comparison.",
            ),
        ],
        (
            "Challenge the exclusion assumption",
            "The invitation itself includes a reminder to finish the next exercise. A student can read that reminder and decline the session. Which comparison remains interpretable?",
            "The reminder could raise completion without attendance. That opens a direct path from invitation to outcome, violating the assumption needed for the participation estimate.",
            "The randomized comparison still estimates the effect of the complete invitation policy, including the reminder. To isolate participation, design a comparison that keeps reminder exposure consistent across the assignment groups.",
        ),
        """invited = [(60, 42), (40, 18)]
control_n, control_hits = 100, 48
n = sum(count for count, _ in invited)
completion = sum(hits for _, hits in invited) / n
effect = completion - control_hits / control_n
uptake = invited[0][0] / n
answers = 100 * effect, uptake, 100 * effect / uptake""",
        trace(
            "Unadjusted: 12.0\nStandardized: -4.0",
            "Use a high-risk share of 0.8 for both groups. The treated rate is 16.4 and the comparison rate is 21.6, giving −5.2 points. A machine’s age before service could influence both the maintenance decision and the later failure rate within a risk group.",
            (3, "The two lists contain rates for low-risk and high-risk cases. The function weights the first rate by the low-risk share and the second by the high-risk share."),
            (5, "The unadjusted calculation uses 90% high risk for treated cases and 10% for comparison cases. Their rates are 18.2 and 6.2, a difference of 12."),
            (6, "Using the same 50% high-risk share produces rates of 11 and 15. The difference reverses to −4. This adjustment addresses the recorded risk category under the stated weighting rule."),
        ),
    ),
    "distribution-shift": investigation(
        "Estimate deployment error by reweighting a reference sample",
        (
            "A speech model was evaluated mostly on quiet recordings. The deployment stream contains more noisy recordings. Labels arrive a week later, so the engineer needs a provisional estimate of the new error rate using the observed mix of environments.",
            "Under a stable error rate within each environment, multiply each reference group’s error rate by its deployment share and add the contributions. The same result comes from weighting each reference observation by the ratio of deployment share to reference share.",
            "The table gives reference counts, errors and an unlabeled deployment batch. Each batch contains 100 examples. Treat the environment as the only adjustment variable and test that assumption when labels arrive.",
        ),
        ("Environment", "Reference examples", "Reference errors", "Live examples"),
        [("Quiet", 80, 4, 40), ("Noisy", 20, 6, 60)],
        [
            checkpoint(
                "Measure the baseline error",
                "The reference sample contains 80 quiet and 20 noisy recordings. The error rates within those groups are 4/80 and 6/20.",
                "What is the overall reference error rate as a fraction?",
                0.1,
                "Add the ten errors and divide by 100.",
                "The reference error is 0.1. Quiet recordings have a 5% error rate and noisy recordings have a 30% error rate. The quieter group dominates the original average.",
                "These rates describe the labeled reference period. Treating them as deployment rates is an assumption that can be checked only when relevant live outcomes become available.",
            ),
            checkpoint(
                "Reweight the noisy recordings",
                "Noisy examples account for 20% of the reference set and 60% of the deployment set. To give them their new share, weight each noisy reference example by the ratio of those proportions.",
                "What weight should each noisy reference example receive?",
                3,
                "Divide 0.6 by 0.2.",
                "The noisy weight is three. The quiet weight is 0.4/0.8 = 0.5. The weighted counts become 20 × 3 = 60 and 80 × 0.5 = 40.",
                "The total weight is still 100. A noisy observation contributes six times as much as a quiet one. The resulting estimate depends heavily on the smaller reference group.",
            ),
            checkpoint(
                "Estimate the live error under the stable-rate assumption",
                "Weight the reference errors by the same factors as the reference observations. Divide by the sum of all weights. This produces the expected error under the new mix and the old group rates.",
                "What is the projected live error rate as a fraction?",
                0.2,
                "The weighted error count is 4 × 0.5 + 6 × 3.",
                "The weighted count is 2 + 18 = 20 errors out of 100. The projected rate is 0.2. The same result follows from 0.4 × 0.05 + 0.6 × 0.30.",
                "The shift in the mix alone would double the error rate under this assumption. The unlabeled data cannot establish whether performance within either environment also changed.",
            ),
        ],
        (
            "Identify a region with no reference support",
            "Suppose the live batch also contains recordings from a new microphone absent from the labeled sample. Can the same ratio estimate the error for that microphone?",
            "The reference share for the new group is zero, so the ratio is undefined. Reweighting cannot create labeled examples for a group that was never observed.",
            "Report the unsupported share and collect labels for the new microphone. If it accounts for 10% of the live batch, its contribution to the overall error could range from zero to ten percentage points before observing any outcomes.",
        ),
        """groups = [(80, 4, 40), (20, 6, 60)]
reference_n = sum(n for n, _, _ in groups)
live_n = sum(m for _, _, m in groups)
weights = [(m/live_n) / (n/reference_n) for n, _, m in groups]
baseline = sum(errors for _, errors, _ in groups) / reference_n
weighted_errors = sum(w*errors for w, (_, errors, _) in zip(weights, groups))
weighted_n = sum(w*n for w, (n, _, _) in zip(weights, groups))
answers = baseline, weights[1], weighted_errors / weighted_n""",
        trace(
            "Variation: 0.2",
            "Doubling the live counts preserves their proportions, so the variation stays 0.2. Concentrating all live observations in the last bin gives proportions [0, 0, 1] and variation 0.9. A coarse bin can hide a shift from its lower end to its upper end.",
            (1, "The reference batch has 100 observations. The live batch has 200. Comparing raw counts would mix sample size with changes in composition."),
            (3, "Normalizing gives reference proportions [0.6, 0.3, 0.1] and live proportions [0.4, 0.3, 0.3]."),
            (4, "The absolute differences are 0.2, zero and 0.2. Half their sum is 0.2. This is the amount of probability mass that moved between the bins."),
        ),
    ),
    "release": investigation(
        "Make a release decision when failures cluster in one segment",
        (
            "A new model serves a small randomized share of requests. Its overall failure rate is below the release limit. A closer look shows that the failures concentrate on a rarely used input format. Decide whether to expand traffic or hold the rollout.",
            "Use a release rule with three requirements. The candidate’s overall failure rate must be at most 1%. Each format must have at least 100 candidate requests. Within each format the candidate rate must exceed the baseline rate by no more than one percentage point.",
            "The table contains counts from the same observation period. A failure is a request that receives no usable result. Evaluate the requirements for the candidate, then compare the costs of keeping the old model and routing by format.",
        ),
        ("Format", "Baseline requests", "Baseline failures", "Candidate requests", "Candidate failures"),
        [("Standard", 9000, 45, 900, 3), ("Legacy", 1000, 10, 100, 5)],
        [
            checkpoint(
                "Compute the candidate’s overall failure rate",
                "The candidate received 900 standard and 100 legacy requests. Count all its failures, regardless of format. Express the rate as a percentage.",
                "What is the candidate’s overall failure rate in percent?",
                0.8,
                "There are eight candidate failures among 1,000 requests. Multiply the fraction by 100.",
                "The overall failure rate is 100 × 8/1000 = 0.8%. It passes the 1% limit. Both formats also meet the minimum of 100 candidate requests.",
                "The baseline has 55 failures out of 10,000 requests, or 0.55%. The candidate’s overall deterioration is 0.25 percentage points. This average is dominated by standard requests.",
            ),
            checkpoint(
                "Check the legacy format against its baseline",
                "The baseline legacy rate is 10/1000 = 1%. The candidate legacy rate is 5/100 = 5%. Compare these as percentage points under the specified release rule.",
                "How many percentage points worse is the candidate for legacy requests?",
                4,
                "Subtract 1% from 5%.",
                "The difference is four percentage points. It exceeds the allowed increase of one point. The release must be held under the stated rule.",
                "For standard requests the candidate rate is 3/900 ≈ 0.333% and the baseline rate is 0.5%. The candidate improves on this format. Combining the two formats conceals the failure of the legacy gate.",
            ),
            checkpoint(
                "Estimate the impact of a compatible fallback",
                "Suppose the service can reliably identify the format before inference. Route standard requests to the candidate and legacy requests to the baseline. Keep the volume at 900 standard and 100 legacy requests and assume the observed rates hold.",
                "How many failures would this policy predict per 1,000 requests?",
                4,
                "Use three expected failures from standard requests and 1% of 100 legacy requests.",
                "The expected count is 3 + 1 = 4. Under the observed rates this is half the candidate-only estimate of eight failures. It is also below the baseline-only estimate of 5.5.",
                "The routing change defines a different system. Test the format detector and fallback path before applying the release checks to that combined system. Misrouted requests could reintroduce the same failures.",
            ),
        ],
        (
            "Design a retry after a failed release",
            "The team fixes a parser for the legacy format. Specify a test that could justify another rollout attempt and a condition that should trigger a rollback.",
            "Replay the failing legacy inputs and a held-out set of valid legacy examples. Verify that the fix preserves correct standard predictions. Run a fresh randomized canary and require both formats to meet the minimum counts and failure limits.",
            "Track the same denominators, time window and model version in both arms. If the legacy difference exceeds one percentage point again after the minimum sample is reached, stop expansion and return that traffic to the last verified version.",
        ),
        """formats = [(9000, 45, 900, 3), (1000, 10, 100, 5)]
requests = sum(n for _, _, n, _ in formats)
failures = sum(f for _, _, _, f in formats)
baseline = [f/n for n, f, _, _ in formats]
candidate = [f/n for _, _, n, f in formats]
legacy_gap = candidate[1] - baseline[1]
mixed = formats[0][2]*candidate[0] + formats[1][2]*baseline[1]
answers = 100*failures/requests, 100*legacy_gap, mixed""",
        trace(
            "Mean: 39.0 p95: 120\nHold {'latency': False, 'recall': True}",
            "Increase the last latency from 300 to 600. Rank 19 still contains 120, so p95 is unchanged. A maximum-latency gate of 400 would fail on the new value. Keep the last verified model available and retry only after a fresh run meets every stated gate.",
            (2, "There are 20 requests. Eighteen took 20 milliseconds, one took 120 and one took 300. The slow tail raises the mean above the typical latency."),
            (4, "The nearest-rank p95 uses rank ceil(0.95 × 20) = 19. The code subtracts one for zero-based indexing. The latency gate fails and the recall gate passes."),
            (6, "The mean is 780/20 = 39 milliseconds. The all function requires every gate to pass, so the program prints Hold and displays the individual decisions."),
        ),
    ),
}
