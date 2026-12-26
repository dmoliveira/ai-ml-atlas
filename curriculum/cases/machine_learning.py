from . import case

CASES = [
    case(
        "conformal-prediction-intervals", "Put an interval around a power forecast", "Split conformal prediction",
        "Build a split conformal prediction interval from nine held-out errors. Test a change in load and see where the coverage assumption matters.",
        ["residuals", "distribution-shift"],
        "A model predicts a server will use 120 watts. A planner wants an interval with 80% marginal coverage. Which errors may be used to choose its width?",
        "Freeze the regression model before opening a separate calibration set. For each calibration example, take the absolute difference between the reading and the frozen prediction. Here nine absolute errors in watts are 1, 1, 2, 2, 2, 3, 3, 4 and 7. Do not use errors from fitting the model. Keep two small evaluation sets untouched until the radius is fixed.",
        "Use the finite-sample order statistic. With n calibration rows and target coverage c, select the ceiling of (n + 1)c, counting from one. The extra position accounts for a new score joining the ordered sample. Under exchangeability of the calibration and future scores, the new rank is symmetric among the n + 1 positions, with ties handled conservatively. A rank beyond n requires an unbounded interval in this simple construction.",
        "rank = ⌈(n + 1) × coverage⌉\ninterval = [prediction − radius, prediction + radius]",
        """from math import ceil, inf

calibration = [1, 1, 2, 2, 2, 3, 3, 4, 7]
coverage = 0.8
rank = ceil((len(calibration) + 1) * coverage)
radius = (sorted(calibration)[rank - 1]
          if rank <= len(calibration) else inf)

def covered(errors):
    return 100 * sum(abs(e) <= radius for e in errors) / len(errors)

ordinary = [0, 2, -3, 4, 6]
hot = [2, 4, -5, 6, 8]
rows = [("Target", 100 * coverage), ("Ordinary", covered(ordinary)),
        ("Hot rack", covered(hot))]""",
        "Coverage (%)", [("Target", 80), ("Ordinary", 80), ("Hot rack", 40)],
        "The rank is 8 and the eighth error is 4 watts. Around 120 watts the interval runs from 116 to 124 inclusive. Four of five ordinary errors fall inside. Only two of five hot-rack errors do. Both holdouts are deliberately small, so a single observation moves either percentage by 20 points.",
        "Report interval width alongside coverage. If the hot rack is a different deployment population, collect a fresh representative calibration sample and reserve new examples for testing. Describe whether the goal concerns all servers together or each thermal regime separately.",
        "Marginal coverage is a repeated-sampling property across exchangeable cases. It does not promise a particular fraction in every small test batch, on each rack or at every input. Temporal dependence or a shift to hotter conditions may break the assumption.",
        "Raise the target to 90% and then 95%. Can nine calibration scores support a finite radius at both targets with this rule?",
        "At 90% the rank is 9, the radius is 7 and the interval is [113, 127]. At 95% the rank is 10. Returning infinity covers every finite example here but gives no useful bound. At least 19 calibration scores are needed for a finite rank at 95%.",
        ("Angelopoulos and Bates · A gentle introduction to conformal prediction", "https://arxiv.org/abs/2107.07511"),
    ),
    case(
        "roc-auc-at-a-fixed-budget", "The better ROC AUC misses the first alarm", "ROC AUC and operating points",
        "Compute ROC AUC from positive-negative pairs. Compare two rankings when an operator can tolerate no false alarms, then change the budget.",
        ["macro-micro", "thresholds"],
        "Which detector should run when operators reject any threshold that produced a false alarm on validation?",
        "Two detectors score the same ten validation events. The rankings below run from highest to lowest score. P denotes a real fault and N a non-fault. There are no ties. Detector A puts a single negative first, then all four positives. Detector B puts two positives first but ranks the other two last. Predict which one wins on area under the ROC curve before counting pairs.",
        "With distinct scores, ROC AUC is the fraction of positive-negative pairs in which the positive ranks higher. There are 4 × 6 = 24 pairs. A different quantity answers the operator’s question. Sweep a threshold down the list, accepting a prefix, and keep the largest recall before crossing the false-positive budget. The empty prefix is allowed.",
        "AUC = correctly ordered pairs / (positives × negatives)\nrecall = detected positives / all positives",
        """a = "NPPPPNNNNN"
b = "PPNNNNNNPP"
budget = 0

def auc(order):
    wins = sum(order[i+1:].count("N")
               for i, kind in enumerate(order) if kind == "P")
    return wins / (order.count("P") * order.count("N"))

def recall(order, limit):
    hits = false_alarms = 0
    for kind in order:
        false_alarms += kind == "N"
        if false_alarms > limit:
            break
        hits += kind == "P"
    return hits / order.count("P")

rows = [("A AUC", auc(a)), ("B AUC", auc(b)),
        ("A recall", recall(a, budget)), ("B recall", recall(b, budget))]""",
        "Score from 0 to 1", [("A AUC", 20/24), ("B AUC", 0.5), ("A recall", 0), ("B recall", 0.5)],
        "A wins 20 pairs because each positive beats five negatives. B wins 12. At zero false alarms, however, A must accept nothing. B can catch two of the four faults. A global ordering score and a local operating constraint lead to different choices.",
        "For this validation constraint, choose B and freeze a threshold that includes its first two results. Measure that fixed score threshold on fresh labeled data. A ranking alone tells you where to cut this list but cannot tell you which numerical threshold to deploy.",
        "Zero observed false alarms in six negative cases provides weak evidence about the population rate. Budget counts also depend on traffic volume. Set the unit of the budget and report uncertainty. For tied scores, move the entire tied group together and give tied pairs half credit in AUC.",
        "Change the budget to one. Predict which detector becomes preferable and whether either AUC changes.",
        "A can now include the first five events, catching all four faults. B reaches only two faults before a second negative would enter. The underlying rankings are unchanged, so both AUC values remain the same.",
        ("scikit-learn · ROC AUC score", "https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html"),
    ),
    case(
        "target-encoding-leakage", "When a category reveals its own answer", "Cross-fitted target encoding",
        "Encode categories using label averages and expose a subtle training leak. Compare in-sample, cross-fitted and smoothed estimates in pure Python.",
        ["tree-depth", "pipeline"],
        "A rare category predicts the label almost perfectly on training data. Is it useful information or a shortcut through the target column?",
        "Eight historical repairs belong to four equipment families. A binary label records whether each repair took more than an hour. A target encoder replaces each family ID with its observed proportion of long repairs. To isolate the encoding effect, use that proportion itself as a probability forecast. We will measure mean squared probability error, also called the binary Brier score.",
        "First compute each mean with the current label included. Then split the first observation from each family into one fold and the second into another. Encode each row using the opposite fold only. This is cross-fitting. In a third run add one prior observation with a fixed long-repair probability of 0.5. The prior is specified before examining the eight labels.",
        "smoothed estimate = (sum of training labels + k × prior) / (training count + k)",
        """families = "AABBCCDD"
labels = [1, 1, 0, 0, 1, 0, 0, 1]
prior = 0.5

def brier(cross_fit, k):
    errors = []
    for i, family in enumerate(families):
        train = [y for j, y in enumerate(labels)
                 if families[j] == family
                 and (not cross_fit or i % 2 != j % 2)]
        p = (sum(train) + k * prior) / (len(train) + k) if train else prior
        errors.append((labels[i] - p)**2)
    return sum(errors) / len(errors)

rows = [("Own row included", brier(False, 0)),
        ("Cross-fitted", brier(True, 0)),
        ("Cross-fit + prior", brier(True, 1)),
        ("Fixed prior", sum((y-prior)**2 for y in labels) / len(labels))]""",
        "Mean squared probability error", [("Own row included", 0.125), ("Cross-fitted", 0.5), ("Cross-fit + prior", 0.3125), ("Fixed prior", 0.25)],
        "For C and D, the labels within each pair disagree. Including the current row makes each estimate 0.5. Removing it makes the only other label the forecast, which is wrong with certainty in all four mixed-family rows. For A and B the pair agrees. Shrinkage lessens the confident mistakes but also weakens those correct estimates.",
        "On these folds the constant prior beats both honest category forecasts. Try more data or another feature before trusting rare IDs. When evaluating a downstream tree, fit the encoding procedure inside each outer training split and transform unseen rows using training information alone.",
        "Cross-fitting is not a guarantee of low error. The folds must reflect the intended use. If the goal is a brand-new family, both entries from a family belong on the same side of a split. If time matters, never encode an early repair using a future label.",
        "Change the third row of results to k = 3. Predict the two probabilities after observing a single label. Does the smoothed estimate beat the prior?",
        "The estimates are 0.375 and 0.625. Four squared errors are 0.375² and four are 0.625², averaging 0.265625. The difference has narrowed, but 0.25 is still lower.",
        ("scikit-learn · Target encoding with internal cross-fitting", "https://scikit-learn.org/stable/auto_examples/preprocessing/plot_target_encoder_cross_val.html"),
    ),
    case(
        "pca-and-measurement-units", "Can changing units rotate a PCA axis?", "PCA and feature scaling",
        "Solve a two-feature PCA problem by hand. Change meters to centimeters, reconstruct the data and decide which measure of error matters.",
        ["principal-components", "scaling"],
        "A compression system stores only one principal component. A change in the unit used for position makes every temperature reading disappear from the reconstruction. Why?",
        "A moving sensor records position in meters and temperature deviation in degrees. The four possible readings are every combination of positions −1 and +1 with temperatures −3 and +3. Each occurs once. Both columns have mean zero. Their products cancel in pairs, so the covariance matrix has zero off-diagonal entries.",
        "In this special case the two axes are already principal directions. The first component follows whichever column has larger numerical variance. Reconstructing with that component preserves one coordinate and replaces the other by its mean. Compute the retained variance fraction in each unit system. Then compare retained information about temperature, which is what the operator needs.",
        "explained fraction = max(position variance, temperature variance) / sum of both variances",
        """points = [(x, t) for x in (-1, 1) for t in (-3, 3)]

def retain(scale):
    n = len(points)
    vx = sum((x*scale)**2 for x, _ in points) / n
    vt = sum(t**2 for _, t in points) / n
    if vx == vt:
        raise ValueError("Tied eigenvalues: choose an axis explicitly")
    overall = 100 * max(vx, vt) / (vx + vt)
    return overall, (100 if vt > vx else 0)

m, tm = retain(1)
unit_scale = 100
scaled, ts = retain(unit_scale)
rows = [("Overall, meters", m), ("Temperature, m", tm),
        ("Overall, rescaled", scaled), ("Temp., rescaled", ts)]""",
        "Variance retained (%)", [("Overall, meters", 90), ("Temperature, m", 100), ("Overall, rescaled", 1000000/10009), ("Temp., rescaled", 0)],
        "In meters the variances are 1 and 9. The first component preserves temperature exactly and explains 90% of the total. In centimeters the position variance is 10,000. The leading component now explains about 99.91% overall, yet reconstruction replaces all temperatures with zero. Their root mean squared error is 3 degrees.",
        "Specify a tolerated error in physical units for each signal before choosing a compression metric. Standardization can prevent a unit change from silently setting the priorities. It cannot decide which sensor matters more to the downstream task.",
        "The shortcut of comparing two variances works here because covariance is exactly zero. For correlated measurements a principal component can mix both coordinates. Explained percentages use different denominators after rescaling, so a larger number is not evidence of better physical reconstruction.",
        "Use scale 3 instead of 100. Why should the code refuse to choose a unique first axis? What happens just below and above that scale?",
        "Both variances are 9 and the off-diagonal entries vanish. Every unit direction then explains 50%. Just below 3 temperature wins, just above it position wins. A tied spectrum makes a unique direction unjustified.",
        ("scikit-learn · How scaling changes PCA", "https://scikit-learn.org/stable/auto_examples/preprocessing/plot_scaling_importance.html"),
    ),
]
