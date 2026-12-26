from curriculum import L

title = "Regression models"
summary = "Fit a curve, diagnose residuals and regularize unstable coefficients."
libraries = ["NumPy", "scikit-learn", "Matplotlib"]
requires = [2, 3]
reading = [
    ["scikit-learn · Linear models", "https://scikit-learn.org/stable/modules/linear_model.html"],
    ["An Introduction to Statistical Learning · Python edition", "https://www.statlearning.com/"],
]
project = "Estimate a server’s power draw"
brief = "Predict power from processor load with linear and polynomial fits. Decide whether extra flexibility helps on held-out machines and where extrapolation becomes dangerous."
milestones = [
    "Plot load versus watts. Compute the constant baseline and fit degree one using the same training data.",
    "Sweep polynomial degree and ridge strength on validation. Select the lowest validation error and report its test RMSE.",
    "Probe loads beyond training support. Plot the extrapolation and identify a range where you would withhold a forecast."
]
lessons = [
    L("residuals", "Fit a line and read its errors",
      "A line predicts power draw from load with two numbers. The intercept is the predicted idle power. The slope is the extra power per unit of load. Plot what the line misses to discover structure that a single score conceals.",
      "Define a residual as observed minus predicted. Positive residuals mean underprediction. A curved pattern suggests a missing nonlinear term. A spread that widens with load suggests changing noise. Do not interpret an intercept physically when zero lies far outside the data.",
      "ŷ = b + wx     •     e = y − ŷ",
      "With idle power 20 watts and slope 0.5 watts per percentage point, 60% load predicts 50 watts. An observation of 56 leaves a residual of +6 watts.",
      """load = [0, 25, 50, 75, 100]
power = [23, 31, 42, 57, 74]
for x, y in zip(load, power):
    pred = 20 + 0.5*x
    print(x, "residual", y-pred)""",
      "Raise the intercept by three. Then restore it and raise the slope instead. Which change moves every residual equally?",
      ("Residuals are positive at both extremes and negative near the middle. What would you try?", "A curved model evaluated on new cases", "A constant upward shift only", "Discard both extremes without checking", "A constant shift cannot straighten a curve. Test a nonlinear feature while keeping the validation set fixed."),
      [(f"Power is predicted by 12 + 2x. At x = {x}, observed power is {y}. What is the signed residual?", y-12-2*x, f"Subtract the prediction of {12+2*x} from {y}.") for x,y in ((9,32),(8,24),(7,26),(3,25))]),

    L("least-squares", "Derive the least-squares fit",
      "Least squares chooses the line with the smallest sum of squared residuals. An intercept lets the line pass through the point formed by both sample means. Center the inputs and targets there to isolate the slope.",
      "Setting the derivative with respect to the intercept to zero makes residuals sum to zero. Substituting that intercept into the slope equation gives a ratio of cross products to squared input deviations. When all inputs agree, the denominator vanishes and the slope is unidentified.",
      "w = Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)²     •     b = ȳ − wx̄",
      "For x = [1, 2, 3] and y = [3, 5, 7], centered values are [−1, 0, 1] and [−2, 0, 2]. The numerator is 4 and the denominator 2. The slope is 2 and intercept 1.",
      """from statistics import mean
x, y = [1, 2, 3], [3, 5, 7]
dx = [v-mean(x) for v in x]
dy = [v-mean(y) for v in y]
w = sum(a*b for a,b in zip(dx,dy)) / sum(a*a for a in dx)
b = mean(y) - w*mean(x)
print("Slope", w, "intercept", b)""",
      "Move just the middle y value to 11. Explain why the slope stays fixed and the intercept moves. Then shift an endpoint by the same amount.",
      ("For an unconstrained least-squares line with intercept, what sums to zero?", "Signed training residuals", "Squared training residuals", "All input values", "The intercept derivative equals minus twice the sum of residuals. At the optimum it is zero up to numerical precision."),
      [(f"A least-squares fit has centered cross product {a} and centered sum of squares {b}. What is its slope?", a/b, f"Divide {a} by {b}. The sign comes from the cross product.") for a,b in ((15,5),(-12,4),(7,2),(0,5))]),

    L("loss-functions", "Choose a regression loss",
      "Should one miss of ten count like ten misses of one? Absolute loss says yes. Squared loss places much more weight on the large miss. That choice affects both what the model learns and which model wins an evaluation.",
      "For a constant prediction, minimizing squared error gives the mean. Minimizing absolute error gives a median. Root mean squared error restores the original units after averaging squares. A rare extreme can be meaningful or a measurement problem. Investigate before choosing a robust loss.",
      "RMSE = √mean(e²)     •     MAE = mean(|e|)",
      "For targets [0, 0, 9], the mean predicts 3 and the median predicts 0. Absolute errors total 12 versus 9. Squared errors total 54 versus 81. The loss reverses the winner.",
      """from statistics import mean, median
y = [0, 0, 9]
for p in [mean(y), median(y)]:
    mae = mean(abs(v-p) for v in y)
    rmse = mean((v-p)**2 for v in y)**0.5
    print(p, round(mae, 2), round(rmse, 2))""",
      "Add an extreme fourth observation. Compare the change in mean and median. Find a situation where a large single miss deserves the extra penalty.",
      ("Which constant minimizes total absolute error?", "A median", "Always the largest value", "The variance", "Moving a prediction toward a majority of values lowers total absolute error. At a median the two sides balance."),
      [(f"Errors are 0, {d}, 0 and −{d}. What is the mean squared error?", d*d/2, f"Two nonzero squares give {2*d*d}. Divide by four. No square root is required for MSE.") for d in (2,3,4,6)]),

    L("polynomials", "Features, flexibility and overfitting",
      "Linear regression can fit a curve when its inputs include powers of the original variable. The model remains linear in its learned coefficients. A bigger feature set can reproduce more detail, including noise that will never repeat.",
      "A degree two model can use the original value and its square. A degree large enough can interpolate distinct training inputs while oscillating between them. Track training and validation losses together. Scaling high powers can improve numerical conditioning.",
      "ŷ = b + w₁x + w₂x²",
      "The three observations (−1, 1), (0, 0), (1, 1) fit x² exactly. Adding 5x(x−1)(x+1) changes none of those predictions. At x = 2 the two curves produce 4 and 34.",
      """def curve(x, c):
    return x*x + c*x*(x-1)*(x+1)

for x in [-1, 0, 1, 0.5, 2]:
    print(x, curve(x, 0), curve(x, 5))""",
      "Invent another coefficient c. Identify where all models agree, then search for a point between training inputs where predictions differ.",
      ("Training loss falls but validation loss rises as degree increases. What is a likely explanation?", "The added flexibility fits training noise", "The larger model must be better", "The validation score is a training gradient", "The wider gap suggests poor generalization. Repeat with fixed splits or folds to see whether it persists."),
      [(f"For ŷ = 2 + 3x + x², what is the prediction at x = {x}?", 2+3*x+x*x, f"Add 2, {3*x} and {x*x}. Square the input before adding the linear term.") for x in (-2,0,2,4)]),

    L("regularization", "Shrink a noisy estimate",
      "Two sensors may convey nearly identical information. A fit can put a huge positive coefficient on one and a huge negative coefficient on the other. Small calibration errors then cause large prediction changes. Regularization discourages extreme solutions.",
      "Ridge adds a squared coefficient penalty, usually leaving the intercept free. Lasso uses absolute values and can set some coefficients exactly to zero. Scale inputs before comparing penalties. Select their strength on validation data. Check the loss normalization used by your library.",
      "ridge objective = Σ(yᵢ − ŷᵢ)² + λΣwⱼ²",
      "For one centered column with cross product 12 and squared norm 4, ordinary least squares gives 3. A ridge penalty of 2 changes the denominator to 6 and gives 2.",
      """x, y = [-2, 0, 2], [-6, 0, 6]
xy = sum(a*b for a,b in zip(x,y))
xx = sum(a*a for a in x)
for penalty in [0, 2, 8, 80]:
    print(penalty, round(xy/(xx+penalty), 3))""",
      "Multiply x by 10 and compare w times the new x with the original predictions. Why does the same penalty no longer have the same effect?",
      ("What is a common effect of increasing ridge strength?", "Smaller coefficient norm with potentially more bias", "All coefficients become exactly zero immediately", "Training error must decrease", "The objective trades fit against coefficient size. A controlled increase in bias can reduce sensitivity to the sample."),
      [(f"In centered one-feature ridge, Σxy = {a}, Σx² = 4 and λ = {l}. What is w for the sum loss?", a/(4+l), f"The adjusted denominator is 4 + {l}. Divide {a} by {4+l}.") for a,l in ((16,4),(18,2),(8,12),(-12,2))]),

    L("logistic", "From scores to probabilities",
      "A line can produce a score outside zero and one. Logistic regression turns that score into a binary probability using a sigmoid. A separate threshold decides which class to report. Fitting and deciding solve different problems.",
      "The linear score represents log odds. Increasing it by one multiplies the odds by the exponential of one. The probability increase depends on the starting point. Binary cross entropy penalizes assigning very small probability to the event that occurred.",
      "p = 1 / (1 + exp(−z))     •     odds = p / (1 − p)",
      "A score of zero gives a probability of one half. A score of ln(3) gives odds of three to one, or probability 0.75. If the true class is positive, the loss is −ln(0.75), about 0.288.",
      """from math import exp, log
for z in [-log(3), 0, log(3)]:
    p = 1/(1+exp(-z))
    print(round(z, 3), "prob", round(p, 3), "loss", round(-log(p), 3))""",
      "Compute loss when the label is zero using −log(1−p). Compare equal magnitude scores of opposite signs. For extreme logits use your framework’s fused loss.",
      ("At what score does a sigmoid give probability 0.5?", "0", "0.5", "1", "The exponential of zero is one. The denominator is therefore two."),
      [(f"Positive odds are {k} to 1. What positive probability does that imply, as a percentage?", 100*k/(k+1), f"There are {k} positive parts out of {k+1} total. Multiply the fraction by 100.") for k in (1,3,4,9)])
]
