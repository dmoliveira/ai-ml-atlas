from . import workshop


WORKSHOPS = {
    "neighbors": workshop(
        "scikit-learn", "Compare a nearest-neighbor vote with a weighted vote",
        (
            "A new vibration reading is 0.5. Four labeled readings are stored at positions 0, 3, 4 and 5. Only the observation at zero belongs to the positive class. The closest example is therefore very informative, but the three nearest examples disagree.",
            "Fit a one-neighbor model and two three-neighbor models. Uniform voting treats every selected example equally. Distance voting weights each contribution by the reciprocal of its distance to the query.",
            "Use the fitted model’s predict_proba method to inspect the positive share of the vote. The model’s classes_ array identifies which column corresponds to the positive class. Also count how many neighbors participate.",
        ),
        ("Voting rule", "Neighbors", "Positive vote"),
        [("One nearest", 1, 1), ("Three uniform", 3, 0.3333), ("Three weighted", 3, 0.7447)],
        (
            "Which rule uses three neighbors and still predicts the positive class at a cutoff of 0.5?",
            "The three distances are 0.5, 2.5 and 3.5. The closest observation receives the largest reciprocal weight.",
            "Three weighted",
            "Uniform voting gives the positive class one vote out of three. The distance weights are 2, 0.4 and 2/7. The positive share is 2/(2 + 0.4 + 2/7) ≈ 0.7447.",
            "The nearest positive point outweighs the two more distant negatives. This vote share describes the local rule. Check calibration before interpreting it as a reliable estimate of the chance of a fault.",
        ),
        (
            "Move the query to exactly zero. How should you handle the reciprocal of a zero distance?",
            "Scikit-learn gives all voting weight to the exact matches when any selected distance is zero. Here that produces a positive share of one. If two exact matches disagree, their labels share the vote and the more distant examples contribute nothing.",
        ),
        """from sklearn.neighbors import KNeighborsClassifier

readings = [[0], [3], [4], [5]]
labels = [1, 0, 0, 0]
query = [[0.5]]
rows = []
for name, k, weights in [
    ("One nearest", 1, "uniform"),
    ("Three uniform", 3, "uniform"),
    ("Three weighted", 3, "distance"),
]:
    model = KNeighborsClassifier(n_neighbors=k, weights=weights).fit(readings, labels)
    positive = model.classes_.tolist().index(1)
    vote = model.predict_proba(query)[0, positive]
    rows.append((name, k, vote))""",
    ),
    "scaling": workshop(
        "scikit-learn", "Compare scales in the presence of an extreme reading",
        (
            "A sensor produces readings 0, 1, 2, 3 and 100. Most examples occupy a narrow range. A distance-based model uses the transformed values. Which scaling choice will preserve a useful separation between ordinary examples?",
            "Fit a standard scaler, a min–max scaler and a robust scaler on the five readings. Compare the distance between one and two after transformation. Also inspect the transformed location of the extreme reading.",
            "Standard scaling subtracts the mean and divides by the standard deviation. Min–max scaling maps the observed range to [0, 1]. Robust scaling subtracts the median and divides by the interquartile range, the distance from the first to the third quartile.",
        ),
        ("Scaler", "Distance from 1 to 2", "Transformed 100"),
        [("Standard", 0.0254, 1.9994), ("Min–max", 0.01, 1), ("Robust", 0.5, 49)],
        (
            "Which scaler preserves the largest separation between the two ordinary readings?",
            "The quartiles are one and three. Their difference is two.",
            "Robust",
            "The robust scale is two, so a one-unit input difference becomes 0.5. The median is two, so the extreme reading becomes (100 − 2)/2 = 49. The robust transform leaves the outlier visible.",
            "Min–max scaling divides by 100 and gives distance 0.01. Standard scaling uses a standard deviation of about 39.4. Both compress the ordinary readings because the extreme observation affects their estimated scales.",
        ),
        (
            "Replace 100 by 1,000 and refit. Which transformed distance remains unchanged? Does the robust scaler bound the extreme value?",
            "The middle three ordered values remain one, two and three. The robust distance stays 0.5, while the extreme value becomes 499. Robust scaling controls how the scale is estimated. A separate clipping rule would be needed to bound the transformed value.",
        ),
        """import numpy as np
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

readings = np.array([0, 1, 2, 3, 100]).reshape(-1, 1)
rows = []
for name, scaler in [
    ("Standard", StandardScaler()), ("Min–max", MinMaxScaler()), ("Robust", RobustScaler())
]:
    values = scaler.fit_transform(readings).ravel()
    rows.append((name, values[2] - values[1], values[-1]))""",
    ),
    "naive-bayes": workshop(
        "scikit-learn", "Inspect a text classifier’s treatment of unseen words",
        (
            "Two labeled messages contain “red red blue” and “green green blue”. The positive class is the first message. A new message says “red red purple”. You want to know how much confidence comes from repeated evidence and how much comes from smoothing.",
            "Fit CountVectorizer on the two training messages. It creates columns for blue, green and red. The word purple has no column, so transforming the new message counts only the two occurrences of red.",
            "Train MultinomialNB with equal class frequencies. Compare the positive posterior and the estimated chance of a red token under the negative class. A larger smoothing parameter adds more pseudo-counts to all three vocabulary entries.",
        ),
        ("Smoothing α", "Positive posterior", "P(red given negative)"),
        [("0.5", 0.9615, 0.1111), ("1", 0.9, 0.1667), ("2", 0.8, 0.2222)],
        (
            "Which setting gives a positive posterior above 0.85 while assigning at least 0.15 probability to red under the negative class?",
            "For α = 1, the red likelihoods in the positive and negative classes are 3/6 and 1/6.",
            "1",
            "With α = 1, the repeated red token yields a likelihood ratio of (3/1)² = 9. Equal priors give a positive posterior of 9/10. The negative-class likelihood of red is 1/6, meeting the second condition.",
            "The smallest α gives too little negative-class mass to red. The largest α makes the two classes more similar and drops the posterior to 0.8. Both quantities depend on the same smoothing parameter.",
        ),
        (
            "Replace the query with “purple purple”. What is the model’s posterior and what does that tell you about coverage?",
            "Both words are outside the training vocabulary. The feature vector is all zeros. Neither class receives any token evidence, so the model returns the equal priors of 0.5. A separate check for an empty vector can flag messages that the vocabulary cannot represent.",
        ),
        """import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

vectorizer = CountVectorizer()
train = vectorizer.fit_transform(["red red blue", "green green blue"])
query = vectorizer.transform(["red red purple"])
red = vectorizer.vocabulary_["red"]
rows = []
for alpha in (.5, 1, 2):
    model = MultinomialNB(alpha=alpha).fit(train, [1, 0])
    posterior = model.predict_proba(query)[0, 1]
    negative = np.exp(model.feature_log_prob_[0, red])
    rows.append((f"{alpha:g}", posterior, negative))""",
    ),
    "margin": workshop(
        "scikit-learn", "Track support vectors as the penalty changes",
        (
            "A linear support vector classifier receives four observations on a line. The negative examples are at −2 and −1, and the positive examples are at one and two. The data are separable, but a strong preference for a small slope can still leave points inside the margin.",
            "Use a linear SVC and compare three values of C. For each fit, compute the signed scores y × f(x). A point with a signed score of at least one has zero hinge loss. The support vectors are the training examples with nonzero dual coefficients.",
            "The data are symmetric, so the decision boundary stays near zero. Watch the number of support vectors and the sum of hinge losses as C increases. This sum excludes the penalty on the weight.",
        ),
        ("Penalty C", "Support vectors", "Total hinge loss"),
        [("0.05", 4, 2.2), ("0.20", 4, 1), ("1.00", 2, 0)],
        (
            "Which fit reaches zero hinge loss using just the two closest examples as support vectors?",
            "At the larger penalty, the points at −1 and one can reach the required signed score of one.",
            "1.00",
            "At C = 1 the slope is one. The two inner examples lie on the margin and the outer two have signed score two. The two support vectors determine the boundary and every hinge loss vanishes.",
            "At C = 0.05 the slope is 0.3, giving two losses of 0.7 and two of 0.4. All four signs are still correct. The hinge loss distinguishes a small positive score from a score that reaches the full margin.",
        ),
        (
            "Keep C = 1 and move the outer examples from −2 and two to −10 and ten. What changes in the fit?",
            "Those points are already outside the margin. Moving them further away still leaves their hinge losses at zero under the original solution. The two inner support vectors and the slope of one remain. Check model.support_ to see the original row indices.",
        ),
        """import numpy as np
from sklearn.svm import SVC

x = np.array([-2., -1., 1., 2.]).reshape(-1, 1)
y = np.array([-1, -1, 1, 1])
rows = []
for c in (.05, .2, 1):
    model = SVC(kernel="linear", C=c, tol=1e-9).fit(x, y)
    signed = y * model.decision_function(x)
    hinge = np.maximum(0, 1 - signed).sum()
    rows.append((f"{c:.2f}", len(model.support_), hinge))""",
    ),
    "kernels": workshop(
        "scikit-learn", "Inspect a kernel matrix before fitting a classifier",
        (
            "Three measurements lie at −1, zero and one on a single axis. A Gaussian kernel turns them into a three-by-three matrix of similarities. You can inspect this matrix before deciding whether the kernel is too local for the application.",
            "The diagonal entries are one. Adjacent points have squared distance one and the endpoints have squared distance four. The Gaussian kernel assigns similarities exp(−γ) and exp(−4γ) respectively.",
            "Use rbf_kernel to build the matrix. Measure one similarity from each distance. The goal is to keep substantial overlap between adjacent measurements while reducing the similarity of the endpoints.",
        ),
        ("Gamma", "Adjacent similarity", "Endpoint similarity"),
        [("0.1", 0.9048, 0.6703), ("0.5", 0.6065, 0.1353), ("2", 0.1353, 0.0003)],
        (
            "Which gamma keeps the adjacent similarity at least 0.5 while reducing the endpoint similarity below 0.2?",
            "Both similarities decrease as gamma rises. Look for a value between the two extreme settings.",
            "0.5",
            "At γ = 0.5 the adjacent similarity is exp(−0.5) ≈ 0.6065 and the endpoint similarity is exp(−2) ≈ 0.1353. The smaller gamma leaves the endpoints too similar. The larger gamma also suppresses adjacent points.",
            "You can derive a range before trying candidate values. The adjacent requirement gives γ ≤ ln(2). The endpoint condition gives γ > ln(5)/4. The middle setting lies in this interval.",
        ),
        (
            "Add a fourth observation at exactly zero. Which entries in the new kernel matrix will be identical?",
            "The duplicate has the same distance to every original point as the first zero. Its entire row and column duplicate the corresponding row and column. The kernel matrix is then singular even though each diagonal entry remains one.",
        ),
        """import numpy as np
from sklearn.metrics.pairwise import rbf_kernel

points = np.array([-1., 0., 1.]).reshape(-1, 1)
rows = []
for gamma in (.1, .5, 2.):
    kernel = rbf_kernel(points, gamma=gamma)
    assert np.allclose(kernel, kernel.T)
    rows.append((f"{gamma:g}", kernel[0, 1], kernel[0, 2]))""",
    ),
    "macro-micro": workshop(
        "scikit-learn", "Expose a rare class hidden by a weighted score",
        (
            "A part sorter sees ten items. Six are standard, three have type A defects and one has a type B defect. A fast baseline labels everything standard. Two candidates redistribute some of the errors between the defect types.",
            "Compare a weighted mean of class recalls with an equal-weight mean. The weighted version multiplies each recall by its share of the test examples. The macro version gives each class one third of the weight.",
            "Use class IDs zero for standard, one for A and two for B. All three classes are present. For every prediction list, compute both scores using the same ten labels and the same class order.",
        ),
        ("System", "Weighted recall", "Macro recall"),
        [("Always standard", 0.6, 0.3333), ("Frequent first", 0.8, 0.5556), ("Balanced", 0.7, 0.7778)],
        (
            "Which system has the highest recall when each class matters equally?",
            "The balanced system finds four standard parts, two type A defects and the single type B defect.",
            "Balanced",
            "The balanced recalls are 4/6, 2/3 and 1. Their mean is 7/9 ≈ 0.7778. The frequent-first system gets all six standard items, two type A cases and no type B case. Its macro recall is (1 + 2/3 + 0)/3 ≈ 0.5556.",
            "The frequent-first system wins on weighted recall because it gets eight of ten items right. For a single-label classification task, weighting recall by the actual class counts gives the overall accuracy.",
        ),
        (
            "Duplicate the six standard examples along with their predictions. Recompute the balanced system’s weighted recall. Does its macro recall change?",
            "The standard group now has eight correct out of 12. The other groups have two and one correct. Weighted recall becomes 11/16 = 0.6875. Every class recall is unchanged, so macro recall remains 7/9.",
        ),
        """from sklearn.metrics import recall_score

truth = [0, 0, 0, 0, 0, 0, 1, 1, 1, 2]
systems = {
    "Always standard": [0]*10,
    "Frequent first": [0, 0, 0, 0, 0, 0, 1, 1, 0, 0],
    "Balanced": [0, 0, 0, 0, 1, 2, 1, 1, 0, 2],
}
rows = []
for name, prediction in systems.items():
    weighted = recall_score(truth, prediction, average="weighted")
    macro = recall_score(truth, prediction, average="macro")
    rows.append((name, weighted, macro))""",
    ),
}
