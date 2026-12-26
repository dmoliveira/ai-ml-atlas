from . import session, explain, worked, experiment, problem


SESSIONS = {
    "tree-splits": session(
        "Evaluate competing decision-tree splits from class counts and explain why a tiny pure leaf can be less helpful than a large mixed one.",
        explain(
            "How much uncertainty does a split remove?",
            "A classification tree asks a sequence of questions. A numerical split might send readings at or below 7 to the left child and higher readings to the right. Each node contains the examples that reached it. A leaf can predict its most frequent class or report the class fractions observed there.",
            "Gini impurity is one minus the sum of squared class proportions. It equals the probability that two independent draws from the node’s class distribution have different labels. For a binary node with positive fraction p it is 2p(1 − p). It is zero for a pure node and reaches 0.5 at an equal split.",
            "Compare the parent with the weighted average of its children. A child containing one case deserves a smaller share than a child containing most of the data. With a continuous feature, candidate thresholds between consecutive distinct training values produce all possible nonempty partitions. Tied values must travel together.",
        ),
        worked(
            "Pick a threshold for a fault detector",
            "Six sorted readings are 1, 2, 3, 4, 5 and 6 with labels 0, 0, 1, 0, 1 and 1. Compare thresholds 1.5, 2.5 and 3.5 using the rule x ≤ threshold on the left.",
            [
                "The parent has three positives and three negatives. Its impurity is 0.5. At 1.5, the left child is pure. The right has three positives among five, so its impurity is 2 × 3/5 × 2/5 = 0.48.",
                "The weighted impurity is 5/6 × 0.48 = 0.4. The gain is 0.1. The pure leaf describes only one observation.",
                "At 2.5, the left child is again pure. The right has three positives among four. Its impurity is 0.375. Weighting by 4/6 gives 0.25 and the gain is 0.25.",
                "At 3.5, each child has a 2-to-1 class ratio. Both have impurity 4/9. The gain is 0.5 − 4/9 ≈ 0.0556. Of these candidates, 2.5 wins.",
            ],
            "The tree makes a greedy local choice. A split that gives the largest immediate gain can lead to a worse finished tree than a different first split. A validation set helps assess the entire model.",
        ),
        experiment(
            "Check every candidate threshold",
            "For the six sorted labels, evaluate all five possible cuts. Predict whether the best split is unique.",
            """labels = [0, 0, 1, 0, 1, 1]

def gini(values):
    p = sum(values) / len(values)
    return 2*p*(1-p)

for cut in range(1, len(labels)):
    left, right = labels[:cut], labels[cut:]
    after = (cut*gini(left) + len(right)*gini(right)) / len(labels)
    print(cut + 0.5, len(left), len(right),
          f"{gini(labels)-after:.3f}", sep=" | ")""",
            ("Cut", "Left n", "Right n", "Gain"),
            [(1.5, 1, 5, "0.100"), (2.5, 2, 4, "0.250"), (3.5, 3, 3, "0.056"),
             (4.5, 4, 2, "0.250"), (5.5, 5, 1, "0.100")],
            "The thresholds 2.5 and 4.5 tie. One isolates the low readings and the other isolates the high readings. Their predictions need not agree in the middle. A reproducible training implementation needs a stable rule to choose between equal gains.",
            "Flip the third label to zero. Then require both leaves to contain at least three observations. Which thresholds survive? Compare the surviving split with the unconstrained best choice.",
        ),
        problem(
            "Compare splits with unequal child sizes",
            "A parent contains 12 positives and 8 negatives. Split A makes a pure leaf of two positives and leaves the other 18 cases together. Split B makes two equal leaves containing 9 and 3 positives respectively. Calculate both gains and select the stronger split.",
            "Compute each child’s positive fraction, then multiply its impurity by its fraction of the 20 rows.",
            "The parent impurity is 2 × 0.6 × 0.4 = 0.48. Split A has weighted impurity 18/20 × 2 × 10/18 × 8/18 = 4/9. Its gain is about 0.0356.",
            "Split B has child impurities 0.18 and 0.42. Their average is 0.30, giving gain 0.18. B produces much clearer separation across the full dataset even though neither child is pure.",
        ),
    ),
    "tree-depth": session(
        "Trace cost-complexity pruning and distinguish the number of leaves, depth and minimum leaf size as controls on model complexity.",
        explain(
            "How many distinctions should a tree learn?",
            "A binary tree with maximum depth d can contain up to 2ᵈ leaves when the root has depth zero. A balanced tree can reach that limit. A tree that repeatedly splits just one branch can be deep with few leaves. Depth limits the number of questions per prediction. Leaf count limits the number of distinct regions.",
            "A minimum leaf size prevents a split from isolating too few observations. This can stabilize leaf averages or class proportions. It can also erase a real rare subgroup. Inspect validation errors by group, especially when the training sample is unbalanced.",
            "Pruning starts with a grown tree and considers replacing a subtree by a single leaf. If the replacement increases training loss by Δ and removes r leaves, the penalty saving is αr. A replacement lowers the penalized objective when α exceeds Δ/r. The choice depends on the loss convention and the set of subtrees available.",
        ),
        worked(
            "Find where a simpler tree overtakes its parent",
            "A subtree has four leaves and total training loss 6. Collapsing it to one leaf would raise its loss to 15. The rest of the tree is fixed.",
            [
                "The replacement costs 15 − 6 = 9 extra loss units. It removes three leaves. The break-even price is 9/3 = 3 per leaf.",
                "At α = 2 the original score is 6 + 8 = 14 and the replacement scores 15 + 2 = 17. Keep the four leaves.",
                "At α = 4 the original scores 22 and the replacement scores 19. The single leaf wins. At α = 3 both score 18, so a preference for fewer leaves breaks the tie.",
                "Suppose a two-leaf alternative scores 9 before penalties. At α = 3 it scores 15, lower than both candidates above. Comparing only the largest and smallest trees could miss the best compromise.",
            ],
            "A pruning path supplies candidate models. Compare those candidates on validation data. An objective value computed with one penalty strength is not a validation score for another strength.",
        ),
        experiment(
            "Which candidate survives each penalty?",
            "Three nested trees have training losses 15, 9 and 6, with one, two and four leaves. Use the simpler tree to break ties.",
            """trees = [(1, 15), (2, 9), (4, 6)]
for alpha in [0, 1, 1.5, 3, 6, 8]:
    score, leaves = min((loss + alpha*k, k) for k, loss in trees)
    print(alpha, leaves, f"{score:g}", sep=" | ")""",
            ("Price", "Leaves", "Score"),
            [(0, 4, 6), (1, 4, 10), (1.5, 2, 12), (3, 2, 15), (6, 1, 21), (8, 1, 23)],
            "At 1.5 the four-leaf tree ties the two-leaf tree. At 6 the two-leaf tree ties the single leaf. Python compares the second tuple entry when scores tie. The jump from four leaves to one skips an important range of prices.",
            "Add a three-leaf tree with loss 7. Calculate its break-even prices against both neighboring trees. Then try a loss of 8 and see whether the new candidate ever wins.",
        ),
        problem(
            "Compare two pruning conventions",
            "A tree with 100 training rows has five leaves and total loss 20. Pruning to two leaves gives total loss 29. Find the tie price when the objective uses total loss. A different implementation uses mean loss. What price gives the same decision?",
            "Express each objective in the same units before comparing. The replacement removes three leaves.",
            "The increase in total loss is 9, so the price is 9/3 = 3. Both candidates then score 35. With mean loss, divide the whole objective by 100. The matching price is 0.03, and each score is 0.35.",
            "A larger price favors the two-leaf tree under either convention. A reported regularization value is interpretable only with the definition of training loss and the treatment of sample weights. Record those details when reproducing a pruning result.",
        ),
    ),
    "forests": session(
        "Explain how bootstrap samples and feature subsampling diversify trees, and calculate the effect of correlated errors on a forest.",
        explain(
            "Why average several trees?",
            "A deep tree can change sharply when a few training rows change. A random forest fits many trees on resampled data and lets each split consider a random subset of features. For regression it averages predictions. For classification a common implementation averages class probabilities before choosing a label.",
            "A bootstrap sample of n draws with replacement contains repeats. For a particular row, each draw has probability 1 − 1/n of missing it. Its probability of being absent from the tree is (1 − 1/n)ⁿ. Use predictions from the trees that omitted the row to estimate its out-of-bag performance.",
            "Averaging removes some variation when the trees make different errors. A shared error survives. Feature subsampling can prevent every tree from choosing the same dominant predictor at its first split. It can also weaken individual trees if it excludes useful inputs. Evaluate the combined result.",
        ),
        worked(
            "Derive the variance of a forest prediction",
            "Suppose each of T trees has prediction variance σ² at a fixed input, with pairwise correlation ρ. This is a simplified model of variation across training runs.",
            [
                "The variance of the sum contains T individual variances and T(T − 1) covariance terms. Each covariance is ρσ² under the stated assumptions.",
                "Divide by T² for the average. Its variance is σ²[ρ + (1 − ρ)/T]. For independent predictions, ρ = 0 and the variance is σ²/T.",
                "With σ² = 9, ρ = 0.25 and T = 9, the variance is 9 × (0.25 + 0.75/9) = 3. The standard deviation is √3.",
                "Even a very large forest approaches variance 9 × 0.25 = 2.25. Lowering the correlation can help more than adding more trees once the individual variation has mostly averaged away.",
            ],
            "Variance is only one part of prediction error. A group of trees that all underestimate the same target can have low variance and a large systematic bias.",
        ),
        experiment(
            "When do returns from extra trees diminish?",
            "Compare independent trees with two correlated groups. For each tree count, calculate the average prediction variance with individual variance nine.",
            """for trees in [1, 3, 9, 90]:
    values = [9*(rho + (1-rho)/trees) for rho in [0, 0.25, 0.75]]
    print(trees, *(f"{v:.3f}" for v in values), sep=" | ")""",
            ("Trees", "ρ = 0", "ρ = 0.25", "ρ = 0.75"),
            [(1, "9.000", "9.000", "9.000"), (3, "3.000", "4.500", "7.500"),
             (9, "1.000", "3.000", "7.000"), (90, "0.100", "2.325", "6.775")],
            "The one-tree rows coincide because no covariance terms enter. Going from nine to ninety trees removes 0.9 variance units for independent trees and only 0.225 for the most correlated group. When ρ = 1, all predictions move together and averaging has no effect on variance.",
            "Add 900 trees and a correlation of one. Recalculate the ratio of the two largest variances. Then set the individual variance to 16 and compare the benefit from reducing correlation with adding trees.",
        ),
        problem(
            "Build an out-of-bag prediction",
            "Four rows are numbered 0 to 3. Three bootstrap samples are [0, 0, 1, 2], [1, 2, 3, 3] and [0, 2, 2, 3]. For row 1 the trees predict 7, 8 and 11. Which prediction is eligible for out-of-bag evaluation? Which row lacks any eligible prediction?",
            "For each tree, write down the set of row IDs that never appear in its sample.",
            "The omitted sets are {3}, {0} and {1}. Only the third tree can supply an out-of-bag prediction for row 1, so the answer is 11. Row 2 appears in all three samples and has no eligible prediction.",
            "The full forest average for row 1 is 26/3 ≈ 8.67. That includes trees trained on the row and cannot be used as its out-of-bag estimate. With few trees, report coverage and add more trees before relying on this diagnostic. For repeated measurements, check whether other rows from the same device remain in training.",
        ),
    ),
    "boosting": session(
        "Follow successive corrections in squared-error gradient boosting and distinguish a smaller learning rate from a smaller number of trees.",
        explain(
            "Fit the error left by the current model",
            "A boosted model builds an additive prediction in stages. Start with a constant, then fit a small tree that improves the current predictions. With half squared error, the negative derivative with respect to a prediction is the residual y − F(x). A regression tree fitted to those residuals proposes a correction.",
            "In a leaf, the best constant under squared error is the mean of the residuals reaching it. A learning rate η scales that correction before it is added to the ensemble. For a different loss, the tree can fit a different negative gradient. The simple residual rule follows from the squared loss used here.",
            "A large step can improve training error quickly. Smaller steps allow more stages to respond to the residuals that remain. Compare learning rates at meaningful numbers of rounds, track a held-out metric and choose a stopping rule before reading the final test.",
        ),
        worked(
            "Fit the first two trees to four targets",
            "At inputs 1, 2, 3 and 4 the targets are 2, 4, 8 and 10. Start at their mean of 6. Restrict both trees to the same split between 2 and 3. Use η = 0.5.",
            [
                "The initial residuals are −4, −2, 2 and 4. Their mean squared error is (16 + 4 + 4 + 16)/4 = 10. The left residual mean is −3 and the right mean is 3.",
                "The first tree proposes [−3, −3, 3, 3]. Adding half the proposal produces predictions [4.5, 4.5, 7.5, 7.5]. The residuals become [−2.5, −0.5, 0.5, 2.5].",
                "The next leaf means are −1.5 and 1.5. Add half again. The new predictions are [3.75, 3.75, 8.25, 8.25]. The residuals are [−1.75, 0.25, −0.25, 1.75].",
                "The left predictions approach 3 and the right predictions approach 9. With this fixed partition the best errors are [−1, 1, −1, 1]. The mean squared error approaches 1, because the trees cannot distinguish the two points within a leaf.",
            ],
            "Real boosting can change the split at every stage. A new partition can distinguish observations that were previously grouped together. The example isolates how the learning rate affects repeated corrections.",
        ),
        experiment(
            "How much error remains after two rounds?",
            "Use the same fixed split and test four learning rates. Compare the first left prediction, the second and the final training error.",
            """for rate in [0.1, 0.5, 1.0, 1.5]:
    left, right = 6, 6
    for step in range(2):
        left += rate * (3 - left)
        right += rate * (9 - right)
        if step == 0:
            first = left
    errors = [2-left, 4-left, 8-right, 10-right]
    mse = sum(e*e for e in errors) / 4
    print(rate, f"{first:.2f}", f"{left:.2f}",
          f"{mse:.4f}", sep=" | ")""",
            ("Rate", "First left", "Next left", "MSE"),
            [(0.1, "5.70", "5.43", "6.9049"), (0.5, "4.50", "3.75", "1.5625"),
             (1.0, "3.00", "3.00", "1.0000"), (1.5, "1.50", "3.75", "1.5625")],
            "At 1.5 the first update crosses the target mean and the second crosses back. The multiplier on the error of a leaf mean is 1 − η. The two rates 0.5 and 1.5 therefore give the same squared error at each step in this fixed-partition experiment.",
            "Run for five rounds. Which rates still have equal error? Try η = 2 and observe how the left prediction alternates. Compare the result with the gradient-descent stability calculation.",
        ),
        problem(
            "Choose a stopping round from validation loss",
            "After rounds 0 through 5, training losses are [10, 7, 5, 4, 3, 2] and validation losses are [11, 8, 6, 5, 5.1, 5.4]. Stop after two consecutive rounds without a strict validation improvement. Identify the stopping round and the model to evaluate on the test set.",
            "Track the best validation result and count consecutive rounds that fail to beat it.",
            "The best validation score is 5 at round 3. Round 4 raises it to 5.1 and round 5 raises it to 5.4. The stopping rule fires at round 5, after two failures to improve.",
            "Evaluate the model through round 3. That means the initial constant and three corrections. The training loss continued falling, so selecting on training performance would have kept the later model. Record both the stopping round and the best round to make the experiment reproducible.",
        ),
    ),
    "xgb-leaves": session(
        "Use the first and second derivatives of a loss to compute an XGBoost leaf update and evaluate a candidate split with a leaf penalty.",
        explain(
            "A tree can use curvature as well as slope",
            "For each training example, take the first derivative g and second derivative h of the loss with respect to the current prediction score. In a proposed leaf the same adjustment w applies to all its examples. Sum their gradients to get G and their curvatures to get H. These two totals summarize the local quadratic approximation for that leaf.",
            "With an L2 penalty λ and no L1 penalty, the part of the objective that depends on w is Gw + ½(H + λ)w². The derivative is G + (H + λ)w. If H + λ is positive, the minimum occurs at −G/(H + λ). The estimated reduction from zero adjustment is ½G²/(H + λ).",
            "A split creates two leaves in place of one. Add the reductions for the two children, subtract the parent reduction and subtract the price γ of the extra leaf. A positive result favors the split in this simplified objective. The learning rate scales the final correction after the tree has been selected.",
        ),
        worked(
            "Check a candidate split with opposite gradients",
            "The left child has G = −6 and H = 3. The right has G = 4 and H = 1. Use λ = 1, γ = 2 and learning rate 0.2. Assume both children satisfy the other split constraints.",
            [
                "The combined leaf has G = −2 and H = 4. Its best adjustment is 2/5 = 0.4 and its estimated reduction is ½ × 4/5 = 0.4.",
                "The left child proposes 6/4 = 1.5 with reduction ½ × 36/4 = 4.5. The right proposes −4/2 = −2 with reduction ½ × 16/2 = 4.",
                "The split gain is 4.5 + 4 − 0.4 − 2 = 6.1. The opposing gradients almost cancel in the parent. Splitting lets each group move in its preferred direction.",
                "Scale the two child weights by 0.2. The actual updates are +0.3 and −0.4. The reported gain was computed from the unscaled local objective. It need not equal the observed loss decrease after shrinkage.",
            ],
            "For logistic loss, curvature depends on the current predicted probability through p(1 − p). A minimum child weight based on summed curvature is different from a minimum count of rows.",
        ),
        experiment(
            "How strongly does regularization shrink a leaf?",
            "Use the two children above. Increase λ and compare both weights with the gain after charging two units for the split.",
            """for penalty in [0, 1, 3, 9]:
    left = 6 / (3 + penalty)
    right = -4 / (1 + penalty)
    gain = 0.5 * (36/(3+penalty) + 16/(1+penalty)
                  - 4/(4+penalty)) - 2
    print(penalty, f"{left:.2f}", f"{right:.2f}",
          f"{gain:.3f}", sep=" | ")""",
            ("λ", "Left", "Right", "Gain"),
            [(0, "2.00", "-4.00", "11.500"), (1, "1.50", "-2.00", "6.100"),
             (3, "1.00", "-1.00", "2.714"), (9, "0.50", "-0.40", "0.146")],
            "The right leaf starts with lower curvature and responds sharply to the first increase in λ. The gain approaches the negative leaf price as both weights shrink toward zero. A positive gain is only one condition for a split. A minimum child curvature or maximum depth can also forbid it.",
            "Try λ = 10 and λ = 12. Find where the sign changes. Change the leaf price from two to zero and explain which part of the calculation moves and which weights stay the same.",
        ),
        problem(
            "Translate a logit update back into a probability",
            "A binary classifier assigns probability 0.5 to each of three examples with labels [1, 1, 0]. For logistic loss the per-row gradient is p − y and curvature is p(1 − p). Compute the leaf update at λ = 0.25. Use learning rate 0.4 and find the new probability.",
            "The score starts at zero because the initial odds are one. Apply the update on the score scale before using the sigmoid.",
            "The gradients are −0.5, −0.5 and 0.5, so G = −0.5. Each curvature is 0.25 and H = 0.75. The leaf weight is 0.5/(0.75 + 0.25) = 0.5.",
            "The update is 0.4 × 0.5 = 0.2. The new logit is 0.2, giving 1/(1 + exp(−0.2)) ≈ 0.550. Adding 0.2 directly to 0.5 would confuse the logit and probability scales. The two positive examples pull the prediction upward.",
        ),
    ),
    "permutation": session(
        "Measure how much a fitted model relies on a feature, then test how correlated inputs and repeated shuffles affect the interpretation.",
        explain(
            "Break one association at a time",
            "Fit a model and freeze it. Measure a loss on held-out observations. Shuffle a feature across those rows, leaving the targets and other features fixed, and measure the loss again. For a loss where lower is better, the increase estimates how much the model relied on that feature under the chosen perturbation.",
            "Repeat the shuffle. A single permutation can leave important values in place or accidentally create an easier problem. Record all differences and their average. A small negative estimate is possible. It means the shuffled inputs happened to improve the score on these cases. More shuffles reveal variability from the shuffle itself.",
            "Two sensors can carry nearly identical information. Shuffling one leaves the other intact. Shuffling both separately may also create physically impossible combinations. A joint permutation can move the two readings together, preserving their relationship while disrupting their association with the target. The question changes from individual to joint reliance.",
        ),
        worked(
            "A model that averages duplicate readings",
            "Four held-out targets are [0, 2, 4, 6]. Both features A and B equal the target in this toy example. The fitted model predicts (A + B)/2. Evaluate MAE after reversing one or both columns.",
            [
                "The unmodified predictions are exact. Baseline MAE is zero. Reversing A gives [6, 4, 2, 0] while B remains [0, 2, 4, 6].",
                "The new predictions are all 3. Absolute errors are 3, 1, 1 and 3, so MAE rises by 2.",
                "Reversing B alone gives the same result. Reverse both with the same permutation and the predictions become [6, 4, 2, 0]. Absolute errors are 6, 2, 2 and 6. MAE rises by 4.",
                "Now suppose the model used A alone. Shuffling B would have no effect even though B contains the same predictive information. A different fitting procedure could rely on B instead.",
            ],
            "This is a controlled dependence test for the particular model and dataset. A loss change cannot establish that intervening on a physical sensor would change the outcome.",
        ),
        experiment(
            "Compare paired and individual shuffles",
            "Use a reversal and a one-position rotation as two deterministic permutations. Compare the increase in MAE when one or both readings move.",
            """y = [0, 2, 4, 6]
for name, order in [("Reverse", y[::-1]),
                    ("Rotate", y[1:] + y[:1]),
                    ("Identity", y)]:
    one = sum(abs((a+b)/2-b) for a, b in zip(order, y)) / len(y)
    both = sum(abs(a-b) for a, b in zip(order, y)) / len(y)
    print(name, f"{one:g}", f"{both:g}", sep=" | ")""",
            ("Order", "One feature", "Both"),
            [("Reverse", 2, 4), ("Rotate", 1.5, 3), ("Identity", 0, 0)],
            "The joint change is exactly twice the individual change because the model averages two identical columns. Identity leaves every row in place. On a tiny dataset the choice of permutation matters. A real estimate would sample multiple permutations and report their spread.",
            "Use unequal weights 0.9 and 0.1. Compare shuffling the first and second feature separately. Then replace the average with max(a, b) and check whether the two individual changes still add up to the joint change.",
        ),
        problem(
            "Interpret a negative importance estimate",
            "Baseline MAE is 2.5. Three shuffles of A give 2.3, 2.6 and 2.3. Shuffling B gives 3.0, 3.4 and 3.2. Compute both importance estimates and describe a follow-up before dropping A.",
            "Subtract the same baseline from each shuffled loss. Check whether the sign is consistent across the repetitions.",
            "A’s differences are −0.2, 0.1 and −0.2, averaging −0.1. B’s differences are 0.5, 0.9 and 0.7, averaging 0.7. A’s estimated effect is small and changes sign.",
            "Repeat the test across held-out groups and check whether A duplicates another feature. Compare a model trained without A against the original on the same validation cases. Removing an input and refitting can change how the model uses the remaining inputs. The permutation score alone cannot answer that question.",
        ),
    ),
}
