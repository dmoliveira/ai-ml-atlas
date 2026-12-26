from curriculum import L

title = "Math for ML"
summary = "Follow vectors, probability and gradients from a sketch to an optimizer."
libraries = ["NumPy", "SciPy", "Matplotlib"]
requires = [1]
reading = [
    ["MIT · Linear algebra", "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/"],
    ["Mathematics for Machine Learning", "https://mml-book.github.io/"],
    ["SciPy · Optimization", "https://docs.scipy.org/doc/scipy/tutorial/optimize.html"],
]
project = "Tune a sensor by gradient descent"
brief = "A cheap sensor drifts with temperature. Calibrate its slope and offset, then check a hand-written optimizer against two numerical solvers."
milestones = [
    "Compute both partial derivatives on paper. Compare them with centered differences at two starting points.",
    "Plot loss against step for three learning rates. Compare your best weights with least squares and SciPy.",
    "Multiply temperatures by 100 and rerun unchanged. Explain any divergence and propose a scaling strategy."
]
lessons = [
    L("dot-product", "Vectors and dot products",
      "A vector can represent a runner, a document or a set of model parameters. The dot product combines two equal length vectors into one number. A linear predictor uses this operation to turn a row of measurements into a score.",
      "Each weight multiplies its matching feature. A negative weight subtracts evidence when that feature is positive. Geometrically the dot product also depends on vector lengths and their angle. Two nonzero perpendicular vectors have a dot product of zero.",
      "x · w = x₁w₁ + … + xₚwₚ",
      "For x = (3, 2) and w = (4, −1), the two contributions are 12 and −2. Adding gives 10. Doubling x doubles the score without changing its direction.",
      """x, w = [3, 2], [4, -1]
assert len(x) == len(w)
parts = [a*b for a, b in zip(x, w)]
print(parts, sum(parts))""",
      "Keep x fixed and find a nonzero w that gives a score of zero. Rotate x by a quarter turn to get one possible answer.",
      ("Which change always doubles the dot product?", "Double every component of x", "Double both vectors", "Add two to every weight", "The operation is linear in each argument separately. Scaling both by two scales the product by four."),
      [(f"Compute ({k}, 3) · (2, −1).", 2*k-3, f"Multiply aligned components, then add. That gives 2 × {k} − 3 = {2*k-3}.") for k in (1,4,6,8)]),

    L("matrix-maps", "Matrices as transformations",
      "A matrix stores many dot products in one operation. Multiplying a batch of feature rows by a table of weights produces a table of scores. Reading the shapes first catches many errors before you run any code.",
      "Every output cell pairs one input row with one weight column. The inner dimensions must match. In NumPy, the at sign denotes matrix multiplication, while a star normally multiplies corresponding elements. A transpose swaps rows and columns.",
      "(m × p) @ (p × k) → (m × k)",
      "The row [2, 1] times a matrix whose rows are [3, 0] and [1, 4] produces [7, 4]. The first column gives 2·3 + 1·1. The second gives 2·0 + 1·4.",
      """X = [[2, 1], [0, 3]]
W = [[3, 0], [1, 4]]
for row in X:
    print([sum(a*b for a,b in zip(row, col))
           for col in zip(*W)])""",
      "Add a third column to W that subtracts the second feature from the first. Verify every output row manually.",
      ("An input has 5 features. How should a weight matrix for 3 scores per row be shaped?", "5 rows and 3 columns", "3 rows and 5 columns", "5 rows and 5 columns", "The input width of five pairs with five rows of weights. Each of the three columns emits a score."),
      [(f"Multiply a batch of shape {n} × 4 by a matrix of shape 4 × {p}. How many scalar outputs are there?", n*p, f"The inner fours contract. The output contains {n} rows of {p} scores.") for n,p in ((2,5),(8,3),(7,1),(12,4))]),

    L("conditional-probability", "Conditional probability and Bayes",
      "A machine beeps when a package might be damaged. How often is a beeping package actually damaged? That question reverses the usual detector specification. The answer depends on how common damage is before you hear the beep.",
      "Conditioning changes the denominator. Count every way a beep can happen, then ask which of those cases involve damage. Bayes’ rule combines the prior rate with how often each kind of package triggers the detector.",
      "P(D | B) = P(B | D) P(D) / P(B)",
      "Out of 1,000 packages, 20 are damaged. A detector beeps on 18 of those and 42 undamaged ones. The chance of damage among beeps is 18/60 = 30%, even though the detector catches 90% of damaged items.",
      """prior = 20/1000
sensitivity = 18/20
false_alarm = 42/980
beep = prior*sensitivity + (1-prior)*false_alarm
print(round(prior*sensitivity / beep, 3))""",
      "Increase the prior to 0.2 without changing the detector. Explain why a beep now means something different.",
      ("Which group belongs in the denominator of P(damaged | beep)?", "All packages that beep", "All damaged packages", "All packages", "The condition after the vertical bar defines the reference group. Swapping the events changes that group."),
      [(f"A sensor beeps for {a+b} items. Of these, {a} are damaged and {b} are intact. What percentage of flagged items are damaged?", 100*a/(a+b), f"Use all {a+b} beeps. Compute 100 × {a}/{a+b}.") for a,b in ((6,14),(15,5),(8,32),(22,28))]),

    L("spread", "Variance and standardization",
      "The mean describes a center. Variance measures how far values spread around it by averaging squared deviations. Standard deviation brings this result back into the original units, making it useful for comparing measurements on different scales.",
      "Here we describe the entire observed population and divide by its size. A common sample estimator instead divides by one fewer. Standardizing subtracts a training mean and divides by a training standard deviation. A constant column needs a special case because its deviation is zero.",
      "σ² = Σ(xᵢ − μ)² / n     •     z = (x − μ) / σ",
      "The population [2, 6] has mean 4. Both squared deviations equal 4, so variance is 4 and standard deviation is 2. A new observation 8 has a standardized score of 2.",
      """from statistics import mean, pstdev
train = [2, 6]
mu, sd = mean(train), pstdev(train)
for value in train + [8]:
    print(value, (value-mu)/sd if sd else 0)""",
      "Multiply the training readings and new value by 100. Which quantities change and which stay fixed? Decide what to do if the training column is constant.",
      ("What units does variance have for measurements in meters?", "Square meters", "Meters", "No units", "Each centered measurement is squared before averaging. Taking the square root restores meters."),
      [(f"Two readings are {10-d} and {10+d}. What is their population variance?", d*d, f"Both sit {d} from the mean of 10. The mean of their squared deviations is {d*d}.") for d in (1,3,4,7)]),

    L("derivatives", "From slopes to gradients",
      "A derivative describes how a small input change affects an output near one point. When a loss depends on multiple parameters, collect its partial derivatives into a gradient. Each entry measures the slope along one coordinate while holding the others fixed.",
      "You can estimate a slope by sampling both sides of a point. This gives a useful check on a symbolic derivative. An extremely small step can make the two sampled values indistinguishable at machine precision.",
      "f′(x) ≈ [f(x + h) − f(x − h)] / (2h)",
      "Let f(x) = (x − 3)². At x = 5 the analytic derivative is 2(5 − 3) = 4. With h = 0.1 the two losses are 4.41 and 3.61. Their difference divided by 0.2 also gives 4.",
      """def loss(x):
    return (x-3)**2

x = 5
for h in [0.1, 1e-5, 1e-16]:
    slope = (loss(x+h) - loss(x-h))/(2*h)
    print(h, slope, "expected", 2*(x-3))""",
      "Use x = 1, then x = 3. Interpret the sign of the derivative and explain the estimate at the smallest step.",
      ("A positive partial derivative suggests which small change reduces loss locally?", "Decrease that parameter", "Increase that parameter", "Double every parameter", "A positive slope means loss rises toward larger values along this coordinate. This is a local prediction for a small step."),
      [(f"For f(x) = (x − 3)², what is f′({x})?", 2*(x-3), f"Use the chain rule. At this point the slope is 2 × ({x} − 3).") for x in (0,2,6,10)]),

    L("gradient-descent", "Choose a step size",
      "Gradient descent repeatedly adjusts parameters in a direction that lowers loss locally. The learning rate controls how far each update travels. Tiny steps crawl. Large steps can cross the bottom of a valley and climb higher on the opposite side.",
      "For the squared loss below, subtracting twice the learning rate times the error scales that error by one minus twice the rate. Magnitude below one gives convergence. A negative factor alternates sides. Curvature differs across real models, so this interval is specific to this example.",
      "wₜ₊₁ = wₜ − η · ∇L(wₜ)",
      "Start at 7 with L(w) = (w − 3)². The gradient is 8. With η = 0.25, the next value is 5 and loss falls from 16 to 4. With η = 1 the error keeps flipping sign without shrinking.",
      """w, rate = 7.0, 0.25
for step in range(8):
    print(step, round(w, 4), round((w-3)**2, 4))
    w -= rate * 2 * (w-3)""",
      "Compare rates 0.5, 0.8, 1 and 1.2. Predict the sign and size of the next error before running each one.",
      ("For this quadratic, which rate reaches 3 in a single update from any start?", "0.5", "1", "0.01", "The new error is (1 − 2η) times the old error. Setting the factor to zero gives η = 0.5."),
      [(f"Start at w = {w} with gradient {g} and learning rate 0.25. What is the next w?", w-0.25*g, f"Subtract the scaled slope. {w} − 0.25 × ({g}) = {w-0.25*g:g}.") for w,g in ((8,4),(3,-8),(1,6),(4,-2))])
]
