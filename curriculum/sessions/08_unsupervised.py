from . import session, explain, worked, experiment, problem


SESSIONS = {
    "k-means": session(
        "Trace a complete clustering iteration, check the change in inertia and explain why initialization can lead to different answers.",
        explain(
            "Two minimizations make one iteration",
            "K-means summarizes a dataset with k centers. For each point, record the index of its nearest center. The objective, called inertia, adds the squared distances to the assigned centers. A center is a coordinate in feature space. It need not coincide with a real observation.",
            "With the centers fixed, each point can minimize its term independently by choosing the nearest center. With assignments fixed, the mean of each nonempty cluster minimizes the sum of squared distances to its center. This is the same mean argument used in the first forecast lesson, applied to every coordinate.",
            "Alternating the two steps cannot increase inertia when each step minimizes the corresponding objective. It can settle at a local solution. A cluster with no assigned points has no mean, so implementations need a policy for empty clusters. Compare several starts and record both the objective and the final assignments.",
        ),
        worked(
            "Find a stable partition that is still worse",
            "Use points [0, 2, 3, 9] and k = 2. Start once at centers 0 and 2 and again at 0 and 9. Break ties in favor of the first center.",
            [
                "For centers 0 and 2 the initial groups are [0] and [2, 3, 9]. Their new centers are 0 and 14/3. The initial inertia was 0 + 0 + 1 + 49 = 50.",
                "The new boundary is 7/3 ≈ 2.33. Point 2 moves left, so the groups become [0, 2] and [3, 9]. Updating gives centers 1 and 6. The boundary is now 3.5, so point 3 also moves left.",
                "The final groups are [0, 2, 3] and [9]. Their centers are 5/3 and 9. Inertia is (25 + 1 + 16)/9 = 14/3. Starting from 0 and 9 gives the same solution immediately after its first update.",
                "For a genuinely different fixed point, use [0, 2, 5, 7, 12]. Centers 1 and 8 stabilize groups [0, 2] and [5, 7, 12] with inertia 28. Centers 3.5 and 12 stabilize [0, 2, 5, 7] and [12] with inertia 29. Both assignments survive their own updates.",
            ],
            "A stable partition guarantees that neither alternating step improves it by itself. A coordinated change in several assignments and centers can do better. Compare restarts on the same normalized data.",
        ),
        experiment(
            "Compare starts on the same data",
            "Run the alternating updates on [0, 2, 5, 7, 12]. Predict which initial centers leave the last point alone.",
            """points = [0, 2, 5, 7, 12]
for start in [(0, 5), (0, 12), (7, 12)]:
    a, b = start
    for _ in range(10):
        left = [x for x in points if abs(x-a) <= abs(x-b)]
        right = [x for x in points if abs(x-a) > abs(x-b)]
        if not left or not right:
            break
        a, b = sum(left)/len(left), sum(right)/len(right)
    loss = sum(min((x-a)**2, (x-b)**2) for x in points)
    print(str(start), f"{a:g}", f"{b:g}", f"{loss:g}", sep=" | ")""",
            ("Start", "Left", "Right", "Inertia"),
            [("(0, 5)", 1, 8, 28), ("(0, 12)", "2.33333", "9.5", "25.1667"),
             ("(7, 12)", 3.5, 12, 29)],
            "Three starts yield three stable partitions. The lowest inertia groups [0, 2, 5] together and [7, 12] together. Its value is 38/3 + 25/2 = 151/6. The limited run illustrates why checking only one initialization can give a misleading answer.",
            "Start both centers at zero and inspect the empty group. Try reseeding it with the point farthest from the occupied center. Compare the resulting inertia with the three earlier starts.",
        ),
        problem(
            "Does lower inertia prove a third cluster exists?",
            "Four points lie at 0, 2, 8 and 10. Calculate the optimal inertia for one center and for two centers at 1 and 9. Add a third center at 0 and refit the remaining centers. What does the improvement tell you about the number of real groups?",
            "For the three-center solution, group [0], [2] and [8, 10]. Compare squared errors before and after splitting the first pair.",
            "One center at 5 gives 25 + 9 + 9 + 25 = 68. Two centers give four squared distances of one, so inertia is 4. Three centers at 0, 2 and 9 give 0 + 0 + 1 + 1 = 2.",
            "The extra center can always leave a previous solution available and may improve it by splitting a group. Four centers would give zero error. Inertia alone cannot identify a meaningful number of populations. Check stability, interpretability and performance on the task that uses the clusters.",
        ),
    ),
    "density": session(
        "Identify core, border and noise points in DBSCAN and predict when a small change in neighborhood radius joins two clusters.",
        explain(
            "A cluster can follow a curved chain",
            "Density-based clustering begins with two parameters. The radius ε defines which observations are neighbors. The minimum count specifies how many observations, including the point itself, make that neighborhood dense enough. A core point can extend a cluster to other core points within its radius.",
            "Connect core points with an edge whenever their distance is at most ε. Each connected component of that graph is a cluster of cores. A noncore point near a core can join as a border. A noncore point with no such neighbor is noise under these settings. A border can touch two components, so a tie convention can affect its assignment.",
            "This rule can follow a curved region because each step is local. Two points in the same cluster can be much farther apart than ε. A narrow chain of dense points can also join regions that you intended to separate. The units and scaling of your features are central to the choice of radius.",
        ),
        worked(
            "Follow the chain through a gap",
            "Place observations at 0, 1, 2, 4, 5, 6 and 12. Use minimum count three and compare radii 1 and 2.",
            [
                "At radius 1, point 1 sees [0, 1, 2] and point 5 sees [4, 5, 6]. Each is core. Points 0, 2, 4 and 6 each see two observations and are borders. Point 12 is noise.",
                "There is no core edge between 1 and 5. Two groups form, [0, 1, 2] and [4, 5, 6]. The point at 12 remains outside.",
                "At radius 2, the first six points each see at least three observations. The points at 2 and 4 see one another and become connected cores. The first six now form a single group.",
                "The two ends of the new group are six units apart. The chain of dense neighborhoods, rather than a distance from a single center, makes the group connected.",
            ],
            "A point marked noise can be an important rare event. Treat its classification as evidence about the chosen neighborhood rule and inspect the original measurement before removing it.",
        ),
        experiment(
            "Count neighbors at the critical radius",
            "Keep the points fixed. Compare the number of core points and the number of connected core groups as ε grows. In one dimension, sorted neighboring cores belong to separate groups when their gap exceeds ε.",
            """points = [0, 1, 2, 4, 5, 6, 12]
for radius in [0.9, 1, 1.9, 2, 6]:
    core = [x for x in points
            if sum(abs(x-y) <= radius for y in points) >= 3]
    groups = int(bool(core)) + sum(
        b-a > radius for a, b in zip(core, core[1:]))
    noise = sum(all(abs(x-y) > radius for y in core)
                for x in points)
    print(radius, len(core), groups, noise, sep=" | ")""",
            ("Radius", "Core", "Groups", "Noise"),
            [(0.9, 0, 0, 7), (1, 2, 2, 1), (1.9, 2, 2, 1), (2, 6, 1, 1), (6, 6, 1, 0)],
            "At exactly 2 the two groups merge. At 6 the final point becomes a border because it touches the core at 6 but sees only two points including itself. A count of core points alone would miss that change.",
            "Add a second observation at 12. Recalculate the last row and explain why duplicate measurements can change local density. Then increase the minimum count from three to four.",
        ),
        problem(
            "Can a border connect two clusters?",
            "Use points [0, 0.1, 0.2, 1.2, 2.2, 2.3, 2.4] with radius 1 and minimum count four. Identify the core points and the status of 1.2. Does 1.2 merge the two dense groups?",
            "Count observations within one unit of each point, with equality included. Only core points can extend a cluster.",
            "Point 0.2 sees 0, 0.1, 0.2 and 1.2. Point 2.2 sees 1.2, 2.2, 2.3 and 2.4. They are the two cores. The point 1.2 sees only itself and those two cores. It is a border.",
            "The cores are two units apart, so there is no edge between them. The shared border can join either group, depending on the assignment rule. It cannot propagate the connection. The remaining points are borders attached to their nearby core.",
        ),
    ),
    "silhouette": session(
        "Calculate a silhouette from pairwise distances and distinguish a good average from a partition that hides poorly assigned points.",
        explain(
            "How close are the other clusters?",
            "For each observation, compute a, its average distance to the other members of its own cluster. For each other cluster, compute the average distance to all its members. The smallest of those averages is b. The silhouette compares how far the observation is from its own group with how far it is from the closest competing group.",
            "The value (b − a)/max(a, b) lies between −1 and 1 when the distances are nonnegative and the denominator is positive. A value near one means the point is much closer on average to its own group. A negative value suggests a competing cluster is closer. It does not prove that moving the point improves the whole partition.",
            "A singleton lacks a within-cluster average. Use the stated convention of zero here. A dataset with only one cluster lacks any competing group. Report that the score is undefined for that partition. The distance measure and treatment of noise affect comparisons across algorithms.",
        ),
        worked(
            "Score every point in a two-cluster partition",
            "Use one-dimensional groups A = [0, 2] and B = [5, 7]. Distances are absolute differences. Start with the two inner points.",
            [
                "For point 2, a = 2 and b = (3 + 5)/2 = 4. Its silhouette is (4 − 2)/4 = 0.5. By symmetry, point 5 also scores 0.5.",
                "For 0, a = 2 and b = (5 + 7)/2 = 6. Its silhouette is 4/6 = 2/3. Point 7 has the same score.",
                "The mean is (2/3 + 1/2 + 1/2 + 2/3)/4 = 7/12 ≈ 0.583. The outer points are further from the other group and have higher scores.",
                "Try A = [0, 2, 5] and B = [7]. Point 5 now has a = (5 + 3)/2 = 4 and b = 2. Its score is −0.5. The singleton receives zero by convention.",
            ],
            "A useful diagnosis reports the score distribution by cluster. A few ambiguous boundary cases can be important even when the overall average is high.",
        ),
        experiment(
            "Which cases lose separation when a point moves?",
            "Compare the balanced split with the singleton split. For each point, print the two silhouette values. Predict which one becomes negative.",
            """def scores(groups):
    result = []
    for own, other in [groups, groups[::-1]]:
        for x in own:
            if len(own) == 1:
                result.append(0)
                continue
            a = sum(abs(x-y) for y in own) / (len(own)-1)
            b = sum(abs(x-y) for y in other) / len(other)
            result.append((b-a) / max(a, b))
    return result

a = scores([[0, 2], [5, 7]])
b = scores([[0, 2, 5], [7]])
for x, u, v in zip([0, 2, 5, 7], a, b):
    print(x, f"{u:.3f}", f"{v:.3f}", sep=" | ")""",
            ("Point", "Balanced", "Singleton"),
            [(0, "0.667", "0.500"), (2, "0.500", "0.500"),
             (5, "0.500", "-0.500"), (7, "0.667", "0.000")],
            "Point 5 changes sign. Point 2 keeps the same silhouette even though both averages change. Its within and between distances become 2.5 and 5, preserving their ratio. A score alone does not tell you the underlying distances.",
            "Replace 7 with 12 in both partitions and the printed labels. Recalculate the averages. Decide whether the singleton convention hides useful information about a very distant observation.",
        ),
        problem(
            "A nearby point or a nearby cluster?",
            "A point’s distances to the other members of its own group are 2 and 4. Its distances to cluster B are 1, 9 and 11. To cluster C they are 5 and 5. Compute its silhouette and identify the main competing cluster. What mistake comes from using the single nearest foreign point?",
            "Average the distances within each cluster before selecting the smallest outside average.",
            "The within average is 3. The averages for B and C are 7 and 5. The closest competing cluster is C, so b = 5 and the silhouette is (5 − 3)/5 = 0.4.",
            "Using the closest individual from B gives b = 1 and a score of (1 − 3)/3 ≈ −0.667. It changes the sign and suggests a different competitor. That calculation asks a nearest-neighbor question. The silhouette uses the average distance to a group.",
        ),
    ),
    "principal-components": session(
        "Find the principal direction of a centered cloud, calculate its reconstruction error and check the effect of a change in units.",
        explain(
            "A projection keeps one coordinate in a new basis",
            "Principal component analysis first subtracts the mean vector. A unit direction u assigns each centered point v a scalar score v · u. Multiplying that score by u gives its closest point on the line through the origin. Add the mean back to reconstruct in the original coordinates.",
            "The residual is perpendicular to the direction because its dot product with u is v · u − (v · u)(u · u) = 0. Pythagoras then splits each squared length into the squared score and squared reconstruction error. With total squared length fixed, maximizing retained variation is equivalent to minimizing squared reconstruction error.",
            "The leading principal direction is an eigenvector of the covariance matrix with largest eigenvalue. The eigenvalue gives the variance of the projected scores under the chosen denominator. The sign of the direction is arbitrary. Reversing it also reverses the scores, so the reconstructed points stay fixed.",
        ),
        worked(
            "Find a direction from a symmetric cloud",
            "Use four points (3, 1), (1, 3), (−3, −1) and (−1, −3). Their mean is zero. Compare the axes with the two diagonal directions.",
            [
                "The sums of squared x and y coordinates are both 20. The sum of xy products is 12. With divisor four the covariance matrix has rows [5, 3] and [3, 5].",
                "Multiplying the matrix by (1, 1) gives (8, 8). The unit diagonal (1, 1)/√2 is an eigenvector with eigenvalue 8. The other diagonal (1, −1)/√2 has eigenvalue 2.",
                "Total variance is 5 + 5 = 10. The first direction retains 8/10 = 80%. The squared reconstruction error over all four points is 4 × 2 = 8.",
                "For (3, 1), the score is 4/√2 and reconstruction is (2, 2). The residual (1, −1) has squared length 2. Each of the four points contributes the same squared error.",
            ],
            "The variance fraction describes geometry. If labels depend on a low-variance direction, a high retained fraction can still give poor predictions. Evaluate the downstream task as well.",
        ),
        experiment(
            "Rotate the projection line",
            "Project the four points above at several angles. Which orientation keeps the largest sum of squared scores?",
            """from math import cos, sin, radians
points = [(3, 1), (1, 3), (-3, -1), (-1, -3)]
total = sum(x*x + y*y for x, y in points)
for angle in [0, 30, 45, 90, 135]:
    a = radians(angle)
    scores = [x*cos(a) + y*sin(a) for x, y in points]
    kept = sum(s*s for s in scores)
    print(angle, f"{kept/total:.1%}", f"{total-kept:.2f}",
          sep=" | ")""",
            ("Degrees", "Retained", "Squared error"),
            [(0, "50.0%", "20.00"), (30, "76.0%", "9.61"), (45, "80.0%", "8.00"),
             (90, "50.0%", "20.00"), (135, "20.0%", "32.00")],
            "At 45° the projection keeps 32 of the 40 units. At 135° it keeps only eight. The directions are perpendicular. A direction and its negative span the same line. The two orthogonal axes together preserve the original squared length.",
            "Add 225° to verify the sign ambiguity. Multiply x by 10 before computing total and the scores. Compare 0° and 45° again and predict which angle will now be closer to optimal.",
        ),
        problem(
            "A change in measurement units changes the first component",
            "Four centered points are all combinations of x = ±2 and y = ±1. Find the leading coordinate and its variance fraction. Now report y in a unit ten times smaller so its numeric values become ±10. What changes if both columns are standardized first?",
            "The cross-product terms cancel. Compare the two diagonal entries of the covariance matrix.",
            "The original variances are 4 and 1 with covariance zero. The x axis retains 4/5 = 80%. After rescaling, the variances are 4 and 100. The y axis now retains 100/104 ≈ 96.15%. The underlying observations have not changed.",
            "Standardizing both columns gives equal unit variances and zero covariance. Every unit direction now retains half the total variation. No unique first direction exists in this symmetric example. Choose preprocessing based on which physical differences the representation should preserve.",
        ),
    ),
    "svd": session(
        "Interpret a singular value decomposition as a sum of rank-one matrices and choose a rank using a reconstruction target and a storage budget.",
        explain(
            "What the three factors store",
            "For a real m × n matrix X, the singular value decomposition writes X = UΣVᵀ. The columns of U describe directions in the output space and the columns of V describe directions in the input space. The nonnegative singular values in Σ scale the corresponding directions. Order them from largest to smallest.",
            "A rank-one term is σⱼuⱼvⱼᵀ. It is an outer product, so its entry in row a and column b is σⱼ times the a-th entry of uⱼ times the b-th entry of vⱼ. Adding the first k terms gives a rank-at-most-k approximation. Orthogonality makes the squared contributions add when measuring error over all entries.",
            "The truncated decomposition minimizes the sum of squared entrywise errors among matrices of rank at most k. The omitted squared singular values give that error. With centered data, the right singular vectors are principal directions and the squared singular values divided by the covariance denominator give the component variances.",
        ),
        worked(
            "Reconstruct a two-by-two matrix from its strongest direction",
            "Take X with rows [3, 1] and [1, 3]. The unit vectors u = (1, 1)/√2 and v = (1, −1)/√2 are orthogonal.",
            [
                "X maps u to 4u and v to 2v. The matrix is symmetric with positive eigenvalues here, so these directions serve on both sides of the decomposition. Its singular values are 4 and 2.",
                "The first outer product 4uuᵀ has both rows [2, 2]. The second, 2vvᵀ, has rows [1, −1] and [−1, 1]. Adding them recovers X.",
                "Keeping just the first term gives a squared error of 1 + 1 + 1 + 1 = 4. This equals the omitted singular value squared. The total squared energy is 16 + 4 = 20.",
                "The retained fraction is 80%. Storing two vectors of length two and one singular value requires five numbers, one more than storing the original matrix. A smaller rank is not automatically a smaller file.",
            ],
            "For large rectangular matrices a compact representation can save memory. Count both sets of vectors and the singular values. Include any mean vector or other preprocessing information needed for reconstruction.",
        ),
        experiment(
            "Compare reconstruction quality with storage",
            "A 100 × 50 matrix has nonzero singular values [10, 6, 3, 1]. Compare the retained energy and the number of stored scalars at each rank.",
            """values = [10, 6, 3, 1]
total = sum(s*s for s in values)
for k in range(1, 5):
    missed = sum(s*s for s in values[k:])
    fraction = 1 - missed / total
    entries = k * (100 + 50 + 1)
    print(k, f"{fraction:.2%}", missed, entries, sep=" | ")""",
            ("Rank", "Retained", "Error²", "Scalars"),
            [(1, "68.49%", 46, 151), (2, "93.15%", 10, 302),
             (3, "99.32%", 1, 453), (4, "100.00%", 0, 604)],
            "Rank three reaches 99% and uses 453 of the 5,000 original scalar slots. The difference between ranks three and four is just one unit of squared error here. A visually important or rare signal could still be concentrated in that last component.",
            "Replace the singular values with [5, 5, 5, 5]. Find the first rank reaching 90%. Compare storage when the original matrix is only 4 × 4.",
        ),
        problem(
            "Choose a rank under two constraints",
            "A 40 × 20 matrix has singular values 8, 4, 2 and 2, with all others zero. The budget is 150 scalars. Can you keep at least 95% of the squared energy? Find the smallest budget that meets the target under the storage rule above.",
            "Each term uses 40 + 20 + 1 scalars. Compute the squared energy of the first two terms, then of the first three.",
            "Total energy is 64 + 16 + 4 + 4 = 88. The budget permits two terms, which use 122 scalars and keep 80/88 ≈ 90.91%. This misses the target.",
            "Three terms keep 84/88 ≈ 95.45% and require 183 scalars. That is the smallest budget for the stated representation. The two equal final singular values make the choice of the third direction nonunique. The reconstruction error is the same for either choice.",
        ),
    ),
    "mixtures": session(
        "Compute soft assignments in a Gaussian mixture and follow an expectation–maximization update from responsibilities to new parameters.",
        explain(
            "A point can belong partly to several components",
            "A Gaussian mixture generates an observation by choosing a component with probability πₖ and then drawing a value from that component’s Gaussian distribution. The density at x is the weighted sum of the component densities. A density can exceed one. Probabilities come from integrating density over a region.",
            "Given an observation, each component’s responsibility is its weighted density divided by the sum of all weighted densities. The responsibilities sum to one. A small component can dominate at a point where its density is much larger than the others. A narrow component can have a high peak because its probability mass occupies a small region.",
            "Expectation–maximization alternates between computing responsibilities under current parameters and refitting parameters using those weights. The component’s effective count is the sum of its responsibilities. Divide by the total number of observations for its new mixing weight. Use the weighted average for its new mean. A variance update uses weighted squared deviations from that new mean.",
        ),
        worked(
            "Update two overlapping groups",
            "Three observations are 0, 2 and 6. The first component has responsibilities 0.9, 0.6 and 0.1. The remaining mass belongs to the second component.",
            [
                "The effective counts are 1.6 and 1.4. Dividing by three gives mixing weights about 0.533 and 0.467. They still sum to one.",
                "The first weighted sum is 0 × 0.9 + 2 × 0.6 + 6 × 0.1 = 1.8. The new mean is 1.8/1.6 = 1.125.",
                "The second weighted sum is 0 × 0.1 + 2 × 0.4 + 6 × 0.9 = 6.2. The new mean is 6.2/1.4 ≈ 4.429.",
                "The mixture mean is (1.8 + 6.2)/3 = 8/3, which agrees with the raw data mean. Each observation contributed its full mass across the two components.",
            ],
            "The next round must recompute responsibilities using the new parameters. Different starting values can lead to different solutions. Very narrow components can concentrate around single observations, so monitor variance and use appropriate regularization.",
        ),
        experiment(
            "When does the smaller component dominate?",
            "Use Gaussian means 0 and 2, both with standard deviation one. The second component has prior weight 0.2. Compare its responsibility at five positions.",
            """from math import exp
for x in [0, 1, 2, 3, 4]:
    a = 0.8 * exp(-x*x/2)
    b = 0.2 * exp(-(x-2)**2/2)
    r = b / (a + b)
    print(x, f"{1-r:.3f}", f"{r:.3f}", sep=" | ")""",
            ("x", "Component 1", "Component 2"),
            [(0, "0.967", "0.033"), (1, "0.800", "0.200"), (2, "0.351", "0.649"),
             (3, "0.068", "0.932"), (4, "0.010", "0.990")],
            "The common Gaussian normalization factor cancels because both standard deviations are one. At x = 1 the two densities are equal and the responsibilities equal the prior weights. At x = 2 the second density is sufficiently larger to overcome its smaller prior.",
            "Set both weights to 0.5. Locate the new tie and compare the responsibilities at 0 and 2. Then give the second component standard deviation two and include its additional 1/2 normalization factor.",
        ),
        problem(
            "Locate the soft decision boundary",
            "For the two equal-width Gaussians in the experiment, find x where the posterior responsibilities are equal. What happens if the second prior falls to 0.1 and the first rises to 0.9?",
            "Take the natural log of the ratio of the two weighted densities. Equal responsibilities mean zero log ratio.",
            "For component two relative to one the log ratio is ln(0.2/0.8) + [x² − (x − 2)²]/2 = −ln(4) + 2x − 2. The tie occurs at x = 1 + ln(4)/2 ≈ 1.693.",
            "With weights 0.9 and 0.1 the log prior ratio becomes −ln(9). The tie moves to 1 + ln(9)/2 ≈ 2.099. A less common component needs stronger density evidence before its responsibility exceeds one half.",
        ),
    ),
}
