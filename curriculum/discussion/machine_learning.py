from . import problem

QUESTIONS = {
    5: problem(
        "Fit linear and polynomial regression models, diagnose residual patterns and use regularization to control unstable coefficients.",
        "residuals",
        "Can zero average error hide a bad power model?",
        "At four increasing processor loads a model predicts 10, 20, 30 and 40 watts. Measurements are 14, 16, 26 and 44 watts. One engineer reports zero mean signed error. Explain what the report leaves out.",
        "Subtract each prediction from the reading. The residuals are 4, −4, −4 and 4 watts. They average to zero, yet every prediction misses by 4 watts. The model falls short at both ends and overshoots in the middle. Plotting residuals against load preserves this pattern.",
        "A colleague wants to increase the intercept by 2 watts. Without fitting anything, decide whether this improves mean squared error.",
        "The residuals become 2, −6, −6 and 2. Their mean squared error rises from 16 to 20 square watts. A constant shift cannot remove this curve. Compare a quadratic term on held-out loads and inspect how it behaves outside the training range.",
    ),
    6: problem(
        "Compare k-nearest neighbors, naive Bayes and support vector machines. Test how feature scales and class imbalance change classification decisions.",
        "scaling",
        "Does the nearest neighbor depend on the ruler?",
        "A query has two features, distance in meters and delay in seconds. Relative to the query, example A differs by (3, 1) and B by (1, 2). They have opposite labels. Which label does an unscaled Euclidean 1-NN classifier choose?",
        "Squared distances are 3² + 1² = 10 for A and 1² + 2² = 5 for B. B wins. These coordinates use different physical units, so the calculation silently gives a meter and a second the same numerical weight. There is no reason this must fit the prediction task.",
        "Store distance in kilometers. Does the predicted label change? Propose a reproducible way to choose a scale.",
        "A now scores 0.003² + 1 = 1.000009 and B scores 0.001² + 4 = 4.000001. A wins. Fit a scaler on training rows only and compare it with a meaningful domain scale on the same validation cases. Standardization makes the calculation invariant to this unit conversion when both training scales are positive.",
    ),
    7: problem(
        "Grow a decision tree, average predictions in a random forest and follow how XGBoost uses gradients and curvature to update a leaf.",
        "xgb-leaves",
        "Why did two leaves get different updates?",
        "For a fixed leaf in a second-order tree model, let its update be −G ÷ (H + λ), with summed gradients G and positive summed curvature H. Leaf A has G = −6 and H = 2. Leaf B has G = −6 and H = 8. Set λ = 1. Which update moves further?",
        "A moves by 6 ÷ 3 = 2 and B by 6 ÷ 9 ≈ 0.667. Both steps are positive because both summed gradients are negative. A larger curvature makes the local quadratic bend more sharply and reduces the minimizing step for the same gradient.",
        "Compare two ways to shrink the updates. Keep λ = 1 and apply learning rate 0.5, or use λ = 4 with learning rate 1. Do both choices give the same model?",
        "The first choice gives A = 1 and B = 1/3. The second gives A = 1 and B = 1/2. Agreement on A hides a difference on B. This comparison holds the tree structure fixed. Changing regularization can also change which splits a training algorithm chooses.",
    ),
    8: problem(
        "Cluster examples without labels and project data with PCA. Compare distance, density and reconstruction error before interpreting the groups.",
        "principal-components",
        "Can 99% retained variance erase the useful feature?",
        "Four centered samples are (−10, −1), (−10, 1), (10, −1) and (10, 1). A pump is faulty exactly when the second coordinate is positive. What happens if you keep just the first principal component?",
        "The coordinates have zero cross-product sum. Their sums of squares are 400 and 4, so the leading axis is horizontal and retains 400 ÷ 404 ≈ 99.01% of the variation. Each projected value now belongs to one healthy and one faulty pump. No rule using only that projection can correctly label more than two of the four.",
        "Standardize both features to unit variance first. Is a one-component projection now guaranteed to preserve the fault signal?",
        "The two standardized axes have equal variance and zero covariance. Every unit direction explains half of the variation. A vertical choice separates the labels and a horizontal choice still loses them. Test the entire pipeline on held-out labels before claiming that a compression is useful for detection.",
    ),
}
