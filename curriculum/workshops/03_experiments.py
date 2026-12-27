from . import workshop


WORKSHOPS = {
    "honest-splits": workshop(
        "scikit-learn", "Separate a forecast origin from the last training label",
        (
            "A maintenance model predicts whether a machine will fail in the next three days. A row stamped day t can be formed from measurements at that time, but its target requires observations through day t + 3.",
            "Use 12 daily rows numbered zero through 11. TimeSeriesSplit produces three validation folds of size two. The last fold begins at day ten. At the start of that day, the team can use outcomes only through day nine.",
            "The gap parameter excludes rows just before each test block. For the final split, count the training rows whose targets would still be unknown at the start of day ten. The measurement date and the date when a label becomes available play different roles.",
        ),
        ("Excluded days", "Training rows", "Unavailable labels"),
        [("Gap 0", 10, 3), ("Gap 1", 9, 2), ("Gap 2", 8, 1), ("Gap 3", 7, 0)],
        (
            "Which gap keeps the most training rows while ensuring that every training label is known before the final test block?",
            "Day six is the last training origin whose three-day target ends by day nine.",
            "Gap 3",
            "With no gap, the training origins are zero through nine. The targets for origins seven, eight and nine use outcomes through days ten, 11 and 12. Leaving out the last three origins makes six the final training origin.",
            "The earliest training rows in each fold remain usable. The split checks both the chronological order of the inputs and the availability of their targets. A chronological split with no gap would pass the first check and fail the second.",
        ),
        (
            "Suppose the decision is made after the day-ten outcomes arrive. Keep the test origin at ten and allow labels ending at ten. Which gap now suffices?",
            "The final usable training origin becomes seven, since 7 + 3 = 10. A gap of two is sufficient under this revised timing convention. The decision-time definition must match the actual service.",
        ),
        """import numpy as np
from sklearn.model_selection import TimeSeriesSplit

days = np.arange(12)
horizon = 3
rows = []
for gap in range(4):
    splits = TimeSeriesSplit(n_splits=3, test_size=2, gap=gap)
    train, test = list(splits.split(days))[-1]
    unavailable = (days[train] + horizon >= days[test[0]]).sum()
    rows.append((f"Gap {gap}", len(train), unavailable))""",
    ),
    "pipeline": workshop(
        "scikit-learn", "Keep an unseen category distinct from a known one",
        (
            "A pipeline receives station codes A, A, B and C in training. In production, a new code D appears. A one-hot encoder usually creates a column for each category. Its handling of unknown inputs determines whether D can be distinguished from a known station.",
            "Fit three encoders on the training codes and transform only A and D. With handle_unknown='ignore', an unseen category becomes an all-zero row. Dropping the first column also gives the reference category an all-zero row.",
            "A third encoder pools categories with fewer than two training examples. It sends unfamiliar codes into that group when it exists. Compare the output width and the number of coordinates that differ between the encodings of A and D.",
        ),
        ("Encoding", "Output columns", "Differing coordinates"),
        [("Full", 3, 1), ("Drop first", 2, 0), ("Pool rare", 2, 2)],
        (
            "Which encoder uses just two columns while keeping A and D distinguishable?",
            "The dropped reference is A. An all-zero row for D can coincide with the reference row.",
            "Pool rare",
            "The full encoder maps A to [1, 0, 0] and D to [0, 0, 0]. Dropping A gives both rows [0, 0]. You may see a warning for the unknown code in that run. The pooled encoder maps A to [1, 0] and D to [0, 1].",
            "Pooling works because B and C each have frequency one. The learned infrequent group has a dedicated column. If every category met the minimum frequency, there would be no such group to receive D.",
        ),
        (
            "Add another B and another C to the training data. How do the pooled columns and the encoding of D change?",
            "Now all three categories occur twice. The pooled encoder has three columns and no infrequent group. D becomes all zeros. A production pipeline should check its fitted categories and monitor unknown inputs rather than assuming a rare bucket always exists.",
        ),
        """import numpy as np
from sklearn.preprocessing import OneHotEncoder

train = [["A"], ["A"], ["B"], ["C"]]
future = [["A"], ["D"]]
options = {
    "Full": dict(handle_unknown="ignore"),
    "Drop first": dict(handle_unknown="ignore", drop="first"),
    "Pool rare": dict(handle_unknown="infrequent_if_exist", min_frequency=2),
}
rows = []
for name, config in options.items():
    encoder = OneHotEncoder(sparse_output=False, **config).fit(train)
    matrix = encoder.transform(future)
    rows.append((name, matrix.shape[1], np.count_nonzero(matrix[0] != matrix[1])))""",
    ),
    "confusion": workshop(
        "scikit-learn", "Evaluate a classifier that can ask for help",
        (
            "A classifier can defer uncertain examples to a human reviewer. Its accuracy on the remaining automatic decisions improves as more examples are deferred. An evaluation needs to report how much work the model actually handles.",
            "Use six labeled cases. Their scores are 0.05, 0.35, 0.45, 0.6, 0.8 and 0.95. Their true labels are 0, 1, 0, 0, 1 and 1. The classifier predicts one at scores of 0.5 or more.",
            "In each experiment, send scores strictly between the two specified limits to review. Keep scores on the limits. Coverage is the fraction of cases classified automatically. Compute accuracy only on that retained subset and report both quantities.",
        ),
        ("Review interval", "Coverage", "Automatic accuracy"),
        [("None", 1, 0.6667), ("0.4 to 0.7", 0.6667, 0.75), ("0.3 to 0.7", 0.5, 1)],
        (
            "Which rule gives the highest automatic accuracy while handling at least four of the six cases without a reviewer?",
            "The wider review interval removes the scores 0.35, 0.45 and 0.6. Check how many remain.",
            "0.4 to 0.7",
            "Without review, the predictions are wrong at 0.35 and 0.6. Accuracy is four out of six. The narrower interval sends 0.45 and 0.6 to review. Of the four automatic decisions, three are correct.",
            "The wider interval leaves only three automatic decisions. All are correct, but coverage is 50%, below the requirement. Reporting the 100% figure alone would hide that half the workload moved to the reviewer.",
        ),
        (
            "Assume the reviewer gets all deferred examples right. Compare end-to-end accuracy for the two review rules.",
            "The narrower interval gives three correct automatic decisions and two correct reviewed cases, or five out of six. The wider interval gives six out of six. Replace the perfect-review assumption with observed reviewer outcomes before evaluating a real system.",
        ),
        """import numpy as np
from sklearn.metrics import accuracy_score

scores = np.array([.05, .35, .45, .6, .8, .95])
truth = np.array([0, 1, 0, 0, 1, 1])
predicted = scores >= .5
rows = []
for label, low, high in [
    ("None", .5, .5), ("0.4 to 0.7", .4, .7), ("0.3 to 0.7", .3, .7)
]:
    keep = (scores <= low) | (scores >= high)
    accuracy = accuracy_score(truth[keep], predicted[keep])
    rows.append((label, keep.mean(), accuracy))""",
    ),
    "thresholds": workshop(
        "scikit-learn", "Choose a threshold when recall has extra weight",
        (
            "An alert system ranks eight cases by risk. A team using F1 chooses one cutoff. Another team that prioritizes catching faults uses F2. Both ask for a balance of precision and recall, but they value the balance differently.",
            "The score Fβ is (1 + β²)TP divided by (1 + β²)TP + β²FN + FP. With β = 2, a missed positive adds four units to the denominator and a false alarm adds one. With β = 1, the two errors carry equal weight.",
            "The scores in descending order are 0.98, 0.90, 0.86, 0.74, 0.69, 0.66, 0.63 and 0.58. The true labels in that order are 1, 1, 0, 1, 0, 0, 0 and 1. Predict a positive label whenever the score reaches the cutoff.",
        ),
        ("Cutoff", "F1", "F2"),
        [("0.90", 0.6667, 0.5556), ("0.70", 0.75, 0.75), ("0.50", 0.6667, 0.8333)],
        (
            "Which cutoff maximizes F2 on this validation set?",
            "At the lowest cutoff every case is flagged. There are four true positives and no missed positives.",
            "0.50",
            "At 0.90 there are two true positives, no false positives and two misses. F2 is 10/(10 + 8) ≈ 0.556. At 0.70 there are three true positives, one false alarm and one miss, giving F2 = 15/20 = 0.75.",
            "At 0.50 there are four true positives and four false alarms, giving F2 = 20/24 ≈ 0.833. F1 peaks at 0.70 instead. The choice of metric changes the selected cutoff even when the ranking is fixed.",
        ),
        (
            "A team can inspect at most four alerts. Which cutoff maximizes F2 under that capacity?",
            "The 0.50 cutoff generates eight alerts and is infeasible. The 0.70 cutoff generates four and the 0.90 cutoff generates two. The best feasible F2 is 0.75 at 0.70. A metric comparison needs the operational constraint as well.",
        ),
        """import numpy as np
from sklearn.metrics import fbeta_score

scores = np.array([.98, .9, .86, .74, .69, .66, .63, .58])
truth = [1, 1, 0, 1, 0, 0, 0, 1]
rows = []
for cut in (.9, .7, .5):
    predicted = scores >= cut
    f1 = fbeta_score(truth, predicted, beta=1)
    f2 = fbeta_score(truth, predicted, beta=2)
    rows.append((f"{cut:.2f}", f1, f2))""",
    ),
    "cross-validation": workshop(
        "scikit-learn", "Select a polynomial by leave-one-out error",
        (
            "A lab has six observations and wants to select a polynomial degree. You first fit each candidate and compute its training error. Then you hold out one observation at a time and fit the entire pipeline again on the other five.",
            "Use x = 0 through five and y = [0, 1, 2, 3, 4, 8]. The last observation lies above the line through the first five. Compare a constant, a line and a cubic. This is a small diagnostic example with deliberately sensitive endpoints.",
            "PolynomialFeatures creates the columns for each degree. LinearRegression fits the coefficients. With LeaveOneOut, each prediction used for the validation error comes from a fit that excluded its target. Report mean absolute error in the units of y.",
        ),
        ("Model", "Training MAE", "Leave-one-out MAE"),
        [("Constant", 2, 2.4), ("Line", 0.7143, 1.2075), ("Cubic", 0.2143, 1.2871)],
        (
            "Which model gives the smallest error on held-out observations?",
            "A model that fits the last point closely can extrapolate poorly when that observation is removed.",
            "Line",
            "The cubic bends toward the last observation and has the smallest training error. With the last point held out, both the line and the cubic fitted to the first five values predict five, missing the target of eight by three.",
            "The six held-out errors average 1.2075 for the line and 1.2871 for the cubic. The cubic is also sensitive to omission of the first observation. Compare the individual errors to find out how much the endpoints contribute to each average.",
        ),
        (
            "Replace the last value with five. Which two models now fit every observation? How would you choose between them?",
            "Both the line and the cubic reproduce the exact line y = x, up to floating-point error. Their held-out errors are zero to the displayed precision. Prefer the line here because it requires fewer fitted coefficients. To report future performance after choosing a degree, use a separate evaluation set.",
        ),
        """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

x = np.arange(6).reshape(-1, 1)
y = np.array([0, 1, 2, 3, 4, 8])
rows = []
for name, degree in [("Constant", 0), ("Line", 1), ("Cubic", 3)]:
    model = make_pipeline(PolynomialFeatures(degree), LinearRegression())
    fitted = model.fit(x, y).predict(x)
    held_out = cross_val_predict(model, x, y, cv=LeaveOneOut())
    rows.append((name, mean_absolute_error(y, fitted), mean_absolute_error(y, held_out)))""",
    ),
    "calibration": workshop(
        "scikit-learn", "Compare two losses for probability forecasts",
        (
            "A classifier assigns a very confident probability to one example and gets it wrong. Another model returns more cautious scores. A single surprising outcome can matter much more under logarithmic loss than under the Brier score.",
            "Use four observations with labels [1, 0, 1, 0]. The original scores are [0.9, 0.1, 0.01, 0.1]. Compare them with scores halfway toward 0.5 and with a constant prediction of 0.5.",
            "The Brier score averages squared probability errors. Log loss averages the negative natural logarithm of the probability assigned to the observed class. Both are minimized by lower values. The code evaluates the same four observations under all three choices.",
        ),
        ("Forecast", "Brier score", "Log loss"),
        [("Original", 0.2525, 1.2303), ("Halfway", 0.2063, 0.6091), ("Constant", 0.25, 0.6931)],
        (
            "Which forecast gives the lowest value for both losses on these four examples?",
            "The original model gives the true class probability 0.01 for the third observation. Its log loss on that row alone exceeds four.",
            "Halfway",
            "The original squared errors sum to 0.01 + 0.01 + 0.9801 + 0.01 = 1.0101. The Brier score is 0.2525. The third example alone contributes −ln(0.01) ≈ 4.605 nats to the total logarithmic loss.",
            "The halfway forecast changes the three successful probabilities to 0.7 for their observed classes. It also raises the difficult example’s probability to 0.255. The gain from that one case outweighs the loss of confidence on the other three. The mean log loss becomes −(3 ln(0.7) + ln(0.255))/4 ≈ 0.6091.",
        ),
        (
            "Change the third original score from 0.01 to 0.001. How does the change affect each average loss?",
            "The Brier score rises by (0.999² − 0.99²)/4 ≈ 0.0045. The log loss rises by ln(10)/4 ≈ 0.576. The logarithmic penalty grows rapidly as the probability of the observed outcome approaches zero.",
        ),
        """import numpy as np
from sklearn.metrics import brier_score_loss, log_loss

truth = [1, 0, 1, 0]
p = np.array([.9, .1, .01, .1])
forecasts = {
    "Original": p,
    "Halfway": (p + .5) / 2,
    "Constant": np.full(4, .5),
}
rows = []
for name, prob in forecasts.items():
    rows.append((name, brier_score_loss(truth, prob), log_loss(truth, prob)))""",
    ),
}
