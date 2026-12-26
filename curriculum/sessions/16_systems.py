from . import session, explain, worked, experiment, problem


SESSIONS = {
    "reproduction": session(
        "Reconstruct a fair model comparison from saved evidence, align predictions by example ID and identify where an apparent improvement comes from.",
        explain(
            "A score needs a trail back to its inputs",
            "Suppose a lab partner sends you a model and a screenshot showing an error of 1.4. Can you determine which examples contributed to that number? A reproducible run links the input snapshot, split membership, preprocessing, training code, fitted parameters and scoring procedure. For a time series, include the prediction time and forecast horizon. Two rows for the same sensor can represent different targets.",
            "Save stable identifiers for the splits and the version of the labels. A seed can reproduce a shuffle of a particular ordering. If someone sorts the input first, the same shuffle can select a different subset. Keep random streams for data selection and model training independent. Record the software versions and device, because identical seeds can still produce slightly different results on different platforms.",
            "For a paired comparison, join predictions on the full example key, check for duplicates and verify that the ID sets agree. Evaluate the same loss on each pair. A negative difference B minus A means B has lower loss on that example. The mean difference equals the difference of the two means on a common set, but the individual differences reveal whether the gain is widespread or depends on one unusual case.",
        ),
        worked(
            "Trace a gain to a single prediction",
            "Run A reports absolute errors for units 1 through 4 in order as 1, 1, 2 and 8. Run B reports the pairs (4, 2), (2, 2), (1, 2) and (3, 2). The same units and labels were used for both runs.",
            [
                "The ID sets match and each ID appears once. Reorder B by ID. Its errors are 2, 2, 2 and 2. Record the original keys so a reviewer can locate the corresponding examples.",
                "The paired differences B minus A are 1, 1, 0 and −6. Their mean is −4/4 = −1. Run B reduces mean absolute error from 3 to 2.",
                "The median paired difference is 0.5. Two units get worse, one is unchanged and one improves substantially. Averages alone cannot reveal this pattern.",
                "As a sensitivity check, temporarily omit unit 4 from both runs. The mean difference on the other three is 2/3. The apparent improvement reverses. Keep the full comparison as the primary result and investigate unit 4 separately.",
            ],
            "A large gain on an exceptionally costly error may be exactly what the project needs. Decide how to weight those errors using the application’s requirements and report the choice before evaluating candidates.",
        ),
        experiment(
            "Can a valid-looking average hide a broken join?",
            "Use three examples with errors recorded under stable IDs. Test a reordered run, one that omits an example and one with a duplicate ID. Compare the difference of available means with a check that requires a complete one-to-one match.",
            """a = {1: 1, 2: 2, 3: 6}
runs = {
    "reordered": [(3, 3), (1, 2), (2, 2)],
    "missing": [(1, 2), (2, 2)],
    "duplicate": [(1, 2), (2, 2), (2, 2), (3, 3)],
}
for name, rows in runs.items():
    b = dict(rows)
    raw = sum(v for _, v in rows) / len(rows) - 3
    valid = len(b) == len(rows) and b.keys() == a.keys()
    print(name, f"{raw:.3f}", valid, sep=" | ")""",
            ("Run", "Mean gap", "Paired?"),
            [("reordered", "-0.667", True), ("missing", "-1.000", False),
             ("duplicate", "-0.750", False)],
            "The incomplete run appears to win by the largest margin because it omits the example with the highest error in A. Converting directly to a dictionary also hides duplicate keys unless you compare the lengths.",
            "Add a fourth run with an extra ID and no duplicates. Then replace the missing example with a prediction of error 9. Compare the matched result with the original incomplete run.",
        ),
        problem(
            "Review a benchmark with repeated records",
            "A team evaluates two forecasts on the same 40 machines. Each machine has one forecast for tomorrow and one for next week. The join uses only machine ID and produces 160 pairs. How many pairs should there be? Describe a corrected comparison and the evidence needed to reproduce it.",
            "Count the combinations created by matching two records on each side of a join. Identify what distinguishes the forecasts within a machine.",
            "A join by machine alone produces two times two combinations per machine, including cross-horizon matches. There should be 40 × 2 = 80 pairs. Use machine ID, prediction time and forecast horizon as the key and verify the target timestamps.",
            "Check that the key is unique in each run and that the complete key sets agree. Save the split and label versions, scoring procedure and per-example predictions. Report results by horizon as well as any predeclared aggregate, because the horizons can have different error scales.",
        ),
    ),
    "data-contracts": session(
        "Specify a feature’s unit, meaning and availability, then test whether training and serving produce the same model input from a shared record.",
        explain(
            "A number can pass a range check and still be wrong",
            "A factory reports a machine’s load as a fraction of its capacity. A value of 0.8 means 80% of capacity. Another factory sends percentages. Its value of 0.8 means less than one percent. Both values fit inside the interval from zero to one. The source and unit must be known before a range check can protect the model.",
            "A useful contract names the source, type, unit, permitted range, missing-value policy and observation window. Check the source format first, apply a documented conversion and validate the canonical value. A value that is missing and a sensor that reports zero can imply different states of the machine. If you choose to impute, make the policy explicit and use the same transformation during training and serving.",
            "Time belongs in the contract too. A feature called daily load might summarize the previous 24 hours or the whole current day. The latter can include future readings at prediction time. Build a small reference batch that includes boundaries, missing observations and timestamps just before and after the cutoff. Compare the transformed features by name and position, and verify that the model receives them in the expected order.",
        ),
        worked(
            "Catch a unit error that survives validation",
            "A model uses a standardized load feature. The training mean is 0.5 and the standard deviation is 0.2, both expressed as fractions. A source sends 0.8 with the unit percent. The production adapter mistakenly treats it as a fraction.",
            [
                "The declared source unit means the correct fraction is 0.8/100 = 0.008. This is a very lightly loaded machine. The adapter’s value of 0.8 represents a heavily loaded one.",
                "Both values pass the interval check. A test of canonical range alone would report zero violations for this record.",
                "The correct standardized value is (0.008 − 0.5)/0.2 = −2.46. The adapter produces (0.8 − 0.5)/0.2 = 1.5. The error is 3.96 standard deviations.",
                "For a linear score with a coefficient of 2 on this feature, the adapter shifts the score by 7.92. A reference test that checks the transformed value and the score would expose the defect before deployment.",
            ],
            "A contract test should contain values that are valid in more than one unit. A fixture containing only obviously invalid percentages, such as 80, misses this ambiguity.",
        ),
        experiment(
            "How many rows survive a wrong unit assumption?",
            "Each batch contains three numeric readings. Count the rows accepted if all values are fractions and if all are percentages. Include a batch that mixes two units even though every entry is a plausible percentage.",
            """batches = {
    "fraction": [0.2, 0.4, 0.8],
    "percent": [20, 40, 80],
    "mixed": [0.2, 40, 0.8],
    "edges": [0, 1, 100],
}
for name, values in batches.items():
    as_frac = sum(0 <= x <= 1 for x in values)
    as_pct = sum(0 <= x <= 100 for x in values)
    print(name, as_frac, as_pct, sep=" | ")""",
            ("Batch", "Fraction", "Percent"),
            [("fraction", 3, 3), ("percent", 0, 3), ("mixed", 2, 3), ("edges", 2, 3)],
            "The percentage interpretation accepts every batch, including the mixed one. Picking the unit that accepts the most rows would turn every true fraction in the first batch into a value one hundred times too small.",
            "Add readings just below zero and just above 100. Then write an explicit conversion for a known source and print the canonical values. Compare the two meanings of the boundary value 1.",
        ),
        problem(
            "Reproduce a time-window feature",
            "At noon a model needs the average of the last two hours of readings. Its contract uses the interval from 10:00 inclusive to 12:00 exclusive and requires readings to have arrived by noon. The values at 10:00, 11:00 and 12:00 are 0.2, 0.6 and 1.0. The 10:00 record arrives at 12:05. What does serving compute? Why might a training query disagree?",
            "Check the event time and the arrival time separately for every row. The denominator counts available observations.",
            "Only the 11:00 reading satisfies both requirements. The 10:00 reading arrives too late and the 12:00 reading lies outside the half-open interval. Serving uses 0.6.",
            "A historical query that filters only on event time would average 0.2 and 0.6 to get 0.4. Reconstruct the data available at the original prediction time. Add a boundary fixture and a late-arrival fixture to the shared transformation tests.",
        ),
    ),
    "slice-audit": session(
        "Compare recall across device families, estimate the uncertainty from small groups and decide what additional labels an audit needs.",
        explain(
            "The denominator determines whose errors count",
            "A fault detector can miss real faults or interrupt work with false alarms. Recall asks what fraction of known faults triggered an alert. The false positive rate asks what fraction of healthy devices triggered an alert. A high recall can coexist with many unnecessary alerts. Compare the metrics that correspond to the failure modes you care about and report the counts behind each rate.",
            "Aggregate recall weights each group by its number of actual faults. A device family with few faults can have little effect on the total even if the model misses most of its failures. An audit should also ask how faults were identified. If technicians inspect only alerted devices, many false negatives remain hidden, making the measured recall look better than it is.",
            "When the observations are independent and each fault in a group has the same detection probability, a binomial model gives a useful uncertainty calculation. A Wilson interval is one way to estimate the plausible range for the underlying rate. It remains informative even when every observed fault was detected. If repeated records come from the same machine, account for that dependence before relying on a row-level interval.",
        ),
        worked(
            "Compare two models with identical overall recall",
            "The evaluation includes 90 faults from family A and 10 from family B. Model X catches 81 in A and 5 in B. Model Y catches 78 in A and 8 in B. A release requires observed recall of at least 75% in each family.",
            [
                "Each model catches 86 of 100 faults. Overall recall is 86% for both. A ranking based only on the overall score would leave them tied.",
                "X catches 90% in A and 50% in B. Its recall gap is 40 percentage points. It fails the requirement in B and misses five of B’s ten faults.",
                "Y catches about 86.7% in A and 80% in B. The gap is about 6.7 points. It catches three additional B faults and misses three more A faults than X. Both observed group rates pass.",
                "For B, a single additional miss would reduce Y’s recall to 7/10 = 70%. A 95% Wilson interval for 8 of 10 spans roughly 49% to 94%. The sample offers limited evidence about performance on future devices.",
            ],
            "A gate on observed recall and a gate on a lower confidence bound answer different questions. Define which one you intend before comparing candidates, then plan the sample size around the smallest relevant group.",
        ),
        experiment(
            "How much can the same recall tell us?",
            "Hold observed recall at 80%. Compute approximate 95% Wilson intervals for four independent sample sizes using z = 1.96. Compare the widths when the number of faults grows by a factor of ten.",
            """from math import sqrt

p, z = 0.8, 1.96
for n in [10, 20, 100, 1000]:
    factor = 1 + z*z/n
    center = (p + z*z/(2*n)) / factor
    spread = p*(1-p)/n + z*z/(4*n*n)
    half = z * sqrt(spread) / factor
    print(n, f"{center-half:.3f}", f"{center+half:.3f}",
          f"{2*half:.3f}", sep=" | ")""",
            ("Faults", "Lower", "Upper", "Width"),
            [(10, "0.490", "0.943", "0.453"), (20, "0.584", "0.919", "0.335"),
             (100, "0.711", "0.867", "0.155"), (1000, "0.774", "0.824", "0.050")],
            "The observed rate stays fixed. The interval at 1,000 faults is about one third as wide as the interval at 100. A lower-bound requirement of 0.75 would pass only the largest sample here.",
            "Set p to 1. At what sample size does the lower bound exceed 0.95? Then set p to 0.5 and compare interval widths with the original experiment.",
        ),
        problem(
            "Investigate a group with perfect measured recall",
            "Two device families have 10 of 10 and 100 of 100 faults detected. The requirement is a lower endpoint of at least 0.90 on a two-sided 95% Wilson interval for each family. Which passes? If the smaller group continues to have no misses, how many more independent faults are needed?",
            "At observed recall one, the lower endpoint simplifies to n/(n + 1.96²). Solve the inequality for n and round up.",
            "The endpoints are approximately 0.722 and 0.963. Only the second family passes. The first family has too little evidence under this rule despite catching every observed fault.",
            "The inequality n/(n + 3.8416) ≥ 0.90 gives n ≥ 34.5744, so 35 faults are required. That means 25 additional independent faults with no misses. Select the audit sample independently of the detector’s alerts so missed faults have a chance to appear.",
        ),
    ),
    "causal": session(
        "Reconstruct a comparison using a common population, identify a reversal caused by unequal group sizes and state the assumptions needed for an intervention claim.",
        explain(
            "What would happen if the decision changed?",
            "Suppose a factory wants to know whether an extra inspection prevents breakdowns. A prediction model can estimate which machines are likely to break down under the current inspection policy. To choose a different policy, ask what would happen to the same population under inspection and under no inspection. Each machine has only one observed outcome for a particular period, so the other outcome must be inferred.",
            "A preexisting vibration problem can make inspection more likely and increase the chance of a breakdown. This common cause is a confounder. Compare inspected and uninspected machines within risk strata defined before the decision. Then weight both sets of rates by the same target population. This standardization asks how the two strategies would compare with an identical risk mix.",
            "A causal interpretation requires more than the arithmetic. Within each stratum the comparison groups must be exchangeable for the outcomes of interest. Each strategy needs support in the strata you want to study. The intervention must have a consistent meaning, and one unit’s treatment should not change another unit’s outcome in this simple design. An unrecorded warning noticed by a technician could still bias the result.",
        ),
        worked(
            "Explain a reversal in a factory report",
            "For low-risk machines, 1 of 20 inspected machines and 8 of 100 uninspected machines break down. For high-risk machines, the corresponding counts are 30 of 100 and 8 of 20. Use all 240 machines as the target population.",
            [
                "The inspected group has 31 breakdowns in 120 machines, about 25.8%. The uninspected group has 16 in 120, about 13.3%. The observed difference is +12.5 percentage points.",
                "Within low risk, the rates are 5% and 8%, a difference of −3 points. Within high risk, they are 30% and 40%, a difference of −10 points. Inspection is associated with a lower rate in both strata.",
                "The inspected group contains 100 high-risk machines while the uninspected group contains just 20. The combined population has 120 machines of each risk level, so use weights of one half for both.",
                "The standardized rates are (5 + 30)/2 = 17.5% and (8 + 40)/2 = 24%. The adjusted difference is −6.5 points. This is the same as averaging the two within-stratum differences.",
            ],
            "The reversal comes from changing the weights. To recommend a new schedule you would still need evidence about how technicians assign inspections and whether the two strategies are comparable within each risk level.",
        ),
        experiment(
            "How does the intended population change the estimate?",
            "At a second factory, 5% of inspected low-risk machines and 30% of inspected high-risk machines break down. The corresponding rates without inspection are 7% and 42%. Vary the share of high-risk machines in the target population.",
            """for high in [0, 0.25, 0.5, 0.75, 1]:
    inspected = 5 * (1-high) + 30 * high
    comparison = 7 * (1-high) + 42 * high
    print(high, f"{inspected:.2f}", f"{comparison:.2f}",
          f"{inspected-comparison:.2f}", sep=" | ")""",
            ("High share", "With (%)", "Without (%)", "Gap (pts)"),
            [(0, "5.00", "7.00", "-2.00"), (0.25, "11.25", "15.75", "-4.50"),
             (0.5, "17.50", "24.50", "-7.00"), (0.75, "23.75", "33.25", "-9.50"),
             (1, "30.00", "42.00", "-12.00")],
            "The difference grows in magnitude as the high-risk share increases because the high-risk gap is larger. A population with 75% high-risk machines has a standardized gap of −9.5 points even though the stratum rates are unchanged.",
            "Change the high-risk comparison rate from 42 to 28. Find the population where the standardized difference is zero. Which strata would you investigate before adopting a uniform policy?",
        ),
        problem(
            "Recognize a missing comparison group",
            "A factory is 70% low risk and 30% high risk. In the low-risk group, breakdown rates are 4% with inspection and 6% without. Every high-risk machine was inspected and 20% broke down. Can you calculate the standardized difference for the full factory from these observations? What comparison can you report?",
            "Write the two weighted averages and leave the unavailable rate as a variable. A missing cell has no observed denominator.",
            "The inspected rate standardized to the factory is 0.7 × 4% + 0.3 × 20% = 8.8%. The comparison rate would be 0.7 × 6% + 0.3 × x, where x is unknown. The full difference is therefore undetermined.",
            "You can report the low-risk association of −2 percentage points with its target population clearly identified. A full-factory estimate needs additional support for the high-risk comparison or explicit assumptions about that missing outcome. Assigning zero would invent evidence.",
        ),
    ),
    "distribution-shift": session(
        "Measure a shift with fixed bins, decompose a change in accuracy into population and within-group effects and decide what to investigate while labels are delayed.",
        explain(
            "A changing input mix can move a score",
            "A camera system processes indoor and outdoor images. A new installation changes the fraction taken outdoors. Even if accuracy within each setting stays constant, aggregate accuracy will change when the two settings have different error rates. This is one possible consequence of a change in the distribution of inputs.",
            "A different failure occurs if the mapping from inputs to targets changes. Imagine a new labeling rule that treats partially hidden defects differently. The incoming images could look identical while the correct labels change. That is a change in the conditional target distribution, often called concept drift. Monitoring only input frequencies would miss it.",
            "Choose fixed bins and compare normalized counts over comparable windows. Total variation is the sum of the positive changes in the bin probabilities, equivalently half the sum of all absolute changes. It tells you the largest difference in probability assigned to any union of those bins. Keep an explicit category for missing data. A moving bin boundary or dropped missing values can hide the shift you intended to measure.",
        ),
        worked(
            "Split an accuracy drop into two parts",
            "The reference window is 80% indoor and 20% outdoor. Accuracy is 95% indoors and 70% outdoors. The recent window is half indoor and half outdoor. After labels arrive, the new accuracies are 94% and 60%.",
            [
                "The input probabilities change by −0.30 and +0.30. Total variation is 0.30. The outdoor category alone has a 30-point increase in frequency.",
                "The original accuracy is 0.8 × 95% + 0.2 × 70% = 90%. If the accuracy of each setting stayed unchanged, the new mixture would yield 0.5 × 95% + 0.5 × 70% = 82.5%.",
                "The actual new accuracy is 0.5 × 94% + 0.5 × 60% = 77%. The new mixture accounts for a 7.5-point decline when the earlier rates are held fixed.",
                "The remaining 5.5 points come from the changes within settings, weighted by the new mix. The outdoor change contributes five points. Investigate lighting, label definitions and the outdoor device configuration.",
            ],
            "This decomposition uses the old rates first and the new weights second. Reversing that order can allocate the drop differently. State the convention and check whether the groups capture all important changes.",
        ),
        experiment(
            "Can accuracy fall when the histogram stays fixed?",
            "Use a reference with 20% outdoor images. Indoor accuracy stays at 98%. Compare a change in outdoor share, a change in outdoor accuracy and both together. The input monitor sees only the two setting labels.",
            """windows = [
    ("initial", 0.2, 0.8), ("mix", 0.6, 0.8),
    ("rate", 0.2, 0.5), ("both", 0.6, 0.5),
]
for name, outdoor, accuracy in windows:
    tv = abs(outdoor - 0.2)
    score = (1 - outdoor) * 0.98 + outdoor * accuracy
    print(name, f"{tv:.2f}", f"{score:.3f}", sep=" | ")""",
            ("Window", "Input TV", "Accuracy"),
            [("initial", "0.00", "0.944"), ("mix", "0.40", "0.872"),
             ("rate", "0.00", "0.884"), ("both", "0.40", "0.692")],
            "The rate-only change cuts accuracy by six points with zero measured drift in the setting mix. The other two windows have the same input distance but very different accuracy. You need outcome labels to tell them apart.",
            "Make outdoor accuracy equal to indoor accuracy in the mix window. Explain why the input alarm still fires. Then simulate a decline in indoor accuracy with the reference input mix.",
        ),
        problem(
            "Investigate a monitor that reports zero drift",
            "A temperature feature is monitored in just two bins, below 20 and at least 20. The reference contains equal counts at 10 and 21. The recent window contains equal counts at 10 and 39. Both windows have 200 readings. What does the monitor report? Propose a better test and explain what remains unknown.",
            "Compute the probability of each bin in each window. Then split the upper bin at a boundary between 21 and 39.",
            "The two-bin distributions are both [0.5, 0.5], so total variation is zero. With a fixed additional boundary at 30 they become [0.5, 0.5, 0] and [0.5, 0, 0.5]. The distance rises to 0.5.",
            "Track a high-temperature bin or a relevant upper quantile alongside the original monitor. Verify source units and compare against a similar operating period. Whether predictions degraded remains an empirical question for labeled observations.",
        ),
    ),
    "release": session(
        "Read tail latency alongside subgroup evidence, make a release decision under explicit gates and specify what would justify a retry.",
        explain(
            "A release is a decision under constraints",
            "A factory wants to replace a fault detector. Before scoring a candidate, decide which devices belong in the evaluation, how many known faults each group needs and what error rate can be tolerated. Define the latency budget at the point where the caller observes the response. Include preprocessing, queue time and serialization if the caller waits for them.",
            "A percentile is a statement about a distribution of requests. Under the nearest-rank convention, sort n observations and take item ceil(q × n) in one-based indexing for quantile q. A p95 gate can pass even when a few requests are very slow. With a small sample, the estimate is sensitive to a handful of observations. Report the sample count, workload and quantile convention so a colleague can repeat the measurement.",
            "A shadow run lets the candidate process representative inputs while the existing system handles decisions. After reviewing the evidence, a canary can send a limited fraction of real requests to the candidate. Decide who monitors it, what triggers rollback and how the previous version will be restored. A fast fallback matters most when the performance labels arrive hours after the requests.",
        ),
        worked(
            "Find the gate that blocks a faster candidate",
            "Require p95 at most 100 ms and recall at least 90% on each of two device families, with at least 50 known faults per family. A shadow run has 100 requests. Ninety-five take 60 ms and five take 240 ms. The candidate catches 96 of 100 faults in A and 19 of 20 in B.",
            [
                "The nearest-rank p95 is item 95, which takes 60 ms. It passes. The p99 is item 99, which takes 240 ms. That tail deserves investigation even though the agreed latency gate uses p95.",
                "The mean latency is (95 × 60 + 5 × 240)/100 = 69 ms. The mean alone would hide the five slow responses. Review their request sizes and queue times.",
                "Observed recall is 96% for A and 95% for B. Both percentages pass, but B has only 20 known faults. A complete evaluation needs at least 30 more from that family.",
                "Hold the release and continue collecting comparable labeled examples. If the next 30 include 26 detections, the total will be 45 of 50, just enough to pass the recall and count gates for B.",
            ],
            "Record which requirement failed, what evidence is needed for another decision and which version will handle live requests in the meantime.",
        ),
        experiment(
            "How many slow requests change a percentile?",
            "Keep the sample size at 100. Replace a few 35 ms responses with 250 ms responses. Find the first slow count that changes p95 and compare it with p99.",
            """from math import ceil

for slow in [0, 1, 2, 5, 6]:
    times = [35] * (100 - slow) + [250] * slow
    times.sort()
    p95 = times[ceil(0.95 * len(times)) - 1]
    p99 = times[ceil(0.99 * len(times)) - 1]
    print(slow, f"{sum(times)/len(times):.2f}",
          p95, p99, sep=" | ")""",
            ("Slow", "Mean ms", "p95 ms", "p99 ms"),
            [(0, "35.00", 35, 35), (1, "37.15", 35, 35), (2, "39.30", 35, 250),
             (5, "45.75", 35, 250), (6, "47.90", 250, 250)],
            "The second slow response changes p99. It takes six to change p95 because the first 95 observations still take 35 ms with five slow requests. Even with six slow requests the mean stays below 50 ms.",
            "Repeat with 20 requests, changing both the list length and the slow counts. Explain why p99 becomes the maximum. Then vary the slow latency while holding the slow count at one.",
        ),
        problem(
            "Respond to a canary failure",
            "A canary sends 5% of traffic to a new version. The agreed rule rolls it back when p95 exceeds 120 ms in two consecutive windows of at least 200 requests each. The windows contain 240, 180, 220 and 210 candidate requests with p95 values of 130, 160, 125 and 140 ms. An undersized window breaks the sequence. When does rollback trigger? Specify the next check.",
            "Apply the minimum sample count before testing the latency limit. Count consecutive eligible failures in chronological order.",
            "The first window exceeds the limit. The second has too few requests and resets the sequence. The third and fourth both qualify and exceed 120 ms. Roll back after window four and confirm that traffic returns to the previous version.",
            "Preserve the version, workload and latency traces for the investigation. Compare preprocessing and queue times with the baseline under the same load. Before retrying, repeat the shadow test with representative traffic and verify both the latency requirement and the subgroup checks.",
        ),
    ),
}
