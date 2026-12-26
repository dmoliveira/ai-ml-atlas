// Keep a testable target separate from the open question at the start of each lab.
// All conditions depend on the reproducible settings and the resulting simulation.
function target(goal, hint, reflect, reached) {
  return { goal, hint, reflect, reached };
}

export const targets = [
  target(
    "Set the last count to 40. Find the integer forecast that minimizes mean absolute error.",
    "Sort the seven counts. Moving one step toward the middle helps more observations than it hurts.",
    "Compare the forecast nearest the mean with your saved forecast. Which one wins under squared error? Explain the switch.",
    (m, [count]) => count === 40 && m.guess === m.median,
  ),
  target(
    "Get the loss below 0.001 in five gradient steps or fewer.",
    "The two coordinates shrink by factors of 1 − η and 1 − 2η. Try balancing their absolute values.",
    "Increase the learning rate to 1.1 and repeat. Which direction becomes unstable first? Use the two update factors to explain why.",
    (m, [, steps]) => steps <= 5 && m.metrics.Loss < 0.001,
  ),
  target(
    "Keep the miss cost at 5. Catch every fault while paying at most 7 in total.",
    "Walk the threshold up from zero. Stop just before the first positive score would be excluded.",
    "Raise the threshold one more step. Compare the cost of losing one true alarm with the cost of keeping an extra false alarm.",
    (m, [, cost]) => cost === 5 && m.fn === 0 && m.metrics.Cost <= 7,
  ),
  target(
    "Find an 11-move route costing 11 while expanding fewer than 15 states.",
    "Make direct travel affordable. Then use distance to the goal to prioritize which cells to explore.",
    "Hold the gravel cost fixed and set the heuristic weight to zero. Does doing more work improve the route?",
    (m) =>
      m.metrics.Moves === 11 &&
      m.metrics["Route cost"] === 11 &&
      m.metrics.Expanded < 15,
  ),
  target(
    "Adjust both coefficients until the line has a root mean squared error below 0.55.",
    "Make the average residual close to zero, then check whether residuals still trend upward or downward across x.",
    "Which points still lie far from the line? Describe a measurement check you would make before dropping either one.",
    (m) => m.metrics.RMSE < 0.55,
  ),
  target(
    "Find a query where circles win by exactly one vote among five neighbors.",
    "Set the neighborhood size first. Move the query slowly across the class boundary.",
    "Keep the query fixed and switch to one neighbor. What might an incorrectly labeled point do to these two decisions?",
    (m) => m.k === 5 && m.metrics["Circle votes"] === 3,
  ),
  target(
    "Use at most eight trees and bring training mean squared error below 0.30.",
    "A larger learning rate applies more of each fitted correction. Compare rates at the same round count.",
    "Does a lower training error predict a better validation score? Specify a split and stopping rule for a fair test.",
    (m) => m.metrics.Trees <= 8 && m.metrics["Train MSE"] < 0.3,
  ),
  target(
    "Keep scatter at 0.5. Find a projection that loses almost all the structure, with mean squared distance above 3.65.",
    "Turn the axis until it crosses the long direction of the cloud at nearly a right angle. Rotating the camera only changes your view.",
    "Rotate the axis by 90 degrees. Why is some information still lost even at the best horizontal angle?",
    (m, [, scatter]) =>
      scatter === 0.5 && m.metrics["Mean squared distance"] > 3.65,
  ),
  target(
    "Make all three hidden units active while the network output is zero.",
    "Move the input to the right of the last bend. Track the sign of each output weight.",
    "Substitute the three positive activations into the weighted sum. Which terms cancel for any input beyond this bend?",
    (m) => m.metrics["Active units"] === 3 && Math.abs(m.value) < 1e-10,
  ),
  target(
    "With the vertical edge filter, find a patch that gives a response of −3.",
    "Look for three bright pixels on the negative side of the filter and three dark pixels opposite them.",
    "Move to the opposite edge. Why can equally sharp boundaries produce opposite signs?",
    (m, [, , filter]) => filter === 0 && m.metrics.Response === -3,
  ),
  target(
    "Sample a 7 Hz signal strictly above twice its frequency using at most 16 samples per second.",
    "Compare the signal frequency with the Nyquist frequency. They must be strictly separated for this exercise.",
    "Now sample at 10 Hz. What slower cosine would produce the same samples, and why can the samples alone no longer identify the original?",
    (m) => m.hz === 7 && m.fs > 2 * m.hz && m.fs <= 16,
  ),
  target(
    "Select query 3 with causal masking. Give its own token over 80% of the attention weight.",
    "Check the third row. Decreasing temperature magnifies score differences among the visible keys.",
    "Remove the mask without changing temperature. Which entries become nonzero? Explain why the original zeros were exact.",
    (m) => Boolean(m.causal) && m.query === 2 && m.weights[2][2] > 0.8,
  ),
  target(
    "Make document B the first result with a similarity score above 8.",
    "A cosine cannot exceed one. Try a metric that rewards length as well as direction, then turn the query.",
    "Keep the direction and switch metrics. Which document gains the most from its length? Would you want length to matter for a search engine?",
    (m) => m.matches[0].key === "B" && m.matches[0].score > 8,
  ),
  target(
    "Set noise estimate error to 0.10. Keep reconstruction RMSE below 0.06 without retaining more than 0.8 of the signal.",
    "More retained signal reduces the error multiplier. Use it to reason about the noise estimate before inspecting the reconstruction.",
    "Compare retained fractions of 0.8 and 0.4 with the same error. Does reconstruction error simply double? Trace both square roots.",
    (m, [retained, error]) =>
      error === 0.1 &&
      retained <= 0.8 &&
      m.metrics["Reconstruction RMSE"] < 0.06,
  ),
  target(
    "Raise the start value above 6 in eight sweeps or fewer.",
    "A sweep propagates information by one move. A higher discount preserves more of a distant goal’s value.",
    "Remove one sweep. Why can the value at the start change abruptly while cells near the goal remain stable?",
    (m, [sweeps]) => sweeps <= 8 && m.metrics["Start value"] > 6,
  ),
  target(
    "Keep the B score drop at 0.24. Adjust the threshold until both families pass the release gate.",
    "Check both recalls and the gap. A high overall recall can hide a shortfall for the smaller family.",
    "Could an alarm that always fires pass this gate? Name the missing examples and one extra metric needed for a release decision.",
    (m, [, drop]) => drop === 0.24 && m.ok,
  ),
];
