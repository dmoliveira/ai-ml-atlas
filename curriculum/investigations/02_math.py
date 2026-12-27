from . import checkpoint, investigation, trace


STUDIES = {
    "dot-product": investigation(
        "Separate forward motion from sideways drift",
        (
            "A robot should travel along a rail that points two meters east for every meter north. Its measured displacement was six meters east and two north. Did it move in the correct direction? An ordinary dot product measures alignment and magnitude together, so a large positive score can coexist with a sideways error.",
            "Represent the desired direction by u and the observation by x. A point on the line through the origin has coordinates c times u for some scalar c. To estimate the robot’s progress, look for the point on the line closest to x. The difference x − cu is the residual.",
            "The closest point has a residual perpendicular to the line. Any remaining component parallel to u could be removed by moving along the line. That gives the equation u · (x − cu) = 0. Use it to recover both the progress and the error.",
        ),
        ("Vector", "East (m)", "North (m)"),
        [("Route u", 2, 1), ("Motion x", 6, 2)],
        [
            checkpoint(
                "Measure alignment",
                "Start with the signed product. Eastward and northward motion contribute separately. If the robot reversed its movement, both contributions would change sign.",
                "What is the dot product x · u in square meters?",
                14,
                "Multiply across the two east coordinates and across the two north coordinates.",
                "The product is 6 × 2 + 2 × 1 = 14. Its positive sign tells us that the displacement makes an acute angle with the route.",
                "A longer vector describing the same route would give a larger product. We need to account for the length of u before interpreting this as progress.",
            ),
            checkpoint(
                "Find the closest point on the line",
                "Expand the perpendicularity equation. It gives u · x − c(u · u) = 0. The scalar c therefore measures how many multiples of u to move. One multiple of u has length √5 meters.",
                "What is the coefficient c for the projection of x onto u?",
                2.8,
                "Divide the first result by the dot product of u with itself.",
                "The denominator is 2² + 1² = 5. The best coefficient is 14/5 = 2.8. Multiply by u to get the closest point (5.6, 2.8).",
                "The actual distance along the route is 2.8√5 ≈ 6.261 meters. A coefficient of 2.8 is a count of route vectors. It would change if you described the direction using a different length.",
            ),
            checkpoint(
                "Quantify the off-route motion",
                "Subtract the projected point from the observed displacement. A squared distance is a sum of squared coordinate differences. It avoids an extra square root when comparing two routes.",
                "What is the squared distance of the observation from the line, in square meters?",
                0.8,
                "The two residual coordinates have opposite signs. Square each one before adding.",
                "The residual is (0.4, −0.8). Its squared length is 0.16 + 0.64 = 0.8. Its product with the direction is 0.4 × 2 − 0.8 × 1 = 0, as required.",
                "As a second check, the squared length of x is 40. The projected part has squared length 2.8² × 5 = 39.2. Perpendicular components add in squared length, giving 39.2 + 0.8 = 40.",
            ),
        ],
        (
            "Change the route description",
            "A colleague represents the same line by (4, 2). Predict what happens to the product, coefficient, projected point and squared error. What if the route vector is zero?",
            "The product doubles to 28 and the denominator quadruples to 20. The coefficient halves to 1.4. The projected point and the residual stay fixed. This scaling check is useful when testing a projection function.",
            "A zero direction has no line to project onto. It also makes the denominator zero. A function can reject it explicitly or define a separate convention for projecting onto the single point at the origin.",
        ),
        """x, u = (6, 2), (2, 1)
product = sum(a * b for a, b in zip(x, u))
scale = product / sum(b * b for b in u)
residual = [a - scale * b for a, b in zip(x, u)]
answers = product, scale, sum(v * v for v in residual)""",
        trace(
            "[12, -2] 10",
            "Rotate (3, 2) by a quarter turn to get (−2, 3). The contributions are −6 and 6. Their sum is zero. The vector (2, −3) works too. A test using the zero vector alone would miss an error that accidentally drops one of the two coordinates.",
            (2, "The assertion verifies that every feature has a matching weight. A pairwise calculation with zip would otherwise ignore any unmatched tail."),
            (3, "The first pair is (3, 4) and the second is (2, −1). Multiplication gives a positive contribution of 12 and a negative one of −2. Keeping this intermediate list makes the sign of each contribution visible."),
            (4, "The sum gives one score. Two different weight vectors can produce the same score on a single input. For example, (2, 2) also gives 10 here."),
        ),
    ),
    "matrix-maps": investigation(
        "When can two layers become one?",
        (
            "A small sensor model receives three readings. Its first layer compresses them into two quantities. The second combines those quantities into a scalar. A developer wants to save work by multiplying the two sets of weights together before an input arrives.",
            "Use row vectors throughout. For an input x of shape 1 × 3, the first weight matrix W has shape 3 × 2. The next matrix v has shape 2 × 1. The product (xW)v is a single score. Matrix multiplication is associative, so x(Wv) gives the same result when both layers are linear.",
            "The table pairs the three readings with the two columns of W. The final layer weights are 2 and −1. There are no biases. Follow the two paths through the model, then decide whether the shortcut still works after an activation.",
        ),
        ("Feature", "x", "Column 1", "Column 2"),
        [("A", 2, 1, 0), ("B", 3, 0, 2), ("C", 4, -1, 1)],
        [
            checkpoint(
                "Compute the hidden coordinates",
                "The first output compares A with C. The second combines twice B with C. You can read those relationships straight from the weight columns.",
                "What is the first hidden coordinate for this input?",
                -2,
                "Take the product of x with the first weight column [1, 0, −1].",
                "The first coordinate is 2 × 1 + 3 × 0 + 4 × (−1) = −2. The second is 2 × 0 + 3 × 2 + 4 × 1 = 10. The hidden row is [−2, 10].",
                "The negative sign carries information about which sensor was larger. It will matter if a later operation treats negative coordinates differently.",
            ),
            checkpoint(
                "Fuse the linear layers",
                "The jth fused weight is the dot product of row j of W with v. Its value describes how one unit of the corresponding input affects the final score, holding the other readings fixed.",
                "What score does the fused model assign to this input?",
                -14,
                "First compute the three entries of Wv. Multiply the result by the input row.",
                "The fused weights are [2, −2, −3]. The score is 2 × 2 − 3 × 2 − 4 × 3 = −14. Using the hidden row gives 2 × (−2) − 10 = −14 as well.",
                "With fixed weights and a large batch, the three fused weights can be reused for every example. A change to either layer requires recomputing them.",
            ),
            checkpoint(
                "Insert a nonlinear operation",
                "A rectified linear unit, or ReLU, maps each negative coordinate to zero and leaves positive ones alone. Apply it immediately after the first layer. The second layer still uses [2, −1].",
                "By how much does the score increase when you insert the ReLU for this input?",
                4,
                "Replace the negative hidden coordinate with zero and subtract the old score from the new one.",
                "The activated row is [0, 10]. The score becomes 2 × 0 − 10 = −10. The increase is −10 − (−14) = 4.",
                "The change depends on which hidden coordinates are negative. A shortcut that multiplies the weights together and omits the activation would give the wrong answer here.",
            ),
        ],
        (
            "Prove that a single linear layer cannot do the job",
            "Negate all three readings. What is the activated model’s response to −x? Compare it with the negative of its response to x. What does this tell you about the shortcut?",
            "The hidden row changes to [2, −10]. ReLU produces [2, 0], giving score 4. The negative of the score on x would be 10. Every linear map obeys f(−x) = −f(x), so no single linear map can reproduce both predictions.",
            "On a restricted region where the signs never change, the same activation pattern can be folded into the weights. A model that operates across several sign patterns needs to account for the boundaries between regions.",
        ),
        """x = [2, 3, 4]
w = [[1, 0], [0, 2], [-1, 1]]
v = [2, -1]

def dot(a, b):
    return sum(u * t for u, t in zip(a, b))

hidden = [dot(x, col) for col in zip(*w)]
fused = [dot(row, v) for row in w]
score = dot(x, fused)
activated = dot([max(0, h) for h in hidden], v)
answers = hidden[0], score, activated - score""",
        trace(
            "[7, 4]\n[3, 12]",
            "Add 1 to the first row of W and −1 to the second as a new final column. The rows become [3, 0, 1] and [1, 4, −1]. The outputs become [7, 4, 1] and [3, 12, −3]. The number of observations is still two.",
            (2, "Both matrices have two rows and two columns, but the shared dimension is the number of features. Each row of X is a separate input. Each column of W gives the weights for one output."),
            (3, "The outer loop takes the inputs [2, 1] and [0, 3] in turn. A fresh set of column pairs must be available on each iteration."),
            (5, "Unpacking W passes its two rows to zip. That yields the columns (3, 1) and (0, 4). The second row of X gives 0 × 3 + 3 × 1 = 3 and 0 × 0 + 3 × 4 = 12."),
        ),
    ),
    "conditional-probability": investigation(
        "Follow a parcel through two rounds of inspection",
        (
            "A sorting center has a fast inspection and a slower second check. The second check is performed only after the first one flags a parcel. A manager wants to know what a double alert means and how many damaged parcels still leave the center.",
            "This is a conditional sampling problem. The second inspector sees a population selected by the first inspector. Its false alarm rate among inspected parcels may differ from the rate it would have on all incoming parcels. Use the observed counts within the selected population.",
            "The center audits the actual condition of all 500 parcels, including those that pass. A parcel is held only if both inspections raise an alert. The last column counts parcels already included in the first alert column.",
        ),
        ("Condition", "Arrivals", "First alert", "Both alerts"),
        [("Damaged", 50, 40, 36), ("Sound", 450, 45, 5)],
        [
            checkpoint(
                "Find the base rate after the first inspection",
                "Imagine choosing one flagged parcel uniformly at random. The first alert is now known. Only the flagged column belongs in the denominator.",
                "What percentage of first alerts concern damaged parcels? Enter a percentage from 0 to 100.",
                100 * 40 / 85,
                "There are 40 damaged parcels and 45 sound parcels among the first alerts.",
                "There are 85 first alerts. The probability of damage given an alert is 40/85 ≈ 0.471, or 47.059%. Before either check the rate was 50/500 = 10%.",
                "The first inspector catches 40/50 = 80% of damaged parcels. That percentage asks about an entirely different population. Draw the denominator before interpreting either rate.",
            ),
            checkpoint(
                "Account for selection in the second test",
                "The final queue contains only parcels flagged twice. We can reconstruct its composition directly from the observed joint counts. No assumption of independence is needed.",
                "What percentage of the final queue is damaged? Enter a percentage from 0 to 100.",
                100 * 36 / 41,
                "Use the 36 damaged parcels and the five sound parcels in the final queue.",
                "There are 41 double alerts. Of them, 36 are damaged. The fraction is 36/41 ≈ 0.878, or 87.805%. The second inspection clears 40 of the original false alerts.",
                "You can also start with the population of 85 alerts. Within it the second check keeps 36/40 of damaged parcels and 5/45 of sound parcels. Weighting those rates by the selected group sizes recovers the same counts.",
            ),
            checkpoint(
                "Recover the missed cases",
                "The final queue is much more concentrated in damaged parcels. To evaluate the entire process, account for the parcels released by each decision. The first check may pass a parcel the second check would have caught.",
                "How many damaged parcels leave the center without being held?",
                14,
                "Count both the damaged parcels that never reached the second inspector and those that passed it.",
                "Ten damaged parcels passed the first inspection. Another four passed the second. The total released is 10 + 4 = 14. The held fraction among all damaged parcels is 36/50 = 72%.",
                "The second test reduces unnecessary holds from 45 to five. It also releases four additional damaged parcels. Whether to require both alerts depends on the cost of each kind of error.",
            ),
        ],
        (
            "What if the second check simply copies the first?",
            "A new system sends every flagged parcel to an identical deterministic detector with the same input. If all detection results repeat, what fraction of the final queue is damaged?",
            "All 85 original alerts would survive. The fraction damaged stays 40/85. Repeating the same observation provides no additional evidence about a particular parcel.",
            "To estimate the benefit of an independent check, record agreement on both damaged and sound parcels. An assumption about independence should be tested within each condition because both inspectors might miss the same kind of damage.",
        ),
        """damaged, sound = (50, 40, 36), (450, 45, 5)
first = damaged[1] + sound[1]
both = damaged[2] + sound[2]
answers = (100 * damaged[1] / first,
           100 * damaged[2] / both,
           damaged[0] - damaged[2])""",
        trace(
            "0.3",
            "With a prior of 0.2, the damaged contribution is 0.18 and the sound contribution is about 0.03429. The posterior rounds to 0.840. More of the beeps now come from damaged parcels even though the detector’s two conditional rates are unchanged.",
            (3, "Out of 1,000 parcels, 20 are damaged. The 18 detected cases supply sensitivity. The 42 false alerts belong to the other 980 parcels. These denominators specify the conditions."),
            (4, "The two products are joint probabilities. The first contributes 0.018, the second contributes 0.042. Adding them gives a beep rate of 0.06 across all parcels."),
            (5, "The numerator is the damaged share of all arrivals that beep, 0.018. Dividing by the total beep share gives 0.018/0.06 = 0.3. You can check this by counting 18 damaged parcels among 60 beeps."),
        ),
    ),
    "spread": investigation(
        "Can an outlier hide itself?",
        (
            "A temperature sensor normally reports values around five degrees above ambient. An engineer flags values more than three standard deviations above the mean. A new reading of 28 looks extreme. The engineer recomputes the mean and spread with the new reading included and the alarm disappears.",
            "This is a consequence of how the reference is chosen. An unusually large value raises the mean and increases the denominator in its own standardized score. Measuring a new observation against a fixed reference asks whether it departs from earlier behavior.",
            "Use a population standard deviation, so the squared deviations are divided by the number of readings. The first five observations define the original reference. Treat the final row as a separate reading until you are asked to include it.",
        ),
        ("Time", "Difference (°C)"),
        [("t1", 2), ("t2", 4), ("t3", 5), ("t4", 6), ("t5", 8), ("t6", 28)],
        [
            checkpoint(
                "Build the first reference",
                "The reference is symmetric around five. Center each value and square its distance from the mean. Squaring gives larger deviations more influence on the spread.",
                "What is the population standard deviation of the first five readings, in degrees Celsius?",
                2,
                "The centered readings are −3, −1, 0, 1 and 3. Average the squares before taking a square root.",
                "The squared deviations add to 9 + 1 + 0 + 1 + 9 = 20. The variance is 20/5 = 4 square degrees. The standard deviation is √4 = 2 degrees.",
                "The original alarm boundary is 5 + 3 × 2 = 11 degrees. A value exactly at eleven would fail the strict greater-than test.",
            ),
            checkpoint(
                "Score the new reading",
                "A standardized score measures signed distance from the reference mean in units of the reference standard deviation. It has no temperature unit.",
                "How many reference standard deviations above the original mean is 28?",
                11.5,
                "Use the original mean and standard deviation. The new reading enters only in the numerator.",
                "The difference from the mean is 23. Dividing by two gives 11.5. The reading is far beyond the original three-standard-deviation limit.",
                "The number 11.5 describes a distance. Turning it into a probability of failure would require a model for how readings vary and evidence that it applies here.",
            ),
            checkpoint(
                "Let the reading change its own reference",
                "Refit the reference on all six observations. A convenient identity for variance is the mean of the squares minus the square of the mean. It follows by expanding each squared deviation and averaging.",
                "What is the new standardized score of 28? Round to three decimal places.",
                115 / (2765 ** 0.5),
                "All six values sum to 53 and their squares sum to 929. Calculate the new mean and variance first.",
                "The mean is 53/6. The variance is 929/6 − (53/6)² = 2765/36. The numerator for the score is 28 − 53/6 = 115/6. Dividing by the standard deviation gives 115/√2765 ≈ 2.187.",
                "The score now falls below three, so the alarm clears. The reading itself stayed at 28. Its contribution to the mean and spread changed how unusual it appeared. This effect is called masking.",
            ),
        ],
        (
            "How large can a standardized training value be?",
            "Suppose a group has five readings, four identical ordinary values and one larger value. Can the largest standardized score exceed two when the same group supplies the mean and population standard deviation?",
            "Let the high reading exceed the others by d. The mean is d/5 above the four ordinary readings. Their centered values are −d/5 and the high value is 4d/5. The variance is 4d²/25, so the standard deviation is 2d/5.",
            "The largest score is exactly two for every positive d. In the five-row replacement example [2, 4, 5, 6, 28] the mean is 9, the variance is 92 and the high reading scores 19/√92 ≈ 1.981. A strict alarm above two would miss it.",
        ),
        """from statistics import mean, pstdev

ref = [2, 4, 5, 6, 8]
reading = 28
updated = ref + [reading]

def z(x, values):
    return (x - mean(values)) / pstdev(values)

answers = pstdev(ref), z(reading, ref), z(reading, updated)""",
        trace(
            "2 -1.0\n6 1.0\n8 2.0",
            "Scaling all three readings by 100 multiplies the mean and standard deviation by 100. The standardized outputs remain −1, 1 and 2. On a constant training column the fallback zero erases every departure. Decide whether to drop that feature or handle changes separately.",
            (3, "The training mean is 4. Both observations are two units from it, so the population standard deviation is 2. The new observation is absent from this fit."),
            (4, "List addition creates a sequence of three readings to inspect. It leaves the original training list unchanged. Recomputing the mean inside this loop would change the scale of the comparison."),
            (5, "Each value is centered and divided by the stored spread. The conditional expression avoids division by zero. Returning zero for a constant column is a convention that deserves a separate test."),
        ),
    ),
    "derivatives": investigation(
        "Find the slope of a two-parameter model",
        (
            "A calibration model predicts ŷ = wx + b. The slope w adjusts how strongly the model responds to an input. The intercept b adds a constant correction. You want to know which knob to turn to reduce a set of errors.",
            "Use a loss equal to half the mean squared error. The factor of one half cancels the two from differentiating a square. If the prediction error is e = wx + b − y, the derivative of ½e² with respect to e is e. The chain rule then multiplies e by the sensitivity of the prediction to the parameter.",
            "At w = 1 and b = 1, use the three observations below. Keep one parameter fixed while differentiating with respect to the other. All readings are in standardized units for this exercise.",
        ),
        ("Observation", "Input x", "Target y"),
        [("A", -1, 1), ("B", 0, 1), ("C", 2, 5)],
        [
            checkpoint(
                "Compute the loss at the starting point",
                "The sign convention matters for gradients. Use prediction minus target throughout. Squaring removes the signs in the loss, but you will need them again for the next calculation.",
                "What is half the mean squared error at w = 1 and b = 1?",
                5 / 6,
                "The predictions are 0, 1 and 3. Find the signed errors, then square them.",
                "The errors are −1, 0 and −2. Their squares sum to 5. Divide by three observations and then by two to get 5/6 ≈ 0.833.",
                "The largest contribution comes from C. A small change in its prediction would change that term more than the same change in the prediction for B, which currently has zero error.",
            ),
            checkpoint(
                "Differentiate the slope",
                "Increasing w by a small amount h changes each prediction by hx. For a negative input, increasing w lowers the prediction. For a zero input, changing w does nothing. The derivative of the loss with respect to w is the mean of ex.",
                "What is the partial derivative with respect to w at the starting point?",
                -1,
                "Multiply each signed error by its own input. Average the three products.",
                "The contributions are (−1)(−1) = 1, 0 × 0 = 0 and (−2) × 2 = −4. Their mean is −3/3 = −1. A small increase in w lowers the total loss.",
                "The first observation alone would favor reducing w. The larger negative contribution from C determines the sign of the average gradient. Looking only at the signs of the errors would miss this conflict.",
            ),
            checkpoint(
                "Differentiate the intercept",
                "A change in b moves every prediction by the same amount. The sensitivity of each prediction to b is one. For this parameter the derivative is simply the mean signed error.",
                "What is the partial derivative with respect to b at the same point?",
                -1,
                "Use the errors −1, 0 and −2 without multiplying by the feature values.",
                "The sum of the errors is −3. Its mean is −1. The gradient in the order (w, b) is (−1, −1). Increasing either parameter slightly while holding the other fixed lowers the loss.",
                "The two partial derivatives happen to be equal here. Their calculations differ. A useful debugging test is to set every feature to zero, which forces the slope derivative to vanish while the intercept can still learn.",
            ),
        ],
        (
            "Check the slope with two function calls",
            "Keep b at one and evaluate the loss at w = 0.5 and w = 1.5. Does the centered difference at w = 1 agree with the analytic derivative? Why is the agreement exact in real arithmetic?",
            "At 0.5 the errors are −0.5, 0 and −3, giving 9.25/6. At 1.5 they are −1.5, 0 and −1, giving 3.25/6. The difference divided by the spacing of one is −1.",
            "For a quadratic, the same second-order contribution appears on both sides of the center and cancels in the subtraction. Higher powers can leave a finite-step error. Try the same comparison on a cubic before trusting a large step size.",
        ),
        """points = [(-1, 1), (0, 1), (2, 5)]
w, b = 1, 1
errors = [w*x + b - y for x, y in points]
n = len(errors)
loss = sum(e*e for e in errors) / (2*n)
dw = sum(e*x for e, (x, y) in zip(errors, points)) / n
db = sum(errors) / n
answers = loss, dw, db""",
        trace(
            "0.1 3.999999999999986 expected 4\n1e-05 3.9999999998485687 expected 4\n1e-16 0.0 expected 4",
            "At x = 1 the analytic slope is −4. At x = 3 the derivative is zero and the symmetric difference is also zero. The tiny step at x = 5 gives a misleading zero because both inputs round to 5. Check more than one step size.",
            (2, "The function squares the distance from 3. Its derivative is twice the signed distance. At 5 the loss is 4 and the slope also happens to be 4."),
            (5, "The loop uses progressively smaller offsets around a fixed point. Each pair of function calls is separated by 2h. The number 1e-5 denotes one hundred-thousandth."),
            (7, "At the first step the loss difference is about 0.8 and the spacing is 0.2. The tiny discrepancies from four come from floating-point arithmetic. When both inputs round to the same value, subtracting the losses produces exactly zero."),
        ),
    ),
    "gradient-descent": investigation(
        "Find a step that actually lowers the loss",
        (
            "A model has one weight w and two observations. Its prediction is wx, and the training loss is the sum of squared errors. A teammate proposes a learning rate of 0.25 because it worked on a different quadratic. You can test the proposal with one step.",
            "A gradient gives a direction for a small change. The loss along that direction can curve upward as you move. A line search evaluates candidate step lengths while keeping the direction fixed. A simple version starts with a proposed rate and halves it whenever the loss fails to decrease.",
            "The two rows below give L(w) = (w − 2)² + (2w − 10)². Start at w = 4. For this small problem you can evaluate the loss at each candidate directly and compare the step with the exact minimizer.",
        ),
        ("Example", "Input x", "Target y"),
        [("A", 1, 2), ("B", 2, 10)],
        [
            checkpoint(
                "Compute the search direction",
                "Each squared error contributes twice the error times the input. The second row’s input is twice as large as the first, so a change of one unit in w moves its prediction twice as far.",
                "What is the gradient of the total loss at w = 4?",
                -4,
                "The two errors are 2 and −2. Multiply them by their inputs and by two.",
                "The first derivative contribution is 2 × 2 × 1 = 4. The second is 2 × (−2) × 2 = −8. The gradient is −4. The descent direction therefore points toward larger weights.",
                "The initial loss is 2² + (−2)² = 8. The errors cancel when added directly, but their gradients do not cancel because the input sensitivities differ.",
            ),
            checkpoint(
                "Test the proposed learning rate",
                "The trial weight is the original weight minus the learning rate times the gradient. Compute a fresh loss at that trial point. Keep the original weight until you decide whether to accept the trial.",
                "What loss would you obtain with a learning rate of 0.25?",
                9,
                "First find the proposed weight. Then predict both targets again.",
                "The proposed weight is 4 − 0.25 × (−4) = 5. The predictions are 5 and 10. The errors are 3 and zero, so the loss is 9. The trial increases the loss by one.",
                "This is a reason to reject the trial under a decrease rule. The update improved the second example but made the first example worse by enough to outweigh that gain.",
            ),
            checkpoint(
                "Retry from the original point",
                "Halve the rate to 0.125. Keep the gradient at −4 because the first trial was rejected. A retry from the rejected point would follow a different search direction.",
                "How much does the loss decrease from its starting value after this retry?",
                0.75,
                "The new weight is halfway between 4 and 5. Evaluate the two squared errors at that point.",
                "At w = 4.5 the predictions are 4.5 and 9. The loss is 2.5² + (−1)² = 7.25. The decrease is 8 − 7.25 = 0.75, so the retry passes.",
                "The accepted point lies on the other side of the optimum. A step can cross a minimum and still improve the loss if the new point is closer to it.",
            ),
        ],
        (
            "Find the best step without trial and error",
            "Derive the exact rate for reaching the minimum in one step. What would happen to that rate if the code used the mean squared error instead of the sum?",
            "Expanding the loss gives 5w² − 44w + 104. Its derivative is 10w − 44. The minimizer is 4.4, which is 0.4 above the starting weight. The descent direction has magnitude 4, so the exact rate is 0.1.",
            "Averaging the two squared errors halves the loss and gradient. The minimizer stays at 4.4, but the new rate is 0.2. Always check how a library reduces the losses across examples before transferring a learning rate.",
        ),
        """pairs = [(1, 2), (2, 10)]
w = 4

def loss(w):
    return sum((w*x - y)**2 for x, y in pairs)

gradient = sum(2*x*(w*x - y) for x, y in pairs)
trial = loss(w - 0.25 * gradient)
retry = loss(w - 0.125 * gradient)
answers = gradient, trial, loss(w) - retry""",
        trace(
            "0 7.0 16.0\n1 5.0 4.0\n2 4.0 1.0\n3 3.5 0.25\n4 3.25 0.0625\n5 3.125 0.0156\n6 3.0625 0.0039\n7 3.0312 0.001",
            "The next errors at rates 0.5, 0.8, 1 and 1.2 are 0, −2.4, −4 and −5.6. The factors are 0, −0.6, −1 and −1.4. The second sequence alternates and shrinks. The third alternates at constant magnitude. The last grows.",
            (1, "The initial weight is four units above the minimizer at 3. The variable rate determines the size of the adjustment. The starting loss is 16."),
            (3, "Each row is printed before the update. Row zero therefore records the starting state. The printed weight and loss are rounded, while the internal variables retain their precision."),
            (4, "The derivative is 2(w − 3). Subtracting a quarter of it leaves half of the old error. The squared error becomes a quarter of its previous size. Eight updates run, but the last displayed row is the state before update eight."),
        ),
    ),
}
