import test from "node:test";
import assert from "node:assert/strict";
import { chapters } from "../src/data.js";
import { plot, readRows } from "../src/views/comparison.js";

test("Read all reference outputs and compare signed or missing values with a shared origin", () => {
  for (const { caseStudy: d } of chapters) {
    const raw = d.rows.map((row) => row.join("\t")).join("\r\n");
    assert.deepEqual(readRows(raw), new Map(d.rows));
    assert(!plot(d).includes("Your run"));
    assert(plot(d, readRows(raw)).includes("Your run"));
  }
  const sample = {
    unit: "Test",
    rows: [
      ["zero", 0],
      ["only reference", 2],
    ],
  };
  const unsafe = readRows("zero\t-2\n<svg onload=evil()>\t1e+0");
  const html = plot(sample, unsafe);
  assert(html.includes("--origin:50%"));
  assert(html.includes("left:0%;width:50%"));
  assert(html.includes("left:50%;width:25%"));
  assert(
    html.includes("absent") &&
      html.includes("&lt;svg") &&
      !html.includes("<svg"),
  );
  assert(!plot({ unit: "zero", rows: [["zero", 0]] }).includes("NaN"));
});
test("Ignore ambiguous, excessive or invalid output without coercing it to data", () => {
  for (const input of [
    null,
    "",
    "\t3",
    "x\t",
    "x\t ",
    "value",
    "x\tNaN",
    "x\tInfinity",
    "x\t1e321",
    "x\t0x20",
    "x\t3\t4",
    "x\t3\nx\t2",
    "x".repeat(61) + "\t1",
    Array.from({ length: 13 }, (_, i) => i + "\t1").join("\n"),
  ]) {
    assert.equal(readRows(input), null);
  }
});
