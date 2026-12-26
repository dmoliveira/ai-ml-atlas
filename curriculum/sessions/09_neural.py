from . import session, explain, worked, experiment, problem


SESSIONS = {
    "neuron": session(
        "Trace an affine score through an activation and use two ReLU units to build a response that changes slope at chosen inputs.",
        explain(
            "What happens at the activation boundary?",
            "A neuron first takes a weighted sum of its inputs and adds a bias. This affine operation sets a boundary w · x + b = 0. For a rectified linear unit, or ReLU, inputs on one side produce zero. On the other side the output follows the affine score. The bias moves the boundary without changing its orientation.",
            "In one dimension, max(0, x − t) turns on at threshold t. Before t, its slope is zero. After t, its slope is one. A second unit can change that slope again. Combining units lets a small network represent a response that bends at several points.",
            "During learning, the derivative of an active ReLU is one and that of an inactive ReLU is zero. At the corner the ordinary derivative is undefined. A training implementation chooses a convention. If a unit is inactive on all examples, those examples can supply no gradient through it at that parameter setting.",
        ),
        worked(
            "Build a capped response from two units",
            "A motor command should rise with its input until it reaches a limit of three. Use h₁ = max(0, x − 2), h₂ = max(0, x − 5) and output h₁ − h₂.",
            [
                "Below 2, both activations vanish. At x = 1 the output is zero. At x = 2 the first score reaches zero and the output is still zero.",
                "Between 2 and 5, only h₁ is active. At x = 4 the activations are 2 and 0, so the output is 2. Each extra input unit adds one to the command.",
                "Above 5, the two units rise at the same rate. At x = 8 they produce 6 and 3, giving 3. In general the difference is (x − 2) − (x − 5) = 3.",
                "The slope therefore changes from zero to one to zero. The bias values set the two breakpoints. The negative output weight cancels the first unit’s growth after the second breakpoint.",
            ],
            "This construction uses chosen weights to make a particular rule. Training would have to learn the thresholds and slopes from data. Sparse coverage near the transition points can leave those thresholds poorly determined.",
        ),
        experiment(
            "What if the second unit only partly cancels the first?",
            "Compare the capped command with one using output weight −0.5 on the second unit. Predict which inputs produce different outputs.",
            """def relu(z):
    return max(0, z)

for x in [1, 2, 4, 5, 8]:
    a, b = relu(x-2), relu(x-5)
    print(x, a, b, f"{a-b:g}", f"{a-0.5*b:g}", sep=" | ")""",
            ("Input", "Unit 1", "Unit 2", "Capped", "Partial"),
            [(1, 0, 0, 0, 0), (2, 0, 0, 0, 0), (4, 2, 0, 2, 2),
             (5, 3, 0, 3, 3), (8, 6, 3, 3, 4.5)],
            "The responses agree until x exceeds 5. The partial cancellation leaves a slope of 0.5 after the second threshold. A test using only inputs below 5 would never reveal the missing part of the output weight.",
            "Replace the subtraction with a second weight of −2. Predict where the result reaches zero again. Compare the new curve with the three-unit network in the chapter lab.",
        ),
        problem(
            "Design a triangular response",
            "Construct a response that is zero up to x = 1, rises to 2 at x = 3 and falls to zero at x = 5. It must stay zero for larger x. Use three units of the form max(0, x − t). Give their thresholds and output weights.",
            "The slopes in the four regions are 0, 1, −1 and 0. Each unit’s output weight is the change in slope at its threshold.",
            "Use thresholds 1, 3 and 5 and output weights 1, −2 and 1. The first unit turns on the rising slope. The second changes the slope by −2, making it −1. The third cancels the final decline.",
            "At x = 3 the activations are [2, 0, 0] and the output is 2. At x = 4 they are [3, 1, 0] and the output is 1. At x = 6 they are [5, 3, 1] and the output is zero. The final slope is zero, so the response remains at zero.",
        ),
    ),
    "network-shapes": session(
        "Account for weights, biases and intermediate activations, and check that a batched forward pass uses the intended matrix orientation.",
        explain(
            "A dimension check describes what can interact",
            "Use a batch X with B rows and d input features. A dense layer with h outputs can store a d × h matrix W and compute XW + b, where b has h entries. Each example receives the same weights and bias. The output has shape B × h. A pointwise activation changes values while preserving that shape.",
            "Some libraries store weights as output rows, so their parameter matrix has shape h × d and the computation uses its transpose. Inspect the expected shape of each tensor. The batch dimension should count examples through a dense layer. A transpose that moves the batch into the feature dimension can mix independent examples.",
            "Parameter count is independent of batch size. Activation storage grows with batch size. During training, gradients, optimizer state and intermediate values also take memory. A useful memory estimate states exactly which tensors it includes and how many bytes each scalar occupies.",
        ),
        worked(
            "Budget a network with two hidden layers",
            "The model has input width 12, hidden widths 8 and 4, and output width 3. Each layer has a bias. Use a batch of 16 and four-byte floating-point values.",
            [
                "The first weight matrix has 12 × 8 = 96 entries and eight biases. Its total is 104. The first output holds 16 × 8 = 128 activations.",
                "The second layer has 8 × 4 + 4 = 36 parameters and 16 × 4 = 64 activations. The last has 4 × 3 + 3 = 15 parameters and 16 × 3 = 48 outputs.",
                "The network has 155 parameters and needs 620 bytes for their values. The three recorded layer outputs contain 240 numbers, or 960 bytes.",
                "Doubling the batch doubles the output storage to 1,920 bytes. The parameter count stays 155. A training run can require much more memory because it may save inputs, pre-activation values and gradients.",
            ],
            "These estimates count only the named arrays. Actual peak memory depends on their lifetimes, the training algorithm and the framework’s allocation strategy.",
        ),
        experiment(
            "Which width adds the most parameters?",
            "Change one hidden width at a time. Compare the size of the network with the number of layer outputs for 16 examples.",
            """for h1, h2 in [(8, 4), (16, 4), (8, 8), (16, 8)]:
    widths = [12, h1, h2, 3]
    count = sum((d+1)*h for d, h in zip(widths, widths[1:]))
    outputs = 16 * sum(widths[1:])
    print(f"{h1},{h2}", count, outputs, sep=" | ")""",
            ("Hidden widths", "Parameters", "Outputs"),
            [("8,4", 155, 240), ("16,4", 291, 368), ("8,8", 203, 304), ("16,8", 371, 432)],
            "Doubling the first hidden width adds 136 parameters because each extra unit needs twelve incoming weights, a bias and four outgoing weights. Doubling the second adds 48. When both widths double, the connecting matrix grows by a factor of four.",
            "Change the output width to 100. Predict which hidden layer is now more expensive to widen. Then change the batch size and verify that only the activation column changes.",
        ),
        problem(
            "Locate the unexpected dimension",
            "A batch of five examples has four features. A programmer stores weights of shape 3 × 4 and writes XW. Give the correct product, its shape and a test that reveals any accidental mixing of examples. What if the model has four outputs instead?",
            "The stored rows represent output units. Check the inner dimensions and the effect of changing just one example.",
            "The product must be XWᵀ, with shapes (5 × 4)(4 × 3) → (5 × 3). Add a length-three bias to every row. The proposed XW has incompatible inner dimensions.",
            "With four outputs the stored matrix is square. The wrong orientation can now run. Use a basis vector as one input and verify the expected weight column. Then change only one row of X and assert that the other four results stay fixed. This second test checks independence across examples.",
        ),
    ),
    "backprop": session(
        "Compute gradients through a branching computation and verify the result with a centered numerical difference.",
        explain(
            "Pass sensitivity backward through the graph",
            "The forward pass computes intermediate quantities and ends with a scalar loss. The backward pass asks how a small change in each intermediate value would change that loss. Begin with the derivative of the loss with respect to itself, one. For every operation, multiply the incoming sensitivity by its local derivative.",
            "When an intermediate result feeds two later operations, a small change affects both paths. Add the contributions from those paths before propagating farther backward. This also explains how a shared weight receives gradients from multiple positions or examples.",
            "Gradient checks compare an analytic derivative with a small perturbation of one parameter. Hold the other parameters and any random choices fixed. Check at a smooth point first. A step that crosses a ReLU corner can mix two different slopes and obscure the source of a discrepancy.",
        ),
        worked(
            "Backpropagate through a shared hidden value",
            "Let z = wx + b, h = max(0, z) and prediction p = 2h + h². Use L = ½(p − y)² with x = 3, w = 1, b = −1 and target y = 5.",
            [
                "The forward pass gives z = 2, h = 2 and p = 4 + 4 = 8. The loss is ½ × 3² = 4.5. The derivative of L with respect to p is 3.",
                "The linear path contributes 3 × 2 = 6 to the derivative with respect to h. The squared path contributes 3 × 2h = 12. Together they give 18.",
                "The ReLU input is positive, so its local derivative is one. The derivative with respect to z is also 18. Multiplying by x gives ∂L/∂w = 54. Multiplying by one gives ∂L/∂b = 18.",
                "For a small reduction of 0.001 in w, the first-order loss change is about −0.054. The exact change will differ slightly because the prediction depends quadratically on h.",
            ],
            "A missing branch would give a weight derivative of 18 or 36 instead of 54. Inspect the graph for reused values before blaming a difference on numerical precision.",
        ),
        experiment(
            "Check an analytic gradient with two perturbed runs",
            "Compare the derived weight gradient with centered differences over three step sizes. Which estimate is closest to 54?",
            """def loss(w):
    h = max(0, 3*w - 1)
    return 0.5 * (2*h + h*h - 5)**2

for step in [0.1, 0.01, 0.001]:
    value = (loss(1+step) - loss(1-step)) / (2*step)
    print(step, f"{value:.6f}", f"{value-54:.6f}", sep=" | ")""",
            ("Step", "Gradient", "Difference"),
            [(0.1, "55.620000", "1.620000"), (0.01, "54.016200", "0.016200"),
             (0.001, "54.000162", "0.000162")],
            "For these steps the activation stays positive. Expanding the loss around w = 1 gives a centered slope of 54 + 162h² when h denotes the perturbation size. Each tenfold reduction in step size cuts the truncation error by a factor of 100 here.",
            "Use w = 0.2 instead of 1 and small steps. Recompute the analytic gradient before comparing. Now try the corner w = 1/3 and inspect both one-sided slopes.",
        ),
        problem(
            "Differentiate a reused parameter",
            "A scalar weight appears twice in p = wx + w². Let x = 3, w = 2, y = 7 and L = ½(p − y)². Find the gradient with respect to w. A teammate uses only x as the local derivative. What goes wrong?",
            "Write the two paths from w to p. Add their local derivatives before applying the derivative of the loss.",
            "The forward result is p = 6 + 4 = 10. The loss is 4.5 and the output sensitivity is p − y = 3. The two local derivatives are x = 3 and 2w = 4, giving a total of 7.",
            "The correct gradient is 3 × 7 = 21. Using only x gives 9 and loses the contribution of 12 through w². A small numerical perturbation of the single shared weight changes both terms at once, so it checks the full derivative.",
        ),
    ),
    "minibatches": session(
        "Reconstruct a batch gradient from smaller chunks and predict when gradient accumulation matches a single larger update.",
        explain(
            "A batch chooses which examples contribute to a step",
            "A full-batch update averages gradients over the entire training set. A stochastic update can use just one example. A minibatch lies between these extremes. With uniform sampling and an additive mean loss, the minibatch mean is an unbiased estimate of the full gradient at fixed parameters.",
            "A batch of B independent gradients with individual variance σ² has mean variance σ²/B along one coordinate. Correlated examples reduce that benefit. A batch full of neighboring video frames can give less diverse evidence than its size suggests. Shuffling examples may help, provided it respects the task’s grouping and time boundaries.",
            "Gradient accumulation processes smaller chunks while holding parameters fixed. Add their gradient sums and divide by the total count, then update once. If a framework returns a mean for each chunk, multiply by its count before combining. Layers whose behavior depends on batch statistics can make the split computation differ from the full batch.",
        ),
        worked(
            "Combine unequal chunks of vector gradients",
            "Five examples give gradients (2, −1), (0, 1), (4, 2), (4, 0) and (0, 3). The first two form one chunk and the rest form another.",
            [
                "The first gradient sum is (2, 0), giving a mean of (1, 0). The second sum is (8, 5), giving a mean of (8/3, 5/3).",
                "Averaging the two chunk means equally gives (11/6, 5/6). Each observation in the shorter chunk receives weight 1/4. Each in the longer chunk receives weight 1/6.",
                "For an equal weight per observation, add the two sums to get (10, 5) and divide by five. The correct mean is (2, 1).",
                "Starting at weights (3, 2) with learning rate 0.1, the full update gives (2.8, 1.9). The equal-chunk method gives approximately (2.817, 1.917).",
            ],
            "The same bookkeeping applies to loss reporting. If one chunk is shorter, averaging its mean equally with the others changes the reported objective as well as the gradient.",
        ),
        experiment(
            "Does splitting a batch change its gradient?",
            "Use the first coordinate of the five gradients above. Split at every possible boundary and compare the equal-chunk and equal-example means.",
            """gradients = [2, 0, 4, 4, 0]
for cut in range(1, len(gradients)):
    a, b = gradients[:cut], gradients[cut:]
    m1, m2 = sum(a)/len(a), sum(b)/len(b)
    naive = (m1 + m2) / 2
    correct = (len(a)*m1 + len(b)*m2) / len(gradients)
    print(cut, f"{naive:.3f}", f"{correct:.3f}", sep=" | ")""",
            ("First size", "Equal chunks", "Equal examples"),
            [(1, "2.000", "2.000"), (2, "1.833", "2.000"),
             (3, "2.000", "2.000"), (4, "1.250", "2.000")],
            "The equal-chunk value happens to agree at cuts one and three because both chunks have the same mean there. The example-weighted mean stays at two for every partition. A test with only equal-sized chunks would hide this bug.",
            "Replace the last gradient with 10. Predict which cut produces the largest equal-chunk mean. Then test an even-length list with two equal chunks and compare both calculations.",
        ),
        problem(
            "One update or two?",
            "For one scalar w, the two losses are ½(w − 2)² and ½(w − 6)². Start at w = 0 and learning rate 0.5. Compare one update using their mean gradient with two successive updates in the given order. Would reversing the examples change the result?",
            "The gradient of each loss is w minus its target. Recompute it after the first update in the two-step version.",
            "At zero the gradients are −2 and −6. Their mean is −4, so one update gives w = 2. Using the first example alone gives w = 1. The next gradient is 1 − 6 = −5 and the second update gives 3.5.",
            "In reverse order the first update gives 3. The second gradient is 3 − 2 = 1, giving 2.5. Accumulation and sequential learning differ because the latter changes the evaluation point. It also takes twice as many optimizer steps.",
        ),
    ),
    "momentum": session(
        "Follow an exponentially averaged gradient through a change of direction and distinguish its scale from another common momentum convention.",
        explain(
            "The update carries information from previous steps",
            "With v₀ = 0, update vₜ = βvₜ₋₁ + (1 − β)gₜ. Then subtract ηvₜ from the parameter. The current gradient receives weight 1 − β, the previous one β(1 − β), and the one before that β²(1 − β). The old gradients fade geometrically.",
            "Repeated gradients of the same sign build a persistent direction. Alternating gradients can partly cancel. This can smooth noisy movement, but it also creates a delay when the direction should reverse. A gradient that has already changed sign can coexist with an update that continues in the old direction.",
            "Some optimizers use vₜ = βvₜ₋₁ + gₜ instead. With zero initialization and the same gradients, that velocity is larger by a factor 1/(1 − β). The learning rate must reflect the convention. Reconstruct a single update before comparing two training curves.",
        ),
        worked(
            "Track a reversal in the gradient",
            "Start at w = 10 and v = 0. Use β = 0.75, η = 0.2 and the sequence of supplied gradients 4, 4, −4, −4. This calculation isolates the optimizer’s response.",
            [
                "After the first gradient, v = 0.25 × 4 = 1. The weight becomes 9.8. After the second, v = 0.75 × 1 + 1 = 1.75 and the weight is 9.45.",
                "The third gradient is negative. The new velocity is 0.75 × 1.75 − 1 = 0.3125. The weight falls again to 9.3875. The recent history still points downhill in the old direction.",
                "The fourth gradient makes v = 0.75 × 0.3125 − 1 = −0.765625. The weight finally rises to 9.540625.",
                "With β = 0, the velocity equals the current gradient. The weights would be 9.2, 8.4, 9.2 and 10. The same gradient sequence creates different trajectories.",
            ],
            "In real training, each gradient depends on the current weights and data. Holding the sequence fixed isolates the effect of momentum but cannot establish which optimizer will converge faster.",
        ),
        experiment(
            "How long does an old gradient matter?",
            "Compare three decay rates on the same sequence. Focus on the first step after the gradient reverses.",
            """for beta in [0, 0.5, 0.75, 0.9]:
    v, w = 0, 10
    speeds = []
    for g in [4, 4, -4, -4]:
        v = beta*v + (1-beta)*g
        w -= 0.2*v
        speeds.append(v)
    print(beta, f"{speeds[2]:.4f}", f"{v:.4f}",
          f"{w:.4f}", sep=" | ")""",
            ("β", "Third v", "Fourth v", "Final w"),
            [(0, "-4.0000", "-4.0000", "10.0000"), (0.5, "-0.5000", "-2.2500", "9.5500"),
             (0.75, "0.3125", "-0.7656", "9.5406"), (0.9, "0.2840", "-0.1444", "9.7401")],
            "At β = 0.75 and 0.9 the third step retains a positive velocity. The first four updates are smaller at high β because the initial velocity is zero. For a constant gradient g the velocity after t steps is g(1 − βᵗ), which approaches g as the memory fills.",
            "Use four positive gradients instead. Compare the last velocity with 4(1 − β⁴). Then set v initially to 4 and explain why the warm-up effect disappears.",
        ),
        problem(
            "Match the learning rates across optimizers",
            "Optimizer A uses v = 0.8v + 0.2g and learning rate 0.1. B uses v = 0.8v + g. Both start at zero velocity. Choose B’s learning rate to match every update. Verify the first two steps for gradients 3 and 1.",
            "B’s velocity is always five times A’s for the same gradient sequence. Scale the learning rate inversely.",
            "A’s velocities are 0.6 and 0.8 × 0.6 + 0.2 = 0.68. Its updates subtract 0.06 and 0.068. B’s velocities are 3 and 0.8 × 3 + 1 = 3.4.",
            "A rate of 0.02 gives B the same changes. If both optimizers start with identical parameters and use identical gradients at every step, the factor of five persists by induction. Different initialization or additional clipping would require another comparison.",
        ),
    ),
    "dropout": session(
        "Calculate the expectation and variance of inverted dropout and explain why matching the mean of an activation does not preserve every downstream prediction.",
        explain(
            "A training-time mask changes the computation",
            "With drop probability p, a unit is kept with probability q = 1 − p. In inverted dropout, multiply its activation a by a random binary keep indicator and divide by q during training. At evaluation the layer passes a through directly. The inverse factor gives the same expected activation in both modes.",
            "The training output equals a/q with probability q and zero otherwise. Its expected square is a²/q. Subtract the square of the mean to get variance a²(1/q − 1) = a²p/q. Larger drop rates produce more variability. At p = 1 the scaling is undefined.",
            "The expected output of a linear sum can be computed from the expected inputs. A nonlinear function can give a different answer. Dropout changes the training objective by exposing the network to many masked computations. Validate the drop rate on a held-out set and evaluate with the intended inference mode.",
        ),
        worked(
            "Compute the effect of a mask before a nonlinearity",
            "Use a = 4, p = 0.5 and a downstream activation f(z) = max(0, z − 5). Compare training and evaluation.",
            [
                "The training activation z is zero or 8 with equal probability. Its mean is 4 and variance is 16. Evaluation gives the constant value 4.",
                "A linear layer with weight two and bias one produces 1 or 17 in training, with mean 9. At evaluation it gives 2 × 4 + 1 = 9.",
                "The nonlinear layer instead gives zero or 3 in training, averaging 1.5. At evaluation it gives max(0, 4 − 5) = 0.",
                "The mean before the nonlinearity is preserved. The expected output after it changes because only the kept activation crosses the threshold.",
            ],
            "Scaling controls the first moment of each masked activation. It does not guarantee that a nonlinear model’s evaluation prediction equals the average prediction from random masks.",
        ),
        experiment(
            "Inspect the mean and variance without sampling noise",
            "For activation four, enumerate the two possible outcomes at several drop rates. Predict how often the downstream unit with threshold five activates.",
            """a = 4
for p in [0, 0.25, 0.5, 0.75]:
    q = 1-p
    kept = a / q
    variance = a*a * p / q
    response = q * max(0, kept-5)
    print(p, f"{kept:.2f}", f"{variance:.2f}",
          f"{response:.2f}", sep=" | ")""",
            ("Drop p", "Kept value", "Variance", "Mean response"),
            [(0, "4.00", "0.00", "0.00"), (0.25, "5.33", "5.33", "0.25"),
             (0.5, "8.00", "16.00", "1.50"), (0.75, "16.00", "48.00", "2.75")],
            "At p = 0.75 the unit crosses the threshold in only one quarter of cases, but those cases contribute a response of 11. Its mean is 2.75. The expected activation before the threshold is four in every row.",
            "Set the threshold to two. Compare training means with the evaluation result. Then set p close to one and inspect how large a kept activation becomes.",
        ),
        problem(
            "What if two units share a mask?",
            "Two activations are both 3. Each uses inverted dropout with probability 0.5. A downstream layer adds them. Compute the mean and variance of the sum for independent masks and for a shared mask.",
            "For independent masks the sum can be 0, 6 or 12. For a shared mask only two outcomes occur. Use the probabilities of each outcome.",
            "Each unit is zero or 6 with equal probability. Independent masks give sums 0, 6 and 12 with probabilities 1/4, 1/2 and 1/4. The mean is 6. The variance is 36/4 + 0 + 36/4 = 18.",
            "A shared mask gives zero or 12 with equal probability. The mean is still 6, but the variance is 36. Dependence changes the joint behavior even when each unit has the same marginal distribution.",
        ),
    ),
}
