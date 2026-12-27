from . import workshop


WORKSHOPS = {
    "residuals": workshop(
        "scikit-learn", "Find when a constant error band stops working",
        (
            "A server runs at three load levels. Two independent measurements at each level give power readings of 9 and 11 watts at load zero, 10 and 14 at load one, and 10 and 18 at load two. The group means lie on the line 10 + 2x.",
            "Fit a linear model to all six observations. Inspect the residuals separately by load. The signed mean within a group shows whether the line is systematically high or low. The mean absolute residual measures the size of the typical miss.",
            "The measurements are deliberately symmetric. Each pair has a mean exactly on the line, but the spread changes. If the variance of errors depends on the inputs, the pattern is called heteroscedasticity.",
        ),
        ("Load", "Mean residual (W)", "Mean absolute residual (W)"),
        [("Idle", 0, 1), ("Medium", 0, 2), ("High", 0, 4)],
        (
            "Which load level has zero mean residual yet puts both observations outside a band of three watts around the fitted line?",
            "The line predicts 14 watts at the highest load. Compare both observations there with 14.",
            "High",
            "The fitted means are 10, 12 and 14. The three pairs of residuals are (−1, 1), (−2, 2) and (−4, 4). The high-load residuals have magnitude four, so neither fits inside the three-watt band.",
            "The mean residual is zero at every level. Improving the mean prediction alone would not explain this change in spread. A single band would appear to cover four of the six observations while missing both high-load cases.",
        ),
        (
            "Use the largest absolute residual at each load as a separate band. Which observations are covered? What would you need before using the bands as prediction intervals?",
            "The widths on either side of the line are one, two and four watts. They cover all six training readings by construction. Test coverage on independent readings and collect more measurements per load before assigning a probability to each interval.",
        ),
        """import numpy as np
from sklearn.linear_model import LinearRegression

load = np.repeat([0, 1, 2], 2)
power = np.array([9, 11, 10, 14, 10, 18])
model = LinearRegression().fit(load[:, None], power)
residuals = power - model.predict(load[:, None])
rows = []
for level, name in enumerate(["Idle", "Medium", "High"]):
    r = residuals[load == level]
    rows.append((name, r.mean(), np.abs(r).mean()))""",
    ),
    "least-squares": workshop(
        "NumPy", "Diagnose a fit with redundant measurements",
        (
            "A lab records the same distance in two different units. A regression uses both columns. It predicts every training value exactly, but two analysts report different coefficients. Check which quantities the data can identify.",
            "Use distances x = [1, 2, 3, 4] and responses y = 3x. The second sensor reports 2x. Fit without an intercept so that the relationship between the two coefficients is visible.",
            "NumPy’s lstsq returns a least-squares solution and the numerical rank of the feature matrix. The rank counts independent directions in its columns. Compare the rank with the number of columns and check the prediction error directly.",
        ),
        ("Features", "Matrix rank", "Squared error"),
        [("One sensor", 1, 0), ("Duplicate scale", 1, 0), ("Independent reading", 2, 0)],
        (
            "Which two-column design identifies both coefficients uniquely in this example?",
            "Two columns need rank two. Multiplying the first by a constant creates a dependent second column.",
            "Independent reading",
            "The duplicate design predicts (w₁ + 2w₂)x. Any coefficients satisfying w₁ + 2w₂ = 3 fit exactly. The minimum-norm solution returned by lstsq is (0.6, 1.2), and (3, 0) also fits.",
            "In the third design the second column is [2, 4, 6, 9]. The final nine breaks the proportionality. Only (3, 0) fits all four targets. The zero training error by itself cannot distinguish these cases.",
        ),
        (
            "Change the last value of the independent reading from nine to 8.000001. Is the problem now well conditioned just because its numerical rank is still two?",
            "The columns are almost proportional. The smaller singular value becomes tiny compared with the larger one. A small measurement error can now produce a large coefficient change. Inspect the ratio of the singular values and test the fit after a small perturbation of the target.",
        ),
        """import numpy as np

x = np.array([1., 2., 3., 4.])
y = 3 * x
designs = {
    "One sensor": x[:, None],
    "Duplicate scale": np.column_stack([x, 2*x]),
    "Independent reading": np.column_stack([x, [2, 4, 6, 9]]),
}
rows = []
for name, features in designs.items():
    weights, _, rank, singular = np.linalg.lstsq(features, y, rcond=None)
    residual = y - features @ weights
    rows.append((name, rank, residual @ residual))""",
    ),
    "loss-functions": workshop(
        "scikit-learn", "Turn unequal error costs into a quantile forecast",
        (
            "A repair desk stocks replacement parts for five comparable shifts. Demand was 2, 4, 6, 8 and 12. Each unused part costs one unit. Each missing part costs three. The desk wants a single stocking level for the next shift.",
            "Quantile regression uses an asymmetric absolute loss. A prediction below the observation pays weight q per unit of shortage. A prediction above the observation pays weight 1 − q per unused unit. A shortage cost of three and surplus cost of one give q = 3/(3 + 1).",
            "Fit a constant quantile model by using a zero-valued input and an intercept. The three candidates target the 25th, 50th and 75th percentiles. Compare the learned stocking level and the total cost over the five original shifts.",
        ),
        ("Quantile", "Parts stocked", "Total cost"),
        [("25%", 4, 44), ("50%", 6, 30), ("75%", 8, 24)],
        (
            "Which quantile minimizes the observed total cost with a three-to-one shortage penalty?",
            "Count shortages and unused parts separately for each fitted stocking level.",
            "75%",
            "At stock six, the surplus is 4 + 2 = 6 and the shortage is 2 + 6 = 8. The total cost is 6 + 3 × 8 = 30. At stock eight, the surplus is 6 + 4 + 2 = 12 and the shortage is four, giving cost 24.",
            "The 75th percentile is eight in this sample. Quantile loss at q = 0.75 is one quarter of the specified cost, so minimizing one also minimizes the other. A later set of shifts is needed to evaluate the stocking policy.",
        ),
        (
            "Reverse the costs so that each unused part costs three and each missing part costs one. What does the model now target?",
            "The target quantile becomes 1/(1 + 3) = 0.25. Stock four leaves two unused parts on the first shift and misses 14 requests in total. Its cost is 3 × 2 + 14 = 20. Compare this with 26 at stock six and 40 at stock eight.",
        ),
        """import numpy as np
from sklearn.linear_model import QuantileRegressor

demand = np.array([2, 4, 6, 8, 12])
x = np.zeros((len(demand), 1))
rows = []
for q in (.25, .5, .75):
    model = QuantileRegressor(quantile=q, alpha=0, solver="highs")
    model.fit(x, demand)
    stock = model.intercept_
    shortage = np.maximum(demand - stock, 0)
    unused = np.maximum(stock - demand, 0)
    rows.append((f"{q:.0%}", stock, (3*shortage + unused).sum()))""",
    ),
    "polynomials": workshop(
        "scikit-learn", "Isolate an interaction between two controls",
        (
            "A controller has two signed inputs. The observed response equals their product. For example, setting both to −1 gives a response of one. Changing just one sign reverses the response.",
            "Fit three models to all four combinations of −1 and +1. The linear model uses the raw inputs. The second includes only pairwise interactions in addition to the raw inputs. The third includes every polynomial feature through degree two.",
            "PolynomialFeatures can omit the constant column because LinearRegression supplies an intercept. Compare the number of generated features and the mean absolute error on new settings (2, 1) and (1, −2). Their true responses are two and −2.",
        ),
        ("Features", "Input columns", "Held-out MAE"),
        [("Linear", 2, 2), ("Interaction", 3, 0), ("All quadratic", 5, 0)],
        (
            "Which representation predicts both held-out responses correctly using the fewest columns?",
            "The product x₁x₂ appears in both nonlinear representations. The squared terms are constant on these training inputs.",
            "Interaction",
            "The linear model has no way to express the sign reversal when one input changes. The symmetric training examples give a zero slope on both axes and a zero intercept. Its two errors each have magnitude two.",
            "The interaction model adds x₁x₂, recovering the product exactly. The full quadratic model also adds x₁² and x₂². Those two columns are both constant on the training grid, so neither is needed to explain the observed change.",
        ),
        (
            "Replace the training grid by just (−1, −1) and (1, 1). Can a zero training error still establish that the product feature is responsible?",
            "Both responses equal one. A constant predictor now fits perfectly, and the product column also contains only ones. Include cases with opposite signs and different input magnitudes to distinguish an interaction from a fixed offset.",
        ),
        """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures

train = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]])
test = np.array([[2, 1], [1, -2]])
rows = []
for name, degree, interaction in [
    ("Linear", 1, False), ("Interaction", 2, True), ("All quadratic", 2, False)
]:
    features = PolynomialFeatures(degree, interaction_only=interaction, include_bias=False)
    x = features.fit_transform(train)
    model = LinearRegression().fit(x, train.prod(axis=1))
    prediction = model.predict(features.transform(test))
    rows.append((name, x.shape[1], np.abs(test.prod(axis=1) - prediction).mean()))""",
    ),
    "regularization": workshop(
        "scikit-learn", "See a feature disappear under an L1 penalty",
        (
            "Two independent sensors might explain an outcome. A controller has room for only one of their measurements. Instead of enumerating subsets, compare fits with an L1 penalty on the coefficients.",
            "Use the two-by-two identity matrix as the design and targets [4, 1]. There is no intercept. The unpenalized coefficients are four and one because each observation isolates a different feature.",
            "Scikit-learn’s Lasso minimizes the squared residual sum divided by twice the number of observations, plus α times the sum of absolute coefficients. With these two independent inputs the solution subtracts 2α from each positive coefficient and stops at zero.",
        ),
        ("Penalty α", "Nonzero coefficients", "Training MAE"),
        [("0.25", 2, 0.5), ("0.50", 1, 1), ("1.00", 1, 1.5)],
        (
            "Which penalty leaves at most one nonzero coefficient while giving the smallest training MAE under that constraint?",
            "Subtract 2α from four and one. Count the coefficients that stay strictly positive.",
            "0.50",
            "At α = 0.25 the weights are 3.5 and 0.5. At α = 0.5 they are three and zero. At α = 1 they are two and zero. Both larger penalties meet the constraint.",
            "The middle setting has errors of one and one, giving MAE one. The larger setting has errors of two and one, giving 1.5. The exact threshold follows from this orthogonal design. Correlated features can produce a less stable selection.",
        ),
        (
            "Fit Ridge with a positive penalty on the same matrix. Does it also set the second coefficient exactly to zero?",
            "With Ridge’s sum-of-squares convention the two coefficients are 4/(1 + α) and 1/(1 + α). Both stay positive for every finite α. The quadratic penalty continuously shrinks the weights. The absolute-value penalty can put a weight exactly at zero.",
        ),
        """import numpy as np
from sklearn.linear_model import Lasso

x = np.eye(2)
y = np.array([4., 1.])
rows = []
for alpha in (.25, .5, 1.):
    model = Lasso(alpha=alpha, fit_intercept=False, tol=1e-10).fit(x, y)
    count = np.count_nonzero(model.coef_)
    error = np.abs(y - model.predict(x)).mean()
    rows.append((f"{alpha:.2f}", count, error))""",
    ),
    "logistic": workshop(
        "scikit-learn", "Measure how class weights change a probability",
        (
            "A training set contains three positive cases and nine negatives. To isolate the effect of class weights, give the logistic model a single feature that is zero for every observation. Only the intercept can affect its prediction.",
            "For a constant probability, the optimum weighted logistic loss predicts the fraction of positive weight. If positives receive weight w and negatives receive one, the fitted probability is 3w/(3w + 9). Its odds are 3w/9.",
            "Fit the same observations with positive weights of one, three and nine. Compare the fitted probability and odds. This toy example distinguishes a change to the training objective from a change in the underlying class frequencies.",
        ),
        ("Positive weight", "Predicted probability", "Predicted odds"),
        [("1", 0.25, 0.3333), ("3", 0.5, 1), ("9", 0.75, 3)],
        (
            "Which weight gives equal total influence to the two classes?",
            "There are three positive cases and nine negative cases. Make their total weights equal.",
            "3",
            "Weight three gives each class total weight nine. The predicted probability is 9/18 = 0.5 and the odds are one. Weight nine gives 27 positive units and nine negative units, so the predicted probability rises to 0.75.",
            "The empirical positive fraction remains 3/12 = 0.25. If you want probabilities that reflect the population, check calibration on representative unweighted data. Weighting can be useful for decisions even when it changes the meaning of a probability.",
        ),
        (
            "For the weight-nine fit, divide the predicted odds by nine. What probability do you recover?",
            "The odds change from three to 1/3. Converting with p = odds/(1 + odds) gives 0.25. This correction is exact for the constant model here. With informative features, regularization and model misspecification can change the fitted relationships as well.",
        ),
        """import numpy as np
from sklearn.linear_model import LogisticRegression

y = np.array([1]*3 + [0]*9)
x = np.zeros((len(y), 1))
rows = []
for weight in (1, 3, 9):
    model = LogisticRegression(class_weight={0: 1, 1: weight}, tol=1e-10)
    model.fit(x, y)
    p = model.predict_proba([[0]])[0, 1]
    rows.append((str(weight), p, p/(1-p)))""",
    ),
}
