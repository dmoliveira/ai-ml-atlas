from . import checkpoint, investigation, trace


STUDIES = {
    "neuron": investigation(
        "Diagnose a hidden unit that stopped learning",
        (
            "One hidden unit always outputs zero on a training batch. Its targets are positive. You computed the loss correctly, yet neither its weight nor its bias changes. Trace the derivative through the activation to locate the problem.",
            "The unit has a single input and uses z = wx + b. ReLU outputs z when z is positive and zero otherwise. Its derivative is one for positive z and zero for negative z. The examples avoid the kink at zero.",
            "Start with w = −1 and b = −1. Use the sum of half squared errors, so the derivative with respect to the output a is a − y. Compare ReLU with a leaky activation that has slope 0.1 for negative inputs.",
        ),
        ("Input x", "Target y"),
        [(1, 1), (2, 2), (3, 3)],
        [
            checkpoint(
                "Distinguish loss from activation",
                "Compute the three preactivations. They are all negative, so ReLU produces the same output for all inputs. A unit with a constant output can still have a substantial error.",
                "What is the total half squared error for this batch?",
                7,
                "The outputs are all zero. Add 1², 2² and 3² and divide by two.",
                "The preactivations are −2, −3 and −4. The total loss is (1 + 4 + 9)/2 = 7. The derivative with respect to each output is −1, −2 or −3.",
                "The target values provide a learning signal at the output. To update the weight, that signal must also pass through the activation and the linear computation.",
            ),
            checkpoint(
                "Propagate the derivative to the weight",
                "The chain rule gives the contribution (a − y) × activation derivative × x for each row. The input values are nonzero. Inspect the middle factor.",
                "What is the total derivative of the loss with respect to w for ReLU?",
                0,
                "Each preactivation lies in the flat part of ReLU.",
                "Every contribution has a factor of zero, so the weight derivative is zero. The bias derivative is also zero because its contributions replace x by one.",
                "An ordinary gradient step on this batch leaves the unit unchanged. If the same condition holds across the training set and its inputs stay fixed, the unit can remain inactive indefinitely.",
            ),
            checkpoint(
                "Let a small gradient pass through",
                "Replace ReLU by the leaky activation. The three new outputs are −0.2, −0.3 and −0.4. Each output has derivative 0.1 with respect to its preactivation.",
                "What is the new total derivative with respect to w?",
                -1.6,
                "Use (−1.2 × 1 − 2.3 × 2 − 3.4 × 3) × 0.1.",
                "The contributions are −0.12, −0.46 and −1.02. They sum to −1.60. A step of size 0.1 increases the weight from −1 to −0.84.",
                "The bias derivative is −0.69. Updating both parameters makes the preactivations less negative, although all three remain negative after this first step. Recalculate the activation region on every pass.",
            ),
        ],
        (
            "Try a different bias instead",
            "Return to ordinary ReLU and change the bias to 1.5, holding w at −1. Which examples contribute to the weight gradient now? Does the loss reach zero?",
            "The preactivations become 0.5, −0.5 and −1.5. Only the first example contributes. Its gradient is (0.5 − 1) × 1 = −0.5.",
            "The loss is (0.25 + 4 + 9)/2 = 6.625. One active observation can restore a learning signal. Track how many examples activate each unit across batches to distinguish temporary inactivity from a persistent problem.",
        ),
        """rows = [(1, 1), (2, 2), (3, 3)]
w, b = -1, -1

def evaluate(leak):
    loss = gradient = 0
    for x, y in rows:
        z = w*x + b
        slope = 1 if z > 0 else leak
        a = slope*z
        loss += (a-y)**2 / 2
        gradient += (a-y) * slope * x
    return loss, gradient

loss, relu_gradient = evaluate(0)
answers = loss, relu_gradient, evaluate(0.1)[1]""",
        trace(
            "1 (-3, 0)\n4 (0, 0)\n6 (2, 2)",
            "With the second input fixed at three and b = 1 the preactivation is x₁ − 5. The output first becomes positive at integer input six. Increasing the bias by two moves the kink from five to three, so the first positive integer input is four.",
            (3, "The dot product multiplies each input by its corresponding weight. Adding b gives the preactivation. The function returns both the preactivation and the value after ReLU."),
            (6, "The weighted sum is 2 − 6 = −4 for all three calls. The loop changes only the bias. At bias four the unit sits exactly at the kink, so its output is zero."),
        ),
    ),
    "network-shapes": investigation(
        "Catch a loss that silently compares every pair of rows",
        (
            "A network outputs one prediction per example. The model trains without a shape error, yet the predictions drift toward the average label. Inspect the shapes of the prediction and target tensors before adjusting the optimizer.",
            "Broadcasting aligns dimensions from the right. A missing leading dimension acts like a dimension of size one. If two aligned sizes differ, one must be one for broadcasting to succeed.",
            "The predictions have shape (3, 1) and the targets have shape (3,). The loss is the mean of the squared differences. The table shows which prediction belongs to which target.",
        ),
        ("Example", "Prediction", "Target"),
        [("A", 1, 1), ("B", 3, 3), ("C", 5, 6)],
        [
            checkpoint(
                "Predict the shape of the subtraction",
                "Align the column of predictions with the one-dimensional target array. The target shape behaves like (1, 3) in this subtraction. The two singleton dimensions expand in different directions.",
                "How many scalar differences does the broadcast subtraction produce?",
                9,
                "The output has three rows and three columns.",
                "The broadcast shape is (3, 3), which contains nine elements. Every prediction is compared with all three targets. Only the diagonal contains the intended pairings.",
                "The first row of the difference matrix is [0, −2, −5]. The extra errors involve targets belonging to other examples. A reduction to a scalar can hide this expanded intermediate shape.",
            ),
            checkpoint(
                "Calculate the unintended objective",
                "The second row of differences is [2, 0, −3]. The third row is [4, 2, −1]. Square every entry and divide by the total number of entries.",
                "What is the mean squared error of the broadcast matrix?",
                63 / 9,
                "The row sums of squared errors are 29, 13 and 21.",
                "The total is 29 + 13 + 21 = 63. The mean is seven. The first example contributes 29 squared-error units despite being perfectly predicted.",
                "For a fixed prediction, this objective averages its squared distance to every target. Each prediction is pulled toward the batch mean, which is 10/3 here.",
            ),
            checkpoint(
                "Restore one target per prediction",
                "Reshape the targets to (3, 1). The column dimensions now match. The subtraction has one entry per example and reduces across three values.",
                "What is the intended mean squared error?",
                1 / 3,
                "The correct pairwise errors are zero, zero and −1.",
                "Only example C has an error. The mean squared error is 1/3 ≈ 0.333. The two correctly predicted examples have zero gradient with respect to their individual predictions.",
                "For a PyTorch regression model, check pred.shape == target.shape before subtracting. If the model intentionally returns one column, reshape the labels with target.unsqueeze(1) when they have shape (B,).",
            ),
        ],
        (
            "Check the gradient as a debugging signal",
            "Compute the derivative of the unintended mean loss with respect to A’s prediction. Why can testing only a batch of size one hide the error?",
            "The three terms involving A have differences 0, −2 and −5. Differentiation gives 2(0 − 2 − 5)/9 = −14/9. A gradient step would increase a prediction that was already correct.",
            "For a batch of size one the broadcast result contains a single difference, which happens to be correct. Include a batch with distinct labels in your test and inspect the intermediate shape before reduction.",
        ),
        """from statistics import mean

prediction = [1, 3, 5]
target = [1, 3, 6]
broadcast = [[p-y for y in target] for p in prediction]
paired = [p-y for p, y in zip(prediction, target)]
all_errors = [v*v for row in broadcast for v in row]
answers = len(all_errors), mean(all_errors), mean(v*v for v in paired)""",
        trace(
            "Layer sizes: [27, 8]\nTotal parameters: 35\nFloat32 weight and bias bytes: 140",
            "Use widths [8, 6, 2] to get 54 + 14 = 68 parameters. Adding a second hidden layer of width six gives 54 + 42 + 14 = 110. Doubling the batch size changes the number of activations processed while leaving these learned parameters fixed.",
            (2, "The width list describes the input, hidden layer and output. Pairing it with a one-position shift gives the transitions 8 to 3 and 3 to 2. Each output unit has one bias in addition to its input weights."),
            (4, "The first transition contributes 9 × 3 = 27 parameters. The second contributes 4 × 2 = 8. The network has 35 trainable scalars."),
            (5, "Each float32 scalar occupies four bytes. The calculation covers stored weights and biases. A training run also needs space for intermediate activations, gradients and any optimizer state."),
        ),
    ),
    "backprop": investigation(
        "Follow a gradient through a skip connection",
        (
            "A small residual block adds its input to a transformed copy. A developer implements backpropagation for the transformed path and gets the correct weight gradient, yet earlier layers receive the wrong signal.",
            "Use h = ReLU(wx + b), z = x + h and L = (z − y)²/2. The input x reaches the loss along two paths. Its gradient is the sum of the contributions along those paths.",
            "The table describes two independent forward passes with shared parameters. Use the first row to derive the gradients. The second row tests what happens when the transformed path is inactive.",
        ),
        ("Case", "Input x", "Weight w", "Bias b", "Target y"),
        [("Active", 2, 3, -1, 4), ("Inactive", -2, 3, -1, 4)],
        [
            checkpoint(
                "Compute the upstream derivative",
                "For the active case the preactivation is 3 × 2 − 1 = 5. ReLU passes it through. Add the input to obtain the block output before computing the loss.",
                "What is the derivative of the loss with respect to z?",
                3,
                "The derivative of the half squared error is z − y.",
                "The block outputs 2 + 5 = 7, so the derivative is 7 − 4 = 3. The loss itself is 9/2. Keep these two quantities distinct during the backward pass.",
                "The addition sends the upstream derivative of three to both inputs of the sum. Each branch receives the full derivative because the partial derivative of addition with respect to either input is one.",
            ),
            checkpoint(
                "Differentiate the transformed branch",
                "The preactivation is positive, so the ReLU derivative is one. The derivative of wx + b with respect to w is x. There is only one route from w to the loss.",
                "What is the gradient of the active case’s loss with respect to w?",
                6,
                "Multiply the upstream derivative by one and then by x = 2.",
                "The gradient is 3 × 1 × 2 = 6. The bias gradient is three because its local derivative is one.",
                "The skip connection contains no w. Omitting its backward contribution would still give the correct weight gradient for this block. Checking only that parameter could miss the bug.",
            ),
            checkpoint(
                "Add both paths to the input gradient",
                "The derivative of the direct path from x to z is one. The transformed path contributes w times the activation derivative. Multiply the sum of these local derivatives by the upstream derivative.",
                "What is the total gradient with respect to x in the active case?",
                12,
                "The direct contribution is three. The transformed branch contributes 3 × 1 × 3.",
                "The two contributions are three and nine, giving 12. In the active region the whole block is z = 4x − 1, whose derivative is four. Multiplying by three confirms the result.",
                "A routine returning just nine would send a smaller gradient to preceding layers. When a value feeds several operations, its backward contributions must accumulate rather than overwrite one another.",
            ),
        ],
        (
            "Test the inactive branch",
            "For the second row, find the input gradient and the weight gradient. What signal remains when the ReLU derivative vanishes?",
            "At x = −2 the preactivation is −7 and h = 0. The output is −2. The upstream derivative is −2 − 4 = −6.",
            "The weight gradient is zero because the activation is flat. The direct path still supplies an input gradient of −6. The central difference in the program below checks this behavior if you change x to −2.",
        ),
        """x, w, b, y = 2, 3, -1, 4

def loss(x, w):
    z = x + max(0, w*x + b)
    return (z-y)**2 / 2

pre = w*x + b
upstream = x + max(0, pre) - y
local = int(pre > 0)
dw = upstream * local * x
dx = upstream * (1 + local*w)
eps = 1e-5
check = (loss(x+eps, w) - loss(x-eps, w)) / (2*eps)
assert abs(check - dx) < 1e-6
answers = upstream, dw, dx""",
        trace(
            "12.0 12.000000000256248",
            "Add (v − 1)² to the loss function. At w = 2 its derivative is 2(w − 1) = 2. The total analytic gradient is 14. The central difference should agree to within a small floating-point error.",
            (3, "The loss function takes a candidate weight v and holds the input and target fixed. At v = 2 the prediction is six and the squared error is four."),
            (5, "The analytic derivative is twice the prediction error times the input. This loss has no factor of one half, so the result is 2 × 2 × 3 = 12."),
            (7, "The numerical check estimates the slope from evaluations on either side of the current weight. The interval width is twice eps. Subtraction and rounding explain the small difference in the printed answer."),
        ),
    ),
    "minibatches": investigation(
        "Match a large batch when memory is limited",
        (
            "A network fits only three examples in memory. You want the update that a single batch of five examples would produce. Two smaller passes fit, but the last pass has fewer examples and your training loop clips the gradients.",
            "To reproduce a full-batch mean gradient, evaluate all chunks at the same parameter values. Weight each mean gradient by its share of the total example count. Apply gradient clipping once to the accumulated result.",
            "The table contains the gradient of each example with respect to a single weight. The clip rule limits the final gradient to the interval [−1, 1]. Start with weight two and use a learning rate of 0.2.",
        ),
        ("Chunk", "Example gradients", "Size"),
        [("First", "4, 4, 4", 3), ("Second", "−5, −5", 2)],
        [
            checkpoint(
                "Accumulate the correct mean",
                "The first chunk has mean four and the second has mean −5. Because the sizes differ, averaging the two means would give each example in the smaller chunk more influence.",
                "What full-batch mean gradient should the optimizer receive before clipping?",
                0.4,
                "Add all five per-example gradients and divide by five.",
                "The weighted mean is (3 × 4 + 2 × (−5))/5 = 2/5 = 0.4. The unweighted mean of the two chunk means would be −0.5.",
                "The sign changes when the weights are wrong. For mean-reduced losses, multiply the first loss by 3/5 and the second by 2/5 before calling backward on each.",
            ),
            checkpoint(
                "Apply clipping at the right point",
                "Clipping the accumulated gradient of 0.4 leaves it unchanged. Suppose the loop instead clips each chunk mean before weighting and adding the means.",
                "What gradient would that early clipping procedure produce?",
                0.2,
                "The two clipped chunk means are one and −1. Use the original chunk weights.",
                "The result is 3/5 × 1 + 2/5 × (−1) = 0.2. Clipping before the sum changes the contribution of the two large opposing gradients.",
                "Clipping is nonlinear. In a network with many parameters, clipping the norm also couples the coordinates. Accumulate all gradients before computing the norm if the desired operation is full-batch clipping.",
            ),
            checkpoint(
                "Update the parameter once",
                "Use the correctly accumulated and clipped gradient. A gradient descent step subtracts the learning rate times the gradient. The model should not update its parameters between the two forward passes.",
                "What is the weight after the full-batch-equivalent update?",
                1.92,
                "Start at two and subtract 0.2 × 0.4.",
                "The new weight is 2 − 0.08 = 1.92. Early clipping would have produced 1.96. Using the unweighted mean would have moved the weight in the opposite direction to 2.1.",
                "In a PyTorch training loop, clear the optimizer’s gradients before the first chunk, backpropagate each scaled loss, clip the accumulated gradients and then call optimizer.step() once.",
            ),
        ],
        (
            "Check a model with batch-dependent layers",
            "Does matching the chunk weights guarantee identical results if the model uses batch normalization in training mode?",
            "Batch normalization estimates statistics from the examples in each forward pass. The first chunk and the second chunk can have different means and variances from the full batch. The per-example gradients can therefore change before you accumulate them.",
            "Compare the two approaches on a toy batch with a fixed random seed. Start with independent per-example computations, then enable batch normalization. Inspect the intermediate normalized values to locate the first difference.",
        ),
        """from statistics import mean

chunks = [[4, 4, 4], [-5, -5]]
n = sum(map(len, chunks))

def clip(g):
    return max(-1, min(1, g))

def accumulate(transform):
    return sum(len(c) * transform(mean(c)) for c in chunks) / n

full = accumulate(lambda g: g)
early = accumulate(clip)
answers = full, early, 2 - 0.2 * clip(full)""",
        trace(
            "Batch mean of means: 3.0\nExample mean: 4.0",
            "Split the eight examples into [0, 2, 4, 4] and [5, 5, 6, 6]. Their means are 2.5 and 5.5, so the unweighted mean now equals four. In general each chunk’s mean loss receives a factor equal to its size divided by the total example count.",
            (2, "The two batches have sizes two and six. Their mean values are one and five."),
            (3, "Averaging those two means gives three. Each element of the first batch receives weight 1/4 while each element of the second receives 1/12."),
            (4, "The sum of all eight values is 32. Dividing by eight gives four. This expression uses the same weight for every example."),
        ),
    ),
    "momentum": investigation(
        "Unpack the first steps of Adam",
        (
            "A parameter receives a large gradient on its first update and a smaller one on the next. Plain momentum tracks the recent signed direction. Adam also tracks the squared gradient to adjust the magnitude of each coordinate’s update.",
            "Let m and v start at zero. Update m with the exponential average of g and v with the exponential average of g². For step t, divide them by 1 − β₁ᵗ and 1 − β₂ᵗ respectively to correct the initial zero bias.",
            "Use β₁ = β₂ = 0.5, learning rate 0.1 and initial weight two. For these nonzero second moments, set the denominator stabilizer to zero to simplify the arithmetic. Treat the two gradients as given.",
        ),
        ("Step", "Gradient g"),
        [(1, 4), (2, -2)],
        [
            checkpoint(
                "Correct the first moment on step one",
                "The first raw signed average is 0.5 × 0 + 0.5 × 4 = 2. The raw squared average is 0.5 × 16 = 8. Both have only half their eventual total weight.",
                "What is the bias-corrected signed average at step one?",
                4,
                "Divide the raw first moment by 1 − 0.5.",
                "The corrected first moment is 2/0.5 = 4. The corrected second moment is 8/0.5 = 16. The update direction is 4/√16 = 1.",
                "The first step therefore subtracts 0.1 from the weight, giving 1.9. With these settings, multiplying the first gradient by a positive constant would leave the ratio unchanged.",
            ),
            checkpoint(
                "Track the sign reversal",
                "Use the raw moments from step one as the state for step two. The new gradient is −2. Its square is four. The signed average and the squared average react differently to this reversal.",
                "What is the corrected second moment at step two?",
                8,
                "The raw squared average is 0.5 × 8 + 0.5 × 4. Divide it by 1 − 0.5².",
                "The raw second moment is six. The correction gives 6/0.75 = 8. The new first moment is 0.5 × 2 + 0.5 × (−2) = 0.",
                "The squared average stays positive because a change of sign still contributes a positive square. The first moment cancels exactly. The resulting step has magnitude zero even though the current gradient is nonzero.",
            ),
            checkpoint(
                "Reconstruct the parameter after two updates",
                "At each step the update subtracts 0.1 times the corrected signed average divided by the square root of the corrected second moment. There is no weight decay in this calculation.",
                "What is the parameter value after both steps?",
                1.9,
                "The first step moved the parameter to 1.9. The second corrected signed average is zero.",
                "The second update is 0.1 × 0/√8 = 0. The parameter remains 1.9. A gradient descent step using only the latest gradient would instead move upward by 0.2.",
                "The optimizer state changed even though the parameter stayed still. When resuming training, save the optimizer state and the step counter as well as the model weights.",
            ),
        ],
        (
            "Resume with missing optimizer state",
            "Imagine saving the weight after step one and restarting Adam from empty moments. Apply the second gradient of −2. How does this restart change the result?",
            "The restarted optimizer treats −2 as its first gradient. Its corrected moments are −2 and four. It subtracts 0.1 × (−2)/√4, increasing the weight from 1.9 to 2.",
            "The uninterrupted run stays at 1.9. Restoring only the weights loses the history that canceled the second update. This difference can persist through subsequent batches.",
        ),
        """from math import sqrt

w, m, v = 2, 0, 0
beta1, beta2 = 0.5, 0.5
moments = []
for t, g in enumerate([4, -2], start=1):
    m = beta1*m + (1-beta1)*g
    v = beta2*v + (1-beta2)*g*g
    m_hat = m / (1-beta1**t)
    v_hat = v / (1-beta2**t)
    moments.append((m_hat, v_hat))
    w -= 0.1 * m_hat / sqrt(v_hat)

answers = moments[0][0], moments[1][1], w""",
        trace(
            "v 1.0 w 1.9\nv 1.75 w 1.725\nv 0.812 w 1.644\nv 0.109 w 1.633\nv -0.418 w 1.675",
            "With beta zero, v equals the latest gradient and reverses on the first negative gradient. With beta 0.95, v is 0.39 after the first two positive gradients. The next four values are about 0.271, 0.157, 0.049 and −0.053. Extend the list by one more −2 to see the fourth negative gradient reverse the direction.",
            (2, "The weight starts at two with no stored momentum. The sequence supplies two positive gradients followed by three negative gradients."),
            (4, "Each new velocity retains three quarters of the preceding value and adds one quarter of the current gradient. The first negative gradient leaves v at 0.8125, so the weight still decreases."),
            (5, "Only the printed numbers are rounded. On the final step the velocity crosses zero and the weight begins to increase."),
        ),
    ),
    "dropout": investigation(
        "Measure the noise that reaches the next layer",
        (
            "Two hidden units make opposite contributions to a linear output. Their sum is small. During training the output fluctuates dramatically, even though each unit uses inverted dropout with the correct scaling.",
            "Inverted dropout multiplies a retained value by 1/q where q is its keep probability. A dropped unit contributes zero. The expected value of each term is preserved, but the variance of their sum depends on how the masks are sampled.",
            "The contributions below already include the next layer’s weights. Use independent masks with q = 0.5 and zero output bias. Enumerate all four possible masks before estimating the spread.",
        ),
        ("Unit", "Contribution before dropout", "Keep probability"),
        [("A", 3, 0.5), ("B", -2, 0.5)],
        [
            checkpoint(
                "Evaluate the retained pair",
                "When a unit survives, divide its contribution by the keep probability. The two retained values add at the output. Each of the four possible masks has probability 1/4.",
                "What output occurs when both units are retained?",
                2,
                "The retained contributions are six and −4.",
                "The output is 6 − 4 = 2. When only A survives the output is six. When only B survives it is −4. When both drop it is zero.",
                "The output at evaluation time is the unmasked sum, three minus two, which is one. The two-unit training output never equals that value for any of the four masks.",
            ),
            checkpoint(
                "Average over all masks",
                "The four outputs are equally likely. Their expectation is the sum of each possible output multiplied by its probability.",
                "What is the expected training output?",
                1,
                "Average zero, six, −4 and two.",
                "The mean is (0 + 6 − 4 + 2)/4 = 1. This matches the evaluation output. The scaling preserves the expectation of a linear combination.",
                "The mean can be accurate even when individual outcomes vary widely. A downstream nonlinear function can change the expectation because it acts on each sampled output separately.",
            ),
            checkpoint(
                "Compute the variance of the linear output",
                "Use the population variance across the four equally likely masks. Subtract the expected output from each outcome and average the squared deviations.",
                "What is the variance of the training output?",
                13,
                "The four deviations from one are −1, 5, −5 and 1.",
                "The variance is (1 + 25 + 25 + 1)/4 = 13. The standard deviation is √13 ≈ 3.606, which is much larger than the mean.",
                "Independent masks let the two opposing contributions appear separately. If a shared mask retained both or dropped both, the output would alternate between two and zero. That would preserve the same expectation with variance one.",
            ),
        ],
        (
            "Pass the result through a sigmoid",
            "Apply a sigmoid to the four possible training outputs. Compare the expected probability with the sigmoid of the evaluation output. Does inverted dropout preserve the expected probability?",
            "The four probabilities are approximately 0.500, 0.998, 0.018 and 0.881. Their mean is about 0.599. Applying the sigmoid to the evaluation output of one gives about 0.731.",
            "The linear output has the same mean in both settings, while the probabilities differ. Use the model’s evaluation mode for ordinary validation and keep the training and inference conventions explicit.",
        ),
        """from itertools import product
from statistics import mean, pvariance

contributions = [3, -2]
keep = 0.5
masks = list(product([0, 1], repeat=2))
outputs = [sum(m*x/keep for m, x in zip(mask, contributions))
           for mask in masks]
answers = outputs[-1], mean(outputs), pvariance(outputs)""",
        trace(
            "[8.0, 8.0, 8.0, 8.0, 8.0, 8.0, 0, 0] mean: 5.776 eval: 6",
            "Set keep to 0.5. The two possible values are zero and 12, giving expected mean six and variance 36. At keep 0.75 the variance is 12. Compare the two sample sizes with the theoretical values. A larger sample usually estimates the mean more closely, while the individual draws still have the larger variance.",
            (3, "The imports supply a seeded random generator and an averaging function. Repeating the experiment with the same seed reproduces the draws."),
            (5, "The retained value is 6/0.75 = 8. Each draw independently keeps it with probability 0.75 or returns zero."),
            (6, "The first eight draws contain six retained values. The full sample mean implies 722 retained values out of 1,000. The evaluation output uses the original input of six."),
        ),
    ),
}
