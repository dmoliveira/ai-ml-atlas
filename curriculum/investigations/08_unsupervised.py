from . import checkpoint, investigation, trace


STUDIES = {
    "k-means": investigation(
        "Cluster a histogram without expanding every observation",
        (
            "A temperature logger stores counts at each rounded reading. A student runs k-means on the distinct readings and gets centers that disagree with a classmate’s result on the original data. The counts are the missing information.",
            "For repeated observations, the contribution of a reading to inertia is its count times its squared distance to the assigned center. For a fixed assignment the minimizing center is the count-weighted mean.",
            "Use two initial centers, zero and ten. Break distance ties in favor of the smaller center. The histogram describes 12 readings. Keep each group of identical readings together throughout the calculation.",
        ),
        ("Reading", "Count"),
        [(0, 1), (4, 5), (6, 1), (10, 5)],
        [
            checkpoint(
                "Update the first center",
                "The initial midpoint is five. Readings zero and four go to the first cluster. The other two readings go to the second. Count how many observations are represented on each side.",
                "What is the weighted mean of the first cluster?",
                20 / 6,
                "The sum of the six readings assigned left is 1 × 0 + 5 × 4.",
                "The first center is 20/6 = 10/3 ≈ 3.333. The second is (6 + 5 × 10)/6 = 28/3 ≈ 9.333. The centers move toward the readings with the largest counts.",
                "Ignoring the counts would give centers two and eight. That calculation treats the lone reading of zero as equally important as the five readings of four.",
            ),
            checkpoint(
                "Check the new assignment boundary",
                "In one dimension, the midpoint of the current centers separates the two nearest-center regions. Compare the reading of six with the new boundary.",
                "How many observations are assigned to the first cluster after reassignment?",
                7,
                "The midpoint of 10/3 and 28/3 is 19/3. Compare that with six.",
                "The boundary is about 6.333. The single observation at six moves left, so the first cluster now contains 1 + 5 + 1 = 7 observations.",
                "The new centers are 26/7 and 10. Their midpoint is 48/7 ≈ 6.857. The four distinct readings keep their assignments, so another iteration would give the same centers.",
            ),
            checkpoint(
                "Account for every contribution to inertia",
                "Use the converged centers. The five readings of ten contribute nothing. For the other cluster, multiply the squared error of each distinct reading by its count.",
                "What is the final sum of squared errors across all 12 readings?",
                136 / 7,
                "The three distances on the left are 26/7, 2/7 and 16/7. The middle one occurs five times.",
                "The inertia is (26² + 5 × 2² + 16²)/49 = 952/49 = 136/7 ≈ 19.429.",
                "A useful check uses the identity Σcx² − (Σcx)²/Σc. Here Σcx² = 116 for the left cluster, so the result is 116 − 676/7 = 136/7. Both computations count the same repeated observations.",
            ),
        ],
        (
            "Evaluate the unweighted centers on the original data",
            "Treat the four readings as equally common, giving centers two and eight. Using the original histogram, compute the inertia of this unweighted solution. Why is the comparison meaningful?",
            "All four distinct readings are two units from their nearest center, giving a squared error of four each. The 12 observations therefore contribute 12 × 4 = 48.",
            "Both evaluated solutions use the same 12-observation objective. The unweighted solution is stable for the four unique readings but loses frequency information. Comparing scores computed on different datasets would obscure this distinction.",
        ),
        """histogram = [(0, 1), (4, 5), (6, 1), (10, 5)]
centers = [0, 10]

def group(centers):
    boundary = sum(centers) / 2
    return [[(x, n) for x, n in histogram if (x <= boundary) == left]
            for left in (True, False)]

def update(groups):
    return [sum(x*n for x, n in g) / sum(n for _, n in g) for g in groups]

first = update(group(centers))
groups = group(first)
final = update(groups)
assert group(final) == groups
inertia = sum(n*(x-c)**2 for g, c in zip(groups, final) for x, n in g)
answers = first[0], sum(n for _, n in groups[0]), inertia""",
        trace(
            "[[1, 3], [8, 10]] [2, 9]\n[[1, 3], [8, 10]] [2, 9]\n[[1, 3], [8, 10]] [2, 9]",
            "With 30 added and starts 1 and 10, the final groups are [1, 3, 8, 10] and [30], giving inertia 54. Starting with 1 and 3 also reaches this solution. With two identical starts, the first assignment can leave the second group empty. The code keeps that group’s old center until a later assignment fills it.",
            (2, "The input consists of four scalar observations and two starting centers. The distance rule is absolute difference."),
            (7, "At each iteration the program allocates empty groups and sends each observation to the closest indexed center. A distance tie favors the first index."),
            (9, "Each nonempty group replaces its center with its mean. The first update gives two and nine. The next assignments remain identical, so the last two iterations repeat the same result."),
        ),
    ),
    "density": investigation(
        "Connect two dense groups through a sparse corridor",
        (
            "A robot records landmarks along a straight corridor. There are two dense groups and a single landmark halfway between them. A student sees a path of short edges and concludes that density clustering must join the groups.",
            "In DBSCAN, a core point has at least min_samples observations within radius ε, including itself. A border point can join a cluster when it lies within radius of a core. To connect two core groups through a chain, the intermediate points must be cores too.",
            "Use min_samples = 4 and include distances exactly equal to ε. Distinct landmark positions are given in meters. Start with ε = 2. Track the neighborhood of the middle point as the radius grows.",
        ),
        ("Region", "Landmarks in meters"),
        [("Left", "0, 1, 2, 3"), ("Corridor", "5"), ("Right", "7, 8, 9, 10")],
        [
            checkpoint(
                "Count the middle point’s neighbors",
                "At radius two, the middle point can see every landmark from three through seven. The endpoint of each dense group is exactly on the inclusive neighborhood boundary.",
                "How many observations are in the neighborhood of five, including itself?",
                3,
                "List the recorded positions in the closed interval [3, 7].",
                "The neighborhood is {3, 5, 7}. There are three observations, one short of the core requirement.",
                "The point at three sees 1, 2, 3 and 5, so it is a core. The point at seven is also a core. The middle point is a border point reachable from either group.",
            ),
            checkpoint(
                "Count connected components of cores",
                "Build a graph with one vertex per core point and an edge between two cores at distance at most two. A border point can belong to a cluster without appearing as a connector in this graph.",
                "How many distinct clusters are present at radius two?",
                2,
                "The nearest core on the left is three and the nearest core on the right is seven. Their distance is four.",
                "The cores are 1, 2, 3 and 7, 8, 9. Within each group the three cores are connected. No edge crosses the gap, so there are two clusters.",
                "Depending on traversal order, the ambiguous border point at five can receive either cluster label. That changes the membership of a cluster while leaving the two core components intact.",
            ),
            checkpoint(
                "Find the first radius that merges the groups",
                "Increase ε from two while leaving the core requirement at four. The fourth-nearest observation to five, counting five itself, determines when the corridor point becomes a core.",
                "What is the smallest radius in meters at which the groups merge?",
                3,
                "The sorted distances from five start with 0, 2, 2, 3 and 3.",
                "At radius three the neighborhood of five is {2, 3, 5, 7, 8}. The middle point becomes a core and connects the two existing groups. The smallest radius is three.",
                "Below three the middle point cannot provide a core path. The direct gap between the nearest left and right cores is four. A chain through the middle therefore creates the first merger.",
            ),
        ],
        (
            "Change the density requirement instead",
            "Keep ε = 2 and reduce min_samples to three. What happens to the endpoints at zero and ten, and to the corridor point?",
            "Zero sees {0, 1, 2} and ten sees {8, 9, 10}. Both now qualify as cores. Five also qualifies because it sees {3, 5, 7}.",
            "All nine points are now cores in one connected component. Reducing the neighborhood requirement changed the interpretation of the same short edges. Check whether a corridor with only one intermediate observation should join the two physical regions.",
        ),
        """points = [0, 1, 2, 3, 5, 7, 8, 9, 10]
minimum = 4

def neighbors(x, radius):
    return [v for v in points if abs(v-x) <= radius]

def components(radius):
    core = [x for x in points if len(neighbors(x, radius)) >= minimum]
    # In one dimension a gap larger than the radius starts a new component.
    return int(bool(core)) + sum(b-a > radius for a, b in zip(core, core[1:]))

radii = sorted({abs(a-b) for a in points for b in points})
merged = next(r for r in radii if components(r) == 1)
answers = len(neighbors(5, 2)), components(2), merged""",
        trace(
            "0 border\n1 core\n2 border\n8 noise",
            "Add seven and nine. At radius one the cores are one and eight. At radius three the nearest cores on the two sides are still five units apart. At radius five the existing cores two and seven become adjacent and the groups merge. The endpoints zero and nine first become cores at radius two.",
            (2, "Each dictionary entry contains the positions within the radius of its key. For one the list is [0, 1, 2], including the point itself."),
            (3, "Only the point at one has three neighbors. The set of core points contains just that position."),
            (5, "The loop checks core membership first. A noncore point with a core neighbor is a border point. Eight has only itself in its neighborhood, so the program labels it noise."),
        ),
    ),
    "silhouette": investigation(
        "See how a small cluster disappears in an average",
        (
            "A clustering report gives a high average silhouette score. A scientist inspecting the individual assignments finds two points that would fit better elsewhere. How can the average conceal them?",
            "For a point, a is its mean distance to the other members of its cluster. The value b is the lowest mean distance to any other cluster. The silhouette is (b − a)/max(a, b), with a score of zero when both distances vanish.",
            "On a number line, cluster A has four points at −1 and four at +1. Cluster B has one point at −8 and one at +8. Use absolute difference as distance. The table gives the mean distances for each point before aggregation.",
        ),
        ("Cluster", "Points with this pattern", "a", "b"),
        [("A", 8, "8/7", 8), ("B", 2, 16, 8)],
        [
            checkpoint(
                "Inspect the small cluster",
                "The two members of B are 16 units apart. Each has a mean distance of eight to A. The denominator uses the larger of the within-cluster and between-cluster distances.",
                "What is the silhouette of either member of B?",
                -0.5,
                "The numerator is 8 − 16. Divide by 16.",
                "The score is −8/16 = −0.5. Each point in B is closer on average to A than to its only companion.",
                "A negative score suggests reviewing the assignment. Moving one of these points would change the distances of other members as well. Recompute the score after any reassignment.",
            ),
            checkpoint(
                "Average over observations",
                "A point in A has three companions at distance zero and four at distance two, so a = 8/7. Its distances to B are seven and nine, giving b = 8. Its silhouette is (8 − 8/7)/8 = 6/7.",
                "What is the mean silhouette over all ten observations?",
                41 / 70,
                "Add eight scores of 6/7 and two scores of −0.5, then divide by ten.",
                "The total is 48/7 − 1 = 41/7. The mean over the ten observations is 41/70 ≈ 0.586. The large group has enough high scores to dominate the summary.",
                "The overall score describes the experience of an average observation. A histogram or a report by cluster would make the negative tail visible.",
            ),
            checkpoint(
                "Give each cluster equal influence",
                "An analyst wants to compare the quality of the two groups as units. Compute the mean silhouette within each cluster and average the two means equally.",
                "What is the resulting equal-cluster average?",
                5 / 28,
                "Each cluster contains points with identical scores in the table. Use 6/7 and −0.5 once each.",
                "The result is (6/7 − 1/2)/2 = 5/28 ≈ 0.179. The small cluster contributes half of this summary instead of one fifth.",
                "Report which weighting convention you use. A mean over points and a mean over cluster summaries can disagree even when every individual silhouette is identical across the two reports.",
            ),
        ],
        (
            "Diagnose a cluster of size one",
            "Suppose a new clustering isolates one unusual point in its own group. Its distance to every other cluster is large. Should it get a silhouette of one?",
            "There are no other points in its own cluster, so the within-cluster mean is undefined. Assigning a = 0 and blindly using the formula would make the point look perfectly clustered.",
            "A common convention assigns a singleton a silhouette of zero. Report the number of singletons separately and inspect how the chosen clustering handles unusual observations.",
        ),
        """from statistics import mean

groups = [[-1]*4 + [1]*4, [-8, 8]]

def silhouette(own, other, i):
    x = own[i]
    a = mean(abs(x-y) for j, y in enumerate(own) if i != j)
    b = mean(abs(x-y) for y in other)
    return (b-a) / max(a, b) if max(a, b) else 0

scores = [[silhouette(g, other, i) for i in range(len(g))]
          for g, other in (groups, groups[::-1])]
answers = scores[1][0], mean(scores[0] + scores[1]), mean(map(mean, scores))""",
        trace(
            "Silhouette: 0.75",
            "Try distances [4, 6] to the other members and [1, 3] to the nearest competing group. The score is (2 − 5)/5 = −0.6. Two ends of a long curved cluster can be far apart in straight-line distance even when a chain of nearby examples joins them.",
            (2, "The lists contain distances from one focal point. The within-cluster list omits the focal point itself."),
            (3, "The mean distance to its own cluster is two. The mean distance to the competitor is eight. The code assumes that this is the closest competing cluster."),
            (4, "The difference is six and the larger mean is eight. The conditional expression avoids division by zero when all the listed distances vanish."),
        ),
    ),
    "principal-components": investigation(
        "Project a new observation with the training mean",
        (
            "An instrument records two voltage channels. Most of their variation comes from a common signal. A one-component PCA model will compress each pair to one number. An engineer obtains wildly different scores in production after centering each new batch separately.",
            "PCA uses a mean and a direction estimated from the training observations. For a new pair, subtract the stored mean before computing the dot product with the unit direction. Add the same mean back when reconstructing the original coordinates.",
            "The training pairs below are symmetric around (10, 20). All centered pairs point along (1, 1) or its opposite. Use the unit direction u = (1, 1)/√2 and examine the two future measurements.",
        ),
        ("Data split", "Channel 1", "Channel 2"),
        [("Training", 8, 18), ("Training", 9, 19), ("Training", 11, 21),
         ("Training", 12, 22), ("Future A", 13, 21), ("Future B", 15, 23)],
        [
            checkpoint(
                "Compute a score relative to training data",
                "Future A is three units above the first training mean and one unit above the second. The projection onto the common direction measures movement shared by the two channels.",
                "What is A’s score on the first component?",
                4 / 2**0.5,
                "The centered pair is (3, 1). Take its dot product with (1, 1)/√2.",
                "The score is (3 + 1)/√2 = 2√2 ≈ 2.828. A positive score places the reading on the high side of the training cloud.",
                "The training scores range from −2√2 to +2√2. A sits at the upper end of that range along the fitted axis. Its perpendicular displacement is a separate question.",
            ),
            checkpoint(
                "Reconstruct the original reading",
                "Multiply A’s score by the component direction, then add the training mean to recover a point on the fitted line. Subtract that reconstruction from the actual reading to find the residual vector.",
                "What is the squared Euclidean reconstruction error for A?",
                2,
                "The projected centered pair is (2, 2). Add (10, 20) before comparing with (13, 21).",
                "The reconstruction is (12, 22). The residual is (1, −1). Its squared length is 1² + (−1)² = 2.",
                "The residual is perpendicular to the retained direction because (1, −1) · (1, 1) = 0. This error measures disagreement between channels that the single component cannot represent.",
            ),
            checkpoint(
                "Recenter on the test batch and measure the damage",
                "Suppose the engineer recomputes the center using only future A and B. The new center is (14, 22). Keep the learned unit direction fixed and project A relative to that batch center.",
                "What score would this incorrect procedure produce for A?",
                -2 / 2**0.5,
                "Relative to the batch mean, A becomes (−1, −1).",
                "The score becomes −2/√2 ≈ −1.414. The same observation has changed from a positive score at the edge of the training cloud to a negative score near the center.",
                "If A arrived alone, its batch-centered score would be zero. A downstream classifier would receive a different feature for the same reading depending on the other requests in the batch.",
            ),
        ],
        (
            "Detect a change hidden by recentering",
            "Compute the mean of the two correct future scores. What happens to this mean if the batch is centered on itself? Which quantity would you monitor for a shared voltage shift?",
            "The second correct score is (5 + 3)/√2 = 4√2. Together the two scores have mean 3√2 ≈ 4.243. The mean training score is zero.",
            "Batch centering forces the mean future score to zero because the centered vectors sum to zero. Monitor scores against the fixed training reference. The reconstruction error measures another type of change and can stay small during a large shift along the learned direction.",
        ),
        """from math import sqrt
from statistics import mean

training = [(8, 18), (9, 19), (11, 21), (12, 22)]
future = [(13, 21), (15, 23)]
u = [1/sqrt(2)] * 2

def center(rows):
    return [mean(col) for col in zip(*rows)]

def score(x, mu):
    return sum((v-m)*axis for v, m, axis in zip(x, mu, u))

mu = center(training)
x = future[0]
z = score(x, mu)
reconstructed = [m + z*axis for m, axis in zip(mu, u)]
error = sum((v-r)**2 for v, r in zip(x, reconstructed))
answers = z, error, score(x, center(future))""",
        trace(
            "Score: 2.828\nReconstruction: [2.0, 2.0]",
            "Negate both components of u. The score becomes −2.828 and the reconstruction remains [2.0, 2.0]. Multiplying the changed score by the changed direction cancels the two minus signs. Use the same direction consistently when transforming future data.",
            (2, "The input is already centered. Both entries of u equal 1/√2, so the squared length of u is one."),
            (3, "The dot product adds 3/√2 and 1/√2. This measures the signed distance along the chosen unit direction."),
            (6, "The projection multiplies the scalar score by each direction component. The first coordinate falls by one and the second rises by one. Rounding is applied only to the printed values."),
        ),
    ),
    "svd": investigation(
        "Recover a low-rank matrix from a few directions",
        (
            "A laboratory stores three signal channels together. Two channels share almost the same signal. The signal matrix is symmetric in this example, so its singular directions can be checked directly by multiplying the matrix by a vector.",
            "For a singular value σ and unit vectors u and v, the rank-one contribution is σuvᵀ. Its entry in row i and column j is σuᵢvⱼ. Adding the first k contributions gives a rank-k approximation.",
            "The table gives a small matrix X. Its first two directions are (1, 1, 0)/√2 and (1, −1, 0)/√2. The third direction is (0, 0, 1). For this matrix the left and right directions coincide.",
        ),
        ("Row", "Column 1", "Column 2", "Column 3"),
        [(1, 5, 3, 0), (2, 3, 5, 0), (3, 0, 0, 1)],
        [
            checkpoint(
                "Identify the leading singular value",
                "Multiply X by the first direction. The first two entries of the product are equal and the third is zero. The result is a multiple of the input direction.",
                "What is the multiplier for the first direction?",
                8,
                "The first entry of the product is (5 + 3)/√2. Divide it by the first component of the direction.",
                "The multiplier is eight. The second direction gives (5 − 3)/√2 in the first entry and its negative in the second, so its multiplier is two. The last direction gives one.",
                "The three unit directions are mutually perpendicular and all multipliers are positive. They give singular values 8, 2 and 1 for this symmetric example.",
            ),
            checkpoint(
                "Build the rank-one reconstruction",
                "Keep only the leading term 8uuᵀ with u = (1, 1, 0)/√2. The top-left block contains four identical entries. Every entry involving the third coordinate vanishes.",
                "What is the reconstructed entry in row one, column two?",
                4,
                "Multiply eight by the first component of u and by its second component.",
                "The reconstructed entry is 8 × (1/√2) × (1/√2) = 4. The corresponding original entry was three. The two diagonal entries in the top-left block both move from five to four.",
                "The leading approximation records the signal common to channels one and two. It drops the second direction’s contrast between the two channels and all of channel three.",
            ),
            checkpoint(
                "Measure the reconstruction loss",
                "The squared Frobenius error adds the squared differences across all entries. It can also be obtained by summing the squares of the discarded singular values.",
                "What is the squared reconstruction error at rank one?",
                5,
                "The two discarded singular values are two and one. Square them before adding.",
                "The error is 2² + 1² = 5. In the top-left block the four errors are 1, −1, −1 and 1. The last diagonal entry contributes the remaining one.",
                "The total squared magnitude is 8² + 2² + 1² = 69. The leading direction retains 64/69 ≈ 92.8% of that magnitude. This percentage measures energy across the entire matrix.",
            ),
        ],
        (
            "Check a requirement for the third channel",
            "A downstream detector uses only the third channel. Would retaining two singular directions protect the detector’s input? Compare overall energy with the error for that channel.",
            "The first two directions have zero in the third coordinate. Even at rank two, every entry in the third column is zero. The approximation loses the entire signal from that channel.",
            "Rank two retains 68/69 ≈ 98.6% of total energy. To protect the third channel, retain it separately or choose a representation using a channel-specific error criterion. Check the detector’s actual output after compression.",
        ),
        """from math import sqrt

matrix = [[5, 3, 0], [3, 5, 0], [0, 0, 1]]
u = [1/sqrt(2), 1/sqrt(2), 0]
product = [sum(a*b for a, b in zip(row, u)) for row in matrix]
sigma = sum(a*b for a, b in zip(product, u))
rank_one = [[sigma*a*b for b in u] for a in u]
error = sum((a-b)**2 for row, fit in zip(matrix, rank_one)
            for a, b in zip(row, fit))
answers = sigma, rank_one[0][1], error""",
        trace(
            "1 retained 0.714 error 10\n2 retained 0.971 error 1\n3 retained 1.0 error 0",
            "For [5, 3, 1], rank two retains 34/35 ≈ 97.1%, so it is the smallest rank meeting 95%. For [5, 5, 5] the three directions contribute equally. Rank two retains only two thirds, so all three are required.",
            (2, "The singular values are already sorted. Squaring and summing them gives the squared Frobenius norm of the original matrix, 35."),
            (4, "At rank one the slice starts at index one, leaving singular values three and one. The squared error is ten."),
            (5, "The retained fraction is one minus the fraction of energy discarded. The last iteration has an empty slice and zero error."),
        ),
    ),
    "mixtures": investigation(
        "Carry soft memberships through a Gaussian mixture update",
        (
            "A sensor returns three measurements from two overlapping operating modes. A preliminary model assigns each measurement a probability of coming from the first mode. You want to update the mixture without forcing an uncertain observation into just one group.",
            "In expectation–maximization, the expectation step estimates responsibilities using the current parameters. The maximization step treats those responsibilities as fractional observation counts. Each component updates its own mean, spread and share of the population.",
            "Use the supplied responsibilities from one expectation step. The probability for component B is one minus that for A. Assume independent scalar Gaussian observations and use the maximum-likelihood variance for each component.",
        ),
        ("Measurement", "Responsibility A", "Responsibility B"),
        [(0, 0.9, 0.1), (2, 0.6, 0.4), (6, 0.1, 0.9)],
        [
            checkpoint(
                "Estimate the new population share",
                "Sum the responsibilities for A. This effective count represents the expected number of observations assigned to the component. Divide by the number of observations to update its mixing proportion.",
                "What is the new mixing proportion of component A?",
                1.6 / 3,
                "The effective count is 0.9 + 0.6 + 0.1. The total count is three.",
                "Component A receives an effective count of 1.6. Its new proportion is 1.6/3 ≈ 0.533. The other component receives 1.4/3 ≈ 0.467.",
                "The two proportions add to one because each observation contributes a total weight of one. The expected count of 1.6 is meaningful even though no observation is physically split.",
            ),
            checkpoint(
                "Compute the responsibility-weighted mean",
                "Multiply each measurement by its responsibility for A and divide by A’s effective count. A distant observation can influence the estimate even when its responsibility is small.",
                "What is the updated mean of component A?",
                1.8 / 1.6,
                "The weighted sum is 0 × 0.9 + 2 × 0.6 + 6 × 0.1.",
                "The sum is 1.8. Dividing by 1.6 gives 1.125. The measurement at six contributes 0.6 to the numerator, a third of the total.",
                "Assigning each observation to its most likely component would send zero and two to A. Their unweighted mean is one. The soft estimate incorporates the remaining uncertainty about six.",
            ),
            checkpoint(
                "Update the component variance",
                "Use the new mean of 1.125. Average the squared deviations with the same responsibilities used for the mean. This is the likelihood update, so divide by the full effective count.",
                "What is the new variance of component A?",
                6 / 1.6 - 1.125**2,
                "The weighted second moment is (0.9 × 0² + 0.6 × 2² + 0.1 × 6²)/1.6. Subtract the square of the mean.",
                "The weighted sum of squares is 2.4 + 3.6 = 6. Divide by 1.6 to get 3.75. The variance is 3.75 − 1.125² = 2.484375.",
                "The measurement at six supplies more than half of the weighted second moment. Its small responsibility still matters because its deviation is large. The next expectation step will use the updated spread.",
            ),
        ],
        (
            "Compare soft and hard assignments",
            "Replace each responsibility by one for the more likely component and zero for the other. Compute the resulting variance of B. What problem would that cause for a Gaussian density?",
            "Only the observation at six belongs to B under the hard rule. Its mean is six and its variance is zero. A Gaussian with zero variance has no ordinary density on the real line.",
            "The soft update gives B a positive variance because it also receives contributions from zero and two. In a fitted mixture, a component can still collapse around a single observation. A small variance floor and multiple initializations help diagnose and manage this failure.",
        ),
        """measurements = [0, 2, 6]
weights = [0.9, 0.6, 0.1]
count = sum(weights)
share = count / len(measurements)
mean_a = sum(w*x for w, x in zip(weights, measurements)) / count
variance_a = sum(w*(x-mean_a)**2 for w, x in zip(weights, measurements)) / count
answers = share, mean_a, variance_a""",
        trace(
            "[0.4, 0.6]",
            "Try priors 6/7 and 1/7. Each prior times its likelihood is 0.6/7, giving responsibilities of 0.5 each. Multiplying both likelihoods by the same positive factor cancels during normalization.",
            (1, "The first list gives the component proportions. The second gives the likelihoods of the same observation under the two components."),
            (2, "Pairing the lists gives unnormalized masses of 0.08 and 0.12. The second component has a smaller prior but a much larger likelihood."),
            (3, "The denominator is the sum of both masses, 0.2. Dividing by it produces responsibilities of 0.4 and 0.6, which add to one."),
        ),
    ),
}
