from curriculum import L

title = "Responsible ML systems"
summary = "Audit a model, monitor drift and defend a release or rollback decision."
libraries = ["pandas", "NumPy", "scikit-learn", "Matplotlib"]
requires = [3, 7, 9]
reading = [
    ["Google · Rules of ML", "https://developers.google.com/machine-learning/guides/rules-of-ml"],
    ["Fairlearn · Assessing fairness", "https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html"],
    ["NIST · Confidence intervals for proportions", "https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm"],
    ["Hernán & Robins · Causal inference", "https://miguelhernan.org/whatifbook"],
    ["PyTorch · Reproducibility", "https://docs.pytorch.org/docs/stable/notes/randomness.html"],
    ["Mitchell et al. · Model Cards for Model Reporting", "https://arxiv.org/abs/1810.03993"],
    ["Google · Monitoring ML pipelines", "https://developers.google.com/machine-learning/crash-course/production-ml-systems/monitoring"],
]
project = "Write a release audit"
brief = "A sensor classifier will move to a new factory. Build a reproducible evaluation report with subgroup counts, distribution shift, test quality and a documented decision rule."
milestones = [
    "Freeze feature order, units, seed and model parameters. Define a baseline, slice metric and stop condition before scoring.",
    "Evaluate a reference batch and a shifted batch. Report uncertainty for small slices and separate feature drift from labeled performance.",
    "Write a model card and defend a release or a hold. Define a monitoring interval, who investigates, a fallback and a retest criterion."
]
lessons = [
    L("reproduction", "Make a run reproducible",
      "A result is much easier to trust when another person can regenerate it. Save the data version, feature order, split identifiers, code revision, environment, random seeds and metric definition. A model file alone rarely explains a score.",
      "Use independent random streams for splitting and model initialization so one code change does not quietly change another comparison. Seed control reduces variation but cannot guarantee identical floating-point results across software or devices. Define tolerances and repeat across seeds.",
      "paired comparison = same inputs + same split + same scoring rule",
      "Two methods report 86% and 84% accuracy on different 100-example splits. The two-point gap might reflect split difficulty. Evaluate both on the same examples and inspect the cases where predictions disagree.",
      """from random import Random
def split(seed):
    ids = list(range(12))
    Random(seed).shuffle(ids)
    return ids[:8], ids[8:]

a, b = split(41)
assert set(a).isdisjoint(b)
print(a, b, (a,b) == split(41))""",
      "Reorder the source records and replay the same seed. Explain why saving stable example identifiers is stronger than saving only the seed.",
      ("What makes the most informative single addition to a comparison with undocumented splits?", "The exact training and evaluation identifiers", "More decimal places in the scores", "A screenshot without configuration", "Stable identifiers reveal whether the same examples were compared and whether any appeared in both groups. Use synthetic or approved public IDs for shared reports."),
      [(f"Compare {m} models on {f} fixed folds across 3 training seeds. How many fits are required without a final refit?", m*f*3, f"Every model needs {f} × 3 fits. Multiply by {m}.") for m,f in ((2,5),(4,3),(5,4),(3,3))]),

    L("data-contracts", "Validate data at the boundary",
      "A model expects particular columns, units, meanings and time windows. A data contract turns those expectations into checks. A temperature suddenly reported in a different unit may still be a valid number while completely changing the prediction.",
      "Distinguish invalid structure from a surprising but possible observation. Reject or isolate structural violations. Investigate shifts in valid measurements. Test that training and serving apply the same transformations to a small reference batch. Keep unnecessary personal fields out of examples and logs.",
      "invalid rate = rejected rows / inspected rows",
      "An input contract requires load as a fraction between 0 and 1. Values [0.3, 60, None, 0.8] contain one unit violation and one missing value. Rejecting both produces an invalid rate of 2/4.",
      """from math import isfinite
def valid(x):
    return type(x) in (int, float) and isfinite(x) and 0 <= x <= 1

batch = [0.3, 60, None, 0.8, True, float("nan")]
print("Invalid positions:", [i for i,x in enumerate(batch) if not valid(x)])""",
      "Add boundary tests for 0 and 1, numeric strings and infinity. Propose a separate explicit conversion step for sources that report percentages.",
      ("Why reject a bare 60 when the contract specifies a fraction?", "Its unit or meaning is ambiguous at this boundary", "Large values must always be deleted", "All integer inputs are invalid", "A named source conversion can safely convert percentages. Guessing the intended unit row by row can hide upstream defects."),
      [(f"Of {n} records, {a} fail the contract. What percentage is invalid?", 100*a/n, f"Divide {a} by {n} and multiply by 100.") for n,a in ((40,2),(50,6),(200,3),(1000,8))]),

    L("slice-audit", "Inspect uneven performance",
      "A high overall score can hide differences between groups. Start with a specific harm, identify who can experience it and choose a metric that reflects that harm. Always report the underlying counts, especially when some groups are small.",
      "For missed equipment faults, compare recall conditioned on true faults across device models. Other settings require other questions, stakeholder input and attention to how labels were collected. A small numerical gap on one metric is insufficient to certify that a system is fair.",
      "recall gap = largest group recall − smallest group recall",
      "Model A detects 90 of 100 faults on one device family and 6 of 10 on another. Aggregate recall is 96/110 ≈ 87.3%. The group recalls are 90% and 60%, a 30 percentage point gap.",
      """groups = {"A": (90,100), "B": (6,10)}
recalls = {k: a/n for k,(a,n) in groups.items() if n}
print(recalls)
print("Point gap:", round(100*(max(recalls.values())-min(recalls.values())),2))""",
      "Add one success to the smaller group without changing its total. Compare the change with one extra success in the larger group. Explain the importance of uncertainty intervals.",
      ("A group has no observed positives. How should its recall be reported?", "Undefined, with a count of zero positives", "Automatically 100%", "Automatically the overall recall", "There is no positive denominator. A blank rate plus counts makes the lack of evidence visible."),
      [(f"Group recalls are {a}% and {b}%. What is the absolute gap in percentage points?", abs(a-b), f"Subtract the smaller percentage from the larger. The answer is {abs(a-b)} points.") for a,b in ((88,72),(95,90),(66,82),(73,45))]),

    L("causal", "Separate prediction from intervention",
      "Machines receiving more maintenance might also fail more often. Perhaps technicians prioritize machines already showing warning signs. A predictive association does not by itself tell you whether scheduling another service visit will reduce failures.",
      "A confounder can affect both treatment assignment and outcomes. Comparing within risk strata and averaging with a common target distribution can reduce measured confounding. A causal interpretation additionally needs assumptions about unmeasured factors, overlap and consistent interventions.",
      "standardized difference = Σₛ weightₛ × (treated rateₛ − comparison rateₛ)",
      "For low risk machines, rates are 2% with service and 4% without. For high risk machines they are 20% and 26%. With an equal risk mix, the standardized difference is (−2 − 6)/2 = −4 percentage points.",
      """treated, comparison = [2, 20], [4, 26]
def rate(values, high_share):
    return values[0]*(1-high_share) + values[1]*high_share

print("Unadjusted:", rate(treated,.9) - rate(comparison,.1))
print("Standardized:", rate(treated,.5) - rate(comparison,.5))""",
      "Change the target population to 80% high risk. Identify one pre-service variable that could still confound both decisions and outcomes.",
      ("Why might an unadjusted comparison reverse the within-group pattern?", "The groups have different underlying risk mixtures", "A percentage can never be averaged", "Service records are always randomized", "A larger fraction of high-risk machines among serviced units can outweigh better within-risk rates. Investigate assignment and measurement before attributing cause."),
      [(f"Two equally weighted strata have treated-minus-control differences of {a} and {b} percentage points. What is the standardized difference?", (a+b)/2, f"Multiply each difference by 0.5 and add, keeping the signs.") for a,b in ((-2,-8),(-4,2),(5,1),(3,-3))]),

    L("distribution-shift", "Monitor change without labels",
      "A deployed model sees a stream of new inputs. You may notice a change in their distribution before labels arrive. Measure the change and investigate what caused it. An input shift is an alarm to inspect, not proof that predictions have failed.",
      "Covariate shift concerns the feature distribution. Concept drift changes the conditional relationship between inputs and target. The latter can occur while the input histogram looks stable. Use reference bins, comparable windows and delayed labeled checks. Normal seasonal cycles can trigger false alarms.",
      "total variation for binned data = ½ Σ |pᵢ − qᵢ|",
      "A reference histogram has probabilities [0.6, 0.3, 0.1]. A recent window has [0.4, 0.3, 0.3]. Absolute differences sum to 0.4, so total variation is 0.2. It does not identify the direction of any accuracy change.",
      """ref, live = [60, 30, 10], [80, 60, 60]
p = [x/sum(ref) for x in ref]
q = [x/sum(live) for x in live]
print("Variation:", round(sum(abs(a-b) for a,b in zip(p,q))/2, 3))""",
      "Double every recent count. Then move all observations into a single bin. Describe which change matters after normalization and what a coarse bin could hide.",
      ("Can an unchanged feature distribution rule out concept drift?", "No, the target relationship can change", "Yes, feature counts determine every label", "Yes, if the batch is large", "Two time periods can have identical feature frequencies and different conditional probabilities of the target. Confirm using labels."),
      [(f"Two-bin distributions are [{a/10:g}, {(10-a)/10:g}] and [{b/10:g}, {(10-b)/10:g}]. What is total variation?", abs(a-b)/10, f"The bin differences each have magnitude {abs(a-b)/10:g}. Add both and divide by two.") for a,b in ((7,4),(8,3),(4,4),(9,1))]),

    L("release", "Make a release decision",
      "A useful release decision combines predictive quality with reliability, response time, known limitations and a way to reverse course. Write the stop conditions before looking at the final results. Make it clear who will investigate if those limits are crossed.",
      "Describe intended use, training population, failure modes and unsupported settings in a model card. Measure tail latency on representative requests including preprocessing. A shadow evaluation can observe a candidate without letting it control decisions. A small canary rollout then limits initial exposure.",
      "nearest-rank p95 = sorted latency at one-based rank ceil(0.95n)",
      "For 20 requests, the nearest-rank 95th percentile is item 19. If the two slowest times are 120 and 300 milliseconds, p95 is 120. A limit of 100 fails even if the mean is small.",
      """from math import ceil
ms = [20]*18 + [120, 300]
p95 = sorted(ms)[ceil(0.95*len(ms))-1]
gates = {"latency": p95 <= 100, "recall": 0.93 >= 0.9}
print("Mean:", sum(ms)/len(ms), "p95:", p95)
print("Release" if all(gates.values()) else "Hold", gates)""",
      "Change just the slowest request and explain why p95 might stay fixed. Add a maximum or p99 gate, a fallback and a condition for retrying the release.",
      ("A candidate fails a predeclared reliability gate while accuracy improves. What is the defensible default?", "Hold it, document the failure and investigate", "Hide the failing metric", "Change the gate after seeing the score", "The gate represents an agreed requirement. Investigate and retest any fix. A requirement change deserves an explicit new decision."),
      [(f"Under the nearest-rank convention, which one-based rank gives p95 for {n} requests?", (95*n+99)//100, f"Take the ceiling of 0.95 × {n} = {n*.95:g}.") for n in (20,40,50,101)])
]
