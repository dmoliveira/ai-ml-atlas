from . import session, explain, worked, experiment, problem


SESSIONS = {
    "residuals": session(
        "Read residual patterns to diagnose a model and distinguish a systematic miss from a large isolated error.",
        explain(
            "A residual carries a direction",
            "A regression model estimates a numerical outcome. A residual is the observed value minus the fitted value. Here a positive residual means the line predicted too little. State that convention because some software reports prediction minus observation. The sign matters when the model is used to provision power or capacity.",
            "Put the input or fitted value on the horizontal axis and the residual on the vertical axis. A horizontal band centered near zero is consistent with a well-chosen trend. A curve suggests a missing relationship. A band that widens with load suggests that uncertainty varies. A run of similar signs over time can indicate drift or dependence.",
            "A large residual points to a case worth investigating. A point far from the typical input range can exert strong influence on a fitted line even with a small residual. To check influence, refit with and without that point and compare predictions on the same held-out rows. Check the measurement before changing the dataset.",
        ),
        worked(
            "A line with zero bias and a visible bend",
            "A controller predicts 20 + 0.5x watts for load x in percentage points. At loads 20, 40, 60 and 80, measured power is 34, 36, 46 and 64 watts.",
            [
                "The fitted values are 30, 40, 50 and 60. The residuals are 4, −4, −4 and 4 watts. Their signed mean is zero and their absolute mean is 4.",
                "The line predicts too little at the ends and too much in the middle. Increasing its intercept by 4 would fix both ends but change the middle errors to −8. A different intercept alone cannot remove this pattern.",
                "Center load at 50. Squared distances from that center are 900, 100, 100 and 900. A correction of 0.01(x − 50)² − 5 gives exactly 4, −4, −4 and 4 on the observed rows.",
                "The correction matches all four training points. At 100% load it adds 20 watts. Check that prediction against a held-out measurement before using it to set a power limit.",
            ],
            "A residual plot suggests a hypothesis. Reusing the same observations to invent and evaluate the correction gives an optimistic assessment of the new curve.",
        ),
        experiment(
            "Compare two residual patterns at equal MAE",
            "Each model has four errors with magnitude four. Use a low-load and high-load mean to locate a systematic miss. Which model has the largest difference between those halves?",
            """patterns = [("Bend", [4, -4, -4, 4]),
            ("Slope", [-4, -4, 4, 4]),
            ("Constant", [4, 4, 4, 4])]
for name, errors in patterns:
    low = sum(errors[:2]) / 2
    high = sum(errors[2:]) / 2
    mae = sum(map(abs, errors)) / 4
    print(name, f"{mae:g}", f"{low:g}", f"{high:g}", sep=" | ")""",
            ("Pattern", "MAE", "Low mean", "High mean"),
            [("Bend", 4, 0, 0), ("Slope", 4, -4, 4), ("Constant", 4, 4, 4)],
            "The slope pattern changes by eight watts between the halves. The constant pattern has a positive bias in both. Averaging the two halves hides the bend completely. The individual residuals and their ordering still matter even after computing subgroup summaries.",
            "Replace the low and high groups with the two ends and the two middle points. Which pattern is now easiest to detect? Try alternating signs and propose another diagnostic.",
        ),
        problem(
            "Detect a change after a firmware update",
            "A monitor reports residuals of −2, 2, −1, 1 before an update and 3, 4, 5, 4 afterward. Calculate the mean residual in each period and the combined MAE. A colleague wants to increase every prediction by 4 watts. Quantify the new errors on both periods.",
            "Adding a constant to a prediction subtracts that constant from the residual. Keep the two periods separate.",
            "The period means are zero and 4 watts. The original absolute error total is 6 + 16 = 22, so combined MAE is 22/8 = 2.75. The later errors are all positive. Check whether the update changed measurements or real power draw.",
            "Adding 4 changes the first period to [−6, −2, −5, −3] and the second to [−1, 0, 1, 0]. Their MAEs are 4 and 0.5. The combined MAE becomes 18/8 = 2.25. The overall improvement hides a worse fit on the earlier regime. Evaluate the correction on later data from the regime where it will be used.",
        ),
    ),
    "least-squares": session(
        "Derive the least-squares line with an intercept and check the fit using the residual sums.",
        explain(
            "Find the best vertical fit",
            "Ordinary least squares chooses a line that minimizes the sum of squared vertical differences between the observed responses and predictions. It treats the input coordinates as given. If both sensors have substantial measurement error, distance perpendicular to the line may describe a different problem.",
            "For a fixed slope w, the best intercept is the average of y − wx. This follows from the same argument that makes the mean the best constant for squared loss. Substituting b = ȳ − wx̄ centers the inputs and outputs. The fitted line passes through the point (x̄, ȳ).",
            "Call the centered inputs u and the centered outputs v. The squared error becomes Σv² − 2wΣuv + w²Σu². If Σu² is positive, the derivative vanishes at w = Σuv/Σu². The coefficient of w² is positive, so this is a minimum. When every x is identical, the data identify only the common prediction, leaving the slope undetermined.",
        ),
        worked(
            "Fit a line to imperfect data",
            "Use (1, 2), (2, 5) and (3, 5). Find the coefficients and verify the two conditions at the optimum.",
            [
                "The means are 2 and 4. Centered inputs are [−1, 0, 1] and centered outputs are [−2, 1, 1]. Their product sum is 2 + 0 + 1 = 3. The input square sum is 2.",
                "The slope is 3/2 = 1.5. The intercept is 4 − 1.5 × 2 = 1. Predictions are [2.5, 4, 5.5]. The residuals are [−0.5, 1, −0.5].",
                "The residuals sum to zero. Their dot product with the inputs is −0.5 + 2 − 1.5 = 0. These conditions say the errors are perpendicular to the constant column and the input column.",
                "The squared error is 0.25 + 1 + 0.25 = 1.5. A horizontal prediction of 4 would give 4 + 1 + 1 = 6. The slope explains part of the variation left by the constant.",
            ],
            "The two zero sums are useful debugging checks when a model is fitted by ordinary least squares with an intercept. They need not hold on validation data or with a penalty on the coefficients.",
        ),
        experiment(
            "Move the slope while refitting the intercept",
            "Keep the three points fixed. For each proposed slope, choose the best intercept. Predict how the sum of squares changes on either side of 1.5.",
            """x, y = [1, 2, 3], [2, 5, 5]
for w in [0, 1, 1.5, 2, 3]:
    b = sum(v - w*u for u, v in zip(x, y)) / len(x)
    residuals = [v - (w*u + b) for u, v in zip(x, y)]
    loss = sum(e*e for e in residuals)
    print(w, f"{b:g}", f"{loss:g}", sep=" | ")""",
            ("Slope", "Intercept", "Squared error"),
            [(0, 4, 6), (1, 2, 2), (1.5, 1, 1.5), (2, 0, 2), (3, -2, 6)],
            "Loss is symmetric around the optimum because the intercept is refitted each time. For a slope shift d, the loss increases by d²Σu² = 2d². The residuals at the optimum have zero dot product with u, so the cross term vanishes.",
            "Force b to zero and repeat the sweep. Add w = 27/14. Compare the loss with the best line that includes an intercept and explain why the optimal slope changes.",
        ),
        problem(
            "What survives a change of origin?",
            "Recode the inputs above as z = x − 2. Fit the same line using z. Then use a new unit t = 100z. Find both sets of coefficients and the prediction at the original x = 4. What happens if every input is constant?",
            "Rewrite 1 + 1.5x using x = z + 2, then substitute z = t/100.",
            "The centered model is 4 + 1.5z. In the new unit it is 4 + 0.015t. At x = 4 the transformed inputs are 2 and 200. Both give 7, exactly as the original line does.",
            "If all inputs equal a constant c, only b + wc is observed. Any coefficients with b + wc = ȳ minimize the training loss. A horizontal line at ȳ is one consistent convention. The data give no evidence about what happens when x moves away from c.",
        ),
    ),
    "loss-functions": session(
        "Choose a loss based on the cost of errors and derive the constant prediction preferred by absolute, squared or asymmetric loss.",
        explain(
            "A loss defines what counts as a good prediction",
            "A residual of −6 and one of +6 both contribute six to absolute loss and 36 to squared loss. A residual of size twelve doubles the absolute penalty and quadruples the squared penalty. This makes squared loss sensitive to large misses. That sensitivity can be valuable when large errors are especially costly.",
            "MAE averages absolute errors. RMSE takes the square root after averaging squared errors. Both are in the units of the target. RMSE is at least MAE because the variance of the absolute errors is nonnegative. Equality holds when all absolute errors have the same size.",
            "For a constant predictor, squared loss favors the mean and absolute loss favors a median. If an underestimate costs three times as much as an overestimate, the preferred constant moves toward the upper quartile. In a sorted sample, moving a forecast slightly upward saves the underprediction cost on every larger observation and adds the overprediction cost on every smaller one.",
        ),
        worked(
            "Choose a stocking level under three losses",
            "Daily demand is 2, 4, 6 and 20. Compare constant guesses 5, 8 and 6. The sample median can be any number between 4 and 6 for absolute loss.",
            [
                "For 5, absolute errors are 3, 1, 1 and 15. MAE is 20/4 = 5. The squared sum is 236, so RMSE is √59 ≈ 7.68.",
                "For 8, the sample mean, absolute errors are 6, 4, 2 and 12. MAE is 6. The squared sum is 200, giving RMSE √50 ≈ 7.07.",
                "For 6, the errors in magnitude are 4, 2, 0 and 14. Its MAE is 5 and its RMSE is √54 ≈ 7.35.",
                "Charge three per shortage and one per surplus. The total at 6 is 4 + 2 + 0 + 42 = 48. Between 6 and 20, raising stock by one costs one extra unit on each of three days and saves three on the fourth. Every forecast in that interval has the same total cost.",
            ],
            "When the empirical optimum is an interval, a practical constraint such as storage capacity can choose a point within it. Test the choice on new demand before relying on this small sample.",
        ),
        experiment(
            "Which loss reacts most to a single large miss?",
            "Make three errors equal to one and vary the fourth. Compare the average miss with RMSE and the largest single miss.",
            """from math import sqrt
for largest in [1, 3, 9, 20]:
    errors = [1, 1, 1, largest]
    mae = sum(errors) / len(errors)
    rmse = sqrt(sum(e*e for e in errors) / len(errors))
    print(largest, f"{mae:.2f}", f"{rmse:.2f}", sep=" | ")""",
            ("Largest miss", "MAE", "RMSE"),
            [(1, "1.00", "1.00"), (3, "1.50", "1.73"),
             (9, "3.00", "4.58"), (20, "5.75", "10.04")],
            "The equal errors in the first row give equal metrics. As the last error dominates, RMSE approaches half its size and MAE approaches one quarter. These factors depend on the four observations. A summary can conceal the single event that drives the result.",
            "Replace the first three ones with zeros. Verify that the ratio RMSE/MAE is exactly two for every positive fourth error. Extend the list to nine rows with one nonzero error and predict the new ratio.",
        ),
        problem(
            "Find a cost at which two rules tie",
            "Model A has signed errors [−4, 0, 0, 4]. Model B has [−1, −1, −1, −1]. Positive means a shortage. Compare MAE and RMSE. Then charge c per shortage and one per surplus. Can any nonnegative c make A cheaper?",
            "Calculate each total cost before comparing. B never produces a shortage.",
            "A has MAE 2 and RMSE √8 ≈ 2.83. B has MAE and RMSE both equal to 1. A’s signed errors cancel, whereas B systematically overpredicts by one unit.",
            "A costs 4 + 4c and B costs 4. They tie at c = 0. For any positive shortage cost, B is cheaper. This is a boundary case where the less biased predictor is worse for every strictly positive price of a shortage.",
        ),
    ),
    "polynomials": session(
        "Build polynomial features, distinguish interpolation from extrapolation and test a model outside the range used for fitting.",
        explain(
            "A nonlinear curve can be linear in its parameters",
            "For inputs x, x² and x³, a model with coefficients b, w₁, w₂ and w₃ is a cubic polynomial in x. Fix the inputs and each coefficient enters as a simple multiplier. You can fit the expanded feature matrix by linear least squares. The degree controls which shapes the model can express.",
            "Interpolation asks for values inside the observed range. Extrapolation asks what happens outside it. A coefficient that appears small on the training range can dominate once x grows. If a physical quantity has known bounds, compare the curve with them before making a recommendation.",
            "Center and scale the input before taking high powers. Values of x near 1,000 give squared features near a million. Large differences in scale can make the fitted coefficients sensitive to rounding. Evaluate polynomials with nested multiplication, which avoids computing each power separately.",
        ),
        worked(
            "Fit the same points with two contradictory curves",
            "Three measurements give f(0) = 1, f(1) = 2 and f(2) = 5. A quadratic candidate is q(x) = 1 + x². A cubic is r(x) = q(x) − x(x − 1)(x − 2).",
            [
                "The second term vanishes at each training input because one factor equals zero. Both polynomials therefore interpolate all three measurements exactly.",
                "At x = 1.5, q = 3.25. The product is 1.5 × 0.5 × (−0.5) = −0.375, making r = 3.625. Even the predictions inside the range differ.",
                "At x = 3 the quadratic gives 10. The cubic subtracts 3 × 2 × 1 = 6 and gives 4. At x = 4, the cubic becomes 17 − 24 = −7.",
                "A nonnegative power reading rules out the cubic’s prediction at 4. If the data describe a physical system with a known operating limit, restrict the evaluation to realistic inputs and check the model at the boundary.",
            ],
            "The observations alone cannot fix the coefficient of x(x − 1)(x − 2). More measured points, a constraint or a preference for a simpler curve can resolve that ambiguity.",
        ),
        experiment(
            "Where do equally good fits disagree?",
            "Evaluate three polynomials that agree at 0, 1 and 2. The extra coefficient multiplies the product with those three roots. Predict the first input where the results differ.",
            """for x in [0, 1, 1.5, 2, 3, 4]:
    base = 1 + x*x
    term = x * (x-1) * (x-2)
    print(x, f"{base-term:g}", f"{base:g}", f"{base+term:g}",
          sep=" | ")""",
            ("x", "Minus term", "Base", "Plus term"),
            [(0, 1, 1, 1), (1, 2, 2, 2), (1.5, 3.625, 3.25, 2.875),
             (2, 5, 5, 5), (3, 4, 10, 16), (4, -7, 17, 41)],
            "The models separate at 1.5 and fan out rapidly beyond 2. At 4 their spread is 48 units. A held-out observation at 4 can distinguish them much more clearly than an observation near a shared root, provided that input is relevant to the task.",
            "Evaluate at 0.5 and −1. Check the sign of the product. Multiply the extra term by 0.1 and find a location where the two cubic predictions still differ by at least one.",
        ),
        problem(
            "Recover the unknown coefficient from a fourth point",
            "A family of curves is 1 + x² + c x(x − 1)(x − 2). The measurement at x = 3 is 13. Find c and predict the value at 4. How would an error of ±1 in the measurement at 3 affect the forecast?",
            "The product at 3 is 6 and at 4 is 24. Solve for the coefficient before propagating the error.",
            "At 3 the prediction is 10 + 6c. Setting it to 13 gives c = 0.5. The prediction at 4 is 17 + 24 × 0.5 = 29.",
            "A one-unit measurement error changes c by 1/6 in magnitude. At x = 4 it changes the prediction by 24/6 = 4 units. The possible forecast range is 25 to 33 from that measurement uncertainty alone. This calculation assumes the first three measurements and the polynomial family are exact.",
        ),
    ),
    "regularization": session(
        "Derive the ridge estimate, quantify the trade-off between small weights and training error and explain why feature units matter.",
        explain(
            "Why put a price on large coefficients?",
            "If two features carry similar information, several combinations of weights may fit the training rows almost equally well. Small changes in the data can send the individual coefficients in opposite directions. Regularization adds a preference to the fitting objective. Ridge regression charges a penalty proportional to the sum of squared coefficients.",
            "For one centered input x and centered output y, minimize Σ(yᵢ − wxᵢ)² + λw². Expanding gives a quadratic in w. Its derivative is 2w(Σxᵢ² + λ) − 2Σxᵢyᵢ. With λ > 0 the optimum is unique even if all inputs are zero. Relative to least squares, the coefficient is multiplied by Σxᵢ²/(Σxᵢ² + λ) when the input has variation.",
            "The intercept is usually excluded from the penalty. Shifting the target by a fixed amount should then shift the intercept without changing the slopes. Feature units also matter. A coefficient measured per centimeter is smaller than one measured per meter. Standardize using training data before applying a common penalty to features with very different scales.",
        ),
        worked(
            "Pay more training error for a smaller slope",
            "Use centered x = [−1, 0, 1] and y = [−3, 0, 3]. Compare ordinary least squares with λ = 2 under the sum-of-squares convention.",
            [
                "The cross product Σxy is 6 and Σx² is 2. Least squares gives slope 3 and zero residual error. Its squared coefficient is 9.",
                "With λ = 2, the fitted slope is 6/(2 + 2) = 1.5. The predictions are [−1.5, 0, 1.5]. The squared residuals sum to 4.5.",
                "The penalty is 2 × 1.5² = 4.5. The total objective is 9. Using the unregularized weight of 3 in the same objective would cost 0 + 2 × 9 = 18.",
                "A zero slope costs 18 in residual error and zero penalty. The fitted weight balances the two terms. It gives a better penalized objective than either extreme.",
            ],
            "Compare validation errors to choose λ. The training objective is useful for optimizing at a fixed λ. Its minimum across different penalty strengths does not decide which model generalizes best.",
        ),
        experiment(
            "Track the price of shrinkage",
            "The model uses the same three centered points at every penalty level. Predict how the training error changes and whether the penalty term keeps growing.",
            """x, y = [-1, 0, 1], [-3, 0, 3]
for penalty in [0, 1, 2, 4, 10]:
    cross = sum(a*b for a, b in zip(x, y))
    w = cross / (sum(a*a for a in x) + penalty)
    error = sum((b - w*a)**2 for a, b in zip(x, y))
    print(penalty, f"{w:.2f}", f"{error:.2f}",
          f"{penalty*w*w:.2f}", sep=" | ")""",
            ("λ", "Weight", "Error", "Penalty"),
            [(0, "3.00", "0.00", "0.00"), (1, "2.00", "2.00", "4.00"),
             (2, "1.50", "4.50", "4.50"), (4, "1.00", "8.00", "4.00"),
             (10, "0.50", "12.50", "2.50")],
            "The squared residual error rises throughout this sweep. The penalty first rises and then falls as the coefficient shrinks. At λ = 2 the coefficient is exactly half the unpenalized value. This happens at λ = Σx² in the one-feature problem.",
            "Multiply the inputs by ten and retain the same λ values. Compare predictions at the corresponding points. Then multiply each λ by 100 and check whether you recover the original predictions.",
        ),
        problem(
            "Match two implementations of ridge regression",
            "One library minimizes squared error summed over 20 rows plus λΣw², with λ = 5. Another averages the squared error and adds αΣw². Choose α for the same minimizer. If you duplicate every row, what happens when both penalties are kept fixed?",
            "Divide the entire first objective by its sample size. Duplication doubles the sum of errors while keeping their average unchanged.",
            "Divide the sum objective by 20 to obtain mean squared error plus (5/20)Σw². The equivalent α is 0.25. A positive overall scaling of an objective preserves its minimizer.",
            "With 40 rows and λ still 5, the effective coefficient on the penalty relative to the mean loss falls to 5/40 = 0.125. The mean-loss implementation stays at 0.25. Set λ to 10 on the doubled dataset to recover the original balance. Check conventions before comparing reported hyperparameters.",
        ),
    ),
    "logistic": session(
        "Convert a logit into odds and a probability, interpret a coefficient and compute a stable loss for an extreme prediction.",
        explain(
            "The model draws a line in log odds",
            "A binary outcome has probability p of class one. The odds are p/(1 − p). Taking their natural logarithm produces a logit, a quantity that can range over the whole real line. Logistic regression fits a linear score z = b + w · x and uses the sigmoid to map it back to a probability.",
            "Increasing one feature by one unit adds its coefficient to z. Since odds equal exp(z), that change multiplies the odds by exp(w). The probability change depends on the starting point. Near p = 0.5 a small change in z has a large effect. Near zero or one the same change moves p much less.",
            "For a label y in {0, 1}, the negative log likelihood is −ln(p) for a positive and −ln(1 − p) for a negative. Fitting minimizes the sum of these losses. Its derivative with respect to the logit is p − y. A confident mistake produces a gradient close to one in magnitude.",
        ),
        worked(
            "Interpret a doubling of odds",
            "A model starts with fault probability 0.2. Each extra vibration unit adds ln(2) to the logit. Hold the other inputs fixed.",
            [
                "Initial odds are 0.2/0.8 = 1/4. The initial logit is ln(1/4). Multiplying odds by two gives 1/2 after one unit.",
                "Convert odds back using p = odds/(1 + odds). At one unit the probability is 1/3. At two units the odds become one and the probability is 1/2.",
                "At three units the odds become two and the probability is 2/3. The logit rises by the same amount each time. The first probability increase is about 13.3 percentage points and the next is about 16.7.",
                "If the third case is healthy, the loss is −ln(1/3) = ln(3) ≈ 1.099. If it is faulty, the loss is −ln(2/3) ≈ 0.405. The probability of the observed outcome drives the loss.",
            ],
            "A coefficient describes a conditional association under the fitted model. It does not establish that physically increasing vibration would change fault risk by the same amount. Check whether other variables move with it.",
        ),
        experiment(
            "Compute loss directly from the logit",
            "Take a positive label and try logits from −1,000 to 1,000. Predict which cases have the largest loss and compare it with the gradient.",
            """from math import exp, log1p

for z in [-1000, -2, 0, 2, 1000]:
    small = exp(-abs(z))
    p = 1/(1+small) if z >= 0 else small/(1+small)
    loss = max(-z, 0) + log1p(small)
    print(z, f"{p:.3f}", f"{loss:.3f}", f"{p-1:.3f}",
          sep=" | ")""",
            ("Logit", "Probability", "Loss", "Gradient"),
            [(-1000, "0.000", "1000.000", "-1.000"), (-2, "0.119", "2.127", "-0.881"),
             (0, "0.500", "0.693", "-0.500"), (2, "0.881", "0.127", "-0.119"),
             (1000, "1.000", "0.000", "0.000")],
            "For a positive label the loss is ln(1 + exp(−z)). Extract the larger exponential when z is negative to obtain max(−z, 0) + ln(1 + exp(−|z|)). This form avoids an enormous exponential and a logarithm of a rounded zero. At extreme scores the displayed probabilities can round to the endpoints.",
            "Use a negative label by replacing max(−z, 0) with max(z, 0) in the code, using an ordinary minus sign where needed. Change the gradient to p. Check whether the loss at z = 2 equals the old loss at z = −2.",
        ),
        problem(
            "Move the decision boundary without retraining",
            "A model assigns logit z = −2 + 0.4x. Find the smallest x that triggers a positive decision at probability 0.5 and at probability 0.8. What does a change in threshold do to the probabilities?",
            "Set z equal to the log odds of the desired threshold, then solve for x.",
            "At 0.5 the odds are one and log odds are zero. Solving −2 + 0.4x = 0 gives x = 5. At 0.8 the odds are four. The boundary is x = (2 + ln 4)/0.4 ≈ 8.47.",
            "For integer x the second policy first triggers at 9. The probabilities and ranking of cases stay fixed. The decision rule changes which cases enter the queue. Recalculate the expected misses and inspection burden under the new cutoff.",
        ),
    ),
}
