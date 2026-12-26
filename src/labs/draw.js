import { fmt, network, gravel, walls, neighborGrid } from "./models.js";

// Logical dimensions stay the same on a phone, a Retina display and in video.
const W = 960,
  H = 540,
  pi = Math.PI,
  tau = 2 * pi;
const ink = "#122e39",
  muted = "#486571",
  grid = "#d8e6e6",
  teal = "#00766e",
  blue = "#245bc0",
  orange = "#cf4a12",
  yellow = "#facc51",
  violet = "#684bb5",
  red = "#ac2946",
  paper = "#f7fbfb";
const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
function painter(c) {
  function rect(x, y, w, h, color, r = 0, outline = "", bw = 2) {
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    if (color) {
      c.fillStyle = color;
      c.fill();
    }
    if (outline) {
      c.strokeStyle = outline;
      c.lineWidth = bw;
      c.stroke();
    }
  }
  function path(points, color = ink, width = 2, fill = "", dash = []) {
    if (!points.length) return;
    c.beginPath();
    c.moveTo(...points[0].slice(0, 2));
    for (const [x, y] of points.slice(1)) c.lineTo(x, y);
    if (fill) {
      c.fillStyle = fill;
      c.fill();
    }
    if (color) {
      c.strokeStyle = color;
      c.lineWidth = width;
      c.setLineDash(dash);
      c.stroke();
      c.setLineDash([]);
    }
  }
  function ring(x, y, r, color, stroke = "", line = 2) {
    c.beginPath();
    c.arc(x, y, r, 0, tau);
    if (color) {
      c.fillStyle = color;
      c.fill();
    }
    if (stroke) {
      c.strokeStyle = stroke;
      c.lineWidth = line;
      c.stroke();
    }
  }
  function txt(
    value,
    x,
    y,
    size = 21,
    color = ink,
    align = "center",
    weight = 600,
    max = 920,
  ) {
    c.font = weight + " " + size + 'px "DM Sans", Arial, sans-serif';
    c.fillStyle = color;
    c.textAlign = align;
    c.textBaseline = "middle";
    c.fillText(String(value), x, y, max);
  }
  function arrow(a, b, col = ink, w = 3, len = 12) {
    const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const head = (s) => [
      b[0] - len * Math.cos(ang + s),
      b[1] - len * Math.sin(ang + s),
    ];
    path([a, b], col, w);
    path([head(0.48), b, head(-0.48)], col, w);
  }
  function axis(bounds, xr, yr, xStep, yStep) {
    const [l, t, r, b] = bounds;
    const X = (v) => l + ((v - xr[0]) / (xr[1] - xr[0])) * (r - l);
    const Y = (v) => b - ((v - yr[0]) / (yr[1] - yr[0])) * (b - t);
    for (
      let j = Math.ceil(xr[0] / xStep) * xStep;
      j <= xr[1] + 1e-7;
      j += xStep
    ) {
      path(
        [
          [X(j), t],
          [X(j), b],
        ],
        j === 0 ? "#8babb4" : grid,
        1.5,
      );
      txt(fmt(j), X(j), b + 26, 18, muted);
    }
    for (
      let j = Math.ceil(yr[0] / yStep) * yStep;
      j <= yr[1] + 1e-7;
      j += yStep
    ) {
      path(
        [
          [l, Y(j)],
          [r, Y(j)],
        ],
        j === 0 ? "#8babb4" : grid,
        1.5,
      );
      txt(fmt(j), l - 14, Y(j), 18, muted, "right");
    }
    return [X, Y];
  }
  function legend(items, y = 31) {
    const widths = items.map(([name]) => name.length * 11.5 + 44);
    let x = (W - widths.reduce((a, b) => a + b, 0)) / 2;
    items.forEach(([text, color], i) => {
      ring(x + 10, y, 7, color);
      txt(text, x + 26, y, 20, ink, "left", 600, widths[i] - 29);
      x += widths[i];
    });
  }
  function clip(x, y, w, h, fn) {
    c.save();
    c.beginPath();
    c.rect(x, y, w, h);
    c.clip();
    fn();
    c.restore();
  }
  return { rect, ring, path, txt, arrow, axis, legend, clip, c };
}
function outlier({ rect, path, ring, txt, axis, legend }, d) {
  const [X, Y] = axis([72, 74, 895, 466], [0, 8], [0, 45], 1, 5);
  d.counts.forEach((v, i) => {
    const x = X(i + 1);
    rect(x - 27, Y(v), 54, Y(0) - Y(v), i === 6 ? "#ffa570" : "#74cfc0", 8);
    txt(v, x, Y(0) - 14, 18, ink);
  });
  for (const [y, color, dash] of [
    [d.avg, blue, []],
    [d.median, teal, [13, 8]],
    [d.guess, orange, [2, 7]],
  ]) {
    path(
      [
        [72, Y(y)],
        [895, Y(y)],
      ],
      color,
      4,
      "",
      dash,
    );
  }
  legend([
    ["Daily counts", "#49a69d"],
    ["Mean", blue],
    ["Median", teal],
    ["Forecast", orange],
  ]);
  txt("Observation", 482, 519, 18, muted);
}
function project(angle, pitch, scale, cx, cy, zScale = 1) {
  const ca = Math.cos(angle),
    sa = Math.sin(angle),
    cp = Math.cos(pitch),
    sp = Math.sin(pitch);
  return ([x, y, z]) => {
    const side = x * ca - y * sa,
      back = x * sa + y * ca,
      up = z * zScale;
    const depth = back * cp - up * sp,
      size = (scale * 25) / (25 + depth);
    return [cx + side * size, cy - (back * sp + up * cp) * size, depth];
  };
}
function draw3dBase(p, P, r = 4) {
  for (let i = -r; i <= r; i++) {
    p.path([P([i, -r, 0]), P([i, r, 0])], i ? grid : "#89a4af", i ? 1.5 : 2.5);
    p.path([P([-r, i, 0]), P([r, i, 0])], i ? grid : "#89a4af", i ? 1.5 : 2.5);
  }
}
function sphere(p, v, color, r = 9) {
  const [x, y, depth] = v,
    rad = (r * 25) / (25 + depth);
  const g = p.c.createRadialGradient(
    x - rad * 0.35,
    y - rad * 0.35,
    0,
    x,
    y,
    rad,
  );
  g.addColorStop(0, "white");
  g.addColorStop(0.36, color);
  g.addColorStop(1, color);
  p.ring(x, y, rad, g, "#ffffffdb", 1.5);
}
function bowl(p, d, angle, pitch) {
  const P = project(angle, Math.min(0.8, pitch), 65, 480, 373, 0.185);
  // Camera changes invalidate the surface. Moving along the loss path does not.
  const { canvas } = p.c;
  let view = surfaces.get(canvas);
  if (
    !view ||
    view.image.width !== canvas.width ||
    view.image.height !== canvas.height
  ) {
    const image = document.createElement("canvas");
    image.width = canvas.width;
    image.height = canvas.height;
    view = { image };
    surfaces.set(canvas, view);
  }
  if (angle !== view.angle || pitch !== view.pitch) {
    const layer = view.image.getContext("2d");
    layer.setTransform(p.c.getTransform());
    layer.lineJoin = layer.lineCap = "round";
    layer.fillStyle = paper;
    layer.fillRect(0, 0, W, H);
    surface(painter(layer), P);
    view.angle = angle;
    view.pitch = pitch;
  }
  p.c.save();
  p.c.resetTransform();
  p.c.drawImage(view.image, 0, 0);
  p.c.restore();
  markers(p, P, d);
}
const surfaces = new WeakMap();
function surface(p, P) {
  const f = (x, y) => P([x, y, (x * x) / 2 + y * y]);
  const faces = [];
  // A vertex belongs to up to four faces. Project it once per view.
  const vertices = Array.from({ length: 17 }, (_, i) =>
    Array.from({ length: 49 }, (_, j) => {
      const a = (j * tau) / 48;
      return f((i / 4) * Math.cos(a), (i / 4) * Math.sin(a));
    }),
  );
  for (let i = 0; i < 16; i++)
    for (let j = 0; j < 48; j++) {
      const r = i / 4,
        a = (j * tau) / 48;
      const inside = vertices[i],
        outside = vertices[i + 1];
      const pts = [
        inside[j],
        outside[j],
        outside[j + 1],
        inside[j + 1],
        inside[j],
      ];
      const h = clamp((((r * r) / 2) * (1 + Math.sin(a) ** 2)) / 16, 0, 1);
      faces.push({ pts, depth: pts.reduce((sum, a) => sum + a[2], 0), h });
    }
  faces.sort((a, b) => b.depth - a.depth);
  faces.forEach(({ pts, h }) =>
    p.path(
      pts,
      "#2a7f925c",
      1.25,
      "hsl(" + (173 + h * 44) + " 61% " + (87 - h * 34) + "%)",
    ),
  );
  p.legend(
    [
      ["Loss surface", teal],
      ["Update path", orange],
      ["Minimum", ink],
    ],
    509,
  );
  for (const [a, b, label] of [
    [4, 0, "x"],
    [0, 4, "y"],
  ]) {
    const [x, y] = f(a, b);
    p.txt(label, x + 16, y + 1, 24);
  }
}
function markers(p, P, d) {
  const shown = d.path.filter(([x, y]) => x * x + y * y <= 16).map(P);
  sphere(p, P([0, 0, 0]), ink, 8);
  p.path(shown, "#fff", 9);
  p.path(shown, orange, 5);
  shown.forEach((v) => sphere(p, v, orange, 6));
  sphere(p, shown.at(-1), orange, 13);
  if (shown.length < d.path.length) {
    p.rect(268, 424, 424, 45, "#fff0e4", 10);
    p.txt("Update left the plotted domain", 480, 447, 22, orange);
  }
}
function alarm(p, d) {
  const X = (x) => 85 + 790 * x;
  for (let i = 0; i <= 10; i++) {
    p.path(
      [
        [X(i / 10), 49],
        [X(i / 10), 247],
      ],
      grid,
    );
    p.txt((i / 10).toFixed(1), X(i / 10), 270, 19, muted);
  }
  p.rect(X(d.cut), 50, (1 - d.cut) * 790, 197, "#fce6cf88");
  for (const [points, name, y, color] of [
    [d.positives, "Fault", 104, orange],
    [d.negatives, "Healthy", 202, teal],
  ]) {
    p.txt(name, 34, y - 37, 19, color, "left");
    p.path(
      [
        [85, y],
        [875, y],
      ],
      grid,
    );
    points.forEach((v, i) =>
      p.ring(
        X(v),
        y + (i % 2 ? 10 : -10),
        9,
        v >= d.cut ? color : "white",
        color,
        3.5,
      ),
    );
  }
  p.path(
    [
      [X(d.cut), 46],
      [X(d.cut), 250],
    ],
    ink,
    4,
  );
  p.txt("Cutoff " + fmt(d.cut), X(d.cut), 24, 20, ink);
  p.txt("Alert", 433, 325);
  p.txt("No alert", 707, 325);
  for (const [y, label, n1, n2] of [
    [375, "Fault", d.tp, d.fn],
    [455, "Healthy", d.fp, d.tn],
  ]) {
    p.txt(label, 276, y, 21, ink, "right");
    for (const [x, n, ok] of [
      [433, n1, y === 375],
      [707, n2, y === 455],
    ]) {
      p.rect(x - 127, y - 35, 254, 70, ok ? "#c8efe8" : "#ffe2ce", 12);
      p.txt(n, x, y, 29, ok ? teal : orange);
    }
  }
}
function route(p, d) {
  const X = (x) => 112 + x * 48,
    Y = (y) => 460 - y * 48;
  for (let x = 0; x <= 11; x++)
    for (let y = 0; y <= 8; y++) {
      const v = x * 10 + y;
      p.rect(
        X(x) - 21,
        Y(y) - 21,
        42,
        42,
        gravel(x, y) ? "#ffc98d" : d.expanded.has(v) ? "#bcd9fe" : "#e4edee",
        6,
      );
      if (d.expanded.has(v)) p.ring(X(x), Y(y), 3, blue);
    }
  p.path(
    d.path.map((n) => [X(Math.floor(n / 10)), Y(n % 10)]),
    teal,
    7,
  );
  for (const x of [0, 11]) {
    p.ring(X(x), Y(4), 19, x ? orange : ink);
    p.txt(x ? "G" : "S", X(x), Y(4), 20, "white");
  }
  [
    ["Start", ink],
    ["Goal", orange],
    ["Expanded", blue],
    ["Gravel", "#d48725"],
    ["Route", teal],
  ].forEach(([n, c], i) => {
    p.ring(735, 151 + i * 55, 9, c);
    p.txt(n, 758, 151 + i * 55, 22, ink, "left");
  });
}
function regression(p, d) {
  const [X, Y] = p.axis([78, 67, 896, 469], [0, 8], [0, 12], 1, 2);
  p.legend([
    ["Data", blue],
    ["Prediction", teal],
    ["Residual", orange],
  ]);
  p.clip(65, 67, 845, 402, () => {
    d.y.forEach((y, i) =>
      p.path(
        [
          [X(i), Y(y)],
          [X(i), Y(i * d.m + d.b)],
        ],
        orange,
        3.5,
        "",
        [5, 6],
      ),
    );
    p.path(
      [
        [X(0), Y(d.b)],
        [X(8), Y(d.m * 8 + d.b)],
      ],
      teal,
      5,
    );
  });
  d.y.forEach((y, i) => p.ring(X(i), Y(y), 10, blue, "white", 2));
  p.txt("Input x", 484, 519, 18, muted);
}
const maps = new Map();
let voteCounts;
function neighbors(p, d) {
  const X = (x) => 103 + x * 75,
    Y = (y) => 488 - y * 75;
  for (let x = 0; x <= 10; x += 2) p.txt(x, X(x), 19, 17, muted);
  for (let y = 0; y <= 6; y++) p.txt(y, 79, Y(y), 17, muted);
  if (!maps.has(d.k)) {
    const img = document.createElement("canvas");
    img.width = 150;
    img.height = 90;
    const ctx = img.getContext("2d");
    voteCounts ??= neighborGrid(img.width, img.height);
    const pixels = ctx.createImageData(img.width, img.height);
    const triangle = [255, 223, 202, 255],
      circle = [198, 238, 233, 255];
    voteCounts[d.k - 1].forEach((count, index) => {
      pixels.data.set(count > d.k / 2 ? triangle : circle, index * 4);
    });
    ctx.putImageData(pixels, 0, 0);
    maps.set(d.k, img);
  }
  p.c.drawImage(maps.get(d.k), 103, 38, 750, 450);
  p.clip(103, 38, 750, 450, () => {
    for (let i = 0; i <= 10; i++)
      p.path(
        [
          [X(i), 38],
          [X(i), 488],
        ],
        "#ffffff88",
        1.4,
      );
    for (let i = 0; i <= 6; i++)
      p.path(
        [
          [103, Y(i)],
          [853, Y(i)],
        ],
        "#ffffff88",
        1.4,
      );
    const cx = X(d.x),
      cy = Y(d.y);
    p.ring(cx, cy, Math.sqrt(d.nearest.at(-1)[3]) * 75, "#ffffff38", ink, 2.5);
    d.nearest.forEach(([x, y]) =>
      p.path(
        [
          [cx, cy],
          [X(x), Y(y)],
        ],
        muted,
        2.3,
        "",
        [4, 5],
      ),
    );
  });
  for (const [a, b, label] of d.training) {
    const x = X(a),
      y = Y(b);
    if (label)
      p.path(
        [
          [x, y - 13],
          [x + 12, y + 10],
          [x - 12, y + 10],
          [x, y - 13],
        ],
        "white",
        2,
        orange,
      );
    else p.ring(x, y, 11, teal, "white", 2);
  }
  p.ring(X(d.x), Y(d.y), 14, ink, "white", 3);
  p.txt("?", X(d.x), Y(d.y), 20, "white");
  p.legend(
    [
      ["Circles", teal],
      ["Triangles", orange],
      ["Query", ink],
    ],
    516,
  );
}
function ensemble(p, d) {
  const [X, Y] = p.axis([74, 68, 908, 464], [0, 20], [0, 10], 2, 2);
  p.legend([
    ["Target", blue],
    ["Boosted prediction", teal],
    ["Latest split", orange],
  ]);
  if (d.split)
    p.path(
      [
        [X(d.split), 68],
        [X(d.split), 464],
      ],
      orange,
      3,
      "",
      [6, 6],
    );
  p.path(
    d.pred.flatMap((v, i) => [
      [X(i), Y(v)],
      [X(i + 1), Y(v)],
    ]),
    teal,
    5,
  );
  d.y.forEach((v, i) => p.ring(X(i + 0.5), Y(v), 9, blue, "white", 2));
  p.txt("Feature value", 480, 515, 19, muted);
}
function projection(p, d, angle, pitch) {
  const P = project(angle, pitch, 63, 480, 245);
  draw3dBase(p, P);
  p.path(
    [-4.1, 4.1].map((t) => P(d.u.map((v) => v * t))),
    orange,
    5,
  );
  const points = d.cloud
    .map((v, i) => [P(v), P(d.foot[i])])
    .sort((a, b) => b[0][2] - a[0][2]);
  for (const [a, b] of points) {
    p.path([a, b], "#657e96aa", 1.7);
    p.ring(b[0], b[1], 4, orange);
  }
  for (const [a] of points) sphere(p, a, teal, 8.5);
  p.legend(
    [
      ["Centered data", teal],
      ["Projection axis", orange],
      ["Distance", muted],
    ],
    512,
  );
}
function neuron(p, d) {
  const start = [112, 265],
    end = [492, 265],
    centers = [
      [298, 111],
      [298, 265],
      [298, 419],
    ];
  p.txt("Input", 112, 43, 22);
  p.txt("Hidden", 298, 43, 22);
  p.txt("Output", 492, 43, 22);
  centers.forEach((center, i) => {
    const on = d.units[i] > 0;
    p.path([start, center], on ? teal : "#bdd2d7", on ? 4 : 2);
    p.path(
      [center, end],
      on ? (i === 1 ? orange : teal) : "#bdd2d7",
      on ? 4 : 2,
    );
    p.ring(center[0], center[1], 39, on ? teal : "#e0ecee");
    p.txt(fmt(d.units[i]), ...center, 22, on ? "white" : muted);
    p.txt(["x + w", "x", "x − w"][i], center[0], center[1] + 56, 18, muted);
    p.txt(
      ["+1", "−2", "+1"][i],
      408,
      (center[1] + 265) / 2 - 23,
      19,
      i === 1 ? orange : teal,
    );
  });
  for (const [x, y, val] of [
    [...start, d.x],
    [...end, d.value],
  ]) {
    p.ring(x, y, 39, ink);
    p.txt(fmt(val), x, y, 21, "white");
  }
  const [X, Y] = p.axis([605, 130, 907, 389], [-4, 4], [0, 3], 2, 1);
  p.txt("Response", 756, 74, 21);
  const curve = [-4, -d.w, 0, d.w, 4].map((x) => [
    X(x),
    Y(network(x, d.w).value),
  ]);
  p.path(curve, teal, 5);
  p.ring(X(d.x), Y(d.value), 10, orange, "#fff", 2);
  p.txt("Active units pass positive values", 480, 508, 20, muted);
}
function filter(p, d) {
  const area = (cells, x, y, size, style) =>
    cells.forEach((row, r) =>
      row.forEach((v, k) => {
        const [bg, fg, label] = style(v);
        p.rect(x + size * k + 1, y + size * r + 1, size - 2, size - 2, bg, 4);
        if (label)
          p.txt(
            label,
            x + size * (k + 0.5),
            y + size * (r + 0.5),
            size * 0.51,
            fg,
          );
      }),
    );
  p.txt("Input · 8 × 8", 196, 78, 23);
  area(d.pixels, 36, 110, 40, (v) => [
    v ? "#1a6578" : "#e0edef",
    v ? "white" : muted,
    String(v),
  ]);
  p.rect(
    36 + 40 * d.col + 1,
    110 + 40 * d.row + 1,
    118,
    118,
    "#ffdf4533",
    3,
    "#f3a000",
    6,
  );
  p.txt("Kernel", 479, 155, 22);
  area(d.kernel, 404, 193, 50, (v) => [
    v === 0 ? "#e0edef" : v > 0 ? orange : blue,
    v ? "white" : muted,
    String(v),
  ]);
  p.txt(d.divisor === 9 ? "Divide by 9" : "Weighted sum", 479, 378, 17, muted);
  p.txt("Output · 6 × 6", 760, 78, 23);
  area(d.map, 604, 115, 52, (v) => [
    v === 0
      ? "#e0edef"
      : v > 0
        ? "rgba(207,74,18," +
          (0.28 + (0.72 * Math.abs(v)) / (d.divisor === 9 ? 1 : 3)) +
          ")"
        : blue,
    Math.abs(v) >= 1 ? "white" : ink,
    Number(v.toFixed(1)).toString(),
  ]);
  p.rect(605 + 52 * d.col, 116 + 52 * d.row, 50, 50, "", 3, "#f3ab08", 5);
  p.txt(
    "Patch starts at row " +
      d.row +
      ", column " +
      d.col +
      "    →    " +
      fmt(d.map[d.row][d.col]),
    480,
    487,
    21,
  );
}
function signal(p, d) {
  const [X, Y] = p.axis([82, 76, 902, 454], [0, 1], [-1.25, 1.25], 0.1, 0.5);
  p.legend([
    ["Original", teal],
    ["Apparent frequency", orange],
    ["Samples", ink],
  ]);
  const curve = (hz) =>
    Array.from({ length: 601 }, (_, i) => [
      X(i / 600),
      Y(Math.cos((tau * hz * i) / 600)),
    ]);
  p.path(curve(d.hz), teal, 4);
  p.path(curve(d.apparent), orange, 3.5, "", [12, 8]);
  for (let i = 0; i <= d.fs; i++)
    p.ring(
      X(i / d.fs),
      Y(Math.cos((tau * d.hz * i) / d.fs)),
      7,
      ink,
      "white",
      1.5,
    );
  p.txt("Time (seconds)", 480, 510, 20, muted);
}
function attention(p, d) {
  const X = (i) => 158 + 65 * i,
    Y = (i) => 105 + 65 * i;
  d.tokens.forEach((label, i) => {
    p.txt(label, X(i), 48, 18, muted);
    p.txt(label, 100, Y(i), 20, i === d.query ? teal : muted, "right");
    d.weights[i].forEach((v, j) => {
      const masked = d.causal && j > i;
      p.rect(
        X(j) - 30,
        Y(i) - 30,
        60,
        60,
        masked ? "#e5edee" : "hsl(175,58%," + (94 - 74 * Math.sqrt(v)) + "%)",
        7,
      );
      p.txt(
        masked ? "–" : Math.round(v * 100) + "%",
        X(j),
        Y(i),
        17,
        v > 0.55 ? "white" : ink,
      );
    });
  });
  p.rect(X(0) - 36, Y(d.query) - 35, 397, 70, "", 11, orange, 3.5);
  p.txt("Query     “" + d.tokens[d.query] + "”", 735, 48, 23);
  d.weights[d.query].forEach((v, i) => {
    p.txt(d.tokens[i], 640, Y(i), 20, ink, "right");
    p.rect(655, Y(i) - 12, 206, 24, "#e0eaea", 6);
    if (v > 0) p.rect(655, Y(i) - 12, 206 * v, 24, teal, 6);
    p.txt(fmt(v), 923, Y(i), 17, muted, "right");
  });
  p.txt(
    "Columns are keys. Each unrounded row sums to one.",
    480,
    509,
    19,
    muted,
  );
}
function vectors(p, d, angle, pitch) {
  const P = project(angle, pitch, 59, 365, 246);
  draw3dBase(p, P);
  const start = P([0, 0, 0]);
  const docs = d.matches
    .map((m, i) => ({ ...m, end: P(m.p), i }))
    .sort((a, b) => b.end[2] - a.end[2]);
  for (const { end, i } of docs)
    p.path([start, end], i < 3 ? teal : "#9eb4bc", i < 3 ? 3.6 : 1.7);
  p.arrow(start, P(d.q), orange, 6, 17);
  for (const { end, key, i } of docs) {
    const color = i < 3 ? teal : "#587782";
    sphere(p, end, color, 13);
    p.ring(end[0], end[1], 13, color);
    p.txt(key, end[0], end[1], 17, "white");
  }
  p.rect(713, 61, 216, 415, "#e8f2f2", 16);
  p.txt("Ranked matches", 821, 92, 21);
  d.matches.forEach(({ key, score }, i) => {
    const y = 138 + 34 * i,
      col = i < 3 ? teal : muted;
    p.txt(i + 1, 750, y, 17, muted);
    p.txt(key, 795, y, 20, col);
    p.txt(fmt(score), 901, y, 20, col, "right");
  });
  p.legend(
    [
      ["Query", orange],
      ["Top three", teal],
      ["Other vectors", muted],
    ],
    511,
  );
}
function diffusion(p, d) {
  for (const [key, x, label, color] of [
    ["noisy", 251, "Corrupted observations", blue],
    ["pred", 710, "Estimated clean points", teal],
  ]) {
    p.txt(label, x, 52, 23);
    p.rect(x - 207, 92, 414, 380, "#eef5f6", 15);
    p.clip(x - 207, 92, 414, 380, () => {
      for (let i = -3; i <= 3; i++) {
        p.path(
          [
            [x + i * 57, 92],
            [x + i * 57, 472],
          ],
          grid,
          1,
        );
        p.path(
          [
            [x - 207, 282 + i * 57],
            [x + 207, 282 + i * 57],
          ],
          grid,
          1,
        );
      }
      p.ring(x, 282, 1.4 * 57, "", orange, 2.8);
      for (const t of d.cloud)
        p.ring(x + t[key][0] * 57, 282 - t[key][1] * 57, 4.7, color + "bf");
    });
  }
  p.legend(
    [
      ["Reference circle", orange],
      ["Noisy", blue],
      ["Reconstructed", teal],
    ],
    508,
  );
}
function iteration(p, d) {
  const X = (x) => 182 + 90 * x,
    Y = (y) => 450 - 90 * y;
  for (let x = 0; x < 5; x++)
    for (let y = 0; y < 5; y++) {
      const key = x * 10 + y,
        cx = X(x),
        cy = Y(y),
        v = d.V[key];
      const special = walls.includes(key) || key === 44 || key === 33;
      const col = walls.includes(key)
        ? ink
        : key === 44
          ? teal
          : key === 33
            ? red
            : v < 0
              ? "#fee3c9"
              : "hsl(174,55%," + (94 - v * 4.2) + "%)";
      p.rect(cx - 42, cy - 42, 84, 84, col, 9, key === 0 ? orange : "", 4);
      if (special) {
        p.txt(
          key === 44 ? "★" : key === 33 ? "×" : "■",
          cx,
          cy,
          40,
          key === 44 ? yellow : key === 33 ? "white" : "#77929b",
        );
        continue;
      }
      const [a, b] = [
        [0, -1],
        [1, 0],
        [0, 1],
        [-1, 0],
      ][d.policy[key]];
      p.arrow(
        [cx - a * 11, cy - 13 - b * 11],
        [cx + a * 11, cy - 13 + b * 11],
        ink,
        3,
        9,
      );
      p.txt(v.toFixed(2), cx, cy + 19, 19, ink);
    }
  [
    ["Start", orange],
    ["Goal  +10", teal],
    ["Pit  −10", red],
    ["Wall", ink],
  ].forEach(([name, color], i) => {
    p.rect(694, 145 + 56 * i, 23, 23, color, 6);
    p.txt(name, 734, 158 + 56 * i, 23, ink, "left");
  });
  p.txt("Each move costs 0.1", 800, 398, 19, muted);
  p.txt("unless it ends the run.", 800, 425, 19, muted);
}
function audit(p, d) {
  p.legend([
    ["Caught", teal],
    ["Missed", orange],
    ["Recall gate", ink],
  ]);
  for (const [device, points, rate, y] of [
    ["A", d.A, d.a, 140],
    ["B", d.B, d.b, 318],
  ]) {
    p.txt("Family " + device, 51, y - 53, 24, ink, "left");
    p.txt(
      points.filter((v) => v >= d.cut).length +
        " / " +
        points.length +
        "    ·    " +
        fmt(rate * 100) +
        "%",
      910,
      y - 53,
      22,
      teal,
      "right",
    );
    for (let i = 0; i < points.length; i++) {
      p.rect(
        52 + i * 10.68,
        y - 16,
        8.6,
        32,
        points[i] >= d.cut ? teal : orange,
        3,
      );
    }
    p.rect(52, y + 36, 854, 14, "#dce7e8", 7);
    p.rect(52, y + 36, 854 * rate, 14, teal, 7);
    p.path(
      [
        [52 + 854 * 0.75, y + 29],
        [52 + 854 * 0.75, y + 58],
      ],
      ink,
      3,
    );
  }
  p.rect(51, 422, 858, 79, d.ok ? "#d9eee6" : "#ffead9", 14);
  p.txt(
    "Recall gate  ≥ 75% each     •     Gap  " +
      fmt(Math.abs(d.a - d.b) * 100) +
      " points",
    480,
    462,
    24,
    d.ok ? teal : orange,
  );
}
const renderers = [
  outlier,
  bowl,
  alarm,
  route,
  regression,
  neighbors,
  ensemble,
  projection,
  neuron,
  filter,
  signal,
  attention,
  vectors,
  diffusion,
  iteration,
  audit,
];
export function draw(canvas, id, data, angle = -0.4, pitch = 0.53) {
  const c = canvas.getContext("2d");
  c.save();
  c.setTransform(canvas.width / W, 0, 0, canvas.height / H, 0, 0);
  c.lineJoin = "round";
  c.lineCap = "round";
  c.fillStyle = paper;
  c.fillRect(0, 0, W, H);
  renderers[id - 1](painter(c), data, angle, pitch);
  c.restore();
}
