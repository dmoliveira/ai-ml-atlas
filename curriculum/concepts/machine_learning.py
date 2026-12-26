"""Classical machine learning definitions, diagnostic examples and related lessons."""
from . import topic

REGRESSION = {
    "residuals": topic(
        "Regression residual", "residual plots fitted values prediction errors heteroscedasticity",
        "A residual is an observed value minus its fitted value. Its sign tells you whether a regression line falls above or below an observation.",
        "The residuals average zero. At low and high loads the model underestimates power, while at medium loads it overestimates. The team sees no pattern in the average.",
        "Plot signed residuals against load.", "Replace every residual with its absolute value before looking for curvature.",
        "For loads 1, 2 and 3, residuals of +2, −4 and +2 cancel exactly. The U shape still suggests the line misses a systematic relationship. Test a curved alternative on held-out loads.",
        "polynomials"),
    "least-squares": topic(
        "Ordinary least squares", "OLS slope linear regression intercept normal equations",
        "Ordinary least squares fits coefficients by minimizing the sum of squared residuals. An intercept lets a line meet the data away from the origin.",
        "Every observed load is 5 and the mean power is 20. A colleague declares the fitted slope must be 4 even when the model includes a free intercept.",
        "Collect observations at another load.", "Repeat the measurement at load 5 until the slope is identified.",
        "The data constrain 5 × slope + intercept to equal 20. The pairs (4, 0) and (0, 20) fit equally well. Repeated readings can refine the mean at 5 but leave the missing variation in load unresolved.",
        "spread"),
    "loss-functions": topic(
        "Regression loss", "MSE MAE Huber mean median squared absolute errors",
        "A regression loss scores the cost of a prediction error. With a constant forecast, squared loss favors the mean and absolute loss favors a median.",
        "An engineer uses the mean of 1, 1 and 10 to minimize the absolute number of spare parts missing or left over.",
        "Compare the mean with a median using absolute loss.", "Square the large error to better approximate absolute cost.",
        "The mean 4 gives absolute errors 3, 3 and 6, totaling 12. The median 1 gives 0, 0 and 9, totaling 9. A different cost for shortages and surplus would call for a different decision rule.",
        "thresholds"),
    "polynomials": topic(
        "Polynomial regression", "overfitting nonlinear features extrapolation bias variance",
        "Polynomial regression fits a linear combination of powers of the input. Extra powers can capture curvature or amplify errors outside the training range.",
        "Two curves, x and x³, fit the observations at −1, 0 and 1 perfectly. Their author expects them to agree at 2 as well.",
        "Check performance outside the observed range separately.", "Report zero training error as proof they extrapolate equally.",
        "At 2 the two predictions are 2 and 8. Inside the range they can also differ between observed points. If future inputs exceed 1, build an evaluation that probes that range and question the assumed shape.",
        "honest-splits"),
    "regularization": topic(
        "L2 regularization", "ridge shrinkage penalty weight decay lambda",
        "L2 regularization adds a penalty proportional to squared coefficient size. Feature units affect the price of each fitted effect.",
        "A ridge model uses distance in meters. A teammate switches to kilometers and keeps the same penalty without changing the scaling procedure.",
        "Standardize from training data and retune the penalty.", "Assume the penalty stays the same because both units measure distance.",
        "One kilometer equals 1,000 meters. An equivalent unscaled slope in kilometers is 1,000 times larger, so its squared penalty is a million times larger. A unit conversion can change the fitted model.",
        "scaling"),
    "logistic": topic(
        "Logistic regression", "sigmoid log odds logit odds ratio binary probability",
        "Logistic regression models the log odds of a binary outcome as a linear score. A sigmoid converts that score into a probability.",
        "A coefficient of ln(2) doubles the odds per unit. A report says a starting probability of 0.6 therefore becomes 1.2.",
        "Double the odds and convert back to probability.", "Clip the doubled probability at 1.",
        "At 0.6 the odds are 0.6/0.4 = 1.5. Twice that is 3. Converting back gives 3/(1 + 3) = 0.75, with other inputs fixed. A constant odds ratio gives different probability changes at different starting points.",
        "calibration"),
}

CLASSIFICATION = {
    "neighbors": topic(
        "K-nearest neighbors", "kNN KNN nearest neighbour voting distance ties",
        "K-nearest neighbors (k-NN) predicts from nearby training examples. The choice of distance, neighbor count and vote weighting determines the result.",
        "A team chooses k = 3 to guarantee a unique winner in a classifier that recognizes three materials.",
        "Specify a deterministic tie rule.", "Keep every odd k and leave ties undefined.",
        "A neighborhood with one vote for each material ties three ways. An odd k avoids a tie in a two-class unweighted vote, assuming exactly k votes. For more classes, document how equal counts and equal distances are handled.",
        "macro-micro"),
    "scaling": topic(
        "Feature scaling", "units standard scaler distance normalization euclidean",
        "Feature scaling changes the relative influence of coordinates in distances and penalties. Fit the transformation using training data only.",
        "A point has two possible neighbors with offsets (1, 0) and (0, 2). The first coordinate changes from meters to centimeters and the nearest neighbor flips.",
        "Define comparable feature scales before computing distance.", "Keep raw units and break ties alphabetically.",
        "The original distances were 1 and 2. They become 100 and 2, so there is no tie to break. A useful scale should reflect variation or the cost of differences in each feature.",
        "regularization"),
    "naive-bayes": topic(
        "Naive Bayes", "conditional independence classification smoothing likelihood",
        "Naive Bayes combines a class prior with feature likelihoods under conditional independence. Repeated evidence can make its probabilities overconfident.",
        "Two columns are exact copies of the same alarm. One alarm gives a likelihood ratio of 3. A model reports ninefold evidence after reading both columns.",
        "Remove the duplicate or model their dependence.", "Treat the separate column names as independent observations.",
        "With prior odds 1, one observation gives odds 3 and probability 0.75. Multiplying by the same likelihood ratio twice gives odds 9 and probability 0.9. A copied value supplies no new observation.",
        "conditional-probability"),
    "margin": topic(
        "Support vector machine", "SVM geometric margin hyperplane hinge loss",
        "A support vector machine (SVM) chooses a decision boundary using margins. Geometric distance depends on the score divided by the weight norm.",
        "An engineer multiplies the weights and intercept by 10 and claims the separating hyperplane moved ten times farther from every example.",
        "Divide the new score by the new weight norm.", "Compare only the magnitudes of the raw scores.",
        "For a score of 6 and norm of 3 the distance is 2. After scaling both quantities it is 60/30, still 2. Multiplying by a positive constant preserves signs and the same zero-score boundary.",
        "dot-product"),
    "kernels": topic(
        "RBF kernel", "radial basis function Gaussian similarity gamma bandwidth SVC",
        "The radial basis function (RBF) kernel gives nearby points high similarity. Increasing gamma shortens the effective range of influence.",
        "A modeler raises gamma from 1 to 4 because they expect more distant examples to become influential.",
        "Compare exp(−gamma × distance²) at a fixed distance.", "Treat gamma as a radius measured in feature units.",
        "At distance 1 the similarity drops from about 0.368 to 0.018. The radius where similarity reaches exp(−1) falls from 1 to 0.5. Rescaling features changes the meaning of gamma too.",
        "scaling"),
    "macro-micro": topic(
        "Macro and micro averaging", "macro F1 micro F1 class imbalance multiclass recall",
        "Macro averaging weights each class equally. Micro averaging pools the underlying counts before computing a metric, giving common classes more influence.",
        "A classifier identifies all 99 examples of class A and misses the one example of B. A dashboard labels its 99% accuracy as average class recall.",
        "Report macro recall and each class count.", "Round accuracy to a whole percentage.",
        "The two recalls are 1 and 0, so macro recall is 0.5. Micro recall is 99/100 for this single-label task. With one example of B, its observed recall is also highly uncertain.",
        "slice-audit"),
}

ENSEMBLES = {
    "tree-splits": topic(
        "Gini impurity", "classification tree CART split gain weighted children",
        "Gini impurity measures class mixing in a tree node. Score a candidate split by weighting each child’s impurity by its share of the samples.",
        "A split leaves 90 examples with impurity 0.5 and 10 in a pure node. A reviewer reports post-split impurity of 0.25.",
        "Weight the two impurities by 0.9 and 0.1.", "Give both nodes equal weight because there are two branches.",
        "For equally weighted examples, the overall child score is 0.9 × 0.5 + 0.1 × 0 = 0.45. Treating the small pure branch as half of the dataset overstates the improvement.",
        "macro-micro"),
    "tree-depth": topic(
        "Decision tree depth", "pruning overfitting max depth leaves regularization",
        "Tree depth counts the longest sequence of splits from root to leaf. Restricting depth limits how finely a tree can partition its training data.",
        "A binary tree has maximum depth 3. A student reserves space for exactly eight leaf predictions and assumes all slots must be filled.",
        "Treat eight as an upper bound and count actual leaves.", "Assume every branch stops after exactly three tests.",
        "A root with a pure left leaf and a right subtree of depth 2 can have at most five leaves. A depth limit permits early stopping. Minimum leaf size or lack of useful splits may stop branches sooner.",
        "regularization"),
    "forests": topic(
        "Random forest", "bagging bootstrap out of bag OOB feature subsampling",
        "A random forest combines predictions from many randomized trees. Bootstrap draws can repeat training rows while leaving others out of an individual tree.",
        "A bootstrap sample draws 100 times from 100 records. An analyst assumes each record appeared once, leaving no out-of-bag observations.",
        "Count unique row IDs after sampling with replacement.", "Remove duplicate draws and refill until every ID appears.",
        "A given record is omitted with probability (99/100)¹⁰⁰, about 0.366. The expected number of distinct records is about 63.4. Enforcing exactly one copy per row would turn the draw into a permutation.",
        "permutation"),
    "boosting": topic(
        "Gradient boosting", "shrinkage learning rate GBDT negative gradient residuals",
        "Gradient boosting adds weak learners in sequence to reduce a loss. For half squared error, the next learner targets the current residuals.",
        "A target is 10 and the current prediction is 6. A tree fits the residual exactly. With a learning rate of 0.25 the next tree is also trained on the original residual of 4.",
        "Recompute the residual after the shrunken update.", "Reuse the target residual until the learning rate changes.",
        "The ensemble prediction becomes 6 + 0.25 × 4 = 7. The next target is 10 − 7 = 3. A learner that keeps chasing 4 can overshoot even though the individual tree fits looked perfect.",
        "residuals"),
    "xgb-leaves": topic(
        "XGBoost leaf weight", "XGBoost gbtree gradient Hessian lambda learning rate",
        "An XGBoost tree leaf uses summed gradients and Hessians to compute a correction. An L2 penalty shrinks that correction before the learning rate is applied.",
        "For gradient sum −6, Hessian sum 2 and lambda 1, a developer adds 2 to the prediction even though the learning rate is 0.1.",
        "Apply the learning rate to the leaf weight.", "Multiply the regularization strength by the learning rate instead.",
        "With no L1 penalty or step limit, the optimal weight is −(−6)/(2 + 1) = 2. At a rate of 0.1 the contribution is 0.2 in score space. Changing lambda would change the weight itself.",
        "gradient-descent"),
    "permutation": topic(
        "Permutation importance", "feature importance correlated predictors interpretability",
        "Permutation importance measures how a fitted model’s score changes after one feature is shuffled. Correlated substitutes can mask a feature’s usefulness.",
        "Two sensors report the same quantity. Shuffling one barely changes validation error. A team decides it can remove both sensors.",
        "Check the pair together and retrain without them.", "Add the two small individual importance scores.",
        "If one column can stand in for the other, removing both changes the information available. A joint shuffle using the same permutation preserves the pair’s internal relationship. Retraining addresses whether a new model can adapt.",
        "causal"),
}

UNSUPERVISED = {
    "k-means": topic(
        "K-means clustering", "centroid kmeans inertia initialization local optimum",
        "K-means alternates assigning points to their nearest centers and replacing each center with a mean. It minimizes within-cluster squared distances locally.",
        "A clustering run with four centers has lower training inertia than a run with two. The analyst declares there must be four natural groups.",
        "Check stability and usefulness across several values of k.", "Choose the largest k that fits in memory.",
        "An extra center can duplicate an existing center without raising the best achievable loss. With one center per distinct point, inertia can even reach zero. Low training loss alone cannot select a meaningful number of groups.",
        "silhouette"),
    "density": topic(
        "DBSCAN", "density clustering eps epsilon min samples core point outlier",
        "DBSCAN connects dense neighborhoods to form clusters. A point can join as a border point even when it lacks enough neighbors to be a core point.",
        "With a minimum count of four including the point itself, a point has only two nearby neighbors. A teammate labels it noise immediately.",
        "Check whether either neighbor is a core point.", "Promote the point to a core if both neighbors are close enough.",
        "Three points in the neighborhood fall short of four. A neighboring core can still pull this point into its cluster. A border point does not extend the cluster the way another core would.",
        "neighbors"),
    "silhouette": topic(
        "Silhouette coefficient", "cluster validation cohesion separation silhouette score",
        "The silhouette coefficient compares a point’s average distance to its own cluster with its lowest average distance to another cluster.",
        "A point has mean distance 3 within its cluster. Another cluster contains a point at distance 1 but has mean distance 6. These are the only two clusters. The student reports a negative silhouette.",
        "Use 6 as the other-cluster distance.", "Use the nearest individual neighbor at distance 1.",
        "The score is (6 − 3)/max(6, 3) = 0.5. The isolated close neighbor may deserve investigation, but the coefficient compares average distances to whole groups.",
        "density"),
    "principal-components": topic(
        "Principal component analysis", "PCA eigenvector dimension reduction explained variance",
        "Principal component analysis (PCA) finds orthogonal directions of high variance in centered data. A high-variance direction need not separate classes.",
        "One coordinate is a large random offset. The other equals +1 for one label and −1 for the other. A team keeps only the dominant principal component to preserve prediction quality.",
        "Validate the reduced features against the label task.", "Accept the projection if explained variance exceeds 99%.",
        "With uncorrelated coordinates of variance 400 and 1, the first component explains 400/401 of total variance. If the offset is independent of the label, the discarded coordinate contains all the predictive signal.",
        "svd"),
    "svd": topic(
        "Singular value decomposition", "SVD matrix rank compression Frobenius norm energy",
        "Singular value decomposition (SVD) expresses a matrix using orthogonal directions and their strengths. Squared singular values determine retained squared energy.",
        "A matrix has singular values 4 and 3. A report says the best rank-one approximation retains 4/7 of its squared Frobenius norm.",
        "Use squared singular values in the ratio.", "Average the singular values before dividing by the largest.",
        "The total squared norm is 4² + 3² = 25. Retaining the leading term keeps 16/25 = 64%. The residual has squared norm 9 and norm 3. Naming the quantity prevents confusing the norm with its square.",
        "matrix-maps"),
    "mixtures": topic(
        "Gaussian mixture model", "GMM soft clustering responsibilities expectation maximization",
        "A Gaussian mixture model represents a density as a weighted sum of Gaussian components. Responsibilities are the posterior probabilities of component membership.",
        "Two components have equal density at an observation. An analyst assigns it 50% membership in each, ignoring mixture weights of 0.8 and 0.2.",
        "Multiply each density by its component weight and normalize.", "Use the closer component mean to break the tie.",
        "The equal nonzero densities cancel during normalization. The responsibilities are 0.8 and 0.2. Distance alone also misses how a component’s covariance changes the density.",
        "conditional-probability"),
}
