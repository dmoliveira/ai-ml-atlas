from curriculum import L

title = "Experiments & metrics"
summary = "Design a fair test and find out what an accuracy score leaves out."
libraries = ["scikit-learn", "NumPy", "Matplotlib"]
requires = [1, 2]
reading = [
    ["scikit-learn · Avoiding leakage", "https://scikit-learn.org/stable/common_pitfalls.html"],
    ["scikit-learn · Cross-validation", "https://scikit-learn.org/stable/modules/cross_validation.html"],
    ["scikit-learn · Calibration", "https://scikit-learn.org/stable/modules/calibration.html"],
]
project = "Audit a fault detector"
brief = "An alarm classifier looks excellent in a random split. Check whether it can generalize to a machine it has never seen and decide what errors cost."
milestones = [
    "Compare random and group-disjoint splits. Quantify device overlap before interpreting either score.",
    "Fit scaling inside a pipeline. Use validation machines to choose a threshold under a five-to-one miss penalty.",
    "Freeze the rule, report the test confusion matrix and estimate the cost per 100 readings. Explain which deployment this test represents."
]
lessons = [
    L("honest-splits", "Train, validate, test",
      "Imagine a classifier that spots a rough bearing from sound. A random split of audio clips might put the same machine in training and testing. If your next customer brings a new machine, this test answers the wrong question.",
      "Training fits parameters. Validation supports choices such as model size. A reserved test set estimates performance after those choices are frozen. Split by the unit that will be new, such as a device, location or future week. Document the split before comparing methods.",
      "new-device test → train device IDs ∩ test device IDs = ∅",
      "Clips from A, B and C can train the model. Use D for validation and E for the final test. An extra clip from A in the test set breaks this design, even when the recording itself is unique.",
      """ids = ["A", "A", "B", "B", "C", "C"]
train, test = ids[::2], ids[1::2]
print("Shared after alternating:", sorted(set(train) & set(test)))
print("Shared after grouping:", sorted(set(ids[:4]) & set(ids[4:])))""",
      "Add a fourth machine. Reserve one whole machine for validation and one for testing. Assert all three pairwise intersections are empty.",
      ("You adjust the model after each look at the test score. What has the test set become?", "Another validation set", "A larger training sample automatically", "An unbiased final estimate", "The choices now depend on those test labels. Reserve fresh cases to estimate the selected model’s performance."),
      [(f"Each of {n} devices yields 12 clips. Reserve {m} device{'' if m == 1 else 's'} for validation and 2 for testing. How many training clips remain?", (n-m-2)*12, f"Keep devices together. There are {n-m-2} training devices with 12 clips each.") for n,m in ((8,1),(12,3),(10,2),(15,4))]),

    L("pipeline", "Fit preprocessing once",
      "Preprocessing learns from data too. Even when the labels are hidden, a mean calculated on future observations can leak information. A pipeline binds the transformation and estimator together so the same fitting boundary applies to both.",
      "Fit the scaler on the current training fold. Reuse its stored statistics for validation and production. Recomputing the mean on every arriving batch also makes the same observation change its representation depending on its neighbors.",
      "centered validation value = validation value − training mean",
      "Training readings [2, 4] have mean 3. A validation reading of 12 becomes 9. Fitting on all three would subtract 6 instead. Neither the algorithm nor the labels changed, but the experiment did.",
      """from statistics import mean
train, valid = [2, 4], [12]
center = mean(train)
print("Training center:", center)
print("Transformed:", [v-center for v in valid])
print("Leaky center:", mean(train + valid))""",
      "Append 120 to validation and compare the transformed value for 12. Which version is independent of the new batch?",
      ("Where should imputation be fitted during cross-validation?", "Inside each training fold", "Once on every available row", "On the held-out fold only", "Every fold simulates a new fit. Letting its held-out rows determine a fill value contaminates that simulation."),
      [(f"Training values are {x} and {x+4}. After mean centering, what does a new value of {y} become?", y-x-2, f"The training mean is {x+2}. Subtract it from {y}.") for x,y in ((1,10),(4,2),(11,15),(6,19))]),

    L("confusion", "Precision and recall",
      "A factory finds one defect in every hundred parts. A system that calls every part perfect is ninety nine percent accurate and catches nothing. A confusion matrix separates the ways a classifier can be right or wrong.",
      "Name the positive class first. True positives are caught defects. False positives are good parts flagged by mistake. False negatives are missed defects. Precision asks how trustworthy an alarm is. Recall asks how many actual defects get caught.",
      "precision = TP / (TP + FP)     •     recall = TP / (TP + FN)",
      "The line flags 12 parts. Nine are defective and another six defects slip past. Precision is 9/12 = 75%. Recall is 9/15 = 60%. The 12 alarms and 15 real defects are different groups.",
      """truth = [1, 1, 1, 0, 0, 0]
alarm = [1, 0, 1, 1, 0, 1]
tp = sum(t*a for t, a in zip(truth, alarm))
print("Precision:", tp/sum(alarm))
print("Recall:", tp/sum(truth))""",
      "Flag every part, then flag none. Replace each division with a function that returns None for an empty denominator. Interpret both results.",
      ("Which count directly lowers recall if true positives stay fixed?", "More missed defects", "More correctly rejected good parts", "More false alarms alone", "Misses increase the denominator of recall. False alarms affect precision and the workload of inspectors."),
      [(f"A detector catches {a} of {b} real defects and sends 5 false alarms. What is recall as a percentage?", 100*a/b, f"Recall uses the {b} actual defects. Compute 100 × {a}/{b} and ignore false alarms for this metric.") for a,b in ((7,10),(12,20),(18,24),(9,25))]),

    L("thresholds", "Thresholds and error costs",
      "A classifier produces a score. A decision rule turns it into an action. Lowering the alarm threshold includes more examples. This can recover missed defects and send more good parts to inspection at the same time.",
      "Specify a cost for each kind of error before selecting a threshold. A score can rank examples usefully even when it is a poor probability. Choose the operating point on validation data. Report its consequences on untouched test cases.",
      "total cost = cost of a miss × FN + cost of a false alarm × FP",
      "At a high threshold there are three misses and two false alarms. At a lower one there is one miss and seven false alarms. If a miss costs five units and a false alarm costs one, the totals are 17 and 12.",
      """scores = [0.1, 0.4, 0.6, 0.9]
truth = [0, 1, 0, 1]
for cut in [0.3, 0.5, 0.8]:
    miss = sum(t and s < cut for t,s in zip(truth,scores))
    false = sum(not t and s >= cut for t,s in zip(truth,scores))
    print(cut, "cost", 5*miss + false)""",
      "Change the false alarm cost from 1 to 8. Which threshold now wins? Try a cutoff exactly equal to a score.",
      ("With fixed scores and a ≥ rule, lowering the cutoff can do what?", "Increase or preserve recall", "Always increase precision", "Turn a current positive decision into a negative", "Every previously flagged example remains flagged. Recall cannot fall when there are actual positives. Precision can move either way."),
      [(f"A miss costs {a} points. Each false alarm costs 2. The detector records {m} miss{'' if m == 1 else 'es'} and 3 false alarms. What is the total cost?", a*m+6, f"Misses cost {a*m} and false alarms cost 6. Add the two contributions.") for a,m in ((5,2),(8,3),(3,4),(10,1))]),

    L("cross-validation", "Cross-validation and uncertainty",
      "One split can flatter a model by chance. In cross validation, a different fold takes the validation role each round. Evaluating two models on the same folds lets you compare them under the same easy and difficult conditions.",
      "The training sets overlap, so fold scores are dependent. Their spread is descriptive and does not directly give an independent sample confidence interval. Use grouped or time ordered folds where appropriate. Keep a final test or use an outer loop when tuning many settings.",
      "paired gain = mean of (score Bᵢ − score Aᵢ)",
      "Model A scores 70, 85 and 82 percent. Model B scores 72, 84 and 87. The paired differences are +2, −1 and +5 percentage points. Their average is +2. B still loses on one fold.",
      """from statistics import mean
a, b = [70, 85, 82], [72, 84, 87]
gain = [y-x for x,y in zip(a,b)]
print("Gains:", gain)
print("Mean gain:", mean(gain), "points")""",
      "Replace the last B score with 75. Explain why reporting all the paired differences changes the story a reader hears.",
      ("Why reuse identical folds for A and B?", "It separates model differences from split difficulty", "It makes fold scores independent", "It guarantees the better model in production", "The same examples appear in each paired evaluation. The training sets still overlap, and a future population can still differ."),
      [(f"Paired gains on three folds are {x}, {x-3} and {x+6} points. What is the mean gain?", x+1, f"The gains sum to {3*x+3}. Divide by three and report percentage points.") for x in (-2,0,3,8)]),

    L("calibration", "Can you trust a probability?",
      "Among predictions near eighty percent, a well calibrated system should be correct about the positive event roughly eighty percent of the time. Calibration measures frequency agreement. A system can rank examples well while sounding much too certain.",
      "A reliability plot groups similar probabilities and compares their mean with the observed positive fraction. Small groups are noisy. The Brier score averages squared probability errors over individual observations. It reflects both calibration and the ability to separate outcomes.",
      "Brier score = mean of (pᵢ − yᵢ)²",
      "For probabilities [0.8, 0.8] and labels [1, 0], the observed rate is 0.5 and the probability gap is 0.3. Squared errors are 0.04 and 0.64, giving a Brier score of 0.34.",
      """from statistics import mean
p, y = [0.8, 0.8], [1, 0]
print("Gap:", round(mean(p)-mean(y), 3))
print("Brier:", round(mean((a-b)**2 for a,b in zip(p,y)), 3))""",
      "Try [0.5, 0.5] and [0.9, 0.1]. Compare the overall gap and score. Why is one coarse bin insufficient?",
      ("A group averages 90% predicted probability and 60% positives. What does it suggest?", "Overprediction in this group", "Perfect calibration", "A ranking failure is certain", "The forecast exceeds the observed rate by 30 points. Check sample size before generalizing and examine ranking separately."),
      [(f"An event has label {y} and forecast {p/10:.1f}. What is its squared probability error?", round((p/10-y)**2,2), f"Subtract {y} from {p/10:.1f}, then square the difference to get {((p/10-y)**2):.2f}.") for p,y in ((7,1),(6,0),(2,1),(1,0))])
]
