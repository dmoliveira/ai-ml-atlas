from . import workshop


WORKSHOPS = {
    "tree-splits": workshop(
        "scikit-learn", "Move a tree’s first split by changing the cost of a missed fault",
        (
            "Eight bearings have vibration readings from zero to seven. The bearings at three and seven failed. With only one split available, a tree can isolate the failure at seven or put both failures in a wider group that also includes healthy bearings.",
            "Give every healthy example weight one. Increase the weight of each failure and fit a fresh DecisionTreeClassifier with max_depth=1. The tree minimizes the weighted average of its children’s Gini impurities. A weight changes the counts used in this calculation.",
            "Read the threshold from the root of tree_ and inspect the estimated failure probability at reading three. This probability is the failure share of the weighted observations in the leaf reached by that reading.",
        ),
        ("Failure weight", "Split threshold", "Failure share at 3"),
        [("Weight 1", 6.5, 0.1429), ("Weight 4", 2.5, 0.7273), ("Weight 8", 2.5, 0.8421)],
        (
            "Which is the smallest tested weight that makes the tree predict a failure at three using a cutoff of 0.5?",
            "Find the leaf containing three and compare its weighted counts. With a threshold of 2.5 it also contains seven.",
            "Weight 4",
            "At weight one the left leaf contains one failure among seven readings. At weight four the right leaf contains two failures and three healthy examples. Its failure share is 8/(8 + 3) ≈ 0.7273.",
            "The split at 2.5 now puts all the healthy readings below three in a pure leaf. This recovers the missed failure at three at the cost of flagging readings four, five and six. The weighted fraction is a decision score under the chosen costs.",
        ),
        (
            "Keep weight four and raise the failure cutoff to 0.8. How many of the two failures will the tree detect?",
            "Neither failure clears the new cutoff. Both reach the same leaf with score 8/11. A threshold applied after fitting can move a whole leaf between classes, but it cannot distinguish observations inside that leaf.",
        ),
        """import numpy as np
from sklearn.tree import DecisionTreeClassifier

x = np.arange(8).reshape(-1, 1)
y = [0, 0, 0, 1, 0, 0, 0, 1]
rows = []
for weight in (1, 4, 8):
    tree = DecisionTreeClassifier(max_depth=1, class_weight={0: 1, 1: weight})
    tree.fit(x, y)
    score = tree.predict_proba([[3]])[0, 1]
    rows.append((f"Weight {weight}", tree.tree_.threshold[0], score))""",
    ),
    "tree-depth": workshop(
        "scikit-learn", "Use held-out cases to choose a pruning penalty",
        (
            "A test bench records four normal readings followed by three alarms and a final normal reading. A second run has the same inputs, but the last reading also produces an alarm. A tree can memorize the exception from the first run by splitting a second time.",
            "Fit trees with increasing ccp_alpha. For this classifier the pruning objective adds the penalty per leaf to the weighted sum of leaf Gini impurities. The impurity term uses training data. The independent second run lets us count prediction errors on new labels.",
            "The unpruned tree has three pure leaves. Merging the last two makes one leaf with three alarms and one normal reading. Its contribution to the objective is (4/8) × 2 × (3/4) × (1/4) = 0.1875.",
        ),
        ("Penalty", "Leaf count", "Second-run errors"),
        [("α = 0", 3, 1), ("α = 0.20", 2, 0), ("α = 0.30", 1, 4)],
        (
            "Which penalty keeps the useful split and removes the split that memorized the exception?",
            "Compare the cost of the three-leaf tree, 3α, with that of the two-leaf tree, 0.1875 + 2α.",
            "α = 0.20",
            "At 0.20 the objectives are 0.60 and 0.5875. The one-leaf tree has impurity 2 × (3/8) × (5/8) = 0.46875 and objective 0.66875. The two-leaf tree wins.",
            "It predicts an alarm for each of the final four readings and gets the whole second run right. At 0.30 even the root split disappears. The majority class in the first run is normal, so the model misses all four alarms.",
        ),
        (
            "Change the last label in the second run to normal. Which penalty now minimizes errors on that run?",
            "With the exception repeated, the unpruned tree makes zero mistakes. The two-leaf tree makes one and the one-leaf tree makes three. A further independent run would help distinguish a reproducible pattern from a chance match.",
        ),
        """import numpy as np
from sklearn.tree import DecisionTreeClassifier

x = np.arange(8).reshape(-1, 1)
train = [0, 0, 0, 0, 1, 1, 1, 0]
validation = [0, 0, 0, 0, 1, 1, 1, 1]
rows = []
for label, alpha in [("α = 0", 0), ("α = 0.20", 0.2), ("α = 0.30", 0.3)]:
    tree = DecisionTreeClassifier(ccp_alpha=alpha, random_state=0).fit(x, train)
    errors = np.count_nonzero(tree.predict(x) != validation)
    rows.append((label, tree.get_n_leaves(), errors))""",
    ),
    "forests": workshop(
        "scikit-learn", "Compare a forest’s training and out-of-bag errors",
        (
            "A sensor measures a nearly linear response with a repeating disturbance. The forest sees 30 readings. A bootstrap sample draws 30 times with replacement, so some readings are omitted from each tree’s training set.",
            "For each reading, predict once with the entire forest and once using only trees that omitted it. The fitted model stores the second set of estimates in oob_prediction_. A full forest prediction can include many trees that have already seen the target.",
            "Use the same seed and one worker for all three fits. Measure mean absolute error in the original response units. To reproduce the comparison, keep the data and seed together with the number of trees.",
        ),
        ("Forest size", "Training MAE", "Out-of-bag MAE"),
        [("20 trees", 1.1233, 3.1589), ("80 trees", 1.0217, 2.8883), ("160 trees", 1.0108, 2.8547)],
        (
            "Which is the smallest forest whose out-of-bag error is within 0.1 response units of the 160-tree result?",
            "Compare the absolute differences between out-of-bag errors. The training column answers a different question.",
            "80 trees",
            "The 80-tree error exceeds the 160-tree error by 2.8883 − 2.8547 = 0.0336. With 20 trees the gap is 0.3042. Doubling the size from 80 to 160 adds many trees for a small improvement on this run.",
            "The training error underestimates the difficulty of predicting an omitted reading. Out-of-bag predictions provide a useful internal check. A separate test set is still valuable after using those predictions to tune the forest.",
        ),
        (
            "For 80 trees, how many out-of-bag predictions should a typical reading receive on average? Count them with estimators_samples_ and compare.",
            "Each draw misses a particular reading with probability 29/30. The expected number of trees omitting it is 80 × (29/30)³⁰ ≈ 28.9. The actual count varies across readings. A row with very few votes has a noisier estimate.",
        ),
        """import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

x = np.arange(30).reshape(-1, 1)
y = 2 * x[:, 0] + np.tile([-2, 0, 2], 10)
rows = []
for size in (20, 80, 160):
    forest = RandomForestRegressor(n_estimators=size, oob_score=True, random_state=7)
    forest.fit(x, y)
    train = mean_absolute_error(y, forest.predict(x))
    omitted = mean_absolute_error(y, forest.oob_prediction_)
    rows.append((f"{size} trees", train, omitted))""",
    ),
    "boosting": workshop(
        "scikit-learn", "Find a stopping point with staged predictions",
        (
            "A calibration run gives two low readings of two and two high readings of six. A fresh run gives 2.5, 3, 5 and 5.5 at the same settings. Fit a gradient boosting model to the first run and monitor both runs as the model adds trees.",
            "For squared error the initial prediction is the training mean, four. Each one-split tree learns the remaining correction in each group. With a learning rate of 0.5, every stage applies half of that correction.",
            "The staged_predict iterator yields the cumulative prediction after each tree. Evaluate mean absolute error at every stage. This lets you compare a whole sequence of models from a single fit.",
        ),
        ("Stage", "Training MAE", "Validation MAE"),
        [("Round 1", 1, 0.25), ("Round 2", 0.5, 0.25), ("Round 3", 0.25, 0.5)],
        (
            "Which is the earliest round with the lowest measured validation error?",
            "The first tree gives predictions of three and five. Count the absolute errors against the fresh run.",
            "Round 1",
            "Round one misses by 0.5, 0, 0 and 0.5. Round two predicts 2.5 and 5.5, so the errors move to the middle two readings and the average stays at 0.25. The first model reaches the same score with fewer trees.",
            "Round three moves to 2.25 and 5.75. It halves the training error again while doubling the validation error. Use an independent test run to measure the performance of the selected model.",
        ),
        (
            "Change the learning rate to 0.25. What are the predictions and validation error after the first tree?",
            "A quarter of the initial residuals of −2 and +2 gives corrections of −0.5 and +0.5. Predictions of 3.5 and 4.5 yield absolute errors of 1, 0.5, 0.5 and 1. Their mean is 0.75. A lower rate can require more rounds.",
        ),
        """import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

x = np.array([[0], [0], [1], [1]])
train = [2, 2, 6, 6]
validation = [2.5, 3, 5, 5.5]
model = GradientBoostingRegressor(
    learning_rate=0.5, n_estimators=3, max_depth=1, random_state=0
).fit(x, train)
rows = []
for stage, pred in enumerate(model.staged_predict(x), 1):
    rows.append((f"Round {stage}", mean_absolute_error(train, pred),
                 mean_absolute_error(validation, pred)))""",
    ),
    "xgb-leaves": workshop(
        "XGBoost", "Measure how a leaf penalty shrinks a tree’s correction",
        (
            "Two machines in group zero each draw two units of power. Two in group one each draw six. Start an XGBoost regressor at zero and fit a single tree with one split. Fixing base_score avoids an automatic initial estimate that would change both residuals.",
            "For the squared-error objective, each observation contributes curvature one. A leaf with two observations therefore has H = 2. Its gradient sum is −4 for group zero and −12 for group one. The update is −G/(H + λ).",
            "Set learning_rate=1 so that the full update reaches the prediction. The reg_lambda argument controls λ. Compare the learned outputs on the two groups with the hand calculation.",
        ),
        ("Penalty", "Group 0 prediction", "Group 1 prediction"),
        [("λ = 0", 2, 6), ("λ = 1", 1.3333, 4), ("λ = 4", 2, 2)],
        (
            "Which penalty makes the larger prediction exactly four while keeping the two groups distinct?",
            "Solve 12/(2 + λ) = 4. Both leaves use the same denominator.",
            "λ = 1",
            "The denominator becomes three. The two new predictions are 4/3 and 12/3. Each is two thirds of its unpenalized value because both leaves contain two observations.",
            "A larger λ gives smaller updates. At λ = 4 the split disappears. Compare G²/(H + λ) for the root and the two children. The root scores 16²/8 = 32. The children together score (4² + 12²)/6 ≈ 26.67. Splitting would reduce the score, so all four observations share one update of 16/8 = 2.",
        ),
        (
            "Set λ to zero and learning_rate to 2/3. What should this first tree predict? Why might a second tree behave differently?",
            "The outputs are again 4/3 and 4. Here the rate multiplies the fitted update. The penalty also affects the gain used to choose splits, and its shrinkage factor H/(H + λ) varies with leaf size. A later tree with different leaf sizes need not preserve this equivalence.",
        ),
        """import numpy as np
from xgboost import XGBRegressor

x = np.array([[0], [0], [1], [1]])
y = [2, 2, 6, 6]
rows = []
for penalty in (0, 1, 4):
    model = XGBRegressor(
        objective="reg:squarederror", base_score=0, learning_rate=1,
        n_estimators=1, max_depth=1, reg_lambda=penalty, tree_method="hist",
        random_state=0, n_jobs=1,
    ).fit(x, y)
    low, high = model.predict(np.array([[0], [1]]))
    rows.append((f"λ = {penalty}", low, high))""",
    ),
    "permutation": workshop(
        "scikit-learn", "Test which input a fitted predictor actually uses",
        (
            "A controller predicts a response from load, temperature and a station identifier. The simulation uses three times the load minus twice the temperature. Fit a linear model on eight combinations and measure the effect of breaking each input’s alignment with the target on a second set.",
            "The evaluation set contains every combination of two load values, two temperature values and two station identifiers. The model can achieve zero error here. Shuffling just one column across rows keeps its values but changes which target each value accompanies.",
            "Use permutation_importance with negative mean squared error as the score. A drop in this score equals an increase in squared error. Report the mean and standard deviation over 20 permutations with the same seed.",
        ),
        ("Shuffled input", "Mean error increase", "Shuffle SD"),
        [("Load", 20.7, 5.011), ("Temperature", 7.2, 2.4), ("Station", 0, 0)],
        (
            "Which input causes the largest average increase in prediction error when shuffled?",
            "Both physical inputs span the same range in the evaluation set. Compare their fitted coefficients and then check the measured increases.",
            "Load",
            "A change from −1 to +1 changes the prediction by six units for load and four for temperature. A row where a shuffle swaps the signs contributes 36 or 16 squared units respectively. Across these shuffles the mean increases are 20.7 for load and 7.2 for temperature.",
            "Station has a fitted coefficient of zero. Its permutations leave the predictions alone. The spread across permutations measures sensitivity to the particular shuffle. It gives no direct estimate of the uncertainty from collecting a new dataset.",
        ),
        (
            "Change the test temperatures to −2 and +2. Which input should now have the largest importance? Keep the fitted model fixed.",
            "A temperature sign flip now changes the prediction by eight. Its squared effect of 64 exceeds the load effect of 36. The importance ranking describes this model on this evaluation distribution, so a change in operating range can reverse it.",
        ),
        """from itertools import product
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression

train = np.array(list(product([-2, 2], [-2, 2], [0, 1])))
test = np.array(list(product([-1, 1], [-1, 1], [0, 1])))
coef = [3, -2, 0]
model = LinearRegression().fit(train, train @ coef)
effect = permutation_importance(
    model, test, test @ coef, n_repeats=20, scoring="neg_mean_squared_error",
    random_state=0,
)
rows = list(zip(["Load", "Temperature", "Station"],
                effect.importances_mean, effect.importances_std))""",
    ),
}
