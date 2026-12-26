from curriculum import L

title = "Classification"
summary = "Draw decision boundaries with neighbors, Bayes and margin methods."
libraries = ["scikit-learn", "NumPy", "Matplotlib"]
requires = [3, 5]
reading = [
    ["scikit-learn · Nearest neighbors", "https://scikit-learn.org/stable/modules/neighbors.html"],
    ["scikit-learn · Support vector machines", "https://scikit-learn.org/stable/modules/svm.html"],
    ["scikit-learn · Naive Bayes", "https://scikit-learn.org/stable/modules/naive_bayes.html"],
]
project = "Classify interlocking moons"
brief = "Two curved clusters make a challenging test for a straight boundary. Compare a linear classifier with neighbor voting and a kernel machine on the same examples."
milestones = [
    "Plot the training set. Sketch the best straight separator you can find and predict its likely errors.",
    "Select neighbors and kernel width on the same validation points. Plot decision regions alongside the held-out examples.",
    "Rescale one feature by 100 and compare results with and without training-only standardization. Explain the change using distances."
]
lessons = [
    L("neighbors", "Let neighbors vote",
      "A nearest neighbor classifier keeps labeled examples. For a new point it measures distance, selects the closest examples and lets their labels vote. Most of the computation happens when someone asks for a prediction.",
      "One neighbor follows a jagged boundary and reacts to mislabeled points. Larger neighborhoods smooth local variation but may swallow small regions. Tune the neighborhood size on validation data. Decide how to handle tied distances and tied votes.",
      "d²(a, b) = Σ(aⱼ − bⱼ)²",
      "From a query at 5, training positions 4, 7 and 8 have distances 1, 2 and 3. Labels are red, blue, blue. A one-neighbor rule picks red. A three-neighbor rule chooses blue.",
      """from collections import Counter
train = [(4, 'red'), (7, 'blue'), (8, 'blue'), (12, 'red')]
query = 5
ordered = sorted(train, key=lambda t: abs(t[0]-query))
for k in [1, 3]:
    print(k, Counter(label for _,label in ordered[:k]).most_common(1))""",
      "Move the query one unit at a time. Find where the two choices disagree and explain how the stable sort resolves ties.",
      ("Why can comparing squared Euclidean distances save work?", "Squaring nonnegative distances preserves their order", "The squared values are always smaller", "It removes sensitivity to feature units", "Ranking needs only order. Square roots are monotonic, so they do not affect the nearest set, although they can matter for weighted voting."),
      [(f"Two points differ by {a} and {b} on their two axes. What is the squared Euclidean distance?", a*a+b*b, f"Add the squares {a*a} and {b*b}. Leave the sum squared.") for a,b in ((3,4),(5,2),(1,7),(6,0))]),

    L("scaling", "When units change a boundary",
      "Suppose your features are length in meters and mass in grams. A distance calculation may be dominated by the larger numerical range. Changing a unit can then change the label even though the physical item is identical.",
      "Divide each coordinate difference by its training standard deviation to compare typical changes. This gives one possible geometry. It can amplify noise in a feature with tiny variance. Domain knowledge and validation should decide which scales make sense.",
      "scaled d² = Σ[(xⱼ − zⱼ) / sⱼ]²",
      "Candidate A differs by (1, 0), B by (0, 10). Raw distance picks A. If the training scales are (1, 100), the distances become 1 and 0.1. B is closer under the second metric.",
      """offsets = {"A": (1,0), "B": (0,10)}
for scales in [(1,1), (1,100)]:
    dist = {k: sum((d/s)**2 for d,s in zip(v, scales))
            for k,v in offsets.items()}
    print(scales, dist, "nearest", min(dist, key=dist.get))""",
      "Find the second scale for which the two candidates tie. Explain why subtracting the same mean from both points cannot change their distance.",
      ("Which operation leaves Euclidean neighbor order unchanged?", "Translate every point and query by the same vector", "Multiply only one axis by 100", "Delete one feature", "The same added vector cancels in each pairwise difference. Changing relative scales or removing axes can change the ordering."),
      [(f"An offset is ({a}, {b}) and the feature scales are (2, 5). What is the standardized squared distance?", (a/2)**2+(b/5)**2, f"Square {a}/2 and {b}/5 separately, then add.") for a,b in ((4,5),(6,10),(2,15),(8,0))]),

    L("naive-bayes", "Count evidence with naive Bayes",
      "A message classifier can combine a prior class frequency with the likelihood of each word in that class. Naive Bayes treats word occurrences as conditionally independent under the model. This simplifying assumption makes counts surprisingly useful.",
      "For a multinomial model, count tokens within each class. Additive smoothing assigns some mass to vocabulary items absent from that class. Logarithms turn products into sums and reduce numerical underflow. Repeated or correlated clues can still make the resulting probabilities too confident.",
      "P(word | class) = (count + α) / (class token total + αV)",
      "A class has 10 tokens and a fixed vocabulary of 4. A word appears twice. With α = 1 its estimated probability is 3/14. An unseen vocabulary item still gets 1/14.",
      """from math import log
counts = {"hardware": [2, 5, 3, 0], "software": [6, 1, 1, 2]}
for label, c in counts.items():
    prob = [(v+1)/(sum(c)+len(c)) for v in c]
    print(label, round(log(0.5)+log(prob[0])+log(prob[3]), 3))""",
      "Repeat token zero five times in the log score. Change the class priors to 0.9 and 0.1 and explain which evidence dominates.",
      ("What happens to a zero-count vocabulary term with positive smoothing?", "It gets a nonzero likelihood", "It becomes certain", "The class prior vanishes", "A positive pseudo-count avoids a zero product. The denominator also increases so the likelihoods still sum to one."),
      [(f"A class has 15 tokens and vocabulary size 5. With α = 1 and word count {k}, what is the smoothed probability?", (k+1)/20, f"Add one to {k} and divide by 15 + 5 = 20.") for k in (0,2,5,9)]),

    L("margin", "Maximize separation",
      "Several lines might separate a pair of classes perfectly. A support vector machine prefers a wide margin between the closest examples on either side. The examples that constrain that choice are called support vectors.",
      "For labels minus one and plus one, the signed score measures agreement with a decision. Hinge loss is zero only once that score reaches one. A soft margin trades a small weight norm against violations. Larger C puts more emphasis on fitting violations for a fixed loss convention.",
      "hinge loss = max(0, 1 − y · score)",
      "For positive label and score 0.4, the sign is correct but the loss is 0.6. With score 1.4 the loss vanishes. A negative example scoring +0.4 incurs 1.4.",
      """for y in [-1, 1]:
    for score in [-1.5, -0.4, 0.4, 1.5]:
        print(y, score, "hinge", max(0, 1-y*score))""",
      "Add scores exactly at −1, 0 and 1. Draw loss against score separately for each class and locate the corner.",
      ("A correct sign with positive hinge loss means what?", "The point is inside the desired margin", "The classifier is necessarily wrong", "The probability equals the hinge loss", "Sign determines the class. Hinge loss also demands a sufficiently large signed score."),
      [(f"For y = {y} and score {s}, what is hinge loss?", max(0,1-y*s), f"The signed score is {y*s}. Take the larger of 0 and 1 − ({y*s}).") for y,s in ((-1,2),(1,0.5),(-1,-2),(1,-0.5))]),

    L("kernels", "Curves from similarity",
      "An inner product can be computed in a transformed space without writing every transformed coordinate. A valid kernel supplies such a similarity. A linear separator in that space may look like a curve in the original input plane.",
      "The radial basis function kernel decays with squared distance. Larger gamma makes each example influential over a smaller region. Gamma interacts with feature scale and the penalty C. Tune them together using a pipeline and identical folds.",
      "K(x, z) = exp(−γ ‖x − z‖²)",
      "At distance 2 and γ = 0.25 the exponent is −1, giving about 0.368. With γ = 1 the same distance gives about 0.018. At zero distance the similarity remains one.",
      """from math import exp
for gamma in [0.05, 0.25, 1.0]:
    print(gamma, [round(exp(-gamma*d*d), 3) for d in range(5)])""",
      "Double all distances and find a gamma that restores the original similarities. Explain why changing just one axis is harder to undo.",
      ("What happens far from every example as gamma increases?", "Each RBF similarity decays toward zero", "All similarities tend toward one", "The distance itself becomes zero", "At any fixed positive distance, increasing gamma makes the exponent more negative. The learned bias may still contribute to the final score."),
      [(f"In an RBF kernel, γ = {g} and distance is {d}. What is the signed exponent before applying exp?", -g*d*d, f"Multiply −{g} by the squared distance {d*d}.") for g,d in ((0.5,2),(1,3),(0.25,2),(2,4))]),

    L("macro-micro", "Evaluate many classes",
      "A camera sorting parts may see thousands of screws and only a few washers. Global accuracy can hide a complete failure on washers. Report performance per class before collapsing many outcomes into one number.",
      "Macro recall gives each class equal weight. Support weighted recall gives each observed example equal weight, which equals accuracy for ordinary exhaustive single label classification. Micro aggregation pools counts first. Always state what happens when a class has no true examples.",
      "macro recall = (recall₁ + … + recallₖ) / k",
      "The classifier recovers 90 of 100 screws and 2 of 10 washers. Macro recall is (0.9 + 0.2)/2 = 0.55. Accuracy is 92/110, about 0.836. These metrics encode different priorities.",
      """from statistics import mean
counts = [(90, 100), (2, 10)]
print("Macro:", mean(hit/n for hit,n in counts))
print("Accuracy:", sum(h for h,n in counts)/sum(n for h,n in counts))""",
      "Double the number of screws without changing their recall. Which summary changes? Add a third class with zero examples and document a policy.",
      ("When every class should contribute equally to recall, use which summary?", "Macro recall", "Total correct divided by total examples", "Recall of the largest class", "Average the per-class recalls without weighting by sample size. Check rare classes for large uncertainty."),
      [(f"Two classes have recall of {a}% and {b}%. What is macro recall as a percentage?", (a+b)/2, f"Give each class one vote. ({a} + {b}) / 2 = {(a+b)/2:g}.") for a,b in ((80,40),(100,50),(45,75),(92,28))])
]
