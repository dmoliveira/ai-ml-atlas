// Reuse the live experiment and video script in the printable edition.
import { labs } from "../src/labs/catalog.js";
import { targets } from "../src/labs/targets.js";
import { calculate } from "../src/labs/calculations.js";
import { simulate, fmt } from "../src/labs/models.js";

const results = labs.map((lab, i) => {
  const id = i + 1;
  const values = lab.controls.map((c) => c[4]);
  const describe = (row) =>
    lab.controls
      .map(
        ([name, lo, , , , choices], j) =>
          name + " = " + (choices?.[row[j] - lo] ?? fmt(row[j])),
      )
      .join(" · ");
  return {
    name: lab.name,
    question: lab.question,
    model: lab.model,
    task: targets[i],
    settings: describe(values),
    steps: calculate(id, simulate(id, values), values),
    transcript: lab.shots.map(([run, words]) => [describe(run), words]),
  };
});
process.stdout.write(JSON.stringify(results));
