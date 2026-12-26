from . import session, explain, worked, experiment, problem


SESSIONS = {
    "dot-product": session(
        "Explain a linear score one feature at a time and distinguish agreement in direction from the effect of vector length.",
        explain(
            "Two ways to read the same sum",
            "A station model uses two inputs, hours of rain and minutes of walking distance to the nearest bus stop. A weight tells you the change in predicted checkouts per unit of a feature, holding the other inputs fixed. Multiplying a reading by its weight converts it to the units of the score. Only then does adding the contributions make sense.",
            "Write the prediction as b + x · w. The intercept b is the prediction at zero input. The product is linear in x for fixed w. If you combine two inputs, their contributions add. Adding two full predictions also counts the intercept twice. This distinction matters when tracing a layer of a neural network.",
            "For two nonzero vectors in a common Euclidean space, the dot product equals the product of their lengths times the cosine of the angle between them. The length is the square root of the sum of squared components. Dividing by both lengths isolates direction. Orthogonal vectors have zero product even if each vector is large. A zero vector has no direction.",
        ),
        worked(
            "Separate the score from the direction",
            "A search query has coordinates q = (3, 4). Two documents have vectors a = (6, 8) and b = (10, 5). Rank them by inner product and by cosine.",
            [
                "The query length is √(9 + 16) = 5. The document lengths are 10 and √125. Document a is exactly twice the query.",
                "The two dot products are 3 × 6 + 4 × 8 = 50 and 3 × 10 + 4 × 5 = 50. An inner product search gives a tie.",
                "Divide 50 by 5 × 10 for a to get 1. Divide 50 by 5 × √125 for b to get about 0.894. Now a wins. Both documents project onto the query direction with the same signed length 50 ÷ 5 = 10.",
                "Multiply b by 2. Its product rises to 100 and its length doubles, leaving cosine unchanged. A repeated passage can gain weight under an inner product ranking even when its direction stays fixed.",
            ],
            "The geometry assumes that the coordinate scales make sense together. If one coordinate measures a distance in meters and another in millimeters, convert them to compatible units before treating the angle as an indicator of similarity.",
        ),
        experiment(
            "How does a larger norm affect a ranking?",
            "Keep the query fixed. Compare documents pointing along it, partly along it and in the opposite direction. Which document gets the largest positive score?",
            """from math import hypot
q = (3, 4)
docs = [("A", (6, 8)), ("B", (10, 5)),
        ("Long B", (20, 10)), ("Opposite", (-3, -4))]
for name, v in docs:
    dot = sum(x*y for x, y in zip(q, v))
    cosine = dot / (hypot(*q) * hypot(*v))
    print(name, dot, f"{cosine:.3f}", sep=" | ")""",
            ("Document", "Product", "Cosine"),
            [("A", 50, "1.000"), ("B", 50, "0.894"),
             ("Long B", 100, "0.894"), ("Opposite", -25, "-1.000")],
            "The longer version of B takes first place by product. It still ties with B in cosine. Reversing the query changes every sign, so the original opposite vector becomes an exact directional match. The same calculation can express two different search objectives.",
            "Add the vector (4, −3). Check that it is perpendicular to q. Next add (0, 0) and handle the zero denominator explicitly. Decide how your search should treat a document with no usable features.",
        ),
        problem(
            "Preserve a prediction after a unit change",
            "A model predicts 6 + 2x − 0.5z, where x is a length in meters and z is a delay in seconds. Evaluate it for x = 3 and z = 4. A new data source sends x in centimeters. Find the new coefficient and the prediction a pipeline would give if the coefficient stayed fixed.",
            "The new numeric feature is 100 times larger. Preserve its contribution to the score.",
            "The original score is 6 + 6 − 2 = 10. The length contribution should still be 6 when the new reading is 300. The length coefficient becomes 2 ÷ 100 = 0.02 per centimeter. The intercept and delay coefficient stay fixed.",
            "With the old coefficient, the model predicts 6 + 600 − 2 = 604. Both rows have length two, so a shape check passes. Test the pipeline with the same physical observation encoded in both units and require the forecasts to agree.",
        ),
    ),
    "matrix-maps": session(
        "Track the dimensions and numerical values through a linear map, then test whether two maps can be combined.",
        explain(
            "Rows describe examples and columns describe features",
            "Suppose each row of X contains a temperature, a pressure and a vibration reading. The first output should estimate energy use, the second a fault score. Each output needs three weights. Store those weights in a column, one per input. The whole weight matrix W has shape 3 × 2.",
            "For row i and column j of the product, take the dot product of example i with the weights for output j. The inner dimensions must match because every input needs a corresponding weight. The outer dimensions tell you how many examples and output scores remain. A single bias vector can then be added to every row.",
            "Another convention stores a single example as a column and writes Wᵀx. The same computation now uses the rows of Wᵀ. Decide which convention you are using before transposing. A square matrix can allow a mistaken transpose to run with no error and quietly exchange the roles of inputs and outputs.",
        ),
        worked(
            "Compose two maps by hand",
            "A batch has two rows, [1, 2, 0] and [3, 1, 1]. The first layer produces a = x₁ + 2x₂ and b = x₂ − x₃. The second layer returns 3a − b.",
            [
                "Write W with rows [1, 0], [2, 1] and [0, −1]. The columns encode the two formulas. The product of a 2 × 3 batch and this 3 × 2 matrix has shape 2 × 2.",
                "For the first row, (a, b) = (5, 2). For the second, (a, b) = (5, 0). The second layer takes a 2 × 1 vector of coefficients [3, −1]ᵀ and produces scores 13 and 15.",
                "Multiply the weights first. The combined column is [3, 5, 1]ᵀ. The first score is 3 × 1 + 5 × 2 + 0 = 13. The second is 3 × 3 + 5 × 1 + 1 = 15.",
                "Insert an operation that clips negative values to zero between the maps. A row [0, 0, 1] now gives a = 0 and clipped b = 0. The original combined column predicts 1. The extra operation breaks the reduction to a single linear map.",
            ],
            "Linear composition explains why stacking layers with no nonlinear operation adds no new linear functions. It can still change the way the parameters are learned. An intercept in each layer also combines, through the weights of the following layer.",
        ),
        experiment(
            "When can you collapse a stack of layers?",
            "Compare a two-stage calculation with its combined weights. Then clip the intermediate features at zero. Which rows will change?",
            """batch = [[1, 2, 0], [3, 1, 1], [0, 0, 1], [-2, 1, 3]]
for i, (x, y, z) in enumerate(batch, 1):
    a, b = x + 2*y, y - z
    direct = 3*x + 5*y + z
    stacked = 3*a - b
    clipped = 3*max(0, a) - max(0, b)
    print(i, direct, stacked, clipped, sep=" | ")""",
            ("Row", "Direct", "Stacked", "Clipped"),
            [(1, 13, 13, 13), (2, 15, 15, 15), (3, 1, 1, 0), (4, 2, 2, 0)],
            "The unclipped outputs match for every row. For rows three and four, the intermediate b is negative. Subtracting that negative value used to add to the output. Clipping removes this contribution. A test set containing only the first two rows would miss the difference.",
            "Add [−3, 1, 1], where a is negative and b is zero. Then move the clipping to the final output. Find a row for which clipping the intermediate values gives a different score from clipping the final value.",
        ),
        problem(
            "Diagnose a silent transpose",
            "Two outputs use columns [2, 1]ᵀ and [−1, 3]ᵀ. A programmer transposes this 2 × 2 weight matrix before multiplying the row [4, 2]. Calculate both results. Give two inputs that would reveal every entry of the weight matrix from the outputs.",
            "A row with one entry equal to one and all other entries zero selects a row from the weight matrix.",
            "The intended matrix has rows [2, −1] and [1, 3]. The intended output is [4 × 2 + 2 × 1, 4 × (−1) + 2 × 3] = [10, 2]. The transpose gives [4 × 2 − 2, 4 × 1 + 2 × 3] = [6, 10]. Both are valid shapes.",
            "Use [1, 0] and [0, 1] as rows. They should produce [2, −1] and [1, 3]. These inputs form the standard basis. If there were a bias, evaluate the zero row first and subtract that output from the two basis outputs.",
        ),
    ),
    "conditional-probability": session(
        "Build a two-way count table, reverse a conditional probability and predict how a changing base rate affects an alarm.",
        explain(
            "Which population is in the denominator?",
            "The probability of an alarm given a fault describes faulty devices. The probability of a fault given an alarm describes devices with an alarm. Both use the count of devices that are faulty and alarmed. They divide by different totals. Draw the two groups before interpreting a percentage.",
            "The base rate is the fraction faulty before observing the alarm. Sensitivity is the probability of an alarm among faulty devices. The false positive rate is the probability of an alarm among working devices. Both groups contribute to the total number of alarms. Multiply each group’s size by its alarm rate and add.",
            "Bayes’ rule follows by writing the joint probability in two ways. P(F and A) equals P(A | F)P(F) and also P(F | A)P(A). Divide by P(A) when it is positive. If no alarm is possible, the conditional probability given an alarm is undefined. An observed zero in a small sample is weak evidence about what could happen later.",
        ),
        worked(
            "From a test report to a queue of inspections",
            "A fleet of 10,000 devices has a 2% fault rate. A monitor catches 95% of faults and alarms on 3% of working devices. Treat those rates as exact for this calculation.",
            [
                "There are 200 faulty and 9,800 working devices. Of the faulty devices, 190 trigger an alarm and 10 pass through. Of the working devices, 294 trigger a false alarm and 9,506 pass through.",
                "The queue contains 190 + 294 = 484 alarms. A random alarm points to a fault with probability 190 ÷ 484 ≈ 39.26%. Most alarms need attention even though they turn out to be false.",
                "The quiet group contains 10 + 9,506 = 9,516 devices. Its fault rate is 10 ÷ 9,516 ≈ 0.105%. An alarm substantially increases the probability of a fault relative to the original 2%.",
                "Send the detector to a fleet with 10% faulty devices and the same conditional rates. Expect 950 true alarms and 270 false alarms per 10,000. Now 950 ÷ 1,220 ≈ 77.87% of alarms indicate a fault.",
            ],
            "The change in the fraction of true alarms follows from the base rate alone. The assumption of fixed conditional rates needs verification. A new fleet may also have different fault types or sensors.",
        ),
        experiment(
            "How rare can faults be before false alarms dominate?",
            "Use 10,000 devices with the same sensitivity and false positive rate. Vary only the number of faulty devices. Which row has more true alarms than false alarms?",
            """for faults in [100, 200, 500, 1000]:
    correct = faults * 95 // 100
    false = (10000 - faults) * 3 // 100
    probability = correct / (correct + false)
    print(f"{faults/100:g}%", correct, false,
          f"{probability:.1%}", sep=" | ")""",
            ("Faults", "True", "False", "Fault given alarm"),
            [("1%", 95, 297, "24.2%"), ("2%", 190, 294, "39.3%"),
             ("5%", 475, 285, "62.5%"), ("10%", 950, 270, "77.9%")],
            "At 5% and 10%, the true alarms outnumber the false ones. Solve 0.95p > 0.03(1 − p) to get p > 0.03 ÷ 0.98, about 3.06%. The code uses integer division because every chosen group produces whole counts. With other rates use expected counts without rounding until the end.",
            "Change the false positive rate to 1% and recompute the crossover. Compare the revised 1% fault row with the original 2% row. Which change makes a larger difference to the fraction of useful alarms?",
        ),
        problem(
            "Should two alarms count as independent evidence?",
            "A detector has 80% sensitivity, a 10% false positive rate and a 5% fault base rate. Estimate the probability of a fault after one alarm. Estimate it after two alarms if the tests are independent given fault status. What if the second alarm is a duplicate message?",
            "For independent tests within each group, multiply the two probabilities of an alarm before combining the groups.",
            "For one alarm, the faulty contribution is 0.05 × 0.8 = 0.04. The working contribution is 0.95 × 0.1 = 0.095. The fraction of true alarms is 0.04 ÷ 0.135 ≈ 29.63%.",
            "With conditional independence the contributions are 0.05 × 0.8² = 0.032 and 0.95 × 0.1² = 0.0095. The posterior is 0.032 ÷ 0.0415 ≈ 77.11%. A duplicate conveys no new information, so the probability stays at 29.63%. Shared sensor noise can also make two detector outputs dependent. Check the joint rates on labeled cases.",
        ),
    ),
    "spread": session(
        "Compute dispersion from raw values, pool two groups correctly and explain what a standardized score tells you.",
        explain(
            "Why the denominator depends on the question",
            "Subtract the mean from each observation. The deviations add to zero, so their average cannot distinguish a tight group from a scattered one. Squaring them makes large deviations count heavily. The square root of their mean square is the population standard deviation, expressed in the original units.",
            "For a complete set of observations, dividing by n describes that set. If you have an independent sample from a larger population and want an unbiased estimate of its variance, divide the squared deviations by n − 1. The fitted sample mean uses up one degree of freedom. Once the first n − 1 deviations are known, the last is fixed by their sum.",
            "The correction has a quantitative explanation. The sum of squared deviations around the sample mean equals the sum around the true mean minus n times the squared error of the sample mean. For independent draws with variance σ², the expected first sum is nσ² and the mean has variance σ²/n. Subtracting leaves (n − 1)σ². This argument estimates variance. Taking the square root can still introduce bias.",
        ),
        worked(
            "Combine two sensors without losing the gap between them",
            "Sensor A reads 2 and 4. Sensor B reads 8 and 10. Treat the four numbers as the population you want to describe.",
            [
                "The means are 3 and 9. Within either sensor the deviations are −1 and 1, giving variance 1.",
                "The pooled mean is 6. The four deviations are −4, −2, 2 and 4. Their squares add to 40. The pooled variance is 10 and the standard deviation is √10.",
                "Split the pooled variation into two sources. The average within-sensor variance is 1. The two sensor means are each three units from the pooled mean, so the variance of the group means is 9. Together they give 10.",
                "For a reading of 8 from B, the pooled standardized value is 2 ÷ √10 ≈ 0.63. Relative to B alone it is −1. A reading can be high for the fleet and low for its sensor.",
            ],
            "For unequal group sizes, weight both components by their population fractions. A simple average of group variances misses systematic differences between the group means.",
        ),
        experiment(
            "What changes when a sensor is recalibrated?",
            "Keep a training set [2, 4, 8, 10] and a new reading of 12. Shift every value, rescale it, or reverse the sign. Predict which transformations preserve the standardized reading.",
            """from statistics import mean, pstdev
train = [2, 4, 8, 10]
for name, a, b in [("Original", 1, 0), ("Offset", 1, 100),
                   ("Double", 2, 0), ("Reverse", -1, 0)]:
    data = [a*x + b for x in train]
    mu, sd = mean(data), pstdev(data)
    z = (a*12 + b - mu) / sd
    print(name, mu, f"{sd:.2f}", f"{z:.2f}", sep=" | ")""",
            ("Change", "Mean", "Std. dev.", "New z"),
            [("Original", 6, "3.16", "1.90"), ("Offset", 106, "3.16", "1.90"),
             ("Double", 12, "6.32", "1.90"), ("Reverse", -6, "3.16", "-1.90")],
            "The offset cancels after centering. Multiplication scales deviations by a and the standard deviation by |a|. The standardized value keeps its magnitude for any nonzero a, and its sign flips when a is negative. The calculation uses the training mean and standard deviation for the new point.",
            "Set the scale to zero. Handle the resulting constant input explicitly. Next, rescale the training data but leave the new reading unchanged. Trace why a units mismatch changes the reported z-score.",
        ),
        problem(
            "A larger group changes the pooled result",
            "Three devices in group A have mean 4 and population variance 2. One device in B reads 12. Find the overall mean and variance without making up the readings in A. How far is B from the pooled mean in standard deviations?",
            "Use weights 3/4 and 1/4. Combine within-group variation with the squared distances of the group means from the pooled mean.",
            "The mean is (3 × 4 + 12) ÷ 4 = 6. Within-group variance contributes 3/4 × 2 = 1.5. The single device contributes zero within-group variation. Between groups the contribution is 3/4 × (4 − 6)² + 1/4 × (12 − 6)² = 12.",
            "The total is 13.5 and B’s standardized reading is 6 ÷ √13.5 ≈ 1.63. You can standardize it against the fleet. Its own group has zero spread, so a standardized value within B is undefined.",
        ),
    ),
    "derivatives": session(
        "Use a local slope to predict a loss change and check a gradient by perturbing one coordinate at a time.",
        explain(
            "From a finite difference to a derivative",
            "A derivative at x is the limit of the change in output divided by the change in input as the input step approaches zero. A positive derivative means a sufficiently small positive step raises the function. For a step Δx, the first-order prediction is f(x + Δx) ≈ f(x) + f′(x)Δx. The approximation can break down over a long step.",
            "A gradient collects one partial derivative per parameter. To measure the derivative for one parameter, freeze the others. To estimate a change along a vector v, take the dot product of the gradient with v. The units of each partial derivative are loss units per unit of its parameter.",
            "A centered difference uses a point on each side. For a smooth curve the leading curvature terms cancel, often making it more accurate than a one-sided estimate. Very small steps can lose accuracy when two almost equal floating-point numbers are subtracted. Check a range of step sizes when debugging an implementation.",
        ),
        worked(
            "Predict a change in a two-parameter model",
            "One training example has input 3 and target 7. The model predicts wx + b. Use L = ½(wx + b − 7)² at w = 1 and b = 2.",
            [
                "The prediction is 5 and the residual, prediction minus target, is −2. The loss is 2. The derivative of half the squared residual with respect to the residual is the residual itself.",
                "Increasing w by one changes the prediction by 3. Increasing b by one changes it by 1. The chain rule therefore gives ∂L/∂w = −2 × 3 = −6 and ∂L/∂b = −2.",
                "Try Δw = 0.1 and Δb = −0.1. The predicted loss change is −6 × 0.1 + (−2) × (−0.1) = −0.4. The first-order estimate of the new loss is 1.6.",
                "The exact new prediction is 5.2. Its loss is ½ × 1.8² = 1.62. The difference of 0.02 is half the square of the output change, 0.2. It is a second-order term.",
            ],
            "The gradient identifies a locally helpful direction. To decide how far to move, check the loss after the step. A small predicted improvement can disappear when the local slope changes quickly.",
        ),
        experiment(
            "How does the step size affect a numerical gradient?",
            "At x = 2 the derivative of x³ − 2x is 10. Compare forward and centered differences. Predict the error when the step shrinks by a factor of ten.",
            """def f(x):
    return x**3 - 2*x

x = 2
for h in [1, 0.1, 0.01, 0.001]:
    forward = (f(x+h) - f(x)) / h
    centered = (f(x+h) - f(x-h)) / (2*h)
    print(h, f"{forward:.6f}", f"{centered:.6f}", sep=" | ")""",
            ("Step", "Forward", "Centered"),
            [(1, "17.000000", "11.000000"), (0.1, "10.610000", "10.010000"),
             (0.01, "10.060100", "10.000100"), (0.001, "10.006001", "10.000001")],
            "Expand the cube at x = 2. The forward estimate is 10 + 6h + h². The centered one is 10 + h². Reducing h by ten reduces the centered error by a factor of 100 in exact arithmetic. The final digits depend on the precision of the computation.",
            "Append 1e-8 and 1e-16 to the step list. Check whether x + h and x − h still differ from x. Now use abs(x) at zero. Does a stable centered estimate prove that a derivative exists?",
        ),
        problem(
            "Can a zero estimate hide a corner?",
            "A loss is L(w) = |w| at w = 0. Evaluate the forward, backward and centered differences for any positive h. An engineer declares the gradient zero after seeing the centered estimate. What would you tell them?",
            "Evaluate L(h), L(0) and L(−h) separately. Compare the two one-sided slopes as h shrinks.",
            "The forward quotient is (h − 0)/h = 1. The backward quotient is (0 − h)/h = −1. The centered quotient is (h − h)/(2h) = 0. All three values stay fixed as h shrinks.",
            "The left and right slopes disagree, so the ordinary derivative does not exist at zero. The centered estimate averages slopes that cancel. Zero is a valid subgradient for this convex loss, meaning it supplies a supporting line there. State which convention your optimization code uses at the corner.",
        ),
    ),
    "gradient-descent": session(
        "Derive a stable step size for a quadratic loss and diagnose slow progress when two directions have different curvature.",
        explain(
            "A step can be downhill and still overshoot",
            "Gradient descent uses the slope at the current point. The negative gradient gives the steepest local decrease per unit Euclidean distance. It says little about the slope at the far end of a long step. The learning rate controls the distance traveled for a given gradient.",
            "Consider L(w) = ½a(w − c)² with curvature a > 0 and minimum c. The gradient is a(w − c). Subtract η times the gradient. The new error relative to c is (1 − ηa) times the old error. A positive multiplier below one means a smaller error on the same side. A negative multiplier changes sides.",
            "The distance contracts exactly when |1 − ηa| < 1, or 0 < η < 2/a. At η = 1/a the coordinate lands at the minimum in one step. This calculation assumes a fixed quadratic and exact gradients. A different loss or a noisy gradient can change the behavior.",
        ),
        worked(
            "One learning rate, two different directions",
            "Use L(x, y) = (x² + 2y²)/2, the surface in the 3D lab. Start at (2, 1). Its gradient is (x, 2y) and the initial loss is 3.",
            [
                "With η = 0.5 the update gives (2 − 1, 1 − 1) = (1, 0). The loss is 0.5. The y coordinate reaches zero at once. The x coordinate halves on every step.",
                "With η = 0.75 the new point is (0.5, −0.5). The loss is (0.25 + 0.5)/2 = 0.375. The y coordinate crosses the minimum and its distance still shrinks.",
                "With η = 1 the update gives (0, −1). The loss falls to 1. Later steps alternate between y = 1 and y = −1 with no further improvement. The initial decrease can hide an unstable choice.",
                "For both coordinates to contract, enforce the stricter upper bound 2/2 = 1. At η = 2/3 both contraction factors have magnitude 1/3. This balances the two directions for this particular surface.",
            ],
            "In a narrow valley, the steep direction can set a very small safe step for the flat direction. Inspect individual coordinates and the loss curve together. Scaling input features can change the curvature of a regression objective.",
        ),
        experiment(
            "Read a loss curve across learning rates",
            "Predict whether each run converges before comparing the loss after one and eight steps. All runs start at (2, 1).",
            """for rate in [0.25, 0.5, 0.75, 1.0, 1.1]:
    x, y = 2.0, 1.0
    losses = []
    for _ in range(8):
        x -= rate * x
        y -= rate * 2*y
        losses.append((x*x + 2*y*y) / 2)
    print(rate, f"{losses[0]:.4f}", f"{losses[-1]:.4f}",
          sep=" | ")""",
            ("Rate", "Step 1", "Step 8"),
            [(0.25, "1.3750", "0.0201"), (0.5, "0.5000", "0.0000"),
             (0.75, "0.3750", "0.0000"), (1.0, "1.0000", "1.0000"),
             (1.1, "1.4600", "18.4884")],
            "At 1.1 the system first improves, then diverges along y. At 0.5 and 0.75, four decimal places conceal a difference. Print with more precision to see that the coordinate that shrinks most slowly controls the later loss.",
            "Insert 2/3 as a learning rate and print the final loss in scientific notation. Repeat with y = 0 at the start. Why can a run on that axis appear safe even with rate 1.1?",
        ),
        problem(
            "Diagnose a misleading first step",
            "A model has L(u, v) = ½(u² + 10v²). Start at (10, 0.1). A teammate chooses η = 0.25 because the first loss decreases. Calculate the first update and decide whether the iterates converge. Give a fixed rate that halves the magnitude of v without changing its sign.",
            "Write the multipliers for u and v separately. A small initial coordinate can grow for many steps before it dominates the loss.",
            "The gradient is (10, 1). The first update gives (7.5, −0.15). The loss drops from 50.05 to (56.25 + 0.225)/2 = 28.2375. The u multiplier is 0.75 and the v multiplier is −1.5.",
            "The v coordinate grows in magnitude by 50% per step and flips sign. Its squared contribution eventually dominates. Set 1 − 10η = 0.5 to get η = 0.05. Then u shrinks by a factor of 0.95 and v by 0.5. Both converge, with slower progress along u.",
        ),
    ),
}
