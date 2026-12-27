from . import checkpoint, investigation, trace


STUDIES = {
    "residuals": investigation(
        "Detect a change that the average error conceals",
        (
            "A model predicts the electrical load of a building every hour. The mean signed error over six hours is zero. An operator claims that the forecasts are unbiased throughout the day. Put the readings in chronological order before testing that claim.",
            "A residual is the observed value minus the prediction. A positive residual means the model fell short. A run of residuals with the same sign can indicate an omitted variable, a delayed response or a changing operating regime. A plot against time can expose these patterns.",
            "The following hours come from a single validation period. A maintenance crew changed the ventilation schedule between hours three and four. You have the actual observations and the predictions produced before each hour began.",
        ),
        ("Hour", "Actual kW", "Forecast kW"),
        [(1, 18, 20), (2, 20, 22), (3, 22, 23), (4, 25, 24), (5, 28, 26), (6, 30, 28)],
        [
            checkpoint(
                "Locate the error in the first period",
                "Compute the signed residuals in the first three hours. Keep the sign when averaging. This measures the direction of the error for that interval.",
                "What is the mean residual in kilowatts for hours one through three?",
                -5 / 3,
                "Subtract the forecast from the actual value for each hour.",
                "The first three residuals are −2, −2 and −1. Their mean is −5/3 ≈ −1.667 kW. Every forecast in that period is too high.",
                "The next three residuals are 1, 2 and 2. Their mean is +5/3. The two periods cancel in the aggregate. A model can have zero overall bias and still miss in a systematic direction.",
            ),
            checkpoint(
                "Check whether neighboring errors agree",
                "As a first diagnostic, multiply each residual by its immediate predecessor and add the products. Pairs with the same sign contribute positively. A sign change contributes negatively. The sequence here already has mean zero.",
                "What is the sum of the five adjacent products in squared kilowatts?",
                11,
                "The first product is (−2) × (−2). There is no predecessor for the first hour.",
                "The products are 4, 2, −1, 2 and 4. They sum to 11. A common lag-one autocorrelation estimate divides this sum by the sum of all six squared residuals, giving 11/18 ≈ 0.611.",
                "This positive value reflects persistence in the errors. The sample is small and the schedule changed during it. Treat it as a clue for investigation rather than a precise estimate of long-run dependence.",
            ),
            checkpoint(
                "Compare two ways to update the forecast",
                "Suppose you add a constant to every forecast. Matching the average residual would suggest zero adjustment. A different policy uses a separate offset for each period, equal to its own mean residual.",
                "What is the total squared error in the six hours after applying the two period-specific offsets?",
                4 / 3,
                "Subtract −5/3 from each of the first three residuals and +5/3 from each of the last three.",
                "The corrected residuals are −1/3, −1/3, 2/3, −2/3, 1/3 and 1/3. Their squared sum is (1 + 1 + 4 + 4 + 1 + 1)/9 = 4/3.",
                "The squared error falls from 18 to about 1.333 on these six observations. You fitted the offsets on the same observations, so this is a training improvement for the correction.",
            ),
        ],
        (
            "Is the maintenance change responsible?",
            "How could you test whether the schedule explains the pattern? Give a prediction-time feature and a fair way to compare it with the original forecasts.",
            "Use a feature recording the ventilation setting known at prediction time. Compare hours with similar weather, occupancy and time of day. The sign change could also be due to a change in one of those variables.",
            "Fit the adjustment on earlier periods and evaluate both versions on later hours. Report errors by schedule and by time. A schedule change that coincides with an occupancy change cannot by itself identify the cause.",
        ),
        """actual = [18, 20, 22, 25, 28, 30]
forecast = [20, 22, 23, 24, 26, 28]
r = [y-p for y, p in zip(actual, forecast)]
lag = sum(a*b for a, b in zip(r, r[1:]))
groups = [r[:3], r[3:]]
corrected = sum((v - sum(g)/len(g))**2
                for g in groups for v in g)
answers = sum(r[:3]) / 3, lag, corrected""",
        trace(
            "0 residual 3.0\n25 residual -1.5\n50 residual -3.0\n75 residual -0.5\n100 residual 4.0",
            "Increasing the intercept by three subtracts three from every residual. Increasing the slope by 0.1 instead subtracts 0, 2.5, 5, 7.5 and 10. A change in slope leaves the prediction at load zero fixed.",
            (2, "The two lists share an order. The first power reading is for zero load, and the last is for full load. This pairing defines which residuals the code will calculate."),
            (4, "The loop evaluates the same line at every load. At 25 the predicted power is 20 + 12.5 = 32.5. At 75 it is 57.5."),
            (5, "For load 25 the observed 31 is below the prediction, so the residual is −1.5. Both ends have positive residuals. This pattern suggests inspecting a curved relationship."),
        ),
    ),
    "least-squares": investigation(
        "Measure the influence of a single observation",
        (
            "Four measurements lie almost on a line. The highest input produces an unusually high response. Removing it changes the fitted slope. How much of its influence comes from its location on the horizontal axis, and how much from its vertical error?",
            "A point’s leverage measures how strongly its observed value can pull its own fitted prediction. For a straight line with an intercept, leverage is 1/n + (x − x̄)² divided by the sum of squared centered inputs for the second term. The term 1/n comes from shifting the mean. The other term comes from changing the slope.",
            "The observations below are ordered by input. Fit the line to all four, then repeat without the last observation. Treat the last response as a measurement that deserves investigation.",
        ),
        ("Point", "x", "y"),
        [("A", 0, 1), ("B", 1, 3), ("C", 2, 5), ("D", 3, 11)],
        [
            checkpoint(
                "Fit the full line",
                "The means are x̄ = 1.5 and ȳ = 5. Center the inputs and responses to isolate the slope. The fitted line must pass through the point of means.",
                "What slope minimizes the total squared error for all four observations?",
                3.2,
                "The centered input values are −1.5, −0.5, 0.5 and 1.5. Multiply each by its centered response.",
                "The centered responses are −4, −2, 0 and 6. The cross-products sum to 6 + 1 + 0 + 9 = 16. The centered input squares sum to 5. The slope is 16/5 = 3.2.",
                "The intercept is 5 − 3.2 × 1.5 = 0.2. The fitted value at D is 9.8, giving a residual of just 1.2 even though D lies far from the line through the other three points.",
            ),
            checkpoint(
                "Find the leverage of the endpoint",
                "Increase D’s response by one while holding all inputs fixed. The mean response rises by a quarter. The slope rises by (3 − 1.5)/5 = 0.3. At D the slope change contributes 1.5 × 0.3 to the fitted value.",
                "How much does the fitted prediction at D rise for that one-unit increase?",
                0.7,
                "Combine the shift in the mean response with the contribution from the changed slope.",
                "The prediction rises by 0.25 + 0.45 = 0.70. That is the leverage of D. The remaining 0.30 of the change appears in D’s residual.",
                "A point closer to the center would have smaller leverage. At x = 1 the value is 0.25 + 0.5²/5 = 0.30. Leverage depends only on the inputs here.",
            ),
            checkpoint(
                "Predict the omitted observation",
                "The first three points lie exactly on y = 1 + 2x. Refit using only those points. Evaluate the omitted observation with this new line.",
                "What is D’s signed residual when it is excluded from the fit?",
                4,
                "At x = 3 the line through the first three points predicts seven.",
                "The omitted prediction is 7. Its residual is 11 − 7 = 4. Compare that with the full fit’s residual of 1.2.",
                "In ordinary least squares the leave-one-out residual is the full residual divided by one minus the leverage, provided the reduced fit is well defined. Here 1.2/(1 − 0.7) = 4. The shortcut recovers the refitted result.",
            ),
        ],
        (
            "A high-leverage point that fits perfectly",
            "Change D’s response to seven. What happens to its leverage and leave-one-out error? Would you discard it solely because it is at an endpoint?",
            "The inputs stay fixed, so the leverage stays at 0.7. All four points now lie on the same line. The full residual and the leave-one-out residual at D are both zero.",
            "High leverage indicates potential influence. A point can supply valuable information about the slope at an extreme input. Inspect measurement quality and compare fits before deciding whether to exclude it.",
        ),
        """from statistics import mean

x, y = [0, 1, 2, 3], [1, 3, 5, 11]

def fit(x, y):
    dx = [v - mean(x) for v in x]
    slope = sum(a*b for a, b in zip(dx, y)) / sum(a*a for a in dx)
    return slope, mean(y) - slope * mean(x)

w, b = fit(x, y)
w2, b2 = fit(x, y[:-1] + [y[-1]+1])
influence = (w2-w) * x[-1] + b2-b
short, base = fit(x[:-1], y[:-1])
answers = w, influence, y[-1] - (short*x[-1] + base)""",
        trace(
            "Slope 2.0 intercept 1.0",
            "Changing the middle response to 11 raises the response mean from 5 to 7. Its centered input is zero, so the slope stays two and the intercept rises to three. Raising the last response from 7 to 13 instead adds six to the numerator and raises the slope to five.",
            (2, "The three points lie on a line. The input mean is 2 and the response mean is 5. The point (2, 5) will lie on the fitted line."),
            (4, "The centered inputs are [−1, 0, 1] and the centered responses are [−2, 0, 2]. The middle row has no influence on the slope numerator because its input equals the mean."),
            (7, "The numerator is four and the denominator is two. The slope is two. The intercept is 5 − 2 × 2 = 1. If the inputs were all identical the denominator would vanish and the slope would be unidentified."),
        ),
    ),
    "loss-functions": investigation(
        "Limit the pull of one unusually large error",
        (
            "A regression model makes three predictions. One sensor has a large error. Squaring that error can dominate the optimization. Absolute error gives the same gradient magnitude to a tiny miss and a large miss. A loss can combine a smooth center with a gentler penalty for large deviations.",
            "Use the Huber loss with transition δ = 2. For an error e with magnitude at most two, the loss is ½e². Beyond that region, the loss is 2(|e| − 1). The two formulas agree at magnitude two, where both give two. Their slopes also agree at the boundary.",
            "Here the signed error is prediction minus target. Imagine learning a single offset added to all three predictions. The derivative of the error with respect to the offset is one. This makes it easy to see how each observation pushes the fit.",
        ),
        ("Case", "Prediction", "Target"),
        [("A", 11, 10), ("B", 8, 10), ("C", 15, 10)],
        [
            checkpoint(
                "Compute the robust loss",
                "The first two errors are in the quadratic region. The third is in the linear region. Evaluate the correct formula for each case and average the costs.",
                "What is the mean Huber loss across the three predictions?",
                3.5,
                "The signed errors are 1, −2 and 5. The third contribution is twice the magnitude minus two.",
                "The contributions are 0.5, 2 and 8. Their sum is 10.5 and their mean is 3.5. Half the mean squared error would be (1 + 4 + 25)/6 = 5.",
                "The two losses agree on the first two observations. The difference comes entirely from how the third error is penalized.",
            ),
            checkpoint(
                "Find the gradient contribution",
                "For the quadratic region the derivative with respect to the offset is e. Outside it the derivative has the sign of e and magnitude two. This is equivalent to clipping each error into the interval from −2 to 2 before averaging.",
                "What is the derivative of the mean Huber loss with respect to the shared offset at zero?",
                1 / 3,
                "Use the three clipped errors. Keep their signs.",
                "The derivative contributions are 1, −2 and 2. They sum to one, giving a mean of 1/3. A small negative adjustment to the offset lowers the loss.",
                "For half the mean squared error the gradient would be (1 − 2 + 5)/3 = 4/3. The largest observation exerts four times as much influence on the overall update in that comparison.",
            ),
            checkpoint(
                "Fit the offset",
                "Try subtracting one from every prediction. The errors become 0, −3 and 4. Both large errors remain in the linear region, with opposing signs.",
                "What is the mean Huber loss after the offset changes from zero to −1?",
                10 / 3,
                "Use the linear formula for magnitudes three and four.",
                "The contributions are zero, 4 and 6, so the mean is 10/3 ≈ 3.333. The new derivative contributions are 0, −2 and 2, which sum to zero.",
                "The loss is convex as a function of the offset. Its derivative increases through the quadratic region and stays constant on either tail. A zero derivative therefore certifies a minimum here.",
            ),
        ],
        (
            "What if a large miss is genuinely expensive?",
            "The final sensor reading is verified and large mistakes have disproportionate consequences. Compare the offset chosen by squared error with the Huber offset. Which prediction would you investigate first?",
            "Squared error chooses the negative mean signed error, −4/3. Huber chooses −1. The squared-error fit moves further toward the large positive residual. Its adjusted errors are −1/3, −10/3 and 11/3.",
            "The large error merits a separate investigation because it might reflect a different operating regime. A robust training objective can reduce the influence of a faulty reading. It can also underweight genuine rare cases that the application cares about.",
        ),
        """errors = [11-10, 8-10, 15-10]

def huber(e):
    if abs(e) <= 2:
        return e*e / 2
    return 2 * (abs(e) - 1)

def loss(offset):
    return sum(huber(e + offset) for e in errors) / len(errors)

gradient = sum(max(-2, min(e, 2)) for e in errors)
answers = loss(0), gradient / len(errors), loss(-1)""",
        trace(
            "3 4 4.24\n0 3 5.2",
            "Add a fourth observation of 99. The mean rises to 27 and the median to 4.5. The mean is pulled much further toward the extreme value. For a costly failure such as a large overload, inspect the squared-error contribution of 99 explicitly.",
            (2, "The three observations contain two zeros and one nine. Their mean is three, while their middle value is zero."),
            (4, "At prediction three the absolute errors are 3, 3 and 6. Their average is four. At prediction zero only the nine contributes, giving an average of three."),
            (6, "The squared errors total 54 at three and 81 at zero. Taking the square roots of 18 and 27 produces the two displayed RMSE values. Rounding to two decimal places can print a trailing zero as a shorter number."),
        ),
    ),
    "polynomials": investigation(
        "Recover a curved calibration from equally spaced readings",
        (
            "A pump controller records the power consumed at four equally spaced speed settings. The increase per setting grows as the pump speeds up. Before adding another feature, ask how many changes of direction the measurements actually support.",
            "For a linear model the change in the prediction is constant when the input increases by one. For a quadratic model the change itself grows by a constant amount. That second change is called a second difference.",
            "Use the four readings below to construct a predictor. The settings are spaced one unit apart. Treat the readings as exact for now, then test the effect of a measurement error.",
        ),
        ("Setting x", "Power in watts"),
        [(0, 2), (1, 5), (2, 12), (3, 23)],
        [
            checkpoint(
                "Find the curvature in the measurements",
                "Subtract each reading from the next to find the first differences. Each difference compares adjacent settings. Repeat the subtraction on that shorter list.",
                "What is the second difference for the first three settings?",
                4,
                "Compare the rise from zero to one with the rise from one to two.",
                "The first differences are 3, 7 and 11 watts. The first second difference is 7 − 3 = 4. The next is 11 − 7 = 4 as well.",
                "The matching second differences support a quadratic fit on these four points. A straight line would have a constant first difference and a second difference of zero.",
            ),
            checkpoint(
                "Translate the differences into a quadratic feature",
                "Write the model as f(x) = b + ax + cx². The intercept is the reading at zero. The jump from x to x + 1 is a + c(2x + 1), because (x + 1)² − x² = 2x + 1.",
                "What coefficient c belongs on the squared input?",
                2,
                "Find how much the jump a + c(2x + 1) increases when x goes up by one.",
                "The jump grows by 2c each time. Set 2c = 4 to get c = 2. The first jump is a + c = 3, so a = 1. The zero setting gives b = 2.",
                "The fitted function is 2 + x + 2x². The coefficients are linear parameters even though the input enters through both x and x². Ordinary least squares can fit these two features together.",
            ),
            checkpoint(
                "Extrapolate by one setting",
                "A technician wants the prediction at the first unmeasured speed. You can continue the sequence of differences or evaluate the fitted polynomial directly.",
                "How many watts does the model predict at setting four?",
                38,
                "The last jump was 11. Add the second difference to find the next jump.",
                "The next jump is 11 + 4 = 15. Add it to 23 to get 38 watts. Substituting x = 4 gives 2 + 4 + 2 × 16 = 38 as well.",
                "This is an extrapolation. All four measured settings are below four. A change in the pump’s operating regime could invalidate the continuation even when every observed residual is zero.",
            ),
        ],
        (
            "One extra watt and a whole new feature",
            "Suppose the last value was 24 instead of 23. A colleague fits a cubic through all four points. Use the differences to predict the next reading. How much did the one-watt change affect the extrapolation?",
            "The first differences become 3, 7 and 12. The second differences become 4 and 5, so the third difference is 1. A cubic has constant third differences on an equally spaced grid. The next second difference would be 6, and the next first difference would be 18.",
            "The cubic predicts 24 + 18 = 42. The extra watt moved the prediction by four watts. With four observations, a cubic has enough coefficients to absorb a measurement error perfectly. Repeat the last measurement and test the prediction at a new setting before relying on that extra feature.",
        ),
        """power = [2, 5, 12, 23]

def differences(values):
    return [b - a for a, b in zip(values, values[1:])]

jumps = differences(power)
curvature = differences(jumps)
assert len(set(curvature)) == 1
c = curvature[0] / 2
a = jumps[0] - c
x = len(power)
answers = curvature[0], c, power[0] + a*x + c*x**2""",
        trace(
            "-1 1 1\n0 0 0\n1 1 1\n0.5 0.25 -1.625\n2 4 34",
            "Try c = −2. At −1, 0 and 1 the product term is zero for any c. At 0.5 the product is −0.375, so the modified model predicts 0.25 + 0.75 = 1. At −0.5 it predicts −0.5 instead. Check the sign of the product on both sides of zero.",
            (2, "The function starts with x² and adds c times a cubic. The factors x, x − 1 and x + 1 each force the correction to vanish at a different training input."),
            (4, "The loop visits three training inputs, one point between them and one point outside their range. The blank line separates the function definition from its use."),
            (5, "The printed columns are x, the quadratic and the modified curve. At two the product is 2 × 1 × 3 = 6. Multiplying by five adds 30 to the original prediction of four."),
        ),
    ),
    "regularization": investigation(
        "Separate shrinkage from a change of measurement units",
        (
            "Three test runs measure the energy consumed by a motor. A linear predictor has an idle cost and a cost per minute. A colleague fits ridge regression, then records elapsed time in seconds. The new model behaves differently on the same runs.",
            "Use a sum of squared errors plus λ times the squared slope. Leave the intercept unpenalized. For any fixed slope w, the intercept that minimizes squared error is ȳ − wx̄. Substitute that value into the objective to work with centered data.",
            "For the first fit use λ = 2. Compare the predictions at the same physical duration when only the units of the input change.",
        ),
        ("Minutes", "Energy in Wh"),
        [(0, 2), (1, 4), (2, 6)],
        [
            checkpoint(
                "Fit the penalized slope",
                "The centered minutes are −1, 0 and 1. The centered energies are −2, 0 and 2. For one feature, ridge divides the sum of centered cross-products by the sum of squared centered inputs plus λ.",
                "What is the fitted slope in watt-hours per minute?",
                1,
                "The cross-products sum to four. Add the penalty to the two squared nonzero inputs.",
                "The denominator is 1 + 1 + 2 = 4. The numerator is 2 + 2 = 4. The slope is 1 Wh per minute, half the unpenalized slope of two.",
                "The objective is 2(2 − w)² + 2w². At w = 1 its value is four. At w = 2 it is eight, even though the unpenalized line fits the three readings exactly.",
            ),
            checkpoint(
                "Recover the intercept",
                "Ridge penalizes only the slope in this model. The average fitted value must equal the average response. This follows from setting the derivative of the squared errors with respect to the intercept to zero.",
                "How much energy does this fitted model predict at zero minutes?",
                3,
                "The prediction at the mean input of one minute must equal the mean energy of four watt-hours.",
                "The intercept is 4 − 1 × 1 = 3 Wh. The predictions for the three runs are 3, 4 and 5. Their mean is four.",
                "Adding ten watt-hours to every observation would increase the intercept to 13 and leave the slope at one. The centered responses would be unchanged. Penalizing the intercept would break this property.",
            ),
            checkpoint(
                "Preserve the penalty in seconds",
                "Let s = 60x be elapsed seconds. To preserve the same line, a coefficient v on seconds must satisfy 60v = w. Write the original penalty 2w² in terms of v.",
                "Which value of λ in seconds gives the same predictions as λ = 2 in minutes?",
                7200,
                "Substitute w = 60v into 2w² and collect the factor multiplying v².",
                "The new coefficient is 2 × 60² = 7200. The cross-products become 240 and the squared inputs sum to 7200. The new slope is 240/(7200 + 7200) = 1/60 Wh per second.",
                "At two minutes the model still predicts 3 + 120/60 = 5. Using λ = 2 in seconds would instead give a slope of 240/7202. Its prediction at two minutes would be almost six.",
            ),
        ],
        (
            "A shared penalty for several features",
            "What would you do if the model also included a temperature feature recorded in degrees? A single λ now applies to both coefficients.",
            "Fit a standardization step on the training data. Subtract each training mean and divide by its training standard deviation for each nonconstant feature. A change of duration units then multiplies both the centered duration and its standard deviation by the same factor.",
            "Fit ridge on the transformed features and reuse the fitted transformation on validation data. Tune λ inside the training folds. The units now refer to a standard deviation of each input, so the penalty treats equally sized standardized coefficients equally.",
        ),
        """from statistics import mean

x, y = [0, 1, 2], [2, 4, 6]
dx = [a - mean(x) for a in x]
dy = [b - mean(y) for b in y]
penalty = 2
w = sum(a*b for a, b in zip(dx, dy)) / (sum(a*a for a in dx) + penalty)
b = mean(y) - w * mean(x)
seconds = [60 * a for a in dx]
v = w / 60
new_penalty = sum(a*b for a, b in zip(seconds, dy)) / v - sum(a*a for a in seconds)
answers = w, b, new_penalty""",
        trace(
            "0 3.0\n2 2.4\n8 1.5\n80 0.273",
            "Multiply every x by ten. For penalty eight the new slope is 240/808 ≈ 0.297. At the last input of 20 this predicts about 5.941. The old prediction at two was three. The new denominator contains 800 from the input squares, so the same penalty has a much smaller relative effect.",
            (1, "The inputs and targets both have mean zero. This lets the program use the one-feature formula with intercept zero."),
            (3, "Pair each input with its target to get a cross-product sum of 24. The sum of input squares is eight. These two statistics are reused for every penalty."),
            (5, "The loop varies only the denominator. At penalty eight it doubles from eight to 16, halving the slope from three to 1.5. Rounding affects only the displayed value."),
        ),
    ),
    "logistic": investigation(
        "Update a classifier when the base rate changes",
        (
            "A classifier flags damaged components. The training set contains equal numbers of damaged and intact parts because engineers sampled both classes deliberately. In production, one in ten parts is damaged. What should a score of 0.75 mean on that production line?",
            "Assume the distributions of the measured features within each class stay the same. Under this assumption the evidence supplied by the features has the same likelihood ratio in both populations. The prior odds change when the class frequencies change.",
            "Treat the scores as calibrated probabilities in the training population. A review costs one unit and prevents a missed defect that would cost four units. Use the corrected probabilities to decide which parts to inspect.",
        ),
        ("Part", "Training probability", "Production damage rate"),
        [("A", 0.5, "10%"), ("B", 0.75, "10%"), ("C", 0.9, "10%")],
        [
            checkpoint(
                "Extract the evidence in a score",
                "Odds compare the probability of damage with the probability of an intact part. Bayes’ rule gives posterior odds = prior odds × likelihood ratio. The balanced training sample has prior odds of one.",
                "What likelihood ratio does the score for B imply?",
                3,
                "Convert 0.75 to odds using p/(1 − p), then divide by the training prior odds.",
                "For B the training posterior odds are 0.75/0.25 = 3. Divide by one to get a likelihood ratio of three. The measurements are three times as likely under the damaged class as under the intact class.",
                "If the training prior had been different, the same score would imply a different ratio. The score combines the evidence from the features with the class frequency used during training.",
            ),
            checkpoint(
                "Replace the prior and convert back to probability",
                "In production the prior odds are 0.1/0.9 = 1/9. Use that prior with the same evidence. To turn odds o into a probability, solve o = p/(1 − p) for p.",
                "What is the corrected probability of damage for B? Use a number between zero and one.",
                0.25,
                "The corrected odds are 3/9. Use o/(1 + o) to find the probability.",
                "The production odds are 1/3, so the probability is (1/3)/(1 + 1/3) = 1/4 = 0.25. The new base rate makes a large difference to the meaning of this score.",
                "On the logit scale the correction is additive. Subtract ln(9) from every original logit. That shifts the intercept of a logistic model while preserving its ranking of parts.",
            ),
            checkpoint(
                "Make a decision using the cost of a miss",
                "A perfect inspection costs one unit regardless of the part’s condition. Shipping without inspection has expected cost four times the damage probability. Inspect when the expected loss from shipping strictly exceeds one.",
                "How many of the three parts should be inspected under this rule?",
                1,
                "The corrected probabilities for A and C are 0.1 and 0.5. B is exactly at the cost boundary.",
                "The expected costs of shipping A, B and C are 0.4, 1 and 2. Only C exceeds the inspection cost. The rule inspects one part.",
                "For B the alternatives tie. A policy that inspects on ties would send two parts for review. Write the inequality explicitly so that the implementation handles that boundary consistently.",
            ),
        ],
        (
            "Check the assumption behind the correction",
            "A new camera makes scratches easier to see. The production damage rate is still 10%. Is adjusting the intercept sufficient? Design a check using a sample of independently inspected parts.",
            "The camera could change the distribution of measurements even among parts with the same label. Compare score distributions separately for damaged and intact parts under the old and new cameras. Sample outside the review queue as well, so that low scores receive labels.",
            "Group production scores into ranges and compare the average corrected probability with the observed damage frequency in each range. Persistent disagreement suggests the original evidence model or its calibration needs revision.",
        ),
        """from fractions import Fraction

scores = [Fraction(1, 2), Fraction(3, 4), Fraction(9, 10)]
rate = Fraction(1, 10)
evidence = [p / (1 - p) for p in scores]
odds = [ratio * rate / (1 - rate) for ratio in evidence]
corrected = [o / (1 + o) for o in odds]
inspect = sum(4 * p > 1 for p in corrected)
answers = evidence[1], corrected[1], inspect""",
        trace(
            "-1.099 prob 0.25 loss 1.386\n0 prob 0.5 loss 0.693\n1.099 prob 0.75 loss 0.288",
            "For label zero replace −log(p) with −log(1 − p). The losses become 0.288, 0.693 and 1.386. Changing the sign of a logit swaps the two class probabilities. The middle score remains equally uncertain for either label.",
            (2, "The log function is the natural logarithm. The three scores represent odds of 1/3, one and three. The loop retains full precision until printing."),
            (3, "The sigmoid turns each score into a probability. At z = −ln(3), exp(−z) is three. The probability is therefore one quarter."),
            (4, "For a positive label the negative log of the predicted probability is the loss. Assigning the true class probability 0.25 costs ln(4), whereas probability 0.75 costs ln(4/3)."),
        ),
    ),
}
