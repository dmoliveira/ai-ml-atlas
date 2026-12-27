from . import workshop


WORKSHOPS = {
    "k-means": workshop(
        "scikit-learn", "Compare three initializations on an uneven sample",
        (
            "Nine measurements form three groups along a line. The first has four observations near one, the second has three near eleven and the third has two near twenty. You have room for only two representative values.",
            "Run KMeans once for each pair of starting centers. Passing an explicit array as init and setting n_init=1 lets you see the outcome of that particular start. With multiple restarts the estimator normally retains the fit with the lowest inertia.",
            "Measure the final sum of squared distances to each point’s assigned center. Count the observations in the cluster whose center is farther to the right. Sorting by center lets you compare groups even if the software swaps their numeric labels.",
        ),
        ("Starting centers", "Final inertia", "Right cluster size"),
        [("0 and 1", 115.8, 5), ("0 and 21", 115.8, 5), ("12 and 21", 162.2143, 2)],
        (
            "An engineer needs the two largest readings in a group by themselves. Which initialization produces that group? How much extra inertia does it cost?",
            "The right cluster must contain exactly two points. Compare the inertia of that solution with the lowest value in the table.",
            "12 and 21",
            "Starting at 12 and 21 puts the boundary at 16.5. The first seven observations stay together, with mean 39/7. The two highest readings have mean 20.5. The new boundary is near 13, still inside the gap between 12 and 20.",
            "The other two starts both converge to centers 1.5 and 14.8. Combining the two smaller groups costs less in squared distances. Isolating the two highest readings instead raises the inertia by 162.2143 − 115.8 ≈ 46.41. The engineering requirement favors a different partition from the objective.",
        ),
        (
            "Fit three centers starting at 0, 11 and 21. How much squared error remains? What would the extra representative cost?",
            "The centers become 1.5, 11 and 20.5. The three within-group sums of squares are 5, 2 and 0.5, for inertia 7.5. You now need three stored values and three possible assignments. Whether the improvement is worthwhile depends on the application.",
        ),
        """import numpy as np
from sklearn.cluster import KMeans

x = np.array([0, 1, 2, 3, 10, 11, 12, 20, 21], dtype=float).reshape(-1, 1)
rows = []
for a, b in [(0, 1), (0, 21), (12, 21)]:
    centers = np.array([[a], [b]], dtype=float)
    fit = KMeans(n_clusters=2, init=centers, n_init=1).fit(x)
    right = fit.cluster_centers_[:, 0].argmax()
    rows.append((f"{a} and {b}", fit.inertia_, np.count_nonzero(fit.labels_ == right)))""",
    ),
    "density": workshop(
        "scikit-learn", "Distinguish absorbing a border point from joining two clusters",
        (
            "Sensors occupy positions 0, 1, 2, 6, 7, 8 and 11 along a cable. Position 11 is isolated at short range. The two groups on either side of the gap contain three points each.",
            "Fit DBSCAN with min_samples=3, counting the observation itself. A point with at least three observations within the radius ε is a core point. A neighbor of a core point can join its cluster even with too few neighbors to become a core point.",
            "Count the unique nonnegative cluster labels and the number of observations labeled −1. The latter are noise under the chosen radius. Use core_sample_indices_ to check which observations can extend a chain.",
        ),
        ("Radius", "Clusters", "Noise points"),
        [("ε = 1.1", 2, 1), ("ε = 3", 2, 0), ("ε = 4", 1, 0)],
        (
            "Which radius assigns every sensor to a cluster while preserving the gap between the two groups?",
            "The distance from eight to eleven is three. The distance from two to six is four.",
            "ε = 3",
            "Position eight has neighbors at six, seven and eleven in addition to itself. Eleven joins at radius three as a border point. The distance from eleven to seven is four, so eleven has only two observations in its own neighborhood.",
            "The gap remains until the radius reaches four. Then two and six lie within range of each other and are both core points. A chain of core points joins the groups into a single cluster.",
        ),
        (
            "Keep the radius at three and require four observations per neighborhood. Which positions become noise?",
            "The first group supplies only three observations and has no core point. Positions zero, one and two become noise. Eight still has four observations in its neighborhood, so six, seven, eight and eleven form one cluster.",
        ),
        """import numpy as np
from sklearn.cluster import DBSCAN

x = np.array([0, 1, 2, 6, 7, 8, 11]).reshape(-1, 1)
rows = []
for radius in (1.1, 3, 4):
    fit = DBSCAN(eps=radius, min_samples=3).fit(x)
    labels = fit.labels_
    clusters = len(set(labels) - {-1})
    rows.append((f"ε = {radius}", clusters, np.count_nonzero(labels == -1)))""",
    ),
    "silhouette": workshop(
        "scikit-learn", "Check the weakest assignment behind an average silhouette",
        (
            "A team wants to divide eight request durations into short and long groups. A candidate boundary after four milliseconds looks plausible. You can compare it with boundaries after two and seven using the same eight observations.",
            "For each duration compute the mean distance a to its own group, excluding itself, and the mean distance b to the other group. A negative silhouette means the observation is closer on average to the other group.",
            "The silhouette_samples function returns a score for each observation. Compare its average, which summarizes the partition, with the smallest score, which identifies the assignment most in need of inspection.",
        ),
        ("Upper bound for short", "Mean silhouette", "Lowest silhouette"),
        [("2 ms", 0.5968, -0.3333), ("4 ms", 0.6949, 0.3333), ("7 ms", 0.5041, -0.619)],
        (
            "Which boundary gives the strongest worst-case assignment among the three candidates?",
            "For the four-millisecond observation, compare the mean distance to 0, 1, 2 with the mean distance to 7, 8, 9, 10.",
            "4 ms",
            "With the boundary after four, the observation at four has a = 3 and b = 4.5. Its score is (4.5 − 3)/4.5 = 1/3. All the other scores in this partition are higher.",
            "For a boundary after two, four belongs to the long group. Its mean distance to 7, 8, 9, 10 is 4.5 and its distance to the short group averages three. Its score falls to −1/3 even though the overall mean stays positive. Inspect the per-observation scores before treating an average as evidence that every assignment is convincing.",
        ),
        (
            "Isolate the ten-millisecond observation by placing the boundary at nine. What value does scikit-learn assign the singleton?",
            "The singleton’s silhouette is zero by convention. There is no second observation in its group from which to estimate its within-group distance. The zero enters the average along with the seven other scores.",
        ),
        """import numpy as np
from sklearn.metrics import silhouette_samples

durations = np.array([0, 1, 2, 4, 7, 8, 9, 10])
rows = []
for boundary in (2, 4, 7):
    labels = durations > boundary
    scores = silhouette_samples(durations[:, None], labels)
    rows.append((f"{boundary} ms", scores.mean(), scores.min()))""",
    ),
    "principal-components": workshop(
        "scikit-learn", "Budget components by checking reconstruction error",
        (
            "Six sensor states lie on three perpendicular axes. Two readings reach ±3 on the first axis, two reach ±2 on the second and two reach ±1 on the third. The mean is zero and the axes are uncorrelated.",
            "Fit PCA with one, two or three components. With these data the directions appear in decreasing order of variance. The fractions of total variance along the three axes are 9/14, 4/14 and 1/14.",
            "Use transform to encode each state and inverse_transform to recover its three readings. Report the fraction of variance retained and the root mean squared error over all 18 original entries. The second quantity has the same units as a reading.",
        ),
        ("Representation", "Variance retained", "Reconstruction RMSE"),
        [("1 component", 0.6429, 0.7454), ("2 components", 0.9286, 0.3333), ("3 components", 1, 0)],
        (
            "Which is the smallest representation that keeps at least 90% of the variance and has RMSE below 0.4?",
            "After two components only the readings of +1 and −1 are lost. Divide their squared errors by 18 before taking the square root.",
            "2 components",
            "The retained fraction is (9 + 4)/14 ≈ 0.9286. The discarded axis contributes two units of squared error, so the root mean squared error is √(2/18) = 1/3. Both targets are met.",
            "With one component the discarded readings contribute 2 × (2² + 1²) = 10 units of squared error. Three components preserve every reading, but the extra coordinate is unnecessary for the stated tolerances.",
        ),
        (
            "Multiply the third axis by four before fitting. Which direction will a one-component model preserve?",
            "The three squared amplitudes are now 9, 4 and 16. The third axis has the largest variance and accounts for 16/29 of the total. The first component follows that axis, up to sign. When scales represent different units, decide which errors should carry more weight before fitting.",
        ),
        """import numpy as np
from sklearn.decomposition import PCA

axes = np.diag([3, 2, 1])
x = np.vstack([axes, -axes])
rows = []
for k in (1, 2, 3):
    pca = PCA(n_components=k, svd_solver="full").fit(x)
    recovered = pca.inverse_transform(pca.transform(x))
    retained = pca.explained_variance_ratio_.sum()
    rmse = np.sqrt(np.mean((x - recovered) ** 2))
    rows.append((f"{k} component" + ("s" if k > 1 else ""), retained, rmse))""",
    ),
    "svd": workshop(
        "NumPy", "Compress a test image with a limited number of factors",
        (
            "An eight-by-eight grayscale test image has three disjoint bright squares along its diagonal. Their side lengths are four, two and two pixels. Their intensities are 1, 0.75 and 0.25. All remaining pixels are black.",
            "Each constant square contributes one rank-one direction. Because the squares occupy disjoint rows and columns, their directions are orthogonal. The singular values are side length times intensity, giving 4, 1.5 and 0.5.",
            "Keep the first k columns of U, the first k singular values and the first k rows of Vᵀ. Count the numbers stored in these factors, ignoring metadata. Measure the Frobenius error, the square root of the sum of squared pixel differences.",
        ),
        ("Rank", "Numbers stored", "Frobenius error"),
        [("Rank 1", 17, 1.5811), ("Rank 2", 34, 0.5), ("Rank 3", 51, 0)],
        (
            "Which rank keeps the error at or below 0.6 while storing at most 40 numbers?",
            "Each direction needs eight entries from U, one singular value and eight entries from Vᵀ. The discarded singular values determine the error.",
            "Rank 2",
            "Two directions take 2 × 17 = 34 numbers. Omitting the faintest square leaves four errors of 0.25, with norm √(4 × 0.25²) = 0.5.",
            "One direction misses both smaller squares, giving √(1.5² + 0.5²) ≈ 1.5811. Three directions recover all 64 pixels to numerical precision. They exceed the budget by eleven numbers.",
        ),
        (
            "Raise the faint square’s intensity to 0.5. Can you meet both limits with the same storage layout?",
            "Its singular value rises to 1. The best rank-two approximation now has error one. Rank three is exact but needs 51 numbers. You would need a larger budget, a looser tolerance or a representation tailored to this image.",
        ),
        """import numpy as np

image = np.zeros((8, 8))
image[:4, :4] = 1
image[4:6, 4:6] = 0.75
image[6:, 6:] = 0.25
u, values, vt = np.linalg.svd(image, full_matrices=False)
rows = []
for k in (1, 2, 3):
    approx = (u[:, :k] * values[:k]) @ vt[:k]
    stored = u[:, :k].size + k + vt[:k].size
    rows.append((f"Rank {k}", stored, np.linalg.norm(image - approx)))""",
    ),
    "mixtures": workshop(
        "scikit-learn", "Separate component confidence from overall density",
        (
            "A machine has two operating modes. Six training readings cluster around −2 and +2, with three readings per mode. Fit two Gaussian components and ask whether a new reading resembles either group.",
            "The largest responsibility from predict_proba tells you which component wins the comparison. The responsibilities always sum to one, even far from the training readings. The score_samples method instead gives the natural logarithm of the fitted density at each reading.",
            "Evaluate a point between the modes, a point at the right-hand mode and a point far beyond it. A larger log density indicates a more typical reading in this fitted model. The values depend on the measurement units and the estimated variances.",
        ),
        ("Probe", "Largest responsibility", "Log density"),
        [("Reading 0", 0.5, -11.5231), ("Reading 2", 1, -0.7162), ("Reading 4", 1, -12.2162)],
        (
            "Which reading has a nearly certain component assignment yet falls in a region of very low density?",
            "The component at +2 can be more plausible than the one at −2 even if both assign a tiny density.",
            "Reading 4",
            "At four, the distances to the two fitted means are approximately two and six. The closer mode wins almost every bit of the responsibility, yet the observation is about five standard deviations from that mode.",
            "At zero, the modes have equal weight and equal density, so each receives responsibility 0.5. At two the winning responsibility is also close to one. Its log density exceeds that at four by 11.5, so the fitted density is about 99,000 times as large. A confident assignment alone is a weak test for unusual inputs.",
        ),
        (
            "Move the probe at four to −4. What happens to the winning component, its responsibility and the log density?",
            "The component near −2 wins. The symmetric training data give the same maximum responsibility and log density at −4 and +4, to rounding precision. Identify the components by their fitted means, since the numeric labels can exchange places.",
        ),
        """import numpy as np
from sklearn.mixture import GaussianMixture

x = np.array([-2.5, -2, -1.5, 1.5, 2, 2.5]).reshape(-1, 1)
model = GaussianMixture(n_components=2, means_init=[[-2], [2]], random_state=0)
model.fit(x)
probes = np.array([[0], [2], [4]])
confidence = model.predict_proba(probes).max(axis=1)
density = model.score_samples(probes)
rows = [(f"Reading {x}", p, d) for x, p, d in zip(probes[:, 0], confidence, density)]""",
    ),
}
