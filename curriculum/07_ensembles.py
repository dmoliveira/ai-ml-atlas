from curriculum import L

title = "Trees & boosting"
summary = "Grow a tree, combine many of them and test what XGBoost learns."
libraries = ["XGBoost", "scikit-learn", "NumPy", "Matplotlib"]
requires = [3, 5]
reading = [
    ["scikit-learn · Decision trees", "https://scikit-learn.org/stable/modules/tree.html"],
    ["XGBoost · Introduction to boosted trees", "https://xgboost.readthedocs.io/en/stable/tutorials/model.html"],
    ["scikit-learn · Permutation importance", "https://scikit-learn.org/stable/modules/permutation_importance.html"],
]
project = "Benchmark tree ensembles"
brief = "Compare a shallow tree, a random forest and XGBoost gbtree on the same synthetic demand data. Identify which model handles interactions without hiding training costs."
milestones = [
    "Use one fixed split and one target. Compare each method with a training-mean baseline using the same validation MAE.",
    "Tune depth on validation only. Record elapsed fit time and evaluate the frozen settings on the common test set.",
    "Shuffle one validation feature at a time. Add a near-duplicate column, rerun and explain how redundancy changes importance."
]
lessons = [
    L("tree-splits", "Choose a split with Gini impurity",
      "A decision tree asks a sequence of small questions. A classification split is useful when the resulting groups contain fewer mixed labels. Gini impurity measures how mixed a node is using its class proportions.",
      "Compute impurity for each child and weight by its share of observations. Compare the weighted result with the parent. The tree chooses a local gain, so a first split with little immediate value may hide an excellent two-step rule.",
      "Gini = 1 − Σpₖ²     •     gain = parent impurity − weighted child impurity",
      "Four red and four blue labels give impurity 0.5. If two equally sized children each contain three of one class and one of the other, both have impurity 0.375. Gain is 0.125.",
      """from collections import Counter
def gini(items):
    return 1-sum((n/len(items))**2 for n in Counter(items).values())

y = 'RRRBBBRB'
for i in range(1, len(y)):
    after = (i*gini(y[:i]) + (len(y)-i)*gini(y[i:]))/len(y)
    print(i, round(gini(y)-after, 3))""",
      "Change the order of labels. Find the best split and compare it with a split isolating a single point. Treat the order as sorted by one feature.",
      ("Why weight child impurities by size?", "To account for the fraction of examples affected", "So small pure groups always win", "To force the tree to be balanced", "A tiny pure leaf should not contribute as much as a large mixed leaf to the average impurity of an observation."),
      [(f"A binary leaf has {a} red and {10-a} blue examples. What is Gini impurity?", round(2*a*(10-a)/100,2), f"Use 1 − ({a}/10)² − ({10-a}/10)². The result is {2*a*(10-a)/100:g}.") for a in (0,1,3,5)]),

    L("tree-depth", "Control tree complexity",
      "A deep tree can isolate individual examples with a chain of questions. A tiny change in a sensor reading may then jump between very different predictions. Limiting depth or requiring larger leaves trades detail for stability.",
      "In a regression tree trained with squared error, each leaf predicts its training mean. A split is worthwhile when the reduction in squared error justifies extra leaves. Cost complexity pruning adds a price per leaf. Choose that price on validation data.",
      "penalized score = training loss + α × number of leaves",
      "Tree A has training loss 10 and two leaves. Tree B has loss 6 and six leaves. At a price of 2 each, their scores are 14 and 18. The smaller tree wins despite higher raw loss.",
      """trees = [(10, 2), (6, 6), (5, 12)]
for alpha in [0, 0.5, 2]:
    scores = [loss + alpha*n for loss,n in trees]
    print(alpha, "winning index", scores.index(min(scores)))""",
      "Find exactly where the first two trees tie. Repeat after doubling all loss values. Which hyperparameter must scale with them?",
      ("A binary tree has depth 3 with root depth zero. What is the maximum leaf count?", "8", "3", "16", "The number of positions at most doubles per level. Three splits along each path give at most two cubed leaves."),
      [(f"Training loss is {v}, α is {a} and the tree has 5 leaves. What is its penalized score?", v+5*a, f"The penalty contributes 5 × {a}. Add the loss of {v}.") for v,a in ((4,2),(9,0.5),(6,1),(12,3))]),

    L("forests", "Bootstrap a random forest",
      "If several trees make different errors, averaging can make predictions more stable. A random forest varies both the examples used to fit each tree and the candidate features considered at each split. Correlated trees offer less benefit.",
      "A bootstrap sample draws rows with replacement. Some rows occur several times and others never appear. The missing rows are out of bag for this tree and can provide internal predictions. This does not solve leakage between related observations.",
      "P(a row is omitted in n draws) = (1 − 1/n)ⁿ",
      "For four rows and four independent draws, one particular row is omitted with probability (3/4)⁴ ≈ 0.316. In large samples that probability approaches about 0.368.",
      """from random import Random
rng = Random(7)
population = list(range(8))
for _ in range(3):
    sample = rng.choices(population, k=8)
    print(sample, "omitted", sorted(set(population)-set(sample)))""",
      "Repeat the bootstrap 1,000 times and estimate how often row zero is absent. Compare with the formula. Contrast sampling without replacement.",
      ("Which pair offers the least diversity when averaged?", "Two trees with identical predictions everywhere", "Trees trained on different bootstrap samples", "Trees restricted to different features", "Averaging exact copies returns the same predictor. Randomness is useful when the resulting errors differ."),
      [(f"A regression forest predicts {x}, {x+4} and {x+5}. What is its equally weighted prediction?", x+3, f"Average the three outputs. Their sum is {3*x+9}.") for x in (2,4,10,21)]),

    L("boosting", "Boost by correcting residuals",
      "Boosting builds a sequence of trees. Each new tree tries to improve the predictions already made. With half squared error, the direction of improvement for each example is its residual, which becomes the next tree’s training target.",
      "A learning rate shrinks the contribution of each tree. Smaller steps often need more rounds. For other losses the pseudo-residual is the negative derivative with respect to the prediction. Monitor a separate validation metric to choose when to stop.",
      "Fₘ(x) = Fₘ₋₁(x) + η hₘ(x)",
      "A current prediction of 12 misses a target of 20 by 8. A small leaf proposes a correction of 6. With a learning rate of 0.25 the new prediction is 13.5. Its residual is 6.5.",
      """from statistics import mean
y = [4, 6, 14, 16]
pred = [mean(y)] * len(y)
for _ in range(4):
    residual = [a-b for a,b in zip(y,pred)]
    correction = [mean(residual[:2])]*2 + [mean(residual[2:])]*2
    pred = [p + 0.5*h for p,h in zip(pred, correction)]
    print(pred)""",
      "Use rate one. Explain why later trees with the same split cannot remove the remaining within-leaf errors. Change the split on the next round.",
      ("What is fitted in the next squared-error boosting step?", "Remaining errors of the current ensemble", "Only the original feature means", "An independent copy of the first tree", "Later trees depend on current predictions. Once the residual pattern changes, the next useful split can change too."),
      [(f"The current score is {p}. The next tree outputs {h} and η = 0.2. What is the updated score?", p+0.2*h, f"Add 0.2 × ({h}) to {p}.") for p,h in ((5,10),(4,-5),(0,3),(12,-8))]),

    L("xgb-leaves", "Inside an XGBoost leaf",
      "XGBoost uses both slope and curvature information to propose a new leaf value. Sum the gradients of examples in a leaf and do the same for their second derivatives. A penalty in the denominator shrinks updates supported by little curvature.",
      "For half squared error each gradient is prediction minus target and each Hessian is one. A second order expansion plus an L2 leaf penalty gives the update below when there is no L1 penalty or step constraint. The learning rate is applied afterward.",
      "leaf weight = −G / (H + λ)",
      "For predictions [3, 5] and targets [7, 7], the gradients are −4 and −2. The Hessians sum to 2. With λ = 1 the leaf proposes +2. Shrinkage of 0.1 adds just 0.2 to each prediction.",
      """pred, target = [3, 5], [7, 7]
G = sum(a-b for a,b in zip(pred, target))
H = len(pred)
for reg in [0, 1, 10]:
    weight = -G/(H+reg)
    print(reg, weight, [p+0.1*weight for p in pred])""",
      "Duplicate every row in this leaf. Which weights change with duplication? Compare positive regularization with no regularization.",
      ("For fixed positive H, how does larger λ affect a nonzero update?", "It shrinks the magnitude", "It reverses its sign", "It always doubles it", "Only the positive denominator grows. The sign still comes from minus the gradient sum."),
      [(f"A leaf has G = {g}, H = {h} and λ = 2. What is its weight before shrinkage?", -g/(h+2), f"Negate {g} and divide by {h+2}.") for g,h in ((-10,3),(12,2),(-3,4),(6,10))]),

    L("permutation", "Measure reliance by shuffling",
      "To test how much a fitted model relies on a column, break its link to the other rows and measure how performance changes. Permutation importance asks about this model, this dataset and this metric. It does not establish a causal effect.",
      "Keep model weights fixed and shuffle a single validation column repeatedly. For a loss, subtract the original loss from the shuffled loss. Correlated substitutes can mask one another. Independent shuffling may also create examples that never occur naturally.",
      "importance for a loss = mean shuffled loss − original loss",
      "A model with MAE 3 scores 6, 7 and 5 after three permutations. The mean shuffled loss is 6. The estimated importance is 3 error units. Keep the individual changes to show variability.",
      """from random import Random
from statistics import mean
rng = Random(8)
x = [1, 2, 3, 4, 5]
y = [2*v for v in x]
def error(z):
    return mean(abs(2*a-b) for a,b in zip(z,y))
print("Base", error(x))
print("Shuffled", [error(rng.sample(x, len(x))) for _ in range(6)])""",
      "Add a second copy of the feature and average both before predicting. Shuffle one, then jointly shuffle the two with the same permutation.",
      ("A redundant column has low importance. What is safe to conclude?", "The model may have another way to get its information", "The measurement has no causal role", "The dataset has no noise", "A correlated proxy can preserve predictions. This test concerns model reliance under one perturbation."),
      [(f"Baseline MAE is {b}. After shuffling, two MAEs are {s} and {s+2}. What is the estimated importance?", s+1-b, f"Average the shuffled values to get {s+1}. Subtract the original {b}.") for b,s in ((3,5),(1,7),(6,4),(2,2))])
]
