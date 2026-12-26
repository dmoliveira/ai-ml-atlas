// These pure functions drive the lab instruments, saved readings and movies.
export const sum = (xs) => xs.reduce((a, b) => a + b, 0);
export const mean = (xs) => sum(xs) / xs.length;
const sq = (x) => x * x;
const rad = (d) => (Math.PI * d) / 180;
const dot = (a, b) => sum(a.map((x, i) => x * b[i]));
const round = (x) => Number(x.toFixed(3));
export const fmt = (x) =>
  typeof x !== "number"
    ? x
    : Math.abs(x) > 9999 || (Math.abs(x) < 0.001 && x !== 0)
      ? x.toExponential(2)
      : String(round(x));
const pct = (n) => round(n * 100) + "%";
const series = (n, fn) => Array.from({ length: n }, (_, i) => fn(i));
function generator(seed) {
  let state = seed;
  return () => (state = (state * 16807) % 2147483647) / 2147483647;
}
function outlier([v, guess]) {
  const counts = [4, 6, 6, 7, 8, 9, v],
    avg = mean(counts),
    median = [...counts].sort((a, b) => a - b)[3];
  return {
    counts,
    avg,
    median,
    guess,
    metrics: {
      Mean: avg,
      Median: median,
      MAE: mean(counts.map((c) => Math.abs(c - guess))),
      MSE: mean(counts.map((c) => sq(c - guess))),
    },
  };
}
export const objective = (x, y) => sq(x) / 2 + sq(y);
function descent([rate, steps]) {
  const path = [[3, 1.75, objective(3, 1.75)]];
  for (let i = 0; i < steps; i++) {
    const [a, b] = path.at(-1),
      x = a - rate * a,
      y = b - 2 * rate * b;
    path.push([x, y, objective(x, y)]);
  }
  const [x, y, loss] = path.at(-1);
  return { path, metrics: { Loss: loss, "Final x": x, "Final y": y } };
}
function alarm([cut, penalty]) {
  const positives = [
    0.22, 0.3, 0.45, 0.55, 0.56, 0.64, 0.7, 0.79, 0.85, 0.89, 0.98,
  ];
  const negatives = [
    0.04, 0.08, 0.11, 0.18, 0.2, 0.28, 0.39, 0.48, 0.53, 0.68, 0.74,
  ];
  const tp = positives.filter((x) => x >= cut).length,
    fp = negatives.filter((x) => x >= cut).length;
  const fn = positives.length - tp,
    tn = negatives.length - fp;
  return {
    positives,
    negatives,
    cut,
    tp,
    fn,
    fp,
    tn,
    metrics: {
      Recall: pct(tp / positives.length),
      Precision: tp + fp ? pct(tp / (tp + fp)) : "No alarms",
      Accuracy: pct((tp + tn) / (positives.length + negatives.length)),
      Cost: penalty * fn + fp,
    },
  };
}
const moves = [
  [0, 1],
  [1, 0],
  [0, -1],
  [-1, 0],
];
export const gravel = (x, y) => x >= 3 && x <= 8 && y >= 3 && y <= 5;
function route([price, weight]) {
  const start = 4,
    goal = 114;
  const frontier = [[0, 0, start]],
    best = new Map([[start, 0]]),
    parent = new Map(),
    expanded = new Set();
  while (frontier.length) {
    frontier.sort(([a, b, c], [d, e, f]) => a - d || b - e || c - f);
    const [, cost, u] = frontier.shift();
    if (cost !== best.get(u)) continue;
    if (u === goal) break;
    expanded.add(u);
    for (const [dx, dy] of moves) {
      const x = Math.floor(u / 10) + dx,
        y = (u % 10) + dy;
      if (x < 0 || x > 11 || y < 0 || y > 8) continue;
      const v = x * 10 + y,
        next = cost + (gravel(x, y) ? price : 1);
      if (next >= (best.get(v) ?? Infinity)) continue;
      best.set(v, next);
      parent.set(v, u);
      frontier.push([next + weight * (11 - x + Math.abs(4 - y)), next, v]);
    }
  }
  const path = [goal];
  while (path.at(-1) !== start) path.push(parent.get(path.at(-1)));
  return {
    expanded,
    path: path.reverse(),
    metrics: {
      "Route cost": best.get(goal),
      Moves: path.length - 1,
      Expanded: expanded.size,
    },
  };
}
function regression([m, b]) {
  const y = [2.1, 2.2, 4.1, 3.5, 5.7, 6.1, 8.1, 8.5, 9.4];
  const errors = y.map((v, i) => v - (m * i + b));
  const mse = mean(errors.map(sq));
  return {
    m,
    b,
    y,
    errors,
    metrics: {
      MSE: mse,
      RMSE: Math.sqrt(mse),
      "R²": 1 - mse / mean(y.map((v) => sq(v - mean(y)))),
    },
  };
}
const training = [
  [1.1, 4.9, 0],
  [1.6, 3.4, 0],
  [2.1, 4.1, 0],
  [2.7, 5.1, 0],
  [3.1, 2.7, 0],
  [3.4, 3.8, 0],
  [4, 4.7, 0],
  [4.7, 5.3, 0],
  [4.8, 3.8, 0],
  [5.5, 4.3, 0],
  [7.25, 2.55, 0],
  [1.7, 1.9, 0],
  [3.3, 1.3, 1],
  [4.1, 2.35, 1],
  [5.2, 3.2, 1],
  [5.4, 1.2, 1],
  [6.1, 2.5, 1],
  [6.8, 1.7, 1],
  [7.3, 3.4, 1],
  [7.7, 1, 1],
  [8.4, 2.4, 1],
  [9.1, 3.8, 1],
  [8.4, 4.7, 1],
  [2.65, 3.9, 1],
];
export function vote(x, y, k) {
  const nearest = training
    .map(([a, b, c]) => [a, b, c, sq(a - x) + sq(b - y)])
    .sort((a, b) => a[3] - b[3])
    .slice(0, k);
  const n = sum(nearest.map((p) => p[2]));
  return { nearest, n, winner: n > k / 2 ? 1 : 0 };
}
// The training set is fixed. A single distance sort per cell gives the number
// of triangle votes for every k, in the same tie order as the query itself.
export function neighborGrid(width, height) {
  const counts = training.map(() => new Uint8Array(width * height));
  for (let row = 0; row < height; row++) {
    const y = 6 - (row + 0.5) / (height / 6);
    for (let col = 0; col < width; col++) {
      const x = (col + 0.5) / (width / 10);
      const { nearest } = vote(x, y, training.length);
      let positives = 0;
      for (let i = 0; i < nearest.length; i++) {
        positives += nearest[i][2];
        counts[i][row * width + col] = positives;
      }
    }
  }
  return counts;
}

function neighbors([k, x, y]) {
  const { nearest, n, winner } = vote(x, y, k);
  return {
    training,
    x,
    y,
    k,
    nearest,
    winner,
    metrics: {
      Class: winner ? "Triangle" : "Circle",
      "Circle votes": k - n,
      "Triangle votes": n,
    },
  };
}
function ensemble([rounds, eta]) {
  const y = [
    2.2, 1.9, 2.6, 1.5, 2.4, 4.6, 5.1, 5.4, 4.7, 5.9, 3.7, 3.1, 4.3, 3.6, 7.7,
    8.3, 7.2, 8.8, 7, 8.2,
  ];
  let pred = y.map(() => mean(y)),
    split;
  for (let j = 0; j < rounds; j++) {
    const err = y.map((v, i) => v - pred[i]);
    let loss = Infinity,
      best;
    for (let i = 1; i < err.length; i++) {
      const left = mean(err.slice(0, i)),
        right = mean(err.slice(i));
      const step = err.map((_, t) => (t < i ? left : right));
      const score = sum(err.map((v, t) => sq(v - step[t])));
      if (score < loss) {
        loss = score;
        best = step;
        split = i;
      }
    }
    pred = pred.map((v, t) => v + eta * best[t]);
  }
  return {
    y,
    pred,
    split,
    metrics: {
      "Train MSE": mean(y.map((v, i) => sq(v - pred[i]))),
      Trees: rounds,
      "Last cut": split ? "After " + split : "None",
    },
  };
}
function projection([angle, noise]) {
  const rng = generator(84);
  const u = [Math.cos(rad(angle)), Math.sin(rad(angle)), 0];
  const points = series(36, (i) => {
    const t = (i / 35 - 0.5) * 6.4,
      a = rad(32),
      b = noise * (rng() * 2 - 1);
    return [
      t * Math.cos(a) - b * Math.sin(a),
      t * Math.sin(a) + b * Math.cos(a),
      noise * (rng() * 2 - 1),
    ];
  });
  const center = points[0].map((_, j) => mean(points.map((p) => p[j])));
  const cloud = points.map((p) => p.map((x, j) => x - center[j]));
  const foot = cloud.map((p) => u.map((x) => x * dot(p, u)));
  const total = sum(cloud.map((p) => dot(p, p))),
    explained = sum(foot.map((p) => dot(p, p)));
  return {
    u,
    cloud,
    foot,
    metrics: {
      "Energy retained": pct(explained / total),
      "Mean squared distance": Math.max(0, (total - explained) / points.length),
    },
  };
}
export function network(x, w) {
  const units = [x + w, x, x - w].map((z) => Math.max(0, z));
  return { units, value: units[0] - 2 * units[1] + units[2] };
}
function neuron([x, w]) {
  const { units, value } = network(x, w);
  return {
    units,
    x,
    w,
    value,
    metrics: {
      Output: round(value),
      "Active units": units.filter((v) => v > 0).length,
      "Peak height": w,
    },
  };
}
function filter([col, row, mode]) {
  const pixels = series(8, (r) =>
    series(8, (c) => Number(r >= 1 && r <= 6 && c >= 2 && c <= 5)),
  );
  const kernels = [
    [
      [-1, 0, 1],
      [-1, 0, 1],
      [-1, 0, 1],
    ],
    [
      [-1, -1, -1],
      [0, 0, 0],
      [1, 1, 1],
    ],
    series(3, () => [1, 1, 1]),
  ];
  const kernel = kernels[mode],
    divisor = mode === 2 ? 9 : 1;
  const map = series(6, (r) =>
    series(
      6,
      (c) =>
        sum(
          kernel.map((k, i) => sum(k.map((v, j) => v * pixels[r + i][c + j]))),
        ) / divisor,
    ),
  );
  return {
    col,
    row,
    pixels,
    kernel,
    map,
    divisor,
    metrics: { Response: map[row][col], "Output width": 6, Weights: 9 },
  };
}
function alias([hz, fs]) {
  const apparent = Math.abs(hz - Math.round(hz / fs) * fs);
  return {
    hz,
    fs,
    apparent,
    metrics: {
      "Apparent frequency": apparent + " Hz",
      "Nyquist frequency": fs / 2 + " Hz",
      Aliasing: hz > fs / 2 ? "Yes" : hz === fs / 2 ? "At limit" : "No",
    },
  };
}
function attention([query, T, causal]) {
  const tokens = ["the", "rover", "sees", "a", "red", "flag"];
  const vectors = [
    [1.5, 0.1],
    [0.3, 2],
    [0.6, -1],
    [1.2, 0.25],
    [1, 0.9],
    [0.1, 1.8],
  ];
  const weights = vectors.map((q, i) => {
    const scores = vectors.map((k, j) =>
      causal && j > i ? -Infinity : dot(q, k) / Math.sqrt(2) / T,
    );
    const e = scores.map((s) => Math.exp(s - Math.max(...scores)));
    return e.map((v) => v / sum(e));
  });
  const row = weights[query - 1],
    max = Math.max(...row);
  return {
    tokens,
    vectors,
    weights,
    query: query - 1,
    causal,
    metrics: {
      "Strongest key": tokens[row.indexOf(max)],
      Weight: pct(max),
      "Visible keys": row.filter(Boolean).length,
    },
  };
}
function vectors([angle, metric]) {
  const point = (a, z, l) => [
    Math.cos(rad(a)) * Math.cos(rad(z)) * l,
    Math.sin(rad(a)) * Math.cos(rad(z)) * l,
    Math.sin(rad(z)) * l,
  ];
  const q = point(angle, 15, 2.7);
  const docs = [
    [12, 18, 1.6],
    [46, -12, 3.7],
    [83, 31, 2.9],
    [131, 13, 2],
    [158, 37, 3.6],
    [189, -14, 2.4],
    [227, 28, 3.1],
    [265, -5, 1.7],
    [309, 33, 2.8],
    [335, -30, 3.7],
  ];
  const matches = docs
    .map(([a, z, l], i) => {
      const p = point(a, z, l);
      return {
        p,
        key: String.fromCharCode(65 + i),
        score: dot(q, p) / (metric ? 1 : 2.7 * l),
      };
    })
    .sort((a, b) => b.score - a.score);
  return {
    q,
    matches,
    metrics: {
      "Top three": matches
        .slice(0, 3)
        .map((m) => m.key)
        .join(" · "),
      "Best score": matches[0].score,
      Metric: metric ? "Dot product" : "Cosine",
    },
  };
}
function diffusion([alpha, error]) {
  const rand = generator(901);
  const normal = () =>
    Math.sqrt(-2 * Math.log(rand())) * Math.cos(2 * Math.PI * rand());
  const a = Math.sqrt(alpha),
    b = Math.sqrt(1 - alpha);
  const cloud = series(160, (i) => {
    const t = (i / 160) * 2 * Math.PI;
    const clean = [Math.cos(t) * 1.4, Math.sin(t) * 1.4];
    const noise = [normal(), normal()];
    const noisy = clean.map((x, j) => a * x + b * noise[j]);
    const pred = noisy.map(
      (z, j) => (z - b * (noise[j] + error * normal())) / a,
    );
    return { noisy, pred, clean };
  });
  const rmse = Math.sqrt(
    mean(cloud.map((p) => sum(p.clean.map((x, j) => sq(p.pred[j] - x))) / 2)),
  );
  return {
    cloud,
    metrics: {
      "Signal amplitude": a,
      "Error multiplier": b / a,
      "Reconstruction RMSE": round(rmse),
    },
  };
}
export const walls = [11, 21, 13];
function iteration([sweeps, gamma]) {
  const board = series(25, (i) => Math.floor(i / 5) * 10 + (i % 5));
  const options = (s, V) =>
    moves
      .map(([dx, dy], dir) => {
        const t = s + dx * 10 + dy;
        const n = board.includes(t) && !walls.includes(t) ? t : s;
        const q = n === 44 ? 10 : n === 33 ? -10 : -0.1 + gamma * V[n];
        return { q, dir };
      })
      .sort((a, b) => b.q - a.q);
  let V = Object.fromEntries(board.map((s) => [s, 0]));
  const valid = board.filter((s) => ![...walls, 44, 33].includes(s));
  for (let i = 0; i < sweeps; i++) {
    const next = { ...V };
    for (const s of valid) next[s] = options(s, V)[0].q;
    V = next;
  }
  const policy = Object.fromEntries(
    valid.map((s) => [s, options(s, V)[0].dir]),
  );
  return {
    V,
    policy,
    metrics: {
      "Start value": V[0],
      "Positive states": valid.filter((s) => V[s] > 0).length,
      Sweeps: sweeps,
    },
  };
}
function audit([cut, drop]) {
  const device = (n, offset) =>
    series(n, (i) =>
      Math.max(
        0,
        Math.min(
          1,
          round(0.385 + 0.61 * Math.pow((i + 0.5) / n, 0.8) - offset),
        ),
      ),
    );
  const A = device(80, 0),
    B = device(20, drop);
  const rate = (arr) => arr.filter((v) => v >= cut).length / arr.length;
  const a = rate(A),
    b = rate(B),
    gap = Math.abs(a - b);
  const ok = Math.min(a, b) >= 0.75 && gap <= 0.15 + 1e-10;
  return {
    A,
    B,
    cut,
    a,
    b,
    ok,
    metrics: {
      Recall: pct(rate(A.concat(B))),
      "A recall": pct(a),
      "B recall": pct(b),
      Gate: ok ? "Pass" : "Hold",
    },
  };
}
const models = [
  outlier,
  descent,
  alarm,
  route,
  regression,
  neighbors,
  ensemble,
  projection,
  neuron,
  filter,
  alias,
  attention,
  vectors,
  diffusion,
  iteration,
  audit,
];
export const simulate = (id, values) => models[id - 1](values);
