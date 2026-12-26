import { calculate } from "../src/labs/calculations.js";
import test from "node:test";
import assert from "node:assert/strict";
import { targets } from "../src/labs/targets.js";
import { validControls } from "../src/study.js";
import { labs } from "../src/labs/catalog.js";
import { simulate, network, neighborGrid, vote } from "../src/labs/models.js";
const close = (a, b) =>
  assert.ok(Math.abs(a - b) < 1e-8, a + " differs from " + b);
test("every preset is reproducible, reachable with the controls and finite", () => {
  assert.equal(labs.length, 16);
  labs.forEach((l, i) => {
    assert.equal(l.shots.length, 4);
    for (const [values, caption] of [
      ...l.shots,
      [l.controls.map((c) => c[4]), l.name],
    ]) {
      assert.equal(values.length, l.controls.length);
      assert.ok(caption);
      values.forEach((v, j) => {
        const [, lo, hi, step] = l.controls[j];
        assert.ok(v >= lo && v <= hi);
        close((v - lo) / step, Math.round((v - lo) / step));
      });
      const metrics = simulate(i + 1, values).metrics;
      assert.deepEqual(metrics, simulate(i + 1, values).metrics);
      assert.doesNotMatch(JSON.stringify(metrics), /null|NaN|Infinity/);
    }
  });
});
test("outliers and quadratic stability", () => {
  assert.equal(simulate(1, [38, 7]).median, 7);
  assert.ok(
    simulate(1, [38, 7]).metrics.MAE < simulate(1, [38, 11]).metrics.MAE,
  );
  close(simulate(2, [0.5, 1]).metrics.Loss, 1.125);
  assert.ok(simulate(2, [1.15, 15]).metrics.Loss > 100);
});
test("cost-sensitive classification and optimal paths match control cases", () => {
  assert.equal(simulate(3, [0.5, 8]).metrics.Cost, 27);
  assert.equal(simulate(3, [1, 2]).metrics.Precision, "No alarms");
  assert.deepEqual(simulate(4, [5, 0]).metrics, {
    "Route cost": 15,
    Moves: 15,
    Expanded: 102,
  });
  assert.deepEqual(simulate(4, [5, 1]).metrics, {
    "Route cost": 15,
    Moves: 15,
    Expanded: 42,
  });
  for (let price = 1; price <= 8; price++)
    for (let h = 0; h <= 10; h++)
      assert.equal(
        simulate(4, [price, h / 10]).metrics["Route cost"],
        Math.min(15, 11 + 6 * (price - 1)),
      );
});
test("fit, local vote, residual fitting and PCA energy", () => {
  close(simulate(5, [1, 1.5]).metrics.MSE, 2.38 / 9);
  assert.deepEqual(
    labs[5].shots.map(([v]) => simulate(6, v).winner),
    [1, 0, 1, 1],
  );
  let last = Infinity;
  for (let round = 0; round <= 30; round++) {
    const mse = simulate(7, [round, 0.5]).metrics["Train MSE"];
    assert.ok(mse <= last);
    last = mse;
  }
  assert.equal(simulate(8, [32, 0]).metrics["Energy retained"], "100%");
  assert.equal(simulate(8, [122, 0]).metrics["Energy retained"], "0%");
});
test("network, filters, sampling and causal attention", () => {
  close(network(0.4, 2).value, 1.6);
  assert.deepEqual(
    labs[9].shots.map(([v]) => simulate(10, v).metrics.Response),
    [3, 0, 3, 1],
  );
  assert.equal(simulate(11, [7, 10]).apparent, 3);
  const { weights } = simulate(12, [4, 0.3, 1]);
  weights.forEach((row, i) => {
    close(
      row.reduce((a, b) => a + b, 0),
      1,
    );
    assert.ok(row.slice(i + 1).every((p) => p === 0));
  });
});
test("ranking, diffusion recovery, reward propagation and slice gates", () => {
  assert.notEqual(
    simulate(13, [20, 0]).matches[0].key,
    simulate(13, [20, 1]).matches[0].key,
  );
  close(simulate(14, [0.04, 0]).metrics["Reconstruction RMSE"], 0);
  close(simulate(15, [8, 0.9]).V[0], 10 * 0.9 ** 7 - (1 - 0.9 ** 7));
  assert.equal(simulate(16, [0.45, 0]).ok, true);
  assert.equal(simulate(16, [0.45, 0.32]).ok, false);
});
import { readings, dataCSV } from "../src/labs/tables.js";
test("Every lab has a numerical alternative with reproducible CSV rows", () => {
  labs.forEach((l, j) => {
    for (const [values] of l.shots) {
      const data = simulate(j + 1, values);
      const { caption, columns, rows } = readings(j + 1, data);
      assert.ok(rows.length && columns.length && caption);
      rows.forEach((row) => {
        assert.equal(row.length, columns.length);
        row.forEach((v) =>
          assert.ok(typeof v === "string" || Number.isFinite(v)),
        );
      });
      const csv = dataCSV(j + 1, data, values)
        .trim()
        .split("\r\n");
      assert.equal(csv.length, rows.length + 1);
      assert.ok(
        csv.slice(1).every((row) => row.endsWith("," + values.join(","))),
      );
      if (j === 9)
        close(
          rows.reduce((s, r) => s + r[4], 0),
          data.metrics.Response,
        );
      if (j === 10) rows.forEach((r) => close(r[2], r[3]));
      if (j === 11)
        rows.forEach((r) =>
          close(
            r.slice(1).reduce((s, x) => s + x, 0),
            1,
          ),
        );
    }
  });
});

test("each lab target is reachable and requires a change from the starting controls", () => {
  const solutions = [
    [40, 7],
    [0.6, 5],
    [0.2, 5],
    [1, 1],
    [1, 1.5],
    [5, 4.6, 3],
    [5, 1],
    [123, 0.5],
    [2, 1.5],
    [4, 1, 0],
    [7, 15],
    [3, 0.2, 1],
    [28, 1],
    [0.8, 0.1],
    [8, 0.95],
    [0.2, 0.24],
  ];
  assert.equal(targets.length, labs.length);
  targets.forEach(({ goal, hint, reflect, reached }, j) => {
    const start = labs[j].controls.map((c) => c[4]),
      solution = solutions[j],
      id = j + 1;
    assert.ok(goal && hint && reflect);
    assert.ok(validControls(id, solution), goal);
    assert.equal(reached(simulate(id, start), start), false, goal);
    assert.equal(reached(simulate(id, solution), solution), true, goal);
  });
});

test("Worked calculations are well-defined at every preset, control limit and midpoint", () => {
  labs.forEach((lab, j) => {
    const points = lab.controls.reduce(
      (rows, [, lo, hi, step, start]) => {
        const sample = new Set([
          lo,
          hi,
          start,
          Number((lo + step * Math.round((hi - lo) / (2 * step))).toFixed(6)),
        ]);
        return rows.flatMap((row) => [...sample].map((v) => [...row, v]));
      },
      [[]],
    );
    for (const values of [...points, ...lab.shots.map((s) => s[0])]) {
      const id = j + 1,
        m = simulate(id, values);
      const steps = calculate(id, m, values);
      assert.ok(steps.length >= 3);
      for (const row of steps) {
        assert.equal(row.length, 3);
        assert.ok(
          row.every((x) => typeof x === "string" && x.trim().length > 0),
        );
        assert.doesNotMatch(row.join(" "), /NaN|Infinity|\[object Object\]/);
      }
      if (id !== 3 || m.tp + m.fp > 0)
        assert.doesNotMatch(JSON.stringify(steps), /undefined/);
    }
  });
});
test("Calculations explain edge cases and align with the displayed experiment", () => {
  const describe = (id, values) =>
    calculate(id, simulate(id, values), values).flat().join(" ");
  assert.match(describe(2, [0.5, 1]), /1\.125/);
  assert.match(describe(3, [1, 5]), /Precision = undefined/);
  assert.match(describe(7, [0, 0.5]), /zero rounds/);
  assert.match(describe(10, [4, 1, 0]), /≈ -3/);
  assert.match(describe(11, [7, 10]), /= 3 Hz/);
  assert.match(describe(12, [3, 0.2, 1]), /87\.866%/);
  assert.match(describe(14, [1, 0.5]), /b\/a ≈ 0/);
  assert.match(describe(15, [0, 0.9]), /preview/);
  assert.match(describe(16, [0.2, 0.24]), /Pass/);
});

test("cached k-NN background matches live votes at every sample for every slider value", () => {
  const width = 150,
    height = 90;
  const counts = neighborGrid(width, height);
  const [, min, max, step] = labs[5].controls[0];
  for (let k = min; k <= max; k += step) {
    for (let row = 0; row < height; row++)
      for (let col = 0; col < width; col++) {
        const query = vote((col + 0.5) / 15, 6 - (row + 0.5) / 15, k);
        const n = counts[k - 1][row * width + col];
        assert.equal(n, query.n);
        assert.equal(Number(n > k / 2), query.winner);
      }
  }
});
