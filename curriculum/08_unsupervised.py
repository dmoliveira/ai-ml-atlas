from curriculum import L

title = "Unsupervised learning"
summary = "Discover structure, compress measurements and question a cluster map."
libraries = ["scikit-learn", "SciPy", "NumPy", "Matplotlib"]
requires = [2, 3, 6]
reading = [
    ["scikit-learn · Clustering", "https://scikit-learn.org/stable/modules/clustering.html"],
    ["scikit-learn · Matrix decomposition", "https://scikit-learn.org/stable/modules/decomposition.html"],
    ["Distill · How to use t-SNE effectively", "https://distill.pub/2016/misread-tsne/"],
]
project = "Map the shapes of digits"
brief = "Compress a set of handwritten digits without labels, find clusters and test whether visual similarity corresponds to the digit identity."
milestones = [
    "Fit principal components without labels. Reconstruct examples with different numbers of components and quantify pixel error.",
    "Fit k-means in the reduced space with three seeds. Compare inertia and agreement after revealing held-out labels.",
    "Inspect two confusing groups, label a sample by hand and explain why a cluster number is not a class name."
]
lessons = [
    L("k-means", "Alternate assignments and means",
      "When labels are unavailable, you can still look for repeated patterns. K means represents each group with a centroid. It alternates between assigning each point to its closest centroid and moving each centroid to the mean of its assigned points.",
      "Both steps minimize the same sum of squared distances with the other quantity fixed. That sum cannot increase under exact updates. Different starts can yield different local solutions. Large coordinates dominate unless you choose scales deliberately.",
      "inertia = Σᵢ ‖xᵢ − μassigned(i)‖²",
      "For points [1, 3, 8, 10] and initial centers [1, 10], the left pair selects 1 and the right pair selects 10. Updating gives [2, 9]. All four points now lie one unit from their center, so inertia is 4.",
      """from statistics import mean
x, centers = [1, 3, 8, 10], [1, 10]
for _ in range(3):
    groups = [[] for c in centers]
    for v in x:
        i = min(range(len(centers)), key=lambda j: abs(v-centers[j]))
        groups[i].append(v)
    centers = [mean(g) if g else c for g,c in zip(groups,centers)]
    print(groups, centers)""",
      "Add a point at 30 and repeat from several starting pairs. Compute inertia for each final solution. Explain the rule for empty clusters.",
      ("Why can training inertia alone fail to choose k?", "Additional centers can reduce inertia even for noise", "Inertia always grows with k", "Every cluster needs a known label", "The optimal objective cannot worsen when extra centers are available. With one center per point it can reach zero."),
      [(f"A cluster contains {x}, {x+3} and {x+6}. What is its new one-dimensional center?", x+3, f"The mean is ({x} + {x+3} + {x+6}) / 3.") for x in (1,4,9,20)]),

    L("density", "Find clusters by density",
      "A curved trail of samples can form one natural group even when its ends are far apart. DBSCAN connects dense neighborhoods and leaves some points unassigned as noise. It asks for a radius and a minimum neighborhood count.",
      "In the convention used here and in scikit-learn, a point counts itself. A core point has enough neighbors inside the radius. A nearby non-core point may be a border point. Only core points extend the chain. A single global scale may miss sparse groups.",
      "core(x) when count of points within ε of x ≥ min_samples",
      "For [0, 1, 2, 8], radius 1 and minimum 3, the neighborhood of 1 contains 0, 1 and 2. It is core. The points 0 and 2 are borders and 8 is noise.",
      """x, radius, minimum = [0, 1, 2, 8], 1, 3
neighbors = {v: [u for u in x if abs(u-v) <= radius] for v in x}
core = {v for v in x if len(neighbors[v]) >= minimum}
for v, near in neighbors.items():
    print(v, 'core' if v in core else 'border' if core.intersection(near) else 'noise')""",
      "Add 7 and 9. Vary the radius until the two groups become connected. Identify which points first become cores.",
      ("A non-core point touches a core point. How is it classified?", "Border", "Always noise", "A new core by association", "Being reachable attaches it to the group without granting it enough neighbors to extend that group."),
      [(f"At radius {r}, how many points from the integers −5 through 5 lie within that distance of 0, counting 0?", 2*r+1, f"Count the center, {r} negative positions and {r} positive positions.") for r in (1,2,3,4)]),

    L("silhouette", "Validate a cluster story",
      "A colorful cluster plot can be persuasive even when the groups are fragile. A silhouette value compares how close a point is to its own group with how close it is to the nearest other group on average.",
      "Let a be the mean distance to other points in the same group and b the smallest mean distance to another group. Positive values favor the assignment. This geometry tends to reward compact groups. Compare several seeds and resampled datasets as well.",
      "s = (b − a) / max(a, b)",
      "For a = 2 and b = 8, the silhouette is 6/8 = 0.75. Reversing those averages gives −0.75. Singleton clusters need a convention. Here they get a value of zero.",
      """from statistics import mean
other_members, nearby_group = [1, 3], [7, 9]
a, b = mean(other_members), mean(nearby_group)
print("Silhouette:", (b-a)/max(a,b) if max(a,b) else 0)""",
      "Construct two distance lists giving a negative score. Think of a long curved group for which this average-distance test might be misleading.",
      ("What does a negative silhouette suggest?", "Another group is closer on average", "The plotted labels are certainly correct", "There are no other groups", "Negative means b is less than a. It is a reason to inspect an assignment in the chosen metric."),
      [(f"Mean within-group distance a = {a} and nearest other-group mean b = {b}. Compute the silhouette.", (b-a)/max(a,b), f"Divide the difference {b-a} by the larger distance {max(a,b)}.") for a,b in ((1,4),(6,3),(5,5),(2,10))]),

    L("principal-components", "Find a principal direction",
      "A cloud of points can stretch mostly along one tilted axis. Principal component analysis finds orthogonal directions of decreasing variance after centering. Projecting onto the leading directions gives a smaller representation that preserves much of that variation.",
      "For a unit direction, take the dot product with a centered observation to get its coordinate. Multiplying this coordinate by the direction reconstructs its projection. Centering and scaling serve different purposes. A large variance feature can dominate a covariance based fit.",
      "score = (x − μ) · u     •     reconstruction = μ + score × u",
      "The centered point (3, 1) projected onto u = (1, 1)/√2 has score 4/√2. Multiplying by u gives (2, 2). The residual (1, −1) is perpendicular to u.",
      """from math import sqrt
x, u = [3, 1], [1/sqrt(2)]*2
score = sum(a*b for a,b in zip(x,u))
projection = [score*b for b in u]
print("Score:", round(score, 3))
print("Reconstruction:", [round(v, 3) for v in projection])""",
      "Negate both components of u and compare scores and reconstructions. Explain why two correct PCA implementations may print opposite signs.",
      ("What is optimized by the first principal direction?", "Variance of centered projections onto a unit axis", "Accuracy of a classifier", "Distance between two known classes", "PCA does not use class labels. A low variance direction can still carry important label information."),
      [(f"Project ({a}, {b}) onto the unit horizontal axis through the origin. What is the squared reconstruction error?", b*b, f"The projection is ({a}, 0). Only the vertical residual {b} remains, so square it.") for a,b in ((2,3),(5,-4),(8,1),(1,0))]),

    L("svd", "Low-rank reconstruction",
      "The singular value decomposition expresses a matrix as a sum of simple rank one patterns. Keeping the strongest patterns can compress an image or a data table. The singular values tell you how much squared signal energy each pattern contributes.",
      "Order the singular values from largest to smallest. Dropping the tail gives a best fixed-rank approximation under squared entrywise error. For a centered data matrix, right singular vectors give principal directions. The largest singular values can still describe nuisance variation.",
      "X = UΣVᵀ     •     squared rank-k error = sum of σⱼ² for j > k",
      "A matrix has singular values 5, 3 and 1. Rank one keeps 25 of 35 energy units. Rank two keeps 34. Its squared reconstruction error is just 1.",
      """singular = [5, 3, 1]
energy = sum(v*v for v in singular)
for k in range(1,4):
    error = sum(v*v for v in singular[k:])
    print(k, "retained", round(1-error/energy, 3), "error", error)""",
      "Find the smallest rank retaining at least 95% of the energy. Repeat with [5, 5, 5] and explain when compression is less attractive.",
      ("What happens to best achievable reconstruction error as rank increases?", "It cannot increase", "It must double", "It always becomes zero after one step", "The old approximation is still allowed at the larger rank budget. Each newly retained nonzero singular value removes a nonnegative squared term."),
      [(f"Singular values are [10, {a}, {b}]. What is the squared error after keeping just the first component?", a*a+b*b, f"The omitted singular values contribute {a}² + {b}².") for a,b in ((4,3),(5,1),(3,2),(7,0))]),

    L("mixtures", "Soft assignments with mixtures",
      "A recording can sit near the boundary between two operating modes. Instead of committing immediately to one cluster, a mixture model gives each component some responsibility. The numbers combine how common each component is with how well it explains the observation.",
      "Expectation maximization alternates two steps. Compute posterior responsibilities using the current mixture, then refit component parameters with those weights. A Gaussian component needs a valid covariance. Covariance regularization helps avoid collapse around one sample.",
      "rₖ(x) = πₖ p(x | k) / Σⱼ πⱼ p(x | j)",
      "Suppose components have prior weights 0.8 and 0.2 and likelihoods 0.1 and 0.6. The unnormalized masses are 0.08 and 0.12. Dividing by 0.20 gives responsibilities 0.4 and 0.6.",
      """priors, likelihoods = [0.8, 0.2], [0.1, 0.6]
mass = [p*l for p,l in zip(priors,likelihoods)]
print([round(v/sum(mass), 3) for v in mass])""",
      "Find priors that produce equal responsibilities with these likelihoods. Multiply both likelihoods by the same factor and compare.",
      ("Why normalize the component masses?", "To make responsibilities for this observation sum to one", "To force every cluster to the same size", "To remove the effect of priors", "All components compete to explain the same observation. Dividing by total mass preserves their relative support."),
      [(f"Two components have unnormalized masses {a} and {b}. What is the first responsibility as a fraction in decimal form?", a/(a+b), f"Divide {a} by the total {a+b}.") for a,b in ((2,6),(5,5),(9,1),(3,2))])
]
