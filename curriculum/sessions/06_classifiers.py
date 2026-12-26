from . import session, explain, worked, experiment, problem


SESSIONS = {
    "neighbors": session(
        "Compute a nearest-neighbor vote, test its sensitivity to k and explain why distance matters when interpreting the vote.",
        explain(
            "A local rule needs a definition of nearby",
            "A k-nearest neighbors classifier keeps the training examples. For a new point, compute distances, identify the closest k and vote with their labels. Training can be as simple as storing the data. A direct query in d dimensions takes work proportional to the number of examples times d just to compute the distances.",
            "For Euclidean distance, ranking by squared distance gives the same order because the square root increases with its input. Equal distances require a tie rule. An odd k avoids a tied vote with two labels, but several points can tie at the boundary of the selected neighborhood. Their order can still affect the answer.",
            "Small k follows local detail closely and can react to a single mislabeled point. Large k smooths that detail and can overwhelm a rare class. Tune k on validation data after fitting the feature scaling inside the split. Check how far the last neighbor is. Five votes from distant points can be weak evidence about a new region.",
        ),
        worked(
            "Classify a point that sits between two groups",
            "A query has coordinates (2, 2). The training points are A = (2, 3) red, B = (0, 2) blue, C = (4, 3) blue and D = (5, 2) red.",
            [
                "Squared distances to A, B, C and D are 1, 4, 5 and 9. The corresponding distances are 1, 2, √5 and 3. The first neighbor is A, so k = 1 predicts red.",
                "For k = 3 the votes are red, blue and blue. The majority is blue. The fraction of blue votes is 2/3. This fraction is a local summary whose calibration needs checking on new examples.",
                "Weight the three votes by inverse squared distance. Red receives 1. Blue receives 1/4 + 1/5 = 0.45. Red now wins. The very close point has more influence than the other two combined.",
                "If the query exactly equals a training point, inverse squared distance divides by zero. One policy votes among the exact matches only. Conflicting exact matches then need a deterministic rule.",
            ],
            "The nearest-neighbor lab shows a boundary built from many such queries. Changing k changes the boundary without moving any training point. A weighted vote can move it again.",
        ),
        experiment(
            "Does the winning label survive a different vote?",
            "Use the first three neighbors above. Compare equal votes with weights proportional to 1/d and 1/d². Predict the closest point’s influence.",
            """from math import sqrt
neighbors = [("red", 1), ("blue", 4), ("blue", 5)]
for power in [0, 1, 2]:
    votes = {"red": 0, "blue": 0}
    for label, squared in neighbors:
        votes[label] += 1 / sqrt(squared)**power
    print(power, f"{votes['red']:.3f}", f"{votes['blue']:.3f}",
          max(votes, key=votes.get), sep=" | ")""",
            ("Power", "Red", "Blue", "Winner"),
            [(0, "1.000", "2.000", "blue"), (1, "1.000", "0.947", "red"),
             (2, "1.000", "0.450", "red")],
            "Power one reverses the decision by a small margin. Power two makes the closest neighbor dominate. The weights are unnormalized vote totals. Dividing each total by their sum would preserve the winning label.",
            "Change the squared distance of the first point from 1 to 2. Compare the winners. Then duplicate one blue observation and explain how repeated measurements from a single device could distort a vote.",
        ),
        problem(
            "Resolve an equal-distance boundary",
            "At query 0, the points −1, 2, −3 and 3 have labels red, blue, blue and red respectively. Use k = 3 with equal-distance ties broken by input order. Find the decision, reverse the last two training rows and find it again. Give an order-independent alternative.",
            "The third and fourth candidates have the same distance. Count the votes for the first two before deciding which tied point enters.",
            "Distances are 1, 2, 3 and 3. The first two votes split. The original order selects −3 as the third neighbor, so blue wins. Reversing those last two rows selects 3, so red wins.",
            "You could include all points at the boundary distance, giving two votes per label, then report a tie or apply a predefined class preference. Another policy sorts by a stable identifier after distance. Specify that policy before comparing models, because it can affect results at replicated locations.",
        ),
    ),
    "scaling": session(
        "Compute a distance in standardized coordinates and explain when scaling changes the decision, including the case of a constant feature.",
        explain(
            "Distances encode a choice about units",
            "Suppose a query differs from an example by one degree and twenty seconds. Squaring and adding raw differences gives 401. Change seconds to minutes and the same pair has squared distance about 1.11. The geometry changed because the numeric units changed.",
            "Standardization subtracts the training mean and divides by the training standard deviation for each feature. In a pairwise difference the two means cancel. A difference of one training standard deviation now contributes one to squared distance in either feature. Fit those scales on the training set and reuse them at prediction time.",
            "Standardization makes units comparable. It still treats the scaled coordinates as separate sources of evidence. Duplicating one feature doubles its contribution. A single extreme reading can inflate a standard deviation and suppress a useful coordinate. Compare with a robust scale or domain-specific units when the training spread is a poor guide.",
        ),
        worked(
            "One sensor changes its reporting unit",
            "A query differs from station A by (3 °C, 2 s) and station B by (1 °C, 8 s). The training standard deviations are 2 °C and 10 s.",
            [
                "In the original units the squared distances are 9 + 4 = 13 for A and 1 + 64 = 65 for B. A wins.",
                "After standardization, A gives (3/2)² + (2/10)² = 2.29. B gives (1/2)² + (8/10)² = 0.89. B wins because it is much closer in temperature relative to the usual variation.",
                "Switch to milliseconds. The two delays become 2,000 and 8,000. The delay scale becomes 10,000, so the standardized differences stay at 0.2 and 0.8.",
                "If the old delay scale of 10 survived the unit change, the squared delay terms would become 40,000 and 640,000. The model would switch back to A. A robust test checks both the representation and the scale metadata.",
            ],
            "A standardized distance is invariant to a consistent positive change of unit. It can still be a poor measure of similarity if the relevant physical differences have a different scale from the training variation.",
        ),
        experiment(
            "How does the delay scale move the decision boundary?",
            "Keep the temperature scale at two. Vary the training scale for delay. Find the point where the distances to A and B tie.",
            """for scale in [2, 5, 10, 20]:
    a = (3/2)**2 + (2/scale)**2
    b = (1/2)**2 + (8/scale)**2
    print(scale, f"{a:.2f}", f"{b:.2f}",
          "A" if a < b else "B", sep=" | ")""",
            ("Delay scale", "A squared", "B squared", "Winner"),
            [(2, "3.25", "16.25", "A"), (5, "2.41", "2.81", "A"),
             (10, "2.29", "0.89", "B"), (20, "2.26", "0.41", "B")],
            "Subtracting B’s squared distance from A’s gives 2 − 60/scale². At a scale of √30, about 5.48, the two are equally distant. The switch occurs between the second and third rows. Rounding the displayed values can conceal a small difference near the boundary.",
            "Add 30**0.5 to the list and print both distances to ten places. Use a tolerance to report a numerical tie. Duplicate the temperature coordinate and recompute the switch point.",
        ),
        problem(
            "Handle a constant feature without hiding a deployment change",
            "All training devices report supply voltage 5.0 V. A new device reports 4.5 V. Its two other standardized feature differences from one neighbor are 0.6 and 0.8. Compute the distance with the constant feature omitted. What should the team record about the voltage?",
            "The training voltage has zero standard deviation. Compute the two-dimensional Euclidean norm, then consider whether the new voltage is in the observed range.",
            "The two remaining coordinates give squared distance 0.36 + 0.64 = 1, so the distance is 1. Dividing the voltage difference by the training spread is undefined. Omitting it is a documented modeling decision.",
            "Record that 4.5 lies outside the training range, check the units and investigate whether lower voltage changes the outcome. If domain evidence supports a meaningful tolerance, it could supply a scale. A model fitted on a constant voltage cannot learn the effect of changing voltage from those observations alone.",
        ),
    ),
    "naive-bayes": session(
        "Compute a smoothed text classification score in log space and test how repeated or dependent evidence affects confidence.",
        explain(
            "Combine a class prior with token evidence",
            "In multinomial naive Bayes, each class has a prior probability and a distribution over a fixed vocabulary. Estimate the prior from documents and the token probabilities from token counts. A long document adds more evidence to the second estimate. Keep these two denominators distinct.",
            "The model treats tokens as independent draws conditional on the class. For a document with counts nⱼ, the class score is log prior plus Σnⱼ log P(token j | class). The factor that counts different orderings of the same tokens is identical for all classes, so it cancels when comparing scores.",
            "Adding α to each count keeps an observed vocabulary item from assigning a whole message probability zero. The denominator must increase by α times the vocabulary size. A word outside the vocabulary requires an explicit policy, such as ignoring it or mapping it to a reserved unknown token. Changing the vocabulary at prediction time changes the model.",
        ),
        worked(
            "Classify a short message about an outage",
            "The vocabulary is down and update. Class F has counts [5, 1] and class N has [1, 5]. The priors are 1/4 and 3/4. Use α = 1.",
            [
                "After smoothing, F has token probabilities 6/8 and 2/8. N has 2/8 and 6/8. Each pair sums to one.",
                "A message containing only down gives unnormalized scores (1/4)(3/4) = 3/16 for F and (3/4)(1/4) = 3/16 for N. The evidence exactly balances the prior odds.",
                "For down down the scores are (1/4)(3/4)² = 9/64 and (3/4)(1/4)² = 3/64. Normalizing gives probability 3/4 for F.",
                "Add update. The score ratio falls by a factor of three because update is three times as probable under N. The posterior odds return to one and the two classes tie.",
            ],
            "If down down is just a duplicated word from a logging bug, the independence assumption makes the model too confident. Deduplicate in a separate preprocessing experiment and evaluate the effect on held-out messages.",
        ),
        experiment(
            "See how repeated tokens change posterior odds",
            "Treat each occurrence of down as new evidence. Compute the log odds and class probability for increasing counts. What happens with no known tokens?",
            """from math import log, exp
for count in [0, 1, 2, 3, 5]:
    f = log(0.25) + count * log(0.75)
    n = log(0.75) + count * log(0.25)
    log_odds = f - n
    p = 1 / (1 + exp(-log_odds))
    print(count, f"{log_odds:.3f}", f"{p:.3f}", sep=" | ")""",
            ("Count", "Log odds", "P(F)"),
            [(0, "-1.099", "0.250"), (1, "0.000", "0.500"), (2, "1.099", "0.750"),
             (3, "2.197", "0.900"), (5, "4.394", "0.988")],
            "With no evidence the posterior equals the prior. Every added token contributes ln(3) to the log odds. The probability approaches one rapidly. Working with sums of logarithms avoids multiplying many small probabilities into a floating-point zero.",
            "Give both classes prior 0.5. Then count one update as well as each down. Predict which row ties. Check the output against the ratio of token probabilities.",
        ),
        problem(
            "Handle a term missing from one class",
            "The vocabulary is rain, dry and wind. In class A the counts are [3, 1, 0]. In B they are [1, 1, 2]. Use equal priors and α = 1. Classify a message containing rain and wind. How would an unsmoothed fit behave?",
            "Both classes have four tokens and three vocabulary items. Add one to every count and compare the two products.",
            "A has probabilities [4/7, 2/7, 1/7]. B has [2/7, 2/7, 3/7]. The message scores are proportional to 4/49 and 6/49. The common prior and the ordering factor cancel. Normalizing gives probability 0.4 for A and 0.6 for B.",
            "Without smoothing, A assigns wind probability zero. Its entire product vanishes. B has positive probability for both tokens, so it receives all the normalized mass. A limited training sample gives little basis for such certainty. Test the smoothing strength with validation data.",
        ),
    ),
    "margin": session(
        "Distinguish a correct classification from a confident margin and relate the hinge objective to the position of a decision boundary.",
        explain(
            "How far is a point from the boundary?",
            "A linear classifier assigns score f(x) = w · x + b and predicts a class from its sign. With labels encoded as −1 and +1, the signed score y f(x) is positive for a correct prediction and negative for an error. A zero score lies on the decision boundary, where a tie policy is needed.",
            "For a nonzero weight vector, the perpendicular distance to that boundary is |f(x)|/‖w‖. The signed geometric margin is y f(x)/‖w‖. Multiplying all weights and the bias by a positive constant preserves both the boundary and geometric distances. It multiplies the raw scores by that constant.",
            "Hinge loss charges max(0, 1 − y f(x)). A correct point inside the unit score margin still contributes to the loss. A soft-margin support vector machine trades this loss against a penalty on the squared norm of w. The penalty discourages arbitrary growth of the scores. Which points influence the boundary depends on that trade-off.",
        ),
        worked(
            "Compare signed scores with distances",
            "Set w = (3, 4) and b = −5. Consider a positive point A = (2, 0), a negative point B = (1, 1) and a negative point C = (0, 0).",
            [
                "The norm of w is 5. A has score 6 − 5 = 1. Its signed margin is 1/5 = 0.2 and its hinge loss is zero.",
                "B has score 3 + 4 − 5 = 2. Its label is negative, so its signed margin is −2/5 = −0.4. Its hinge loss is 1 − (−2) = 3.",
                "C has score −5 and a negative label. Its signed margin is 1 and its hinge loss is zero. It is correctly classified and lies outside the unit score margin.",
                "Halve both w and b. The new scores are 0.5, 1 and −2.5. The signed distances stay fixed. The hinge losses change to 0.5, 2 and 0.",
            ],
            "A lower sum of hinge losses can come from changing score scale even when the classifier gives exactly the same labels. Evaluate the full training objective and a separate performance measure on held-out points.",
        ),
        experiment(
            "Change the scale without changing the boundary",
            "Use signed scores [1, −2, 5]. Try four positive scaling factors. Predict which scale gives the smallest total hinge loss and which minimizes the penalized objective.",
            """for scale in [0.25, 0.5, 1.0, 2.0]:
    margins = [scale*x for x in [1, -2, 5]]
    hinge = sum(max(0, 1-m) for m in margins)
    objective = hinge + 0.5 * (5*scale)**2
    print(scale, f"{hinge:.2f}", f"{objective:.3f}", sep=" | ")""",
            ("Scale", "Hinge sum", "Objective"),
            [(0.25, "2.25", "3.031"), (0.5, "2.50", "5.625"),
             (1.0, "3.00", "15.500"), (2.0, "5.00", "55.000")],
            "The misclassified point becomes more expensive as the scale grows. The weight penalty grows quadratically. At a scale of 0.25 the sum of losses is 0.75 + 1.5 + 0 = 2.25. The four candidates sample one direction in parameter space. A full optimizer can also rotate and translate the boundary.",
            "Replace −2 with 2 to make all three classifications correct. Compare the hinge sum with the penalized objective. Try the exact scale 0.2, where the largest signed score first reaches one.",
        ),
        problem(
            "Decide which points can affect the fit",
            "A classifier produces signed scores −0.5, 0.4, 1.0 and 1.6. Compute the four hinge losses. If you increase each signed score separately by 0.1, which changes reduce loss? What happens if you decrease a score of exactly 1 by 0.1?",
            "Apply the positive part of 1 minus the signed score on both sides of the margin.",
            "The losses are 1.5, 0.6, 0 and 0. Increasing either of the first two scores by 0.1 saves 0.1. Increasing the last two has no effect on their losses. The point at 0.4 is correctly classified and still contributes.",
            "At exactly 1, a decrease to 0.9 creates loss 0.1. The two one-sided slopes differ at that corner. Samples inside or on the margin can affect the optimal boundary. A point far outside it has zero local hinge loss and can become relevant if the boundary later moves.",
        ),
    ),
    "kernels": session(
        "Use kernel similarities to form a nonlinear decision rule and show how a bandwidth changes the influence of distant examples.",
        explain(
            "A classifier can use similarities as features",
            "A kernel assigns a similarity to two inputs. The Gaussian or radial basis function kernel gives one at equal inputs and decays toward zero as their distance grows. Its parameter γ controls the decay. The distance at which similarity is one half is √(ln 2/γ) for γ > 0.",
            "A kernel classifier can score a query by adding weighted similarities to selected training points and a bias. The weights can be positive or negative. The resulting boundary can be curved in the input coordinates even though the final sum is linear in those similarities.",
            "The kernel matrix contains the pairwise similarities of training examples. For a Gaussian kernel it is symmetric with ones on the diagonal. A dense matrix for n examples has n² entries. Computing it or storing it can dominate the cost on large datasets. At prediction time, the number of stored support vectors affects the amount of work.",
        ),
        worked(
            "Make a positive island between two negative points",
            "Place a positive example at 0 and negative examples at −2 and 2. Use f(x) = K(x, 0) − 0.6K(x, −2) − 0.6K(x, 2) with γ = 0.5. Predict positive for f > 0.",
            [
                "At x = 0, the center contributes 1. Both outer points contribute −0.6 exp(−2). The score is 1 − 1.2 exp(−2) ≈ 0.838, so the center is positive.",
                "At x = 2, the positive contribution is exp(−2). The outer points contribute −0.6 and −0.6 exp(−8). The score is about −0.465. Symmetry gives the same score at −2.",
                "At x = 1, the center and right point are equally close. The score is 0.4 exp(−0.5) − 0.6 exp(−4.5) ≈ 0.236. This point remains positive.",
                "A continuous score changes sign between 1 and 2, and again between −2 and −1. A single threshold on a straight line in one dimension cannot produce this isolated positive region.",
            ],
            "The weights in this example are chosen by hand. A fitted kernel support vector machine learns coefficients from the training objective. Validate the kernel width and the penalty together, using the same feature scaling at every stage.",
        ),
        experiment(
            "How local is the Gaussian kernel?",
            "Compare the similarity of points one and two units apart. Find the distance where the similarity drops to half for each setting.",
            """from math import exp, sqrt, log
for gamma in [0.1, 0.5, 1, 2]:
    near = exp(-gamma)
    far = exp(-4*gamma)
    half = sqrt(log(2) / gamma)
    print(gamma, f"{near:.3f}", f"{far:.3f}", f"{half:.3f}",
          sep=" | ")""",
            ("γ", "At d=1", "At d=2", "Half distance"),
            [(0.1, "0.905", "0.670", "2.633"), (0.5, "0.607", "0.135", "1.177"),
             (1, "0.368", "0.018", "0.833"), (2, "0.135", "0.000", "0.589")],
            "At γ = 2 the distance-two similarity rounds to zero. Its exact value is exp(−8), about 0.000335. The fourth power of the distance-one similarity gives the distance-two value. The squared distance in the exponent is responsible for this rapid decay.",
            "Add γ = 0.01. Compare both similarities and the half distance. Then change the distance unit by multiplying all distances by ten. Determine the adjustment to γ that restores the original kernel.",
        ),
        problem(
            "Keep a kernel model stable after a change of units",
            "A distance measured in meters is 0.5. With γ = 4 the kernel is exp(−1). A pipeline switches to centimeters. Find the γ that preserves every pairwise similarity. Estimate the memory needed for a dense 10,000 × 10,000 kernel matrix at eight bytes per entry.",
            "Make the entire exponent invariant. The unit change multiplies the squared distance by 10,000.",
            "The new distance is 50 and its square is 2,500. Use γ = 4/10,000 = 0.0004. Then γ × 2,500 = 1, and the same scaling argument works for every pair.",
            "The matrix has 100 million entries and occupies 800 million bytes, about 763 MiB. This excludes temporary arrays and the original data. Exploiting symmetry can reduce storage. A solver that computes rows as needed may use much less memory.",
        ),
    ),
    "macro-micro": session(
        "Compute class-level and pooled scores from counts and explain why a change in class mix can reverse a comparison.",
        explain(
            "Decide which unit gets equal weight",
            "For each class, recall divides correctly classified examples by all actual examples of that class. Macro recall gives each class equal weight. Micro recall pools the numerators and denominators first, giving each example equal weight. A support-weighted average of class recalls equals micro recall because the class counts cancel in the weighted sum.",
            "In single-label multiclass classification with exactly one prediction per example, every wrong prediction gives one false positive and one false negative across classes. Micro precision, micro recall and accuracy are therefore equal. This identity need not hold for multilabel prediction or a system that can abstain.",
            "A class with no examples has undefined recall. State whether it is omitted and report the support of each class. A model that succeeds on one of two rare cases has 50% recall on that class. One additional success would make it 100%, so the estimate is much less stable than the same percentage over a thousand cases.",
        ),
        worked(
            "Select a detector for two fault types",
            "A test set has 90 common faults and 10 rare ones. Detector A catches 81 common and 2 rare faults. B catches 72 common and 6 rare faults.",
            [
                "A’s class recalls are 90% and 20%. Its macro recall is (0.9 + 0.2)/2 = 55%. Its pooled recall is 83/100 = 83%.",
                "B’s class recalls are 80% and 60%. Its macro recall is 70% and its pooled recall is 78%. The macro metric prefers B and the pooled metric prefers A.",
                "Give a missed rare fault five times the cost of a missed common one. A misses 9 common and 8 rare, for cost 49. B misses 18 common and 4 rare, for cost 38.",
                "If the rare class fraction is r and class recalls stay fixed, A’s pooled recall is 0.9 − 0.7r. B’s is 0.8 − 0.2r. They tie when r = 0.2.",
            ],
            "The deployment mix and error costs answer different questions. Report the class counts and rates so another team can recompute a weighted score for its own conditions.",
        ),
        experiment(
            "Reweight a fixed set of class recalls",
            "Vary the expected rare fraction from 5% to 50%. Keep the class recalls fixed. At which mix would a pooled comparison favor B?",
            """for rare in [5, 10, 20, 30, 50]:
    r = rare / 100
    a = 0.9*(1-r) + 0.2*r
    b = 0.8*(1-r) + 0.6*r
    print(rare, f"{a:.1%}", f"{b:.1%}", sep=" | ")""",
            ("Rare %", "A pooled", "B pooled"),
            [(5, "86.5%", "79.0%"), (10, "83.0%", "78.0%"), (20, "76.0%", "76.0%"),
             (30, "69.0%", "74.0%"), (50, "55.0%", "70.0%")],
            "A wins below 20%, B above 20%. Equal class shares reproduce the macro results. This is a sensitivity analysis that assumes the class recalls stay fixed. A change in the kinds of examples within either class can also change the rates.",
            "Raise A’s rare recall from 0.2 to 0.5. Recompute the crossover and test the result at 50%. What happens if the rare class is entirely absent from the evaluation data?",
        ),
        problem(
            "Interpret an unobserved class",
            "A classifier has supports [80, 20, 0] and correct counts [72, 8, 0]. Compute micro recall and macro recall over observed classes. What number would a system report if it assigned recall zero to the absent class? Can the test establish performance on that class?",
            "Separate the question about the rule used to average from the question about evidence for the missing class.",
            "The observed recalls are 72/80 = 0.9 and 8/20 = 0.4. Micro recall is 80/100 = 0.8. Macro recall over observed classes is (0.9 + 0.4)/2 = 0.65.",
            "Assigning zero to the absent class gives 1.3/3 ≈ 0.433. The convention changes the reported statistic without adding evidence. Report the missing support and collect examples of that class before interpreting a three-class comparison.",
        ),
    ),
}
