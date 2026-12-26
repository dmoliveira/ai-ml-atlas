// Trace the selected run in plain language. Only the displayed values are rounded.
import { fmt as f, sum, mean, simulate, gravel } from "./models.js";
const dot = (x, y) => sum(x.map((v, i) => v * y[i]));
const sq = (v) => v * v;
const list = (v) => "[" + v.map(f).join(", ") + "]";
const par = (v) => (v < 0 ? "(" + f(v) + ")" : f(v));
const percent = (r) => f(100 * r) + "%";
const steps = [
  ({ counts, guess, metrics }) => {
    const ordered = counts.toSorted((a, b) => a - b);
    const errors = counts.map((v) => Math.abs(v - guess));
    return [
      [
        "Locate the middle",
        "Sorted counts " + list(ordered),
        `The fourth observation, ${ordered[3]}, is the median. Three observations lie on either side in sorted order.`,
      ],
      [
        "Average the counts",
        `${sum(counts)} ÷ 7 ≈ ${f(mean(counts))}`,
        "A one-unit change to any one observation moves the mean by one seventh.",
      ],
      [
        "Score your constant",
        `MAE = ${sum(errors)} ÷ 7 ≈ ${f(metrics.MAE)}`,
        `At a forecast of ${guess}, the absolute errors are ${list(errors)}. Squaring each error before taking the average gives MSE ≈ ${f(metrics.MSE)}.`,
      ],
    ];
  },
  ({ path }, [rate, n]) => {
    const [x, y, loss] = path.at(-1);
    return [
      [
        "Read the gradient",
        "∇L = (x, 2y)",
        "The starting point is (3, 1.75). Moving the same distance along y changes its gradient twice as much as along x.",
      ],
      [
        "Find the update factors",
        `1 − ${rate} = ${f(1 - rate)}   ·   1 − 2 × ${rate} = ${f(1 - 2 * rate)}`,
        "Multiply x by the first factor and y by the second at every step. A negative factor flips the sign. Magnitudes above one cause growth.",
      ],
      [
        "Apply the factors repeatedly",
        `x = 3 × (${f(1 - rate)})^${n} ≈ ${f(x)}\ny = 1.75 × (${f(1 - 2 * rate)})^${n} ≈ ${f(y)}`,
        n
          ? "A straight line on one axis can hide oscillation on the other. Inspect both coordinates in the table."
          : "Zero steps leaves the initial point unchanged. The empty product is one.",
      ],
      [
        "Evaluate the surface",
        `L = x²/2 + y² ≈ ${f(loss)}`,
        "This is the height of the last point, calculated before rounding either coordinate.",
      ],
    ];
  },
  ({ cut, tp, fn, fp, tn, metrics }, [, penalty]) => [
    [
      "Count the decisions",
      `TP = ${tp}   FN = ${fn}   FP = ${fp}   TN = ${tn}`,
      `An alarm fires at a score of ${cut} or above. Read the first two counts among actual faults and the last two among healthy cases.`,
    ],
    [
      "Change the denominator",
      `Recall = ${tp}/${tp + fn} ≈ ${metrics.Recall}\nPrecision = ${tp + fp ? tp + "/" + (tp + fp) + " ≈ " + metrics.Precision : "undefined"}`,
      tp + fp
        ? "Recall asks about all actual faults. Precision asks about all alarms."
        : "There are no alarms, so there is no denominator for precision.",
    ],
    [
      "Price both mistakes",
      `${fn} × ${penalty} + ${fp} × 1 = ${metrics.Cost}`,
      "Count each missed fault at the selected penalty, then add one unit per false alarm.",
    ],
  ],
  ({ path, metrics }, [price, weight]) => {
    const g = path
      .slice(1)
      .filter((s) => gravel(Math.floor(s / 10), s % 10)).length;
    const paved = metrics.Moves - g;
    return [
      [
        "Price the direct route",
        `5 × 1 + 6 × ${price} = ${5 + 6 * price}`,
        "The straight path takes eleven moves. Six destinations are gravel. The starting cell is free.",
      ],
      [
        "Price a detour",
        "11 + 2 + 2 = 15",
        "Move two rows away from the gravel, cross the map, then move two rows back. All fifteen moves enter paved cells.",
      ],
      [
        "Sum the chosen path",
        `${paved} × 1 + ${g} × ${price} = ${metrics["Route cost"]}`,
        `The search expanded ${metrics.Expanded} states. Its priority adds ${weight} times the remaining Manhattan distance to the cost so far. This estimate cannot exceed the remaining cost on this map.`,
      ],
    ];
  },
  ({ m, b, y, errors, metrics }) => {
    const x = errors.map(Math.abs).indexOf(Math.max(...errors.map(Math.abs)));
    const total = sum(errors.map(sq)),
      baseline = sum(y.map((v) => sq(v - mean(y))));
    return [
      [
        "Find the largest miss",
        `ŷ = ${m} × ${x} + ${par(b)} ≈ ${f(m * x + b)}\ny − ŷ ≈ ${f(errors[x])}`,
        `At x = ${x} the observed value is ${y[x]}. A positive residual means the line predicted too little.`,
      ],
      [
        "Measure the typical scale",
        `MSE ≈ ${f(total)} ÷ 9 ≈ ${f(metrics.MSE)}\nRMSE ≈ ${f(metrics.RMSE)}`,
        "Square the nine residuals, average and take the square root to recover the original units.",
      ],
      [
        "Compare with the mean",
        `R² = 1 − SSE / SST ≈ 1 − ${f(total)} / ${f(baseline)} ≈ ${f(metrics["R²"])}`,
        "SSE sums your squared residuals. SST sums the squared errors of predicting the target mean. A negative score means this line loses to that constant.",
      ],
    ];
  },
  ({ nearest, x, y, k, metrics }) => {
    const [a, b, label, d2] = nearest[0];
    return [
      [
        "Find the closest sample",
        `d² = (${a} − ${x})² + (${b} − ${y})² ≈ ${f(d2)}`,
        `The first neighbor is a ${label ? "triangle" : "circle"}. Sorting squared distances gives the same order as sorting distances.`,
      ],
      [
        "Stop at the requested rank",
        `Rank ${k} · d ≈ ${f(Math.sqrt(nearest.at(-1)[3]))}`,
        "Take exactly k samples. If samples are tied at the cutoff, the earlier one in the training list wins.",
      ],
      [
        "Count one vote per neighbor",
        `Circles = ${metrics["Circle votes"]}   ·   Triangles = ${metrics["Triangle votes"]}`,
        `The predicted class is ${metrics.Class.toLowerCase()}. With two classes and an odd k there is always a strict majority.`,
      ],
    ];
  },
  ({ y, pred, split, metrics }, [rounds, eta]) => {
    const initial = mean(y);
    const previous = rounds ? simulate(7, [rounds - 1, eta]).pred : pred;
    const residuals = y.map((t, j) => t - previous[j]);
    return [
      [
        "Start with a constant",
        `F₀ = mean(y) ≈ ${f(initial)}`,
        "The mean minimizes squared error among constant predictions. Each new tree fits the residuals left by the ensemble so far.",
      ],
      rounds
        ? [
            "Fit the last stump",
            `Left mean ≈ ${f(mean(residuals.slice(0, split)))}\nRight mean ≈ ${f(mean(residuals.slice(split)))}`,
            `The best split is after sample ${split}. On each side, average the old residuals. The split minimizes the sum of within-side squared deviations.`,
          ]
        : [
            "Inspect the first residual",
            `${y[0]} − ${f(initial)} ≈ ${f(residuals[0])}`,
            "At zero rounds all fitted values equal the starting constant. Increase rounds to see the split and its correction.",
          ],
      rounds
        ? [
            "Update sample one",
            `${f(previous[0])} + ${eta} × ${par(mean(residuals.slice(0, split)))} ≈ ${f(pred[0])}`,
            "The first sample belongs to the left leaf. The learning rate scales its correction.",
          ]
        : [
            "Keep the baseline",
            `First prediction ≈ ${f(pred[0])}`,
            "With no trees, changing the learning rate has no effect.",
          ],
      [
        "Check the whole fit",
        `Train MSE ≈ ${f(metrics["Train MSE"])}`,
        `Average the squared errors across all ${y.length} training rows. This calculation uses no held-out rows.`,
      ],
    ];
  },
  ({ u, cloud, foot, metrics }) => {
    const t = dot(cloud[0], u),
      total = sum(cloud.map((p) => dot(p, p))),
      kept = sum(foot.map((p) => dot(p, p)));
    return [
      [
        "Find one coordinate",
        `p = ${list(cloud[0])}\nu = ${list(u)}\np · u ≈ ${f(t)}`,
        "Use the first centered point and the current unit direction. The dot product is a signed distance along the line.",
      ],
      [
        "Reconstruct the point",
        `(p · u)u ≈ ${list(foot[0])}`,
        "The third coordinate of this horizontal direction is zero. The reconstruction loses any vertical component.",
      ],
      [
        "Add squared lengths",
        `Kept / total ≈ ${f(kept)} / ${f(total)} ≈ ${metrics["Energy retained"]}`,
        `By orthogonality, subtract kept energy from total energy to get the sum of squared distances. Divide by ${cloud.length} for the mean, approximately ${f(metrics["Mean squared distance"])}.`,
      ],
    ];
  },
  ({ x, w, units, metrics }) => [
    [
      "Shift the input",
      `[x + w, x, x − w] ≈ ${list([x + w, x, x - w])}`,
      `The input is ${x}. The half-width ${w} sets the two outer breakpoints.`,
    ],
    [
      "Clip below zero",
      `ReLU outputs ≈ ${list(units)}`,
      `Each unit keeps only positive input. The active count is ${metrics["Active units"]}.`,
    ],
    [
      "Combine the units",
      `${f(units[0])} − 2 × ${f(units[1])} + ${f(units[2])} ≈ ${f(metrics.Output)}`,
      "The negative weight on the middle unit reverses the slope. Beyond the right breakpoint the three slopes sum to zero.",
    ],
  ],
  ({ row, col, pixels, kernel, divisor, metrics }) => {
    const block = kernel.map((_, j) => pixels[row + j].slice(col, col + 3));
    const sums = block.map((p, j) => dot(p, kernel[j]));
    return [
      [
        "Read the input patch",
        block.map(list).join("\n"),
        `Its top left pixel is at column ${col}, row ${row}, counting from zero. Sliding a width-three window over eight columns yields six valid positions.`,
      ],
      [
        "Multiply corresponding entries",
        kernel
          .map((r, j) => list(block[j]) + " · " + list(r) + " = " + sums[j])
          .join("\n"),
        "Use the filter in its displayed orientation. Each row contributes a dot product.",
      ],
      [
        "Add the row contributions",
        `(${sums.map(par).join(" + ")}) ÷ ${divisor} ≈ ${f(metrics.Response)}`,
        divisor === 9
          ? "Dividing by nine turns the local sum into an average."
          : "The response is signed. Reversing which side is bright reverses the sign.",
      ],
    ];
  },
  ({ hz, fs, apparent }) => {
    const multiple = Math.round(hz / fs);
    return [
      [
        "Locate the limit",
        `${fs} ÷ 2 = ${fs / 2} Hz`,
        hz === fs / 2
          ? "This tone lies exactly at the sampling limit. At this frequency the observed amplitudes can depend strongly on phase."
          : "A cosine below half the sampling rate is inside the baseband.",
      ],
      [
        "Find the nearest multiple",
        `round(${hz} / ${fs}) = ${multiple}`,
        "For a half-integer tie, choose the higher multiple. Both choices yield the same absolute frequency difference.",
      ],
      [
        "Fold the frequency",
        `|${hz} − ${multiple} × ${fs}| = ${apparent} Hz`,
        `At the first sample after time zero, cos(2π × ${hz}/${fs}) and cos(2π × ${apparent}/${fs}) both give approximately ${f(Math.cos((2 * Math.PI * hz) / fs))}. Adding complete cycles and reversing phase sign preserve these cosine samples.`,
      ],
    ];
  },
  ({ tokens, vectors, weights, query, causal }, [, temp]) => {
    const visible = causal ? query + 1 : tokens.length;
    const q = vectors[query],
      keys = vectors.slice(0, visible);
    const raw = keys.map((k) => dot(k, q)),
      scores = raw.map((v) => v / Math.sqrt(q.length) / temp);
    const mx = Math.max(...scores),
      scaled = scores.map((v) => Math.exp(v - mx));
    const k = scores.indexOf(mx);
    return [
      [
        "Score the visible keys",
        `q = ${list(q)}\nq · K ≈ ${list(raw)}`,
        `Query ${query + 1} is “${tokens[query]}”. Use the first ${visible} keys in reading order. ${causal ? "Any future positions are excluded before normalization." : "Full attention makes all positions visible."}`,
      ],
      [
        "Scale and shift",
        `scores = (q · K) / (√2 × ${temp})\nscores ≈ ${list(scores)}`,
        "Divide by the square root of key width and by temperature. Subtract the largest score before exponentiating to avoid overflow.",
      ],
      [
        "Normalize the row",
        `exp(scores − max) ≈ ${list(scaled)}\nrow ≈ ${list(weights[query])}`,
        `The strongest key is “${tokens[k]}” at position ${k + 1}. Its shifted exponential is one, so its weight is 1 divided by the sum of shifted exponentials, approximately ${percent(weights[query][k])}.`,
      ],
    ];
  },
  ({ q, matches }, [, mode]) => {
    const { key, p, score } = matches[0],
      product = dot(q, p),
      length = Math.hypot(...p);
    return [
      [
        "Inspect the winning pair",
        `q ≈ ${list(q)}\n${key} ≈ ${list(p)}`,
        "The search compares the query with ten document vectors. Both direction and length can affect a dot product.",
      ],
      [
        "Take the dot product",
        `q · ${key} ≈ ${f(product)}`,
        "Multiply each pair of corresponding coordinates and add the three products.",
      ],
      [
        "Apply the selected metric",
        mode
          ? `Inner product ≈ ${f(score)}`
          : `Cosine ≈ ${f(product)} / (2.7 × ${f(length)}) ≈ ${f(score)}`,
        `The query length is 2.7. Document ${key} has length ${f(length)}. ${mode ? "This ranking retains the influence of both lengths." : "Dividing by both lengths compares direction alone."} The runner-up is ${matches[1].key} with score ${f(matches[1].score)}.`,
      ],
    ];
  },
  ({ cloud, metrics }, [alpha, error]) => {
    const a = Math.sqrt(alpha),
      b = Math.sqrt(1 - alpha);
    const { clean, pred } = cloud[0];
    const sse = sum(
      cloud.map(({ clean: x, pred: y }) => sum(x.map((v, j) => sq(y[j] - v)))),
    );
    return [
      [
        "Separate the amplitudes",
        `a = √${alpha} ≈ ${f(a)}\nb = √(1 − ${alpha}) ≈ ${f(b)}`,
        "A noisy coordinate equals a times the signal plus b times the noise. Their squared multipliers sum to one.",
      ],
      [
        "Propagate a prediction error",
        `x̂ − x = −(b/a) × error\nb/a ≈ ${f(b / a)}`,
        `Subtract the estimated noise term and divide by a. The error input sets the standard deviation of the noise prediction error to ${error}. Its expected scale after reconstruction is approximately ${f((error * b) / a)}.`,
      ],
      [
        "Check the measured error",
        `First clean point ≈ ${list(clean)}\nReconstruction ≈ ${list(pred)}\nRMSE ≈ √(${f(sse)} / ${cloud.length * 2}) ≈ ${f(metrics["Reconstruction RMSE"])}`,
        "Sum the squared differences over both coordinates of every point. A finite sample can differ from its expected scale.",
      ],
    ];
  },
  ({ V }, [sweeps, gamma]) => {
    const prior = sweeps ? simulate(15, [sweeps - 1, gamma]).V : V;
    const options = [1, 10, 0, 0].map((s) => -0.1 + gamma * prior[s]);
    return [
      [
        "Read the previous grid",
        `Up = ${f(prior[1])}   Right = ${f(prior[10])}\nStay = ${f(prior[0])}`,
        sweeps
          ? `Use values after ${sweeps - 1} completed sweeps. At the start, moving down or left hits the boundary and leaves the position unchanged.`
          : "All values begin at zero. The first update below is a preview.",
      ],
      [
        "Price the four moves",
        `Q = −0.1 + ${gamma} × V(next)\nQ ≈ ${list(options)}`,
        "The order is up, right, down, left. No move from the start ends the episode immediately. At other cells, entering the goal or pit pays the terminal reward alone.",
      ],
      [
        "Choose the maximum",
        sweeps
          ? `V(start) ≈ ${f(V[0])}`
          : `V₀(start) = 0\nV₁(start) ≈ ${f(Math.max(...options))}`,
        "A full sweep updates every cell from the same previous grid. A reward can travel backward by only one move per sweep.",
      ],
    ];
  },
  ({ A, B, cut, a, b, ok }) => {
    const nA = A.filter((x) => x >= cut).length,
      nB = B.filter((x) => x >= cut).length;
    return [
      [
        "Use the same threshold",
        `A = ${nA}/80 = ${percent(a)}\nB = ${nB}/20 = ${percent(b)}`,
        `Count a fault as detected when its score is at least ${cut}. A single missed fault costs family B five percentage points of recall.`,
      ],
      [
        "Combine using the counts",
        `Overall = (${nA} + ${nB}) / 100 = ${percent((nA + nB) / 100)}`,
        "Family A contributes four times as many cases. Averaging the two family percentages with equal weights would answer a different question.",
      ],
      [
        "Apply both release conditions",
        `Lower recall = ${percent(Math.min(a, b))}\nAbsolute gap = ${f(100 * Math.abs(a - b))} percentage points`,
        `${ok ? "Pass" : "Hold"}. Both recalls must reach 75% and the gap must be at most 15 percentage points. This sample provides no estimate of false alarms.`,
      ],
    ];
  },
];
export const calculate = (id, model, values) => steps[id - 1](model, values);
