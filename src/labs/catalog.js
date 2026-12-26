// A control is [label, minimum, maximum, increment, initial, optional value labels].
// Each shot is both a reproducible preset and a cue in a narrated demonstration.
function lab(
  name,
  concept,
  question,
  model,
  controls,
  shots,
  play,
  spatial = false,
) {
  return { name, concept, question, model, controls, shots, play, spatial };
}
export const labs = [
  lab(
    "The outlier effect",
    "missing-data",
    "Can one bad reading move the mean without moving the median?",
    "Six fixed counts and one adjustable count form the whole sample. The forecast is a single constant used for every reading. Both errors are computed on this sample.",
    [
      ["Last count", 4, 42, 1, 24],
      ["Forecast", 1, 18, 1, 8],
    ],
    [
      [
        [9, 7],
        "Seven daily counts start close together. Compare the forecast line with the mean and median.",
      ],
      [
        [38, 7],
        "Lift just the final count. The mean follows the outlier, while the middle observation stays in place.",
      ],
      [
        [38, 11],
        "Move the forecast toward the mean. Squared error rewards this move more than absolute error does.",
      ],
      [
        [38, 7],
        "Return to the median. The best constant depends on how much a large miss costs.",
      ],
    ],
    0,
  ),
  lab(
    "Gradient descent in 3D",
    "gradient-descent",
    "Which step size reaches the bottom quickly without bouncing away?",
    "The surface is L = (x² + 2y²)/2. Each update subtracts the learning rate times (x, 2y) from the current point. The trail ends at the edge of the view if the iterates diverge.",
    [
      ["Learning rate", 0.05, 1.2, 0.05, 0.35],
      ["Steps", 0, 20, 1, 6],
    ],
    [
      [
        [0.1, 0],
        "The orange point starts high on a bowl. The slope is twice as sensitive along the second axis.",
      ],
      [
        [0.1, 8],
        "Eight small gradient steps bring the point closer. Notice how slowly the last part of the path shrinks.",
      ],
      [
        [0.65, 8],
        "A larger step crosses the valley, then converges. Crossing the minimum once does not imply instability.",
      ],
      [
        [1.05, 8],
        "Above a learning rate of one, the second coordinate grows in magnitude. Watch the loss rise again.",
      ],
    ],
    1,
    true,
  ),
  lab(
    "Set an alarm threshold",
    "thresholds",
    "Can you reduce total cost without maximizing accuracy?",
    "Each dot represents one labeled reading. Scores at or above the threshold trigger an alarm. A false alarm costs one unit. The penalty for a missed fault is adjustable.",
    [
      ["Threshold", 0, 1, 0.05, 0.5],
      ["Cost per miss", 1, 12, 1, 5],
    ],
    [
      [
        [0.8, 1],
        "The vertical line is a cutoff. Only readings on its right trigger an inspection.",
      ],
      [
        [0.5, 1],
        "Lowering the cutoff catches more faults, but some healthy machines now trigger an alarm.",
      ],
      [
        [0.5, 8],
        "Suppose a missed fault costs eight times as much as a false alarm. The same decisions now have a different price.",
      ],
      [
        [0.25, 8],
        "Try a more sensitive threshold. Use total cost and the confusion matrix together to defend your choice.",
      ],
    ],
    0,
  ),
  lab(
    "Route a rover",
    "a-star",
    "Can a guiding estimate reduce search work without changing the cheapest route?",
    "A four-way grid charges one per normal step and the chosen price to enter gravel. Priority equals paid cost plus a fraction of Manhattan distance. Ties use paid cost, column, then row. The goal is excluded from the expansion count.",
    [
      ["Gravel cost", 1, 8, 1, 5],
      ["Heuristic weight", 0, 1, 0.1, 1],
    ],
    [
      [
        [1, 0],
        "A rover starts on the left. All steps cost one, so the shortest path crosses the central strip.",
      ],
      [
        [5, 0],
        "Raise the price of gravel. A longer route now saves energy. Blue squares show expanded cells.",
      ],
      [
        [5, 0.5],
        "Add half the Manhattan distance to the priority. The search pays more attention to the goal.",
      ],
      [
        [5, 1],
        "The full lower bound keeps this route optimal. Compare the expansion count with uniform cost search.",
      ],
    ],
    1,
  ),
  lab(
    "Fit a regression line",
    "residuals",
    "Can you minimize squared error by rotating and shifting the line?",
    "Nine fixed samples are compared with y = slope × x + intercept. Dashed segments are signed vertical residuals. The horizontal mean of the targets is the reference for R².",
    [
      ["Slope", -0.5, 2, 0.05, 0.55],
      ["Intercept", -2, 5, 0.1, 2.2],
    ],
    [
      [
        [0.1, 2],
        "Begin with a nearly flat line. Each dashed segment connects an observation to its predicted height.",
      ],
      [
        [0.7, 2],
        "Increase the slope. The longest residuals on the right shrink, and the squared error falls.",
      ],
      [
        [1.6, 2],
        "Keep rotating. The line now overshoots and many residuals change sign.",
      ],
      [
        [1, 1.5],
        "Use the intercept to shift every prediction equally. Seek small residuals with no obvious pattern.",
      ],
    ],
    0,
  ),
  lab(
    "Nearest-neighbor boundaries",
    "neighbors",
    "When do nearby observations disagree with a wider neighborhood?",
    "The colored regions show exact Euclidean votes at a grid of sample locations. Circles and triangles are the labeled training set. Equal distances use the original point order. The outlined query never joins training.",
    [
      ["Neighbors", 1, 11, 2, 3],
      ["Query x", 0, 10, 0.1, 5.2],
      ["Query y", 0, 6, 0.1, 3.1],
    ],
    [
      [
        [1, 2.6, 3.9],
        "The query takes the label of one nearest observation. Small islands can form around unusual points.",
      ],
      [
        [5, 2.6, 3.9],
        "Ask five neighbors instead. The outlined circle reaches the farthest voter and the boundary changes.",
      ],
      [
        [5, 7.8, 2.4],
        "Move the query across the boundary. The highlighted connections identify exactly which examples voted.",
      ],
      [
        [11, 7.8, 2.4],
        "A wide neighborhood smooths local details. Compare the vote counts before trusting a confident region.",
      ],
    ],
    1,
  ),
  lab(
    "Boost a staircase",
    "boosting",
    "How do learning rate and tree count change the fitted curve?",
    "Each round tries every split between adjacent samples and fits two residual means. The best stump minimizes residual squared error. This is squared-loss gradient boosting with no penalty, starting at the target mean.",
    [
      ["Rounds", 0, 30, 1, 5],
      ["Learning rate", 0.05, 1, 0.05, 0.45],
    ],
    [
      [
        [0, 0.5],
        "Start from a constant predictor. The remaining vertical errors are the targets for the next small tree.",
      ],
      [
        [1, 0.5],
        "One decision stump cuts the axis in two. Each side corrects half of its average residual.",
      ],
      [
        [8, 0.5],
        "The sum of several simple splits creates a staircase. Each round is fitted after the previous one.",
      ],
      [
        [25, 0.85],
        "More aggressive corrections can fit small fluctuations. Check separate validation data before adding more trees.",
      ],
    ],
    0,
  ),
  lab(
    "Project a cloud in 3D",
    "principal-components",
    "Which horizontal direction retains the most variation?",
    "A centered three-dimensional cloud is projected onto a unit line in the horizontal plane. Captured energy is the sum of squared projection lengths divided by total squared length. The vertical coordinate prevents perfect reconstruction.",
    [
      ["Axis angle", 0, 180, 1, 35],
      ["Scatter", 0, 1.5, 0.05, 0.5],
    ],
    [
      [
        [115, 0.35],
        "A thin line is our entire compressed representation. Each dot drops perpendicularly onto that line.",
      ],
      [
        [70, 0.35],
        "Rotate the projection axis. The points spread along the line and the reconstruction distances shrink.",
      ],
      [
        [32, 0.35],
        "Point along the long direction of the cloud. A single coordinate now retains most of its energy.",
      ],
      [
        [32, 1.3],
        "Increase the scatter. A second component would now capture more of the variation left behind.",
      ],
    ],
    0,
    true,
  ),
  lab(
    "Build a ReLU network",
    "neuron",
    "Can three simple activations make a peak?",
    "The hidden units are ReLU(x + w), ReLU(x) and ReLU(x − w). A linear output combines them with weights 1, −2 and 1. ReLU returns the larger of zero and its input.",
    [
      ["Input x", -4, 4, 0.1, -0.7],
      ["Half-width w", 0.5, 3, 0.1, 1.8],
    ],
    [
      [
        [-3, 2],
        "Each hidden unit waits for its input to turn positive. At the far left all three are silent.",
      ],
      [
        [-1, 2],
        "The first unit switches on. Its output increases at a constant rate, forming one side of a peak.",
      ],
      [
        [1, 2],
        "Past zero, the middle unit subtracts twice its activation. That turns the rising line downward.",
      ],
      [
        [3, 2],
        "When the last unit switches on, the slopes cancel. Three simple bends produced a triangular response.",
      ],
    ],
    0,
  ),
  lab(
    "Convolution microscope",
    "convolution",
    "Which filters respond to the edge and which respond to the interior?",
    "A three-by-three kernel slides over an eight-by-eight image without padding or flipping. The output is a six-by-six grid. Blue is negative, orange positive. The average kernel divides its sum by nine.",
    [
      ["Column", 0, 5, 1, 1],
      ["Row", 0, 5, 1, 2],
      ["Filter", 0, 2, 1, 0, ["Vertical edges", "Horizontal edges", "Average"]],
    ],
    [
      [
        [0, 2, 0],
        "The yellow frame marks a three by three patch. Multiply corresponding entries by the kernel and add.",
      ],
      [
        [2, 2, 0],
        "On constant brightness the positive and negative columns cancel. Moving the patch changes a single highlighted output.",
      ],
      [
        [3, 0, 1],
        "Rotate the edge detector. A horizontal change in brightness now creates a strong response along the top.",
      ],
      [
        [3, 2, 2],
        "Switch to the average filter. Positive coefficients preserve a bright interior while smoothing its edges.",
      ],
    ],
    0,
  ),
  lab(
    "Sample a signal",
    "frequencies",
    "Can two different frequencies produce identical observations?",
    "A continuous cosine wave is sampled uniformly for one second. The lower-frequency alias is the absolute distance to the closest multiple of the sampling rate. Dashed and solid curves coincide at sample times.",
    [
      ["Signal frequency", 1, 15, 0.5, 7],
      ["Samples per second", 3, 32, 1, 10],
    ],
    [
      [
        [3, 20],
        "The teal wave is continuous. Dots mark what the sensor actually recorded over one second.",
      ],
      [
        [7, 20],
        "Raise the signal frequency while keeping the clock fixed. There are fewer readings in each cycle.",
      ],
      [
        [7, 10],
        "At ten samples per second, a seven hertz cosine looks exactly like a three hertz cosine at every dot.",
      ],
      [
        [7, 24],
        "Raise the sampling rate again. The ambiguous low frequency disappears from the observed band.",
      ],
    ],
    0,
  ),
  lab(
    "Attention under a mask",
    "attention",
    "Where does a token send its attention when future keys are hidden?",
    "The six tokens have fixed two-dimensional query and key vectors. Scores are dot products divided by √2 and by temperature. Each visible row is normalized with softmax. Darker tiles represent larger weights, not causal importance.",
    [
      ["Query position", 1, 6, 1, 4],
      ["Temperature", 0.2, 2.5, 0.1, 0.8],
      ["Mask", 0, 1, 1, 1, ["Full", "Causal"]],
    ],
    [
      [
        [3, 1, 0],
        "Each row asks how a query divides its attention among six keys. Look across the outlined row.",
      ],
      [
        [3, 1, 1],
        "A causal mask excludes future positions. The remaining weights are normalized again to sum to one.",
      ],
      [
        [6, 0.3, 1],
        "At the last token all six keys are available. A lower temperature concentrates weight on strong matches.",
      ],
      [
        [6, 2.2, 1],
        "Raise the temperature and the distribution flattens. The scores keep the same ordering.",
      ],
    ],
    0,
  ),
  lab(
    "Vector neighbors in 3D",
    "cosine",
    "Do the longest document vectors always make the best matches?",
    "The orange arrow is a query of fixed length. Ten document vectors have different lengths and elevations. Cosine and inner product both rank higher scores first. Only cosine removes the effect of length.",
    [
      ["Query azimuth", 0, 360, 2, 28],
      ["Similarity", 0, 1, 1, 0, ["Cosine", "Inner product"]],
    ],
    [
      [
        [20, 0],
        "The orange arrow is a search query. Each endpoint represents a document. The three closest directions are highlighted.",
      ],
      [
        [20, 1],
        "Switch from cosine to raw inner product. Long vectors now have an advantage, even when the direction is less similar.",
      ],
      [
        [128, 1],
        "Rotate the query. The highest scoring document changes as the query moves across the collection.",
      ],
      [
        [128, 0],
        "Normalize again. Compare the ranked identifiers to see which matches depended on magnitude.",
      ],
    ],
    0,
    true,
  ),
  lab(
    "Signal from noise",
    "reverse-noise",
    "Why is a late diffusion step harder to reverse?",
    "A circle is mixed with fixed Gaussian noise using square-root variance weights. The reconstruction uses the true noise plus a controlled independent error. This oracle experiment isolates error amplification. Training a neural denoiser is the next project.",
    [
      ["Signal retained", 0.01, 1, 0.01, 0.44],
      ["Noise estimate error", 0, 0.5, 0.01, 0.12],
    ],
    [
      [
        [0.95, 0.1],
        "The original data forms a circle. Its noisy version is on the left and the reconstructed points are on the right.",
      ],
      [
        [0.35, 0.1],
        "Reduce the signal fraction. The circle is harder to see, but a good noise estimate still recovers its shape.",
      ],
      [
        [0.04, 0.1],
        "The remaining signal is tiny. Dividing by its amplitude magnifies the very same noise prediction error.",
      ],
      [
        [0.04, 0],
        "An exact noise estimate restores the circle. Real models must learn that estimate without seeing the answer.",
      ],
    ],
    0,
  ),
  lab(
    "Plan with value iteration",
    "bellman",
    "How many backups does it take for the reward to reach the start?",
    "The fixed grid uses deterministic moves, −0.1 for a normal step, +10 for entering the goal and −10 for entering the pit. Walls block motion. Each sweep reads only the previous values. Arrows show greedy actions with ties broken by a fixed order.",
    [
      ["Sweeps", 0, 15, 1, 8],
      ["Discount", 0.1, 1, 0.05, 0.9],
    ],
    [
      [
        [0, 0.9],
        "The rover begins at the bottom left. Values start at zero. The star rewards arrival and the cross ends a failed episode.",
      ],
      [
        [2, 0.9],
        "Two sweeps send the reward information two steps backward. Distant states still cannot see the goal value.",
      ],
      [
        [8, 0.9],
        "After eight sweeps the start reflects a complete route. The arrows choose moves using the current values.",
      ],
      [
        [8, 0.5],
        "With a smaller discount, distant rewards count much less. Compare the start value with the value near the star.",
      ],
    ],
    0,
  ),
  lab(
    "Stress-test a release",
    "slice-audit",
    "Can strong overall performance hide an unreliable device family?",
    "A synthetic audit uses 80 faults from family A and 20 from B. A sensor offset lowers only B’s scores. The example gate requires recall of at least 75% per family and a gap no larger than 15 percentage points. No healthy examples are included, so false alarms cannot be evaluated here.",
    [
      ["Threshold", 0.1, 0.9, 0.05, 0.45],
      ["B score drop", 0, 0.6, 0.02, 0.24],
    ],
    [
      [
        [0.45, 0],
        "Start with two device families. The longer row represents more examples, so it dominates combined recall.",
      ],
      [
        [0.45, 0.18],
        "A sensor change lowers scores in the smaller family. More of its real faults now fall below the cutoff.",
      ],
      [
        [0.45, 0.32],
        "Overall recall still looks far better than the smaller group’s rate. Check both gates before release.",
      ],
      [
        [0.2, 0.32],
        "Lowering the threshold may recover recall. This batch contains no healthy devices, so measure false alarms before rollout.",
      ],
    ],
    1,
  ),
];
