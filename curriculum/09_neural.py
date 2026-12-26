from curriculum import L

title = "Neural networks"
summary = "Trace a gradient by hand, then train a small network in PyTorch."
libraries = ["PyTorch", "NumPy", "scikit-learn", "Matplotlib"]
requires = [2, 3, 5]
reading = [
    ["PyTorch · The training loop", "https://docs.pytorch.org/tutorials/beginner/basics/quickstart_tutorial.html"],
    ["PyTorch · Automatic differentiation", "https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html"],
    ["Dive into Deep Learning · Multilayer perceptrons", "https://d2l.ai/chapter_multilayer-perceptrons/index.html"],
]
project = "Learn an exclusive OR boundary"
brief = "A linear model cannot express the four corners of an exclusive OR gate simultaneously. Train a nonlinear network on jittered inputs and examine where its confidence changes."
milestones = [
    "Fit the linear control and inspect its probabilities at all four corners. Explain its limitation geometrically.",
    "Train a hidden layer using raw logits, binary cross entropy and Adam. Check that gradients reach the first layer.",
    "Repeat for three seeds and vary the width. Plot the probability surface and find an input far from training support."
]
lessons = [
    L("neuron", "Build a neuron",
      "A neuron takes a weighted sum, adds a bias and applies a function. Repeating this operation with different weights makes a layer. Applying layers in sequence lets later units reuse combinations found by earlier ones.",
      "Without a nonlinear activation, composing affine layers still gives a single affine map. A rectified linear unit keeps positive inputs and returns zero for negative inputs. It creates a bend that allows a network to represent different slopes in different regions.",
      "z = w · x + b     •     ReLU(z) = max(0, z)",
      "For inputs (2, 3), weights (1, −2) and bias 1, the score is −3 and the activation is 0. Increasing the bias to 6 gives a score and activation of 2.",
      """def unit(x, w, b):
    z = sum(a*v for a,v in zip(x,w)) + b
    return z, max(0, z)

for b in [1, 4, 6]:
    print(b, unit([2,3], [1,-2], b))""",
      "Sweep the first input from −5 to 10. Find the point where the output starts changing. Predict the shift when the bias increases by two.",
      ("What can a stack of dense layers with no activations represent?", "A single affine map", "Every curved boundary", "Only a constant", "Multiply the weight matrices and combine the bias terms. The result is still affine, even with many layers."),
      [(f"A neuron takes x = {x}, weight 2 and bias −3. What does its ReLU output?", max(0,2*x-3), f"The preactivation is {2*x-3}. Clip negative values to zero.") for x in (-1,2,3,6)]),

    L("network-shapes", "Count parameters and activations",
      "A dense layer connects every input feature to every output unit. Each example in a batch uses the same parameters. The batch size changes how many activations must be stored, while the weight count stays fixed.",
      "PyTorch Linear stores one weight row per output unit. For a matrix of row examples it multiplies by the transposed weight and broadcasts the bias across rows. Parameter count is only part of memory use. Gradients, activations and optimizer state also consume space.",
      "parameters = input width × output width + output width",
      "An input width of 8 and output width of 3 require 24 weights and 3 biases. For a batch of 16 examples the output shape is (16, 3), containing 48 activations.",
      """widths = [8, 3, 2]
sizes = [(a+1)*b for a,b in zip(widths, widths[1:])]
print("Layer sizes:", sizes)
print("Total parameters:", sum(sizes))
print("Float32 weight and bias bytes:", 4*sum(sizes))""",
      "Double the hidden width and then add a second hidden layer of the same size. Compare parameter growth with doubling batch size.",
      ("Which change increases activation memory but keeps learned weights fixed?", "A larger batch", "A wider hidden layer", "Adding a learned bias", "Each extra example needs its own intermediate values. It reuses the same layer parameters."),
      [(f"A dense layer maps {a} features to {b} units with a bias per unit. How many learned scalars?", (a+1)*b, f"Count {a*b} connections and {b} biases.") for a,b in ((4,3),(16,4),(2,8),(64,10))]),

    L("backprop", "Backpropagate through a chain",
      "Backpropagation is the chain rule applied in reverse through a computation. Cache intermediate values on the forward pass. Then pass a derivative backward through each operation by multiplying by the local slope. Branches contribute gradients that add together.",
      "For a scalar loss this reverse sweep obtains derivatives for many parameters without perturbing them one at a time. A gradient check compares the result with a centered difference. Avoid checking exactly at a corner of an activation where a derivative may not exist.",
      "z = wx     •     L = (z − y)²     •     ∂L/∂w = 2(z − y)x",
      "Take w = 2, x = 3 and y = 4. Forward gives z = 6 and L = 4. Backward gives ∂L/∂z = 4, then ∂z/∂w = 3. Their product is 12.",
      """w, x, y = 2., 3., 4.
def loss(v):
    return (v*x-y)**2

grad = 2*(w*x-y)*x
eps = 1e-5
print(grad, (loss(w+eps)-loss(w-eps))/(2*eps))""",
      "Use the same w in a second term (w−1)². Add its derivative to the first and compare the total with a numerical check.",
      ("Two paths from one parameter contribute gradients +5 and −2. What is the combined gradient?", "3", "−10", "5", "Multiply local derivatives along a path, then add contributions across paths that share the parameter."),
      [(f"With z = wx and L = (z−y)², let x = {x}, w = 2 and y = {y}. Find ∂L/∂w.", 2*(2*x-y)*x, f"The output is {2*x}. Multiply twice its residual by {x}.") for x,y in ((2,3),(3,7),(-1,2),(4,5))]),

    L("minibatches", "Make a mini-batch update",
      "Computing a full gradient after every example is expensive. A mini batch estimates the gradient from a subset. The average is noisy, but you can make more frequent updates and exploit fast parallel arithmetic.",
      "For a mean loss, average the per-example gradients. In PyTorch, backpropagation adds into existing gradient buffers. Clear them before a fresh update. When accumulating across unequal microbatches, weight by example count to recover the intended overall mean.",
      "g_batch = (g₁ + … + gᵦ) / B",
      "Two microbatches have sizes 2 and 6 and gradient means 1 and 5. Averaging the two means gives 3. The example-weighted mean is (2 × 1 + 6 × 5) / 8 = 4.",
      """batches = [[0,2], [4,4,5,5,6,6]]
means = [sum(b)/len(b) for b in batches]
print("Batch mean of means:", sum(means)/len(means))
print("Example mean:", sum(map(sum,batches))/sum(map(len,batches)))""",
      "Split the same examples into equal batches and repeat. Derive a factor for each loss when using gradient accumulation.",
      ("What happens if gradients accumulate unintentionally between optimizer steps?", "The next update includes earlier gradients", "Parameters are automatically frozen", "The learning rate becomes zero", "Backward adds contributions. Call zero_grad before a new independent step unless accumulation is deliberate."),
      [(f"A size-2 batch has gradient mean {a}. A size-6 batch has mean {b}. What is the mean across all eight examples?", (2*a+6*b)/8, f"Weight the first by 2 and second by 6. Divide their combined sum of {2*a+6*b} by 8.") for a,b in ((1,3),(0,8),(-2,2),(3,-1))]),

    L("momentum", "Build optimizer state",
      "A noisy sequence of gradients may zigzag across a valley. Momentum maintains a running direction that remembers previous gradients. Persistent signals reinforce one another and some oscillations cancel. The optimizer now has state beyond the model weights.",
      "Here the velocity is an exponential moving average with a one minus beta factor. Other conventions absorb that scale into the learning rate. Adam also tracks a moving average of squared gradients and corrects the initial bias of both moments. Restoring training requires optimizer state too.",
      "vₜ = βvₜ₋₁ + (1 − β)gₜ     •     wₜ = wₜ₋₁ − ηvₜ",
      "Let β = 0.75, old velocity 4 and new gradient −2. The new velocity is 3 − 0.5 = 2.5. Despite a negative gradient, this update still decreases the parameter.",
      """w, v, beta = 2., 0., 0.75
for g in [4, 4, -2, -2, -2]:
    v = beta*v + (1-beta)*g
    w -= 0.1*v
    print("v", round(v,3), "w", round(w,3))""",
      "Compare beta zero and 0.95. Count how many negative gradients are required to reverse the update direction.",
      ("What does β = 0 do in this velocity convention?", "Use only the current gradient", "Freeze every update", "Use only the previous velocity", "The coefficient of the old velocity vanishes, leaving the current gradient with coefficient one."),
      [(f"With β = 0.75, previous velocity {v} and new gradient {g}, find the new moving average.", .75*v+.25*g, f"Weight {v} by 0.75 and {g} by 0.25. Sum the two terms.") for v,g in ((2,6),(4,-4),(0,8),(-2,2))]),

    L("dropout", "Train and evaluate deliberately",
      "A network can memorize accidental patterns. Dropout randomly removes some activations during training, encouraging the model to work with different subsets of features. Evaluation uses a stable computation so repeated predictions can be compared.",
      "Inverted dropout scales each retained activation by the reciprocal keep probability. Its expectation matches the original activation. In PyTorch, eval switches dropout and batch normalization behavior. Inference mode separately disables gradient tracking overhead. Use both for ordinary evaluation.",
      "training output = mask × input / (1 − drop probability)",
      "For input 6 and drop probability 0.25, an activation is zero one quarter of the time and 8 otherwise. Its expectation is 0.25 × 0 + 0.75 × 8 = 6.",
      """from random import Random
from statistics import mean
rng = Random(4)
keep, x = 0.75, 6
draws = [x/keep if rng.random() < keep else 0 for _ in range(1000)]
print(draws[:8], "mean:", mean(draws), "eval:", x)""",
      "Lower the keep probability. Compare sample means and variances for 50 and 5,000 draws. Explain why the average can remain similar while variability increases.",
      ("Does disabling gradient tracking also turn off training dropout?", "No, switch the model to evaluation mode too", "Yes, it always turns off dropout", "Only for batch size one", "Training behavior and gradient recording are separate controls. Forgetting eval can make validation unnecessarily stochastic."),
      [(f"An activation of {x} survives inverted dropout with keep probability {p}. What value is emitted on this retained draw?", x/p, f"Divide the original {x} by its keep probability {p}.") for x,p in ((3,.5),(6,.75),(4,.25),(10,.5))])
]
