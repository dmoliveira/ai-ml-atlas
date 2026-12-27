from . import workshop


WORKSHOPS = {
    "neuron": workshop(
        "PyTorch", "Diagnose a silent neuron with autograd",
        (
            "A one-weight model receives input two and should return one. Its weight starts at −1, so the input to the activation is −2. The squared error is positive, yet the weight might receive no gradient.",
            "Compare ReLU with two leaky variants. For a negative input z, LeakyReLU returns az, where a is the negative slope. Positive inputs pass through unchanged. With a = 0 this is ordinary ReLU.",
            "Use a fresh scalar tensor with requires_grad=True for each activation. Call backward on the loss and inspect weight.grad. The optimizer would subtract a multiple of that gradient from the current weight.",
        ),
        ("Activation", "Output", "Weight gradient"),
        [("ReLU", 0, 0), ("Slope 0.1", -0.2, -0.48), ("Slope 0.5", -1, -4)],
        (
            "Which activation gives a nonzero update while keeping the magnitude of the output below 0.5?",
            "At z = −2 the output is −2a. The derivative of the squared loss with respect to the weight is 2(output − 1) × a × 2.",
            "Slope 0.1",
            "The output is −0.2 and the gradient is 2 × (−1.2) × 0.1 × 2 = −0.48. A descent step increases the weight. With ReLU the derivative is zero at this input, so even a large error produces no update.",
            "The slope of 0.5 produces a stronger gradient but moves the activation to −1. This experiment concerns one input. Other observations can still activate the same ReLU and supply a learning signal.",
        ),
        (
            "Use the slope of 0.1 and take one descent step with learning rate 0.5. Does the neuron enter its positive branch?",
            "The new weight is −1 − 0.5 × (−0.48) = −0.76. The preactivation is −1.52, still negative. The prediction becomes −0.152 and the squared loss falls from 1.44 to about 1.3271.",
        ),
        """import torch
from torch import nn

rows = []
for name, activation in [
    ("ReLU", nn.ReLU()), ("Slope 0.1", nn.LeakyReLU(0.1)),
    ("Slope 0.5", nn.LeakyReLU(0.5)),
]:
    weight = torch.tensor(-1.0, requires_grad=True)
    output = activation(2 * weight)
    loss = (output - 1).square()
    loss.backward()
    rows.append((name, output.item(), weight.grad.item()))""",
    ),
    "network-shapes": workshop(
        "PyTorch", "Measure parameters and activations separately",
        (
            "A controller receives eight features per example and emits two scores. It processes 32 examples at a time. Choose a hidden width for a network with one linear layer, a ReLU and a final linear layer.",
            "Count parameters using numel on every tensor returned by model.parameters(). Count hidden activations by applying the first layer and ReLU to a batch. These are different resources. The parameters are shared across examples, while each example has its own activations.",
            "For hidden width h the first layer has 8h weights and h biases. The second has 2h weights and two biases. The hidden tensor has shape (32, h). Check that the output shape stays (32, 2) in every run.",
        ),
        ("Hidden width", "Trainable scalars", "Hidden scalars"),
        [("Width 4", 46, 128), ("Width 8", 90, 256), ("Width 16", 178, 512)],
        (
            "Which is the widest network that fits a budget of 100 parameters and 300 hidden values per batch?",
            "Use 11h + 2 for the parameter count and 32h for the hidden count. Both limits must hold.",
            "Width 8",
            "The first layer has 72 parameters and the second has 18, for 90 total. The batch produces 32 × 8 = 256 hidden numbers. Both quantities fit.",
            "Width 16 breaks both limits. At four bytes per float, width eight requires 360 bytes for parameter values and 1,024 bytes for the hidden tensor. Training also needs storage for gradients and other intermediate results.",
        ),
        (
            "Double the batch size and leave the model alone. Which tested width now fits both limits?",
            "Only width four still fits. Its 46 parameters are shared across the batch and its 64 × 4 = 256 hidden values fit the limit. Width eight now needs 512 hidden values without adding a single parameter.",
        ),
        """import torch
from torch import nn

batch = torch.zeros(32, 8)
rows = []
for width in (4, 8, 16):
    model = nn.Sequential(nn.Linear(8, width), nn.ReLU(), nn.Linear(width, 2))
    hidden = model[:2](batch)
    assert model[2](hidden).shape == (32, 2)
    count = sum(p.numel() for p in model.parameters())
    rows.append((f"Width {width}", count, hidden.numel()))""",
    ),
    "backprop": workshop(
        "PyTorch", "Stop a gradient on one branch and verify the remaining path",
        (
            "A shared feature h = 3w feeds two branches. The direct path contributes h and the second path contributes h/2. At w = 2 the prediction is nine, one unit above the target of eight.",
            "The detach method gives a tensor with the same value and no connection to its earlier gradient history. Try detaching either branch after computing h. The forward calculation still uses both values.",
            "Backpropagate the squared error. The derivative with respect to the final prediction is two. The direct path contributes a factor of three to the derivative with respect to w. The half-strength path contributes 1.5.",
        ),
        ("Gradient path", "Prediction", "Weight gradient"),
        [("Both paths", 9, 9), ("Direct only", 9, 6), ("Half only", 9, 3)],
        (
            "Which run preserves the prediction and sends exactly two thirds of the full gradient to the weight?",
            "Compare the remaining factor with the full derivative of the prediction, 3 + 1.5.",
            "Direct only",
            "The direct path contributes 2 × 3 = 6. The other path would contribute 2 × 1.5 = 3. Detaching the second path leaves six of the nine gradient units.",
            "The value nine survives all three forward passes. If you check the detached variant with finite differences by recomputing both values at nearby weights, you will still see the full slope. Hold the detached value fixed to check the gradient the optimizer receives.",
        ),
        (
            "Set the target to nine. Can the gradient distinguish the three paths at this point?",
            "All three gradients become zero because the derivative of squared error vanishes at an exact prediction. To test gradient flow, choose an input and target that leave a nonzero upstream derivative.",
        ),
        """import torch

rows = []
for path in ("Both paths", "Direct only", "Half only"):
    weight = torch.tensor(2.0, requires_grad=True)
    hidden = 3 * weight
    direct = hidden.detach() if path == "Half only" else hidden
    half = hidden.detach() / 2 if path == "Direct only" else hidden / 2
    prediction = direct + half
    (prediction - 8).square().backward()
    rows.append((path, prediction.item(), weight.grad.item()))""",
    ),
    "minibatches": workshop(
        "PyTorch", "Match a full-batch update with unequal microbatches",
        (
            "A model predicts a single weight for four targets, 1, 1, 1 and 5. The initial weight is zero. A memory limit allows three examples at a time, leaving a final microbatch of one.",
            "PyTorch accumulates gradients in the same leaf tensor across calls to backward. Start each experiment with a new weight. Keep it fixed until both chunks have contributed, then take one step with learning rate 0.1.",
            "Try adding the two mean losses, averaging the two means and weighting them by the number of examples. The objective is the mean squared error over all four examples. Each example should have equal influence.",
        ),
        ("Loss reduction", "Accumulated gradient", "New weight"),
        [("Sum of means", -12, 1.2), ("Mean of means", -6, 0.6), ("By sample count", -4, 0.4)],
        (
            "Which reduction gives exactly the gradient of the full four-example mean?",
            "The chunk means have gradients −2 and −10. The first chunk contains three quarters of the data.",
            "By sample count",
            "The gradient is (3/4) × (−2) + (1/4) × (−10) = −4. The full batch gives the same result because its mean target is two. The descent step moves the weight from zero to 0.4.",
            "Averaging the means gives the last observation half the total influence. Adding the means increases the overall scale and still gives that observation as much influence as the first three combined.",
        ),
        (
            "Split the targets into two groups of two. Which two reductions now agree?",
            "The gradients of the two chunk means are −2 and −6. Both the mean of means and sample weighting give −4. This shortcut works for equal chunk sizes. Recheck the last chunk when the number of examples is uneven.",
        ),
        """import torch

targets = torch.tensor([1.0, 1.0, 1.0, 5.0])
chunks = targets.split(3)
rows = []
for name, factors in [
    ("Sum of means", [1, 1]), ("Mean of means", [0.5, 0.5]),
    ("By sample count", [len(c) / len(targets) for c in chunks]),
]:
    weight = torch.tensor(0.0, requires_grad=True)
    for chunk, factor in zip(chunks, factors):
        loss = (weight - chunk).square().mean()
        (factor * loss).backward()
    gradient = weight.grad.item()
    rows.append((name, gradient, weight.item() - 0.1 * gradient))""",
    ),
    "momentum": workshop(
        "PyTorch", "Measure how long an optimizer follows an old direction",
        (
            "A scalar parameter starts at zero. Feed the optimizer three gradients in sequence, +4, +4 and −4. The sign reversal lets you isolate how momentum affects the update while keeping the gradient sequence identical across runs.",
            "With the default dampening and no weight decay, PyTorch SGD starts its buffer at the first gradient. Later steps use buffer = momentum × previous buffer + gradient. This convention accumulates the full new gradient.",
            "Clear the gradient before supplying each new value. The optimizer keeps its momentum buffer across these calls. Use the same learning rate of 0.1 and record the parameter immediately before and after the reversal.",
        ),
        ("Momentum", "After step 2", "After step 3"),
        [("β = 0", -0.8, -0.4), ("β = 0.5", -1, -0.9), ("β = 0.9", -1.16, -1.444)],
        (
            "Which setting continues to decrease the parameter at step three even though the latest gradient is negative?",
            "The update subtracts 0.1 times the buffer. Look for a positive buffer after the reversal.",
            "β = 0.9",
            "The buffer grows from 4 to 0.9 × 4 + 4 = 7.6. At the reversal it becomes 0.9 × 7.6 − 4 = 2.84. The parameter moves from −1.16 to −1.444.",
            "With momentum 0.5 the buffer after the reversal is 0.5 × 6 − 4 = −1, so the weight begins to rise. A moving-average rule that multiplies the new gradient by 1 − β would give different step sizes.",
        ),
        (
            "Supply one more gradient of −4 at momentum 0.9. Does the parameter still decrease?",
            "The new buffer is 0.9 × 2.84 − 4 = −1.444. The update now increases the weight by 0.1444, to −1.2996. The extra step reverses the direction of motion.",
        ),
        """import torch

rows = []
for beta in (0, 0.5, 0.9):
    weight = torch.nn.Parameter(torch.tensor(0.0))
    optimizer = torch.optim.SGD([weight], lr=0.1, momentum=beta)
    history = []
    for gradient in (4.0, 4.0, -4.0):
        optimizer.zero_grad()
        (gradient * weight).backward()
        optimizer.step()
        history.append(weight.item())
    rows.append((f"β = {beta}", history[1], history[2]))""",
    ),
    "dropout": workshop(
        "PyTorch", "Test evaluation mode separately from gradient tracking",
        (
            "A model uses dropout with probability 0.5. Feed it sixteen ones and inspect the sum of its outputs and the number of zeros. This reveals whether the dropout layer is still masking values during a validation pass.",
            "In training mode the surviving values are doubled. In evaluation mode the layer passes the input through. The no_grad context controls whether PyTorch records operations for differentiation. It leaves the module’s training flag alone.",
            "Reset the seed before each pass so the two training runs use the same random draws. The input requires gradients. Check whether the sum of the outputs requires gradients. This sum is a fresh operation even when the layer simply returns its input.",
        ),
        ("Mode", "Output sum", "Number of zeros"),
        [("Training", 16, 8), ("Train + no_grad", 16, 8), ("Evaluation", 16, 0)],
        (
            "Which setting disables dropout while still permitting a gradient with respect to the input?",
            "Only changing the module’s mode can switch off its random mask. Gradient recording is controlled independently.",
            "Evaluation",
            "Calling eval() disables masking. The output contains all sixteen ones and the gradient of their sum is a vector of ones. This is useful when explaining a prediction by differentiating it with respect to the input.",
            "The two training runs have identical sums and zero counts because they begin from the same seed. Only the first records a gradient. Here eight survivors contribute two each, giving the same total as the evaluation pass. The zero count reveals what the sum hides.",
        ),
        (
            "Wrap the evaluation pass in no_grad. What changes? Which combination would you use for ordinary validation?",
            "The output still contains sixteen ones and no zeros. The sum computed inside that context no longer requires a gradient. The input can still require gradients, and a dropout layer in evaluation mode may return that same tensor. Evaluation mode together with no_grad gives stable dropout behavior and avoids building a graph for a validation calculation that needs no derivatives.",
        ),
        """import torch

layer = torch.nn.Dropout(p=0.5)
x = torch.ones(16, requires_grad=True)
rows = []
for name, training, track in [
    ("Training", True, True), ("Train + no_grad", True, False),
    ("Evaluation", False, True),
]:
    torch.manual_seed(8)
    layer.train(training)
    with torch.set_grad_enabled(track):
        output = layer(x)
        total = output.sum()
    assert total.requires_grad == track
    rows.append((name, total.item(), (output == 0).sum().item()))""",
    ),
}
