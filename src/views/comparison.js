// Standard output is student-controlled. Only simple finite numbers and short
// labels are eligible for a chart. Code and error traces stay in the console.
import { esc } from "../ui.js";

const decimal = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i;
export function readRows(text) {
  if (typeof text !== "string") return null;
  const lines = text.trimEnd().split(/\r?\n/);
  if (lines.length > 12) return null;
  const values = new Map();
  for (const line of lines) {
    const fields = line.split("\t");
    if (fields.length !== 2) return null;
    const [name, raw] = fields.map((s) => s.trim());
    const num = Number(raw);
    if (
      !name ||
      name.length > 60 ||
      values.has(name) ||
      !decimal.test(raw) ||
      !Number.isFinite(num) ||
      Math.abs(num) > 1e100
    )
      return null;
    values.set(name, num);
  }
  return values;
}

const formatter = new Intl.NumberFormat("en-US", {
  maximumSignificantDigits: 7,
});
function valueText(x) {
  if (x === undefined) return "—";
  const a = Math.abs(x);
  if (a >= 1e7 || (a > 0 && a < 1e-5))
    return Number(x.toPrecision(5)).toExponential();
  return formatter.format(x);
}

export function plot(d, trial = null) {
  const reference = new Map(d.rows);
  const names = new Set([...reference.keys(), ...(trial?.keys() ?? [])]);
  const values = [...reference.values(), ...(trial?.values() ?? [])];
  // Both series share one axis, including zero and any negative edited results.
  const left = Math.min(0, ...values),
    right = Math.max(0, ...values);
  const pos = (x) => 100 * ((x - left) / (right - left || 1));
  const origin = pos(0);
  const bar = (value, kind) => {
    if (value === undefined) return "";
    const point = pos(value);
    return `<span class="measure ${kind}" aria-hidden="true"><span style="left:${Math.min(origin, point)}%;width:${Math.abs(point - origin)}%"></span></span>`;
  };
  const legend = trial ? '<span class="trial">Your run</span>' : "";
  const rows = [...names]
    .map((name) => {
      const original = reference.get(name),
        current = trial?.get(name);
      const cell = (value, label, kind) =>
        `<span class="${kind}"><span class="sr">${label} </span>${value === undefined ? '<span aria-hidden="true">—</span><span class="sr">absent</span>' : valueText(value)}</span>`;
      return `<div><dt>${esc(name)}</dt><dd>${cell(original, "Reference", "ref")}${trial ? cell(current, "Your run", "trial") : ""}</dd>
      <dd class="tracks" aria-hidden="true">${bar(original, "ref")}${bar(current, "trial")}</dd></div>`;
    })
    .join("");
  return `<figcaption>${esc(d.unit)}</figcaption>
    <div class="case-key" aria-hidden="true"><span class="ref">Reference</span>${legend}</div>
    <dl class="measures" style="--origin:${origin}%">${rows}</dl>
    <div class="case-axis" aria-hidden="true"><span>${valueText(left)}</span><span>${valueText(right)}</span></div>`;
}
