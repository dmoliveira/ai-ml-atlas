// Numerical views of the live simulation. The screen rounds for readability.
// CSV retains floating-point values and includes the controls for reproduction.
import { gravel, walls } from "./models.js";
import { labs } from "./catalog.js";
function table(caption, columns, rows) {
  return { caption, columns, rows };
}
const seq = (n, fn) => Array.from({ length: n }, (_, i) => fn(i));
const coord = (n) => [Math.floor(n / 10), n % 10];
const series = [
  (d) =>
    table(
      "The seven observations",
      ["Day", "Count", "Residual", "Squared error"],
      d.counts.map((v, j) => [j + 1, v, v - d.guess, (v - d.guess) ** 2]),
    ),
  (d) =>
    table(
      "The complete descent path",
      ["Step", "x", "y", "Loss"],
      d.path.map((p, j) => [j, ...p]),
    ),
  (d) =>
    table(
      "Each decision at the selected threshold",
      ["Truth", "Score", "Alarm", "Outcome"],
      [d.positives, d.negatives].flatMap((scores, j) =>
        scores.map((v) => [
          j ? "Healthy" : "Fault",
          v,
          v >= d.cut ? 1 : 0,
          v >= d.cut ? (j ? "FP" : "TP") : j ? "TN" : "FN",
        ]),
      ),
    ),
  (d) =>
    table(
      "Search grid and chosen path",
      ["Column", "Row", "Terrain", "Expanded", "Step on path"],
      seq(108, (j) => {
        const x = Math.floor(j / 9),
          y = j % 9,
          key = x * 10 + y,
          t = d.path.indexOf(key);
        return [
          x,
          y,
          gravel(x, y) ? "Gravel" : "Normal",
          Number(d.expanded.has(key)),
          t < 0 ? "" : t,
        ];
      }),
    ),
  (d) =>
    table(
      "Fitted line and residuals",
      ["x", "Observed", "Fitted", "Residual"],
      d.y.map((v, j) => [j, v, d.m * j + d.b, d.errors[j]]),
    ),
  (d) =>
    table(
      "Neighbors in order of distance",
      ["Rank", "x", "y", "Class", "Distance", "Votes"],
      d.training
        .map(([x, y, label]) => [
          x,
          y,
          label ? "Triangle" : "Circle",
          Math.sqrt((x - d.x) ** 2 + (y - d.y) ** 2),
        ])
        .sort((a, b) => a[3] - b[3])
        .map((row, j) => [j + 1, ...row, Number(j < d.k)]),
    ),
  (d) =>
    table(
      "Current ensemble",
      ["Sample", "Target", "Prediction", "Residual"],
      d.y.map((v, j) => [j + 1, v, d.pred[j], v - d.pred[j]]),
    ),
  (d) =>
    table(
      "Coordinates before and after projection",
      ["Point", "x", "y", "z", "Projected x", "Projected y", "Projected z"],
      d.cloud.map((p, j) => [j + 1, ...p, ...d.foot[j]]),
    ),
  (d) =>
    table(
      "Hidden units and contributions",
      ["Unit", "Input", "ReLU", "Weight", "Contribution"],
      d.units.map((u, j) => [
        j + 1,
        d.x + (1 - j) * d.w,
        u,
        j === 1 ? -2 : 1,
        u * (j === 1 ? -2 : 1),
      ]),
    ),
  (d) =>
    table(
      "The selected filter window",
      ["Column", "Row", "Pixel", "Weight", "Contribution"],
      seq(9, (j) => {
        const x = j % 3,
          y = Math.floor(j / 3),
          pixel = d.pixels[d.row + y][d.col + x],
          w = d.kernel[y][x] / d.divisor;
        return [d.col + x, d.row + y, pixel, w, pixel * w];
      }),
    ),
  (d) =>
    table(
      "Samples including both endpoints",
      ["Index", "Time in seconds", "Original", "Apparent"],
      seq(d.fs + 1, (j) => [
        j,
        j / d.fs,
        Math.cos((2 * Math.PI * d.hz * j) / d.fs),
        Math.cos((2 * Math.PI * d.apparent * j) / d.fs),
      ]),
    ),
  (d) =>
    table(
      "Attention weights by query and key",
      ["Query", ...d.tokens],
      d.weights.map((row, j) => [d.tokens[j], ...row]),
    ),
  (d) =>
    table(
      "Ranking and document vectors",
      ["Rank", "Key", "x", "y", "z", "Score"],
      d.matches.map((v, j) => [j + 1, v.key, ...v.p, v.score]),
    ),
  (d) =>
    table(
      "Paired positions for each point",
      [
        "Point",
        "Clean x",
        "Clean y",
        "Noisy x",
        "Noisy y",
        "Recovered x",
        "Recovered y",
      ],
      d.cloud.map((v, j) => [j + 1, ...v.clean, ...v.noisy, ...v.pred]),
    ),
  (d) =>
    table(
      "Grid value and greedy action",
      ["Column", "Row", "Cell", "Value", "Action"],
      Object.entries(d.V).map(([key, v]) => {
        const k = Number(key),
          type = walls.includes(k)
            ? "Wall"
            : k === 44
              ? "Goal"
              : k === 33
                ? "Pit"
                : k === 0
                  ? "Start"
                  : "Open";
        return [
          ...coord(k),
          type,
          d.policy[k] === undefined ? "" : v,
          ["Up", "Right", "Down", "Left"][d.policy[k]] ?? "",
        ];
      }),
    ),
  (d) =>
    table(
      "Fault scores by device family",
      ["Family", "Sample", "Score", "Detected"],
      ["A", "B"].flatMap((g) =>
        d[g].map((v, j) => [g, j + 1, v, Number(v >= d.cut)]),
      ),
    ),
];
export const readings = (id, model) => series[id - 1](model);
function encode(value) {
  const s = String(value);
  return /[",\n\r]/.test(s) ? '"' + s.replaceAll('"', '""') + '"' : s;
}
export function dataCSV(id, model, values) {
  const { columns, rows } = readings(id, model);
  const settings = labs[id - 1].controls.map(
    ([label]) => "control_" + label.toLowerCase().replace(/[^a-z0-9]+/g, "_"),
  );
  return (
    [[...columns, ...settings], ...rows.map((row) => [...row, ...values])]
      .map((row) => row.map(encode).join(","))
      .join("\r\n") + "\r\n"
  );
}
