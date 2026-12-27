from . import checkpoint, investigation, trace


STUDIES = {
    "neighbors": investigation(
        "Find the duplicate that makes a classifier look perfect",
        (
            "A repair shop predicts a fault from a vibration reading. Each machine produced two recordings. A nearest-neighbor classifier gets every training row right when the engineer looks up its closest recording. Will it generalize to a new machine?",
            "A nearest-neighbor model stores examples. At prediction time the distance rule chooses which examples supply the label. A training example can be its own nearest neighbor, so start by excluding the query row. Then consider what else the model could recognize.",
            "Use one neighbor, absolute distance and the recording order shown below to break ties. Each machine has a single fault label. The duplicate readings are two separate recordings with the same rounded value.",
        ),
        ("Recording", "Machine", "Reading", "Fault"),
        [(1, "A", 0, "Bearing"), (2, "A", 0, "Bearing"),
         (3, "B", 3, "Belt"), (4, "B", 3, "Belt"),
         (5, "C", 4, "Belt"), (6, "C", 4, "Belt"),
         (7, "D", 8, "Bearing"), (8, "D", 8, "Bearing")],
        [
            checkpoint(
                "Remove only the query recording",
                "In leave-one-out evaluation, hold out one recording, classify it using the other seven and repeat for every recording. Each test fold contains exactly one row.",
                "How many of the eight recordings get the correct label?",
                8,
                "After removing recording one, recording two is still available at distance zero.",
                "Each held-out recording has a partner with the same reading and the same label. All eight predictions are correct. The accuracy is 100% even after removing the query itself.",
                "The model has effectively recognized the machine. This evaluation could be useful for another recording of a known machine. The shop wants predictions for machines with no previous recordings.",
            ),
            checkpoint(
                "Hold out an entire machine",
                "Now remove both recordings from the same machine before searching for neighbors. For the first fold, the query reading is zero and the available readings are three, four and eight.",
                "What is the distance to the closest available recording for machine A?",
                3,
                "The nearest reading with a bearing fault is eight. Compare its distance with the nearest belt fault.",
                "The closest reading is three, from machine B. It is three units away. Both recordings of A are classified as belt faults even though the true label is bearing.",
                "The two recordings of B tie in distance and agree on their label. A tie between distinct labels would require a documented policy. Recording order is a deterministic policy for this example.",
            ),
            checkpoint(
                "Estimate accuracy on unseen machines",
                "Repeat the group holdout for B, C and D. Each of their two recordings is classified using readings from the other three machines. Count a correct prediction only when the predicted fault matches the held-out label.",
                "What percentage of the eight recordings is classified correctly? Enter a number from zero to 100.",
                50,
                "The closest available machine to B is C. For D it is also C.",
                "A predicts belt and is wrong. B and C predict each other’s belt faults and are correct. D predicts belt from C and is wrong. Four out of eight recordings are correct, giving 50%.",
                "The four folds are defined by machines. You have only four independent units of generalization here. A larger study should report accuracy by machine and include enough machines of each fault type.",
            ),
        ],
        (
            "Should a second neighbor change the prediction?",
            "Take a new reading of 2.7. Which two recordings vote if k = 2? How could you make the vote represent two distinct machines?",
            "The two closest recordings are both from B at distance 0.3. Counting both gives B two votes. To use distinct machines, first keep the closest recording per machine and then take the nearest two machines.",
            "Those machines are B at distance 0.3 and C at 1.3. Both vote for belt. The winning label stays the same here, but the vote now reflects two machines. Test the choice of aggregation on held-out machines.",
        ),
        """rows = [
    (machine, reading, label)
    for machine, reading, label in [
        ("A", 0, "bearing"), ("B", 3, "belt"),
        ("C", 4, "belt"), ("D", 8, "bearing")
    ]
    for _ in range(2)
]

def predict(i, by_machine):
    machine, reading, _ = rows[i]
    pool = [row for j, row in enumerate(rows)
            if j != i and (not by_machine or row[0] != machine)]
    nearest = min(pool, key=lambda row: abs(row[1] - reading))
    return abs(nearest[1] - reading), nearest[2]

def hits(by_machine):
    return sum(predict(i, by_machine)[1] == row[2]
               for i, row in enumerate(rows))

answers = hits(False), predict(0, True)[0], 100 * hits(True) / len(rows)""",
        trace(
            "1 [('red', 1)]\n3 [('blue', 2)]",
            "At query six the closest point is seven, so both votes favor blue. At query ten the points eight and twelve tie, and eight comes first in the input. Swapping their order changes the one-neighbor vote to red. With three neighbors the two blue points still win.",
            (3, "The four training pairs contain a number and a label. The query has no label. Counter will tally the labels after the search."),
            (4, "At query five the distances to 4, 7, 8 and 12 are 1, 2, 3 and 7. Sorting by distance places the nearest red point first."),
            (6, "With k = 1 the slice contains only the closest red point. With k = 3 the slice also includes two blue points. The most_common call returns a list of label and count pairs."),
        ),
    ),
    "scaling": investigation(
        "Account for two sensors that move together",
        (
            "Two displacement sensors track the same moving platform. Their errors tend to rise and fall together. You want to match a new reading to a recorded motion. Should a one-unit error in both sensors count twice?",
            "Scaling by each sensor’s standard deviation handles differences in units. Correlation can still make a difference in one direction more unusual than an equally large difference in another. Rotate the coordinates to separate common motion from disagreement.",
            "Both sensors already have unit variance. The reference data give a variance of 1.8 along the common direction and 0.2 along the disagreement direction. The table gives candidate offsets from the query in standardized sensor units.",
        ),
        ("Candidate", "Sensor 1 offset", "Sensor 2 offset"),
        [("A", 1, -1), ("B", 2, 2)],
        [
            checkpoint(
                "Compare ordinary Euclidean distances",
                "The squared Euclidean distance is the sum of the squared offsets. Both axes already have the same scale, so another standardization by unit standard deviation leaves these offsets unchanged.",
                "What is the squared Euclidean distance to A?",
                2,
                "Square the negative offset as well as the positive one.",
                "For A the sum is 1² + (−1)² = 2. For B it is 2² + 2² = 8. Ordinary Euclidean distance chooses A.",
                "A has one sensor above the query and one below it. B has both sensors above the query. The Euclidean calculation treats both directions as equally variable.",
            ),
            checkpoint(
                "Measure the disagreement",
                "Project an offset (u, v) onto the unit directions (1, 1)/√2 and (1, −1)/√2. The coordinates are (u + v)/√2 and (u − v)/√2. Divide each squared coordinate by its reference variance to get a contribution to squared Mahalanobis distance.",
                "What is A’s squared Mahalanobis distance?",
                10,
                "For A the common coordinate is zero. The disagreement coordinate is 2/√2.",
                "A has squared disagreement coordinate 2 and squared common coordinate zero. Its squared distance is 0/1.8 + 2/0.2 = 10.",
                "Disagreement is rare in the reference measurements. A difference of √2 along that direction spans about 3.16 standard deviations because its standard deviation is √0.2.",
            ),
            checkpoint(
                "Reconsider the nearest neighbor",
                "B has equal offsets on the two sensors. Its disagreement coordinate vanishes. The common coordinate is larger than either original offset because the projection collects both movements.",
                "What is B’s squared Mahalanobis distance?",
                8 / 1.8,
                "Square (2 + 2)/√2 and divide by the common variance of 1.8.",
                "The common coordinate is 4/√2. Its square is eight. The distance squared is 8/1.8 ≈ 4.444. The correlation-aware rule chooses B.",
                "The rotation itself preserves Euclidean distance. Dividing by the different variances changes the ordering. In the rotated coordinates the transformation scales each axis to unit variance, a procedure called whitening.",
            ),
        ],
        (
            "What if the readings always agreed?",
            "Imagine that every training observation had identical readings on both sensors. What would happen to the disagreement variance? Suggest a practical way to define a distance for future queries.",
            "The disagreement coordinate would always be zero, so its estimated variance would vanish. Division by zero is undefined. The training set would contain no information about the typical size of disagreement.",
            "If disagreement reflects instrument noise, use a positive variance floor based on calibration data. Alternatively, for fully redundant sensors, keep only the common coordinate. Validate the rule on held-out recordings that include realistic sensor failures.",
        ),
        """offsets = [(1, -1), (2, 2)]
common_var, disagreement_var = 1.8, 0.2

def adjusted(u, v):
    common_sq = (u + v)**2 / 2
    disagreement_sq = (u - v)**2 / 2
    return common_sq / common_var + disagreement_sq / disagreement_var

euclidean_a = sum(d*d for d in offsets[0])
answers = euclidean_a, adjusted(*offsets[0]), adjusted(*offsets[1])""",
        trace(
            "(1, 1) {'A': 1.0, 'B': 100.0} nearest A\n(1, 100) {'A': 1.0, 'B': 0.010000000000000002} nearest B",
            "Use scales (1, 10). Both squared distances are one, and min chooses A because it appears first. Subtracting a common mean m from each point leaves (x − m) − (z − m) = x − z, so it cannot alter the distance.",
            (2, "Each pair contains a difference between a candidate and the query. A differs on the first axis alone. B differs on the second axis alone."),
            (4, "The dictionary comprehension pairs each offset with the corresponding scale. For B the second calculation squares 10/100. Binary floating-point arithmetic gives a value just above 0.01."),
            (5, "The key function looks up each squared distance. The minimum moves from A to B when the second scale increases. A’s distance remains one in both runs."),
        ),
    ),
    "naive-bayes": investigation(
        "Use the absence of a word as evidence",
        (
            "A help desk routes tickets to either the account team or the network team. A short ticket contains the word “reset” three times and never mentions “router”. The team wants a classifier that gives each keyword at most one vote per ticket.",
            "Bernoulli naive Bayes uses a binary feature for each word. It models both the presence and absence of each feature. Within a class, assume the two indicators are independent so their probabilities multiply.",
            "The table counts tickets containing each word, regardless of repetition. The classes have equal priors. Add one pseudo-count to both outcomes of every binary feature, making the smoothed presence probability (count + 1)/(tickets + 2).",
        ),
        ("Team", "Tickets", "Contain reset", "Contain router"),
        [("Account", 8, 7, 1), ("Network", 8, 3, 6)],
        [
            checkpoint(
                "Compute a probability of absence",
                "Within the account class, the word router appears in just one ticket. Smoothing gives it a presence probability of 2/10. Every account ticket either contains the word or omits it.",
                "What is the smoothed probability of no router mention for an account ticket?",
                0.8,
                "Subtract the smoothed presence probability from one.",
                "There are seven account tickets without router. Their smoothed probability is (7 + 1)/(8 + 2) = 0.8. The presence and absence probabilities sum to one.",
                "For network tickets the corresponding absence probability is (2 + 1)/10 = 0.3. The absence of router is more likely for the account team.",
            ),
            checkpoint(
                "Combine both features within a class",
                "The new ticket’s binary features are one for reset and zero for router. Multiply the probability of a reset mention by the probability of no router mention. This gives a likelihood before including the class prior.",
                "What is the likelihood of this feature pair under the network model?",
                0.12,
                "The network reset probability is (3 + 1)/10. Use the network absence probability from the previous step.",
                "The network likelihood is 0.4 × 0.3 = 0.12. For the account model, it is 0.8 × 0.8 = 0.64.",
                "These are probabilities of the same observations under two different models. Their sum need not be one. Each class model distributes its probability across all four possible pairs of indicators.",
            ),
            checkpoint(
                "Normalize the two class scores",
                "Multiply each likelihood by its prior. The prior is 0.5 for each class. Divide the account score by the sum of both scores to get the posterior probability.",
                "What probability does the model assign to the account team?",
                0.64 / 0.76,
                "The unnormalized scores are 0.32 and 0.06. Their sum is 0.38.",
                "The account probability is 0.32/0.38 = 16/19 ≈ 0.842. The network probability is 3/19. The classifier routes the ticket to accounts.",
                "Three mentions of reset still give a single one in the binary vector. A model that treats repetitions as independent token occurrences would weight the repeated word differently.",
            ),
        ],
        (
            "Is a missing field evidence of absence?",
            "The router keyword detector failed for one incoming ticket. You know that reset was present, but have no router result. How should the account probability change if the failure is independent of the ticket and class?",
            "Sum over the two possible router outcomes. Their probabilities add to one for each class, so only the reset feature remains. The likelihoods are 0.8 and 0.4.",
            "With equal priors, the account probability becomes 0.8/(0.8 + 0.4) = 2/3. Treating an unavailable measurement as a confirmed zero would make the model too confident in this example.",
        ),
        """counts = [(8, 7, 1), (8, 3, 6)]
query = {"reset": 3, "router": 0}
present = [query[word] > 0 for word in ("reset", "router")]
likelihoods = []
for n, *hits in counts:
    probabilities = [(h + 1) / (n + 2) for h in hits]
    reset, router = [p if bit else 1-p for p, bit in zip(probabilities, present)]
    likelihoods.append(reset * router)

no_router = 1 - (counts[0][2] + 1) / (counts[0][0] + 2)
answers = no_router, likelihoods[1], likelihoods[0] / sum(likelihoods)""",
        trace(
            "hardware -4.873\nsoftware -2.927",
            "Use five times log(prob[0]) plus log(prob[3]) and the class log prior. The smoothed likelihood ratio favoring software is (7/3)⁵ × 3, about 207.5. Prior odds of 1/9 for software reduce that to about 23.1. The repeated token still makes software the winner.",
            (2, "This program counts token occurrences across messages. Both classes have ten tokens distributed among four vocabulary entries."),
            (4, "Adding one to each count increases the denominator to 14. Token three has probability 1/14 for hardware and 3/14 for software. Its zero training count no longer eliminates hardware."),
            (5, "For each class the displayed score is the logarithm of the prior times two token likelihoods. Taking logs turns the product into a sum. The larger score belongs to software."),
        ),
    ),
    "margin": investigation(
        "Choose between a wide margin and a difficult observation",
        (
            "A quality-control sensor separates faulty parts from intact ones along a single axis. One faulty part sits among the intact parts. You can keep a wide gap for the majority or steepen the score to reduce the loss on that observation.",
            "Use f(x) = wx + b and labels −1 for intact and +1 for faulty. The hinge loss is max(0, 1 − yf(x)). The soft-margin objective here is w²/2 + C times the sum of the hinge losses. Larger C makes violations more expensive.",
            "Compare two proposed scores with b = 0. The wide model has w = 0.5 and the steep model has w = 1. Both put the decision boundary at zero. Their margin boundaries occur where the score is −1 or +1.",
        ),
        ("Reading x", "Label y", "Wide score", "Steep score"),
        [(-3, -1, -1.5, -3), (-2, -1, -1, -2), (-1, 1, -0.5, -1),
         (2, 1, 1, 2), (3, 1, 1.5, 3)],
        [
            checkpoint(
                "Measure the cost of a wrong sign",
                "Four examples have signed scores of at least one under both models. Focus on the faulty part at x = −1. It receives a negative score, so its signed score is also negative.",
                "What is the total hinge loss of the wide model?",
                1.5,
                "The only nonzero term is max(0, 1 − 1 × (−0.5)).",
                "The wide model pays 1.5 for the faulty part and zero for every other point. The steep model pays two for the same part. Its negative score is further from the required positive margin.",
                "The two models make the same classification error. Hinge loss distinguishes them because the score measures how far each prediction is from the desired margin.",
            ),
            checkpoint(
                "Compare the two objective values",
                "For C = 1, add the penalty w²/2 to the loss. The wide model has margin boundaries at −2 and +2. The steep model has them at −1 and +1.",
                "How much larger is the steep model’s total objective than the wide model’s objective?",
                0.875,
                "The penalties are 0.125 for the wide model and 0.5 for the steep model.",
                "The wide objective is 0.125 + 1.5 = 1.625. The steep objective is 0.5 + 2 = 2.5. The difference is 0.875.",
                "Here both the penalty and the total hinge loss favor the wide model. Increasing C cannot reverse this comparison. To study a genuine trade-off, try a third slope that sacrifices some of the correct margin scores.",
            ),
            checkpoint(
                "Find a penalty where two alternatives tie",
                "A third model has w = 0.25. Its hinge losses are 0.25, 0.5, 1.25, 0.5 and 0.25. Its penalty is 0.03125. Compare this model with the original wide model.",
                "For which positive value of C do the third model and the wide model have equal objectives?",
                0.075,
                "Set 0.03125 + 2.75C equal to 0.125 + 1.5C.",
                "Moving terms gives 1.25C = 0.09375, hence C = 0.075. Below this value the third model’s smaller penalty wins. Above it the wide model’s lower loss wins.",
                "This comparison concerns two fixed slopes. A fitting algorithm can also choose intermediate slopes and move the intercept. Tune C on validation data using a metric aligned with the cost of a missed fault.",
            ),
        ],
        (
            "Correct the label and inspect the margin",
            "A second inspection shows that the part at −1 is intact. Find the widest zero-loss margin for a line with a free intercept and positive slope. Where is its decision boundary?",
            "The closest opposing examples are now the intact part at −1 and the faulty part at two. Place the boundary halfway between them at 0.5. Each support point is 1.5 units away.",
            "To reach scores of −1 and +1 over a distance of three, set w = 2/3 and b = −1/3. The full margin width is three. These two observations determine the hard-margin solution. The more distant points already meet the constraints.",
        ),
        """points = [(-3, -1), (-2, -1), (-1, 1), (2, 1), (3, 1)]

def loss(w):
    return sum(max(0, 1 - y*w*x) for x, y in points)

def penalty(w):
    return w*w / 2

wide, steep, third = 0.5, 1, 0.25
gap = penalty(steep) + loss(steep) - penalty(wide) - loss(wide)
tie = (penalty(wide) - penalty(third)) / (loss(third) - loss(wide))
answers = loss(wide), gap, tie""",
        trace(
            "-1 -1.5 hinge 0\n-1 -0.4 hinge 0.6\n-1 0.4 hinge 1.4\n-1 1.5 hinge 2.5\n1 -1.5 hinge 2.5\n1 -0.4 hinge 1.4\n1 0.4 hinge 0.6\n1 1.5 hinge 0",
            "At scores −1, 0 and 1 the negative class losses are 0, 1 and 2. The positive class losses are 2, 1 and 0. The corners occur at score −1 for the negative class and +1 for the positive class. Each curve becomes flat once the signed score reaches one.",
            (1, "The outer loop fixes the true label. The loss curve for a negative example is the mirror image of the curve for a positive example."),
            (2, "The inner loop changes the score while holding that label fixed. In particular, the score −0.4 predicts the negative class."),
            (3, "For y = −1 and score −0.4 the signed score is 0.4. The prediction has the right sign but its hinge loss is 0.6. At −1.5 the margin is satisfied and max returns zero."),
        ),
    ),
    "kernels": investigation(
        "Trace a kernel classifier beyond its training region",
        (
            "A detector recognizes a narrow operating region near a reference setting. The fitted classifier keeps only two support vectors. One pulls the score toward the positive class, the other toward the negative class. You want to understand how a new reading gets its label.",
            "A kernel decision function adds a bias to a weighted sum of similarities. The signed weight includes the support vector’s class. For a Gaussian kernel with γ = ln(2), the similarity at distance d is exactly 2 raised to the power −d².",
            "Use a bias of −0.25 and predict the positive class for a strictly positive score. Here the two signed weights have equal magnitude. The distance to a support vector is the absolute difference between settings.",
        ),
        ("Support vector", "Setting", "Signed weight"),
        [("Positive", 0, 1), ("Negative", 2, -1)],
        [
            checkpoint(
                "Evaluate the score at the positive support vector",
                "At setting zero the positive support vector has maximum similarity. The other vector lies two units away, so its squared distance is four.",
                "What is the decision score at setting zero, including the bias?",
                0.6875,
                "The two similarities are one and 2 raised to the power −4.",
                "The score is 1 − 1/16 − 1/4 = 11/16 = 0.6875. The classifier predicts positive. The negative support vector still contributes even at the positive training setting.",
                "The weights multiply similarities before the bias is added. The result is a signed decision score. A probability would require a separate calibration rule.",
            ),
            checkpoint(
                "Explain the prediction halfway between supports",
                "At setting one the two squared distances are equal. A Gaussian kernel depends only on the squared distance, so both similarities have the same value.",
                "What is the decision score at setting one?",
                -0.25,
                "Each similarity is 1/2. Check the signs of the two weights.",
                "The weighted similarities cancel. The score is 0.5 − 0.5 − 0.25 = −0.25. The classifier predicts negative even though the point is equally close to both supports.",
                "The bias breaks the tie. At setting 0.5 the positive similarity is about 0.841 and the negative one about 0.210. The score is positive there, placing a boundary somewhere between 0.5 and one.",
            ),
            checkpoint(
                "Check what happens far from both supports",
                "At setting −2 the positive vector is closer than the negative one. A nearest-neighbor rule would choose positive. The kernel rule also depends on the absolute size of the two similarities.",
                "What is the decision score at setting −2?",
                1 / 16 - 1 / 65536 - 0.25,
                "The squared distances are four and 16. Use 2 to the power −4 and 2 to the power −16.",
                "The score is 1/16 − 1/65536 − 1/4 ≈ −0.188. The classifier predicts negative. Even the closer vector contributes too little to overcome the bias.",
                "Far away from both supports, the Gaussian similarities tend toward zero. The score approaches −0.25. A positive interval around zero can therefore have a boundary on each side.",
            ),
        ],
        (
            "Locate both boundaries numerically",
            "Use bisection to locate one zero between −2 and zero and another between zero and one. Why does each bracket work?",
            "The score is continuous and has opposite signs at the endpoints of each bracket. Evaluate the midpoint and retain the half with opposite endpoint signs. Each iteration halves the interval containing a zero.",
            "For example, the first midpoint on the left is −1. Its score is 1/2 − 1/512 − 1/4 > 0, so keep [−2, −1]. On the right the first midpoint is 0.5, with positive score, so keep [0.5, 1]. Repeat until the interval is narrow enough for your application.",
        ),
        """support = [(0, 1), (2, -1)]
bias = -0.25

def score(x):
    return bias + sum(weight * 2**(-(x - center)**2)
                      for center, weight in support)

answers = score(0), score(1), score(-2)""",
        trace(
            "0.05 [1.0, 0.951, 0.819, 0.638, 0.449]\n0.25 [1.0, 0.779, 0.368, 0.105, 0.018]\n1.0 [1.0, 0.368, 0.018, 0.0, 0.0]",
            "Use twice each distance and divide every gamma by four. The exponent remains −γd². If just the first coordinate doubles, pairs along that axis require division by four, while pairs along the second axis require the original gamma. A single scalar cannot satisfy both.",
            (2, "The exponential function converts a negative squared distance into a positive similarity. The outer loop chooses three decay rates."),
            (3, "The list comprehension evaluates distances zero through four. At distance two and gamma 0.25 the exponent is −1, so the printed value is 0.368. At distance four and gamma one the value rounds to zero even though the mathematical similarity is positive."),
        ),
    ),
    "macro-micro": investigation(
        "Read a multiclass confusion matrix from both directions",
        (
            "An inspection system assigns every image exactly one of three labels. The maintenance team wants to catch cracks. The review team wants to know how often a crack alert is correct. They need different denominators for the same count of successful detections.",
            "In the matrix, each row is a true class and each column is a predicted class. A diagonal entry is a true positive for its class. The rest of its row contains missed examples, while the rest of its column contains false alarms.",
            "Compare recall, precision and their harmonic mean, F1. Then pool the counts across all three classes and check what the micro average actually measures.",
        ),
        ("Actual class", "Predicted clear", "Predicted crack", "Predicted dent"),
        [("Clear", 42, 6, 2), ("Crack", 3, 6, 1), ("Dent", 2, 2, 6)],
        [
            checkpoint(
                "Read down the crack column",
                "The classifier predicted crack on some clear and dent images as well as on true cracks. Precision asks what fraction of all crack predictions were right.",
                "What is crack precision? Use a fraction expressed as a number between zero and one.",
                6 / 14,
                "The crack column contains six clear images, six cracks and two dents.",
                "There are 14 crack predictions, of which six are correct. Precision is 6/14 = 3/7 ≈ 0.429. Eight of the alerts will send reviewers to another class.",
                "Crack recall instead uses the row total. It is 6/10 = 0.6. The classifier catches most cracks, although fewer than half its crack alerts are correct.",
            ),
            checkpoint(
                "Average F1 across classes",
                "For one class, F1 equals twice the true positives divided by the sum of actual and predicted counts. This follows from substituting precision and recall into their harmonic mean. Compute the score separately for each class.",
                "What is the macro F1 score across all three classes?",
                (84 / 97 + 12 / 24 + 12 / 19) / 3,
                "The row totals are 50, 10 and 10. The column totals are 47, 14 and 9.",
                "The class scores are 84/97 ≈ 0.866 for clear, 12/24 = 0.5 for crack and 12/19 ≈ 0.632 for dent. Their unweighted mean is about 0.666.",
                "Each class gets one third of the weight. Averaging precision and recall first and then taking their harmonic mean generally gives a different result. Specify which operation comes first.",
            ),
            checkpoint(
                "Pool the counts before computing F1",
                "Micro F1 uses the total true positives, false positives and false negatives across all classes. Each wrong prediction creates one false positive for the predicted class and one false negative for the actual class.",
                "What is the micro F1 score for these 70 images?",
                54 / 70,
                "Add the diagonal to get the number of correct predictions. There are 16 errors.",
                "The diagonal sums to 54. The pooled precision and recall both equal 54/(54 + 16) = 54/70. Their harmonic mean is also 54/70 ≈ 0.771.",
                "Micro F1 equals accuracy here because each image has exactly one actual and one predicted label and all classes are included. A multilabel system can make several errors on one image, so the identity needs to be checked again.",
            ),
        ],
        (
            "Audit a classifier that always predicts clear",
            "On these same 70 images, compute micro F1 and macro F1 for a classifier that always predicts clear. Use zero F1 for a class with observed examples and no predicted positives.",
            "The baseline gets all 50 clear images right. Its micro F1 is 50/70 ≈ 0.714. Its clear F1 is 100/(50 + 70) = 5/6. The other class scores are zero.",
            "Its macro F1 is 5/18 ≈ 0.278. The original detector improves micro F1 by four correct images out of 70 and catches 12 defects that the baseline misses. The class scores show where the gain comes from.",
        ),
        """from statistics import mean

matrix = [[42, 6, 2], [3, 6, 1], [2, 2, 6]]
actual = [sum(row) for row in matrix]
predicted = [sum(col) for col in zip(*matrix)]
hits = [row[i] for i, row in enumerate(matrix)]
f1 = [2*h / (a + p) for h, a, p in zip(hits, actual, predicted)]
micro = 2 * sum(hits) / (sum(actual) + sum(predicted))
answers = hits[1] / predicted[1], mean(f1), micro""",
        trace(
            "Macro: 0.55\nAccuracy: 0.8363636363636363",
            "Use (180, 200) for screws. Macro recall stays at 0.55, while accuracy rises to 182/210 ≈ 0.867. For a third class with no true examples, recall is undefined. Exclude it from this average and explicitly report that it was unobserved.",
            (2, "Each pair holds the count of correct classifications and the number of actual examples of one class. There are 100 screws and ten examples of the other class."),
            (3, "The generator produces recalls 0.9 and 0.2. Their arithmetic mean is 0.55. The small class has the same influence as the large one."),
            (4, "The two sums pool all correct predictions and all examples. The fraction is 92/110. A larger class has more influence on this summary."),
        ),
    ),
}
