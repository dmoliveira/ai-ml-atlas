from . import checkpoint, investigation, trace


STUDIES = {
    "tree-splits": investigation(
        "Find the split a tree can actually implement",
        (
            "A sensor rounds readings before the data reach a decision tree. Several parts share a rounded value, including a pass and a failure. An engineer sorts the rows, finds a promising split and then discovers that the decision rule cannot reproduce it.",
            "A threshold sends every example with x ≤ t to the left. Equal values must follow the same branch. A training algorithm can scan sorted groups and update label counts as each group moves from right to left.",
            "Use Gini impurity and weight each child by its share of the eight parts. The table is sorted by the only available feature. Treat the tie at two as a single group when considering a deployable rule.",
        ),
        ("Reading", "Passed", "Failed"),
        [(1, 2, 0), (2, 1, 1), (3, 0, 2), (4, 1, 1)],
        [
            checkpoint(
                "Audit a tempting row boundary",
                "Imagine placing the passing part at reading two before the failing part. A split after that pass would make the left child pure. The left counts would be three passes and zero failures. The right counts would be one pass and four failures.",
                "What gain would that row boundary appear to deliver?",
                0.3,
                "The parent has equal class counts. A child with one pass and four failures has impurity 1 − (1/5)² − (4/5)².",
                "The parent impurity is 0.5. The left impurity is zero and the right impurity is 8/25. Their weighted average is (5/8) × (8/25) = 0.2. The apparent gain is 0.3.",
                "The boundary separates two examples with identical feature values. Either both readings of two satisfy x ≤ t or neither does. The apparent gain is unavailable to a threshold on this feature.",
            ),
            checkpoint(
                "Move both tied observations together",
                "Put the threshold at 2.5. The left side now contains three passes and one failure. The right side contains one pass and three failures.",
                "What is the Gini gain of the threshold at 2.5?",
                0.125,
                "Both children have the same impurity. Compute 1 − (3/4)² − (1/4)² once.",
                "Each child has impurity 6/16 = 0.375. The weighted average is also 0.375. Subtracting from the parent gives 0.125.",
                "The four examples in each child have opposite majority labels. Both children still contain errors. A lower impurity can help a future split even when it leaves some classifications ambiguous.",
            ),
            checkpoint(
                "Choose among valid thresholds",
                "Compare the three midpoints 1.5, 2.5 and 3.5. At 1.5 the left child contains two passes. At 3.5 the right child contains one pass and one failure.",
                "Which midpoint maximizes the gain? Enter the threshold itself.",
                1.5,
                "At 1.5 the right counts are two passes and four failures. At 3.5 both children have equal class proportions.",
                "At 1.5 the right impurity is 4/9. The weighted average is (6/8) × (4/9) = 1/3, so the gain is 1/6. At 3.5 the gain is zero. The largest valid gain belongs to 1.5.",
                "The best gain falls from the impossible 0.3 to about 0.167. Sorting by a second field to break a feature tie could change the apparent optimum. Grouping equal values makes the scan independent of row order.",
            ),
        ],
        (
            "Constrain the size of a terminal group",
            "Require at least three examples in each child. Which split can the algorithm still use? How does the minimum size affect the best gain?",
            "The splits at 1.5 and 3.5 each have a child of size two. The threshold at 2.5 makes two children of size four, so it remains eligible.",
            "The best gain falls to 0.125. The constraint gives each child more observations for estimating its class proportion. A small pure child can be unstable when the next batch of data arrives.",
        ),
        """groups = [(1, 2, 0), (2, 1, 1), (3, 0, 2), (4, 1, 1)]
passed = sum(row[1] for row in groups)
failed = sum(row[2] for row in groups)

def impurity(a, b):
    return 2*a*b / (a + b)**2

def gain(a, b):
    n = a + b
    total = passed + failed
    after = (n * impurity(a, b)
             + (total-n) * impurity(passed-a, failed-b)) / total
    return impurity(passed, failed) - after

a = b = 0
scores = {}
for (x, p, f), (next_x, _, _) in zip(groups, groups[1:]):
    a, b = a + p, b + f
    scores[(x + next_x) / 2] = gain(a, b)
answers = gain(3, 0), scores[2.5], max(scores, key=scores.get)""",
        trace(
            "1 0.071\n2 0.167\n3 0.3\n4 0.125\n5 0.033\n6 0.0\n7 0.071",
            "Try RRRRBBBB. The fourth boundary separates the two classes perfectly, so the gain is 0.5. Isolating the first red gives a gain of about 0.071. The remaining seven points are still mixed.",
            (3, "Counter counts the examples of each label in a child. The function squares each class proportion and subtracts their sum from one."),
            (6, "The label string represents the order of eight distinct feature values. The loop tries seven boundaries. Position i is the number of examples sent left."),
            (8, "At position three the left child is entirely red. The right child contains one red and four blue. Its impurity of 0.32 receives weight 5/8. Subtracting 0.2 from 0.5 gives the printed gain."),
        ),
    ),
    "tree-depth": investigation(
        "Prune the weakest branch of a fitted tree",
        (
            "A fitted tree has two major branches. The left branch spends three leaves on a small improvement. The right branch uses two leaves to classify a difficult group. You need a sequence of smaller candidate trees for validation.",
            "When a subtree becomes one leaf, its training loss rises and its leaf count falls. The ratio of extra loss to leaves removed gives the penalty α at which the two versions tie. This is the effective pruning penalty for that subtree.",
            "Use error counts as training loss and a charge of α per leaf. The root row describes the whole tree. The left and right rows describe its two disjoint subtrees. Compute the penalty again after each pruning step.",
        ),
        ("Subtree", "Leaves", "Current errors", "Errors as one leaf"),
        [("Left", 3, 1, 3), ("Right", 2, 1, 5), ("Root", 5, 2, 11)],
        [
            checkpoint(
                "Price the removal of the left branch",
                "Collapsing the left branch saves two leaves and changes its error count from one to three. The score of the retained branch is 1 + 3α. The collapsed version costs 3 + α.",
                "At which penalty do these two versions of the left branch tie?",
                1,
                "Divide the two additional errors by the two leaves removed.",
                "The tie is at α = (3 − 1)/(3 − 1) = 1. Any larger penalty favors collapsing the left subtree when the rest of the tree is fixed.",
                "The right subtree has an effective penalty of (5 − 1)/(2 − 1) = 4. The whole tree initially has (11 − 2)/(5 − 1) = 2.25. The smallest of the three is the left branch’s one.",
            ),
            checkpoint(
                "Recalculate the root after pruning",
                "After collapsing the left branch, the tree has one left leaf and two right leaves. Its error count is now three plus one. The error count for replacing the root with a single leaf is still 11.",
                "What is the new effective penalty for the root?",
                3.5,
                "The new tree has three leaves and four errors. Compare it with one leaf and 11 errors.",
                "The root now costs (11 − 4)/(3 − 1) = 3.5 per removed leaf. That is below the right branch’s unchanged penalty of four.",
                "The next pruning step collapses the root itself. The sequence has five, three and one leaf. Reusing the original root penalty of 2.25 would remove the right branch too early.",
            ),
            checkpoint(
                "Select the tree for a given penalty",
                "At α = 3, compare the unpruned tree, the tree with only the left branch collapsed and the single root leaf. Each candidate pays its own training errors plus three times its leaf count.",
                "How many leaves does the lowest-cost candidate have?",
                3,
                "The three costs are 2 + 3 × 5, 4 + 3 × 3 and 11 + 3 × 1.",
                "The costs are 17, 13 and 14. The three-leaf tree wins. Pruning only the right branch would leave four leaves and six errors, for a cost of 18.",
                "Pruning defines candidates using training data. A validation set should decide which candidate generalizes best. Report the chosen penalty together with the loss convention because error counts and error rates use different scales.",
            ),
        ],
        (
            "Convert the penalty to an error rate",
            "There are 100 training examples. A colleague replaces the error count by errors divided by 100. What penalty gives the same choice as α = 3 under the original convention?",
            "Divide the entire original objective by 100. Its error term becomes the error rate, and the charge per leaf becomes 3/100 = 0.03.",
            "The candidate scores are then 0.17, 0.13 and 0.14. Using a penalty of three with the normalized loss would make extra leaves costly enough to favor the single root.",
        ),
        """left, right, root = (3, 1, 3), (2, 1, 5), (5, 2, 11)

def effective(leaves, errors, collapsed_errors):
    return (collapsed_errors - errors) / (leaves - 1)

after = (1 + right[0], left[2] + right[1])
trees = [(root[0], root[1]), after, (1, root[2])]
best = min(trees, key=lambda tree: tree[1] + 3*tree[0])
answers = effective(*left), effective(*after, root[2]), best[0]""",
        trace(
            "0 winning index 2\n0.5 winning index 1\n2 winning index 0",
            "The first two costs tie at 10 + 2α = 6 + 6α, giving α = 1. The index method returns zero at that tie. Doubling the losses gives a tie at two. Double the penalty as well to preserve every original comparison.",
            (1, "Each tuple records a training loss and a leaf count. The tree with index zero has the largest loss and the fewest leaves."),
            (3, "At α = 0.5 the costs are 11, 9 and 11. The six-leaf tree has the lowest cost. The list comprehension repeats the calculation for every penalty."),
            (4, "The index method reports the position of the first minimum. At α = 2 the costs are 14, 18 and 29. The smallest tree wins."),
        ),
    ),
    "forests": investigation(
        "Estimate what a forest learns from omitted examples",
        (
            "A small forest classifies four devices. Each tree trained on a bootstrap sample of four draws with replacement. The lab recorded the predictions of all five trees on all four devices. Some predictions come from trees that already saw the device.",
            "For an out-of-bag prediction, keep only trees whose training sample omitted the device. This gives each device its own voting panel. A device with no eligible trees lacks an out-of-bag estimate.",
            "The table shows the device identifiers drawn during training and the binary predictions on A through D. The true labels in order are 1, 0, 1 and 0. Use a strict majority and leave ties unresolved.",
        ),
        ("Tree", "Training draws", "A", "B", "C", "D"),
        [(1, "A A B D", 1, 0, 0, 0), (2, "A B B C", 1, 0, 1, 1),
         (3, "A C C D", 1, 1, 1, 0), (4, "A A B C", 1, 0, 1, 0),
         (5, "A B D D", 1, 0, 1, 0)],
        [
            checkpoint(
                "Identify an eligible panel",
                "A training draw repeated within one tree counts only once when deciding eligibility. A single appearance is enough to exclude that tree from the device’s out-of-bag prediction.",
                "How many trees can vote on device C out of bag?",
                2,
                "Look for training strings that contain no C, regardless of the tree’s prediction.",
                "Trees one and five omitted C. Their votes are zero and one. The panel has two eligible trees and no strict majority.",
                "The full forest predicts one for C with four votes. Three of those votes come from trees that saw C. Using them for out-of-bag evaluation would mix training and evaluation evidence.",
            ),
            checkpoint(
                "Score only covered devices",
                "For this exercise, a device counts as covered only if it has at least one eligible voter and a strict majority. Compute coverage before reporting accuracy.",
                "How many devices have an out-of-bag prediction under this rule?",
                1,
                "A appeared in every sample. B was omitted only by tree three. D was omitted by trees two and four.",
                "A has no votes. C and D each have a tie. Only B has a prediction, from tree three. The coverage is one out of four, or 25%.",
                "The prediction for B is one, but its true label is zero. The accuracy on covered devices is zero out of one. Such sparse coverage makes this estimate a poor summary of the forest.",
            ),
            checkpoint(
                "Estimate the expected number of eligible voters",
                "For a particular device, each of the four draws omits it with probability 3/4. The draws are independent within a bootstrap sample. Multiply the omission probability for one tree by the number of trees.",
                "What is the expected number of out-of-bag voters for one device across five trees?",
                5 * (3 / 4)**4,
                "A device must be absent from all four draws. Raise 3/4 to the fourth power before multiplying by five.",
                "One tree omits a particular device with probability (3/4)⁴ = 81/256. Five trees therefore give 405/256 ≈ 1.582 eligible voters on average.",
                "An expectation can be fractional even when the observed count is an integer. The realized panels here have 0, 1, 2 and 2 voters. Repeated training examples limit the size of each panel.",
            ),
        ],
        (
            "Size the forest to reduce missing panels",
            "For independently sampled trees, choose the smallest number of trees that makes the probability of no eligible vote for one fixed device less than 1%.",
            "A tree includes the device with probability 1 − 81/256 = 175/256. The probability that all T trees include it is (175/256) raised to the power T.",
            "At 12 trees this is about 1.04%. At 13 it is about 0.71%, so 13 suffices for one device. A nonempty panel can still tie, and the chance of a missing panel somewhere in a larger dataset is higher.",
        ),
        """trees = [
    ("AABD", [1, 0, 0, 0]), ("ABBC", [1, 0, 1, 1]),
    ("ACCD", [1, 1, 1, 0]), ("AABC", [1, 0, 1, 0]),
    ("ABDD", [1, 0, 1, 0]),
]
devices = "ABCD"
panels = {d: [votes[i] for draws, votes in trees if d not in draws]
          for i, d in enumerate(devices)}
covered = sum(2 * sum(panel) != len(panel) for panel in panels.values())
n = len(devices)
answers = len(panels["C"]), covered, len(trees) * (1 - 1/n)**n""",
        trace(
            "[2, 1, 5, 0, 4, 2, 0, 4] omitted [3, 6, 7]\n[0, 3, 0, 0, 3, 6, 0, 1] omitted [2, 4, 5, 7]\n[5, 7, 4, 3, 7, 0, 6, 2] omitted [1]",
            "Count the samples in which zero is absent and divide by 1,000. The expected fraction is (7/8)⁸ ≈ 0.344. Drawing eight distinct rows from eight without replacement would include zero every time. The omission fraction would be zero.",
            (3, "The seeded generator produces reproducible draws. The population contains each row identifier from zero through seven exactly once."),
            (5, "Each call to choices performs eight draws with replacement. The first sample contains two copies each of zero, two and four."),
            (6, "Converting the sample to a set removes duplicates. The difference from the full population identifies every omitted row. The number omitted varies across the three samples."),
        ),
    ),
    "boosting": investigation(
        "Fit a second tree that corrects a different pattern",
        (
            "A model predicts delivery times for two depots. Each depot has both a nearby route and a distant route. The first tree can split by depot or by distance. You want to see which information survives in the residuals for the next tree.",
            "For half squared error, the negative gradient with respect to the prediction is the residual y − F(x). Fit each small tree to those residuals. A constant leaf minimizes squared error by predicting their mean.",
            "Start with the overall mean and use a learning rate of 0.5. Each tree has exactly one split. Choose the split with the smaller squared residual error before multiplying its output by the learning rate.",
        ),
        ("Depot", "Route", "Minutes"),
        [("North", "Near", 8), ("North", "Far", 12),
         ("South", "Near", 16), ("South", "Far", 20)],
        [
            checkpoint(
                "Choose the first split",
                "The initial prediction is 14 minutes. The residuals in table order are −6, −2, 2 and 6. A depot split gives leaf means of −4 and +4. A route split gives −2 and +2.",
                "What is the total squared residual error of the depot tree before shrinkage?",
                16,
                "Subtract the appropriate leaf mean from each residual and square the four differences.",
                "The differences are −2, 2, −2 and 2. Their squares sum to 16. With a route split the differences are −4, −4, 4 and 4, which give a sum of 64.",
                "The depot tree wins. With learning rate 0.5 its contribution is −2 in the north and +2 in the south. The new predictions are 12, 12, 16 and 16.",
            ),
            checkpoint(
                "Recompute the residuals before fitting again",
                "The updated residuals are −4, 0, 0 and 4. A second depot tree would predict −2 and +2. A route tree would also predict −2 and +2, but it would assign those values to different rows.",
                "What is the sum of squared residuals after adding the route tree at learning rate 0.5?",
                20,
                "The route adds −1 to each near prediction and +1 to each far prediction.",
                "The new predictions are 11, 13, 15 and 17. The residuals are −3, −1, 1 and 3. The squared errors total 9 + 1 + 1 + 9 = 20.",
                "Either split is optimal for the second tree in this example. Choosing the depot again would also leave a sum of 20, but the pattern of the remaining errors would differ.",
            ),
            checkpoint(
                "Trace the next correction",
                "With the route tree chosen in round two, the current residuals are −3, −1, 1 and 3. The depot means are −2 and +2. The route means are −1 and +1.",
                "What is the predicted time for the far route from the south depot after the best third tree?",
                18,
                "The depot split explains the larger residual difference. Apply half of the south leaf’s mean to its current prediction.",
                "The depot tree leaves squared fitting error four, compared with 16 for the route split. It adds one minute to both south predictions. The far route from the south goes from 17 to 18 minutes.",
                "The three trees together predict 10, 12, 16 and 18. Their residuals are −2, 0, 0 and 2. The ensemble’s squared error is now eight, down from 80 at initialization.",
            ),
        ],
        (
            "Ask whether a fourth tree can fit an interaction",
            "Change only the south far time from 20 to 24. Can an ensemble of one-split trees on depot or route ever fit all four times exactly?",
            "Every such tree adds a depot effect or a route effect. The sum therefore has a single far-minus-near difference shared by both depots. The new data require a difference of four for north and eight for south.",
            "No number of these trees can reproduce both differences. A tree that splits by depot and then by route can learn the interaction. Another option is an explicit feature identifying the south far route.",
        ),
        """from statistics import mean

times = [8, 12, 16, 20]
depot, route = [0, 0, 1, 1], [0, 1, 0, 1]
pred = [mean(times)] * len(times)

def fit(groups):
    r = [y-p for y, p in zip(times, pred)]
    leaves = [mean(v for v, g in zip(r, groups) if g == k) for k in (0, 1)]
    update = [leaves[g] for g in groups]
    return sum((v-h)**2 for v, h in zip(r, update)), update

first, update = fit(depot)
pred = [p + 0.5*h for p, h in zip(pred, update)]
_, update = fit(route)
pred = [p + 0.5*h for p, h in zip(pred, update)]
second = sum((y-p)**2 for y, p in zip(times, pred))
_, update = min(fit(depot), fit(route))
answers = first, second, pred[-1] + 0.5 * update[-1]""",
        trace(
            "[7.5, 7.5, 12.5, 12.5]\n[6.25, 6.25, 13.75, 13.75]\n[5.625, 5.625, 14.375, 14.375]\n[5.3125, 5.3125, 14.6875, 14.6875]",
            "At rate one the first predictions become 5, 5, 15 and 15. The residuals are −1, 1, −1 and 1, with zero mean in each original leaf. Split the first observation away from the last three instead. The new corrections are −1 and +1/3, lowering the total squared error from four to 8/3.",
            (3, "The initial value is the mean of the four targets, ten. Repeating it creates one prediction per row."),
            (6, "The first residuals are −6, −4, 4 and 6. The two leaf means are −5 and +5. Repeating each mean twice assigns it to both observations in that leaf."),
            (8, "The first update adds half of each correction. Subsequent rounds halve the distance to the two leaf means, five and 15. Every row in a leaf receives the same increment."),
        ),
    ),
    "xgb-leaves": investigation(
        "Check whether a logistic split has enough curvature",
        (
            "An XGBoost tree is about to split a group of four examples. A proposed branch has two rows, yet the training configuration rejects it. The reason lies in the curvature of the logistic loss at the current predictions.",
            "For binary logistic loss with raw score z and probability p = sigmoid(z), the derivative with respect to z is g = p − y. Its second derivative is h = p(1 − p). XGBoost sums those terms in each candidate leaf.",
            "Use unit observation weights, λ = 1, no L1 penalty and no extra split cost. The proposed split places A and B on the left and C and D on the right. The minimum child weight is 0.4, measured in summed Hessians.",
        ),
        ("Row", "Current p", "Label y", "Proposed child"),
        [("A", 0.9, 0, "Left"), ("B", 0.9, 0, "Left"),
         ("C", 0.5, 1, "Right"), ("D", 0.5, 1, "Right")],
        [
            checkpoint(
                "Sum curvature within the left child",
                "The Hessian is largest at p = 0.5. As a predicted probability approaches either endpoint, its curvature shrinks. Compute the two contributions on the left.",
                "What is the summed Hessian H for the left child?",
                0.18,
                "Each row contributes 0.9 × 0.1.",
                "The two terms are 0.09 each, so H = 0.18. The right child has H = 0.25 + 0.25 = 0.5. The left child fails the minimum of 0.4.",
                "Both children have two rows. Their curvature differs because the predictions differ. The minimum child weight test can reject a split even when the row counts look balanced.",
            ),
            checkpoint(
                "Compute the proposed leaf update",
                "Temporarily ignore the child constraint. The left leaf has G = 0.9 + 0.9 = 1.8. Its local quadratic objective for an update w is Gw + (H + λ)w²/2.",
                "What raw score update minimizes that quadratic for the left leaf before applying the learning rate?",
                -1.8 / 1.18,
                "Set G + (H + λ)w to zero. The denominator includes the regularization term.",
                "The update is −1.8/(0.18 + 1) ≈ −1.525. The negative direction lowers the probabilities for A and B, whose labels are both zero.",
                "The update acts on log odds. With learning rate 0.1, the new logit is ln(9) − 0.1525 ≈ 2.045. Applying the sigmoid gives a probability near 0.885.",
            ),
            checkpoint(
                "Compare the split with its unsplit parent",
                "For a leaf, the decrease in the regularized quadratic at its minimum is G²/[2(H + λ)]. The split gain is the sum of the two child decreases minus the parent decrease. Use this convention with the factor of one half.",
                "What gain would the split have if the child constraint were lifted?",
                (1.8**2 / 1.18 + 1 / 1.5 - 0.8**2 / 1.68) / 2,
                "The right child has G = −1 and H = 0.5. The parent has G = 0.8 and H = 0.68.",
                "The gain is ½(3.24/1.18 + 1/1.5 − 0.64/1.68) ≈ 1.516. The two children allow updates in different directions, making the proposed split attractive.",
                "The gain is positive, but the original minimum child weight excludes the candidate before selection. A debugging report should include the constraint check alongside the gain.",
            ),
        ],
        (
            "Change one training hyperparameter",
            "Set the minimum child weight to 0.15 and keep all other values fixed. Is the split now eligible? How would a larger λ change the proposed update?",
            "Both Hessian sums exceed 0.15, so the split clears this constraint. Its positive gain also clears a zero split cost. Other candidate splits could still have higher gains.",
            "With λ = 4 the left raw update becomes −1.8/4.18 ≈ −0.431. The curvature totals stay the same. Regularization changes the fitted update while the child constraint uses the data Hessians alone.",
        ),
        """rows = [(0.9, 0), (0.9, 0), (0.5, 1), (0.5, 1)]
reg = 1

def derivatives(group):
    return (sum(p-y for p, y in group),
            sum(p*(1-p) for p, _ in group))

def decrease(g, h):
    return g*g / (2 * (h + reg))

left, right = derivatives(rows[:2]), derivatives(rows[2:])
g, h = left
gain = decrease(*left) + decrease(*right) - decrease(*derivatives(rows))
answers = h, -g / (h + reg), gain""",
        trace(
            "0 3.0 [3.3, 5.3]\n1 2.0 [3.2, 5.2]\n10 0.5 [3.05, 5.05]",
            "Duplicating both rows gives G = −12 and H = 4. The weights become 3, 2.4 and 12/14 ≈ 0.857. With zero regularization, both sums double and the ratio stays fixed. With a positive penalty the regularization term stays fixed while the data terms double.",
            (3, "For half squared error the gradients are −4 and −2, and each Hessian is one. This gives G = −6 and H = 2."),
            (5, "The negative gradient sum pushes the update upward. Adding a penalty of one increases the denominator from two to three, reducing the weight from three to two."),
            (6, "Only a tenth of each weight enters the new prediction. Both rows get the same increment because they share a leaf."),
        ),
    ),
    "permutation": investigation(
        "Shuffle a feature without breaking its operating context",
        (
            "An energy model uses a machine’s operating mode and its temperature. During startup, temperatures are low. During production, they are much higher. A global shuffle creates temperatures that the model never observed for the corresponding mode.",
            "Permutation importance asks how much a fixed model’s loss changes when a feature is reassigned. A global shuffle tests reliance under a broad disruption. A shuffle within operating modes tests reliance on variation that remains after the mode is known.",
            "The model predicts load as temperature minus a mode-specific offset. Use offset 10 for startup and 40 for production. The loss is mean absolute error. Compare two specific permutations on the same four validation rows.",
        ),
        ("Mode", "Temperature", "Observed load"),
        [("Startup", 12, 2), ("Startup", 14, 4),
         ("Production", 45, 5), ("Production", 47, 7)],
        [
            checkpoint(
                "Establish the unshuffled loss",
                "Compute the prediction for each row using its own temperature and mode. The measured load is the target. The model and the targets will stay fixed in the two shuffle experiments.",
                "What is the baseline mean absolute error?",
                0,
                "The first prediction is 12 − 10. The third is 45 − 40.",
                "The predictions are 2, 4, 5 and 7. Each matches its target, so the mean absolute error is zero.",
                "With a zero baseline, the change in loss equals the shuffled loss. In real validation data, subtract the original loss even if the model already makes some errors.",
            ),
            checkpoint(
                "Swap temperatures between modes",
                "Use the reordered temperatures 45, 47, 12 and 14. Keep each row’s original mode and load. This permutation preserves the overall temperature distribution but changes the pairing with the mode.",
                "What is the increase in mean absolute error under this global shuffle?",
                33,
                "The first prediction is now 45 − 10 = 35. The third becomes 12 − 40 = −28.",
                "The new predictions are 35, 37, −28 and −26. Each differs from its target by 33 in absolute value. The mean error rises by 33.",
                "The negative loads show that the shuffle has moved the model into unfamiliar combinations. A large measured importance can reflect sensitivity to these implausible inputs.",
            ),
            checkpoint(
                "Shuffle within operating modes",
                "Swap the two temperatures within startup and the two within production. The resulting order is 14, 12, 47 and 45. Each row still receives a temperature observed in its mode.",
                "What is the increase in mean absolute error for this within-mode permutation?",
                2,
                "The model’s offset stays the same for each row. Each replacement changes the temperature by two units.",
                "The predictions are 4, 2, 7 and 5. The four absolute errors are all two. The loss increases by two.",
                "The two results answer different questions. The global experiment disrupts both between-mode and within-mode information. The grouped experiment measures reliance on differences between runs of the same mode.",
            ),
        ],
        (
            "Average over all within-mode shuffles",
            "A random shuffle within each two-row group can also leave that group unchanged. Enumerate the four possible combinations of swaps. What is the mean importance over all four equally likely permutations?",
            "Swapping neither group gives zero loss. Swapping either group alone gives mean absolute error one. Swapping both gives two. The expected increase is (0 + 1 + 1 + 2)/4 = 1.",
            "The single experiment that swapped both groups gave twice that expected value. Repeat random permutations and report their spread. With only two observations per mode, the estimate is sensitive to this small validation sample.",
        ),
        """from statistics import mean

temperatures = [12, 14, 45, 47]
offsets = [10, 10, 40, 40]
loads = [2, 4, 5, 7]

def loss(order):
    return mean(abs(temperatures[i] - offset - y)
                for i, offset, y in zip(order, offsets, loads))

base = loss(range(len(loads)))
across = loss([2, 3, 0, 1])
within = loss([1, 0, 3, 2])
answers = base, across - base, within - base""",
        trace(
            "Base 0\nShuffled [3.2, 3.2, 2.4, 4.8, 3.2, 4.8]",
            "Use a prediction of a + b, where both features initially equal x. Shuffling one copy produces errors of magnitude |a − x|. Applying the same shuffle to both doubles every error. For the first permutation the respective means are 1.6 and 3.2.",
            (3, "The seed fixes a sequence of permutations. Each call to the generator advances its state."),
            (5, "The target is exactly twice the single feature. The original model therefore fits all five rows without error."),
            (7, "The error function uses the supplied feature order but keeps the target order fixed. It averages the absolute differences between the predictions and the targets."),
            (9, "Each sample contains all five feature values without replacement. The six shuffled losses differ because each permutation breaks the original pairing in a different way."),
        ),
    ),
}
