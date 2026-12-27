import { pad } from "../data.js";
import { answer, state } from "../study.js";
import {
  $,
  $$,
  button,
  copy,
  download,
  esc,
  ext,
  file,
  i,
  persist,
  staticPage,
} from "../ui.js";
import { plot } from "./comparison.js";
import { dataTable, paragraphs } from "./session.js";

function chart(item, column) {
  return plot({
    unit: item.columns[column],
    rows: item.rows.map((row) => [row[0], row[column]]),
  });
}

function prediction(item) {
  if (staticPage) {
    return `<ul>${item.rows.map(([name]) => `<li>${esc(name)}</li>`).join("")}</ul>
      <details class="study-answer"><summary>Get a hint</summary><p>${esc(item.hint)}</p></details>`;
  }
  return `<div class="answers" role="group" aria-labelledby="workshop-prompt">
    ${item.rows
      .map(([name], index) =>
        button(
          "predict-setting",
          esc(name),
          "answer",
          `data-setting="${index}"`,
        ),
      )
      .join("")}
  </div><p id="workshop-feedback" role="status" hidden></p>`;
}

export function workshop(lesson) {
  const w = lesson.session.workshop;
  const path = "notebooks/workshops/" + pad(lesson.chapter) + ".ipynb";
  const colab =
    "https://colab.research.google.com/github/dmoliveira/ai-ml-atlas/blob/main/public/" +
    path;
  const [prompt, ...solution] = w.extension;
  return `<section id="workshop" class="lesson-section question" tabindex="-1">
    <div class="q-meta">
      <span class="eyebrow">${i("SquareTerminal", 18)} ${esc(w.library)} workshop</span>
      <span id="workshop-score"></span>
    </div>
    <h2>${esc(w.title)}</h2>
    ${paragraphs(w.introduction)}
    <h3 id="workshop-prompt">${esc(w.prompt)}</h3>
    ${prediction(w)}
    <details class="study-answer" id="workshop-results">
      <summary>Compare the results</summary>
      <div class="workshop-metrics" role="group" aria-label="Chart metric">
        ${w.columns
          .slice(1)
          .map((name, n) =>
            button(
              "workshop-metric",
              esc(name),
              "btn outline small",
              `data-column="${n + 1}" aria-pressed="${n === 0}"`,
            ),
          )
          .join("")}
      </div>
      <figure id="workshop-plot" aria-live="polite">${chart(w, 1)}</figure>
      ${dataTable(w.columns, w.rows, "Measurements")}
      <p><strong>${esc(w.rows[w.correct][0])}</strong></p>
      ${paragraphs(w.explanation)}
    </details>
    <details class="study-answer" id="workshop-code">
      <summary>Run the Python example</summary>
      <p>The notebook includes the library setup and all six exercises. Run exercise ${lesson.no} to reproduce this comparison.</p>
      <div class="inline workshop-files">
        ${ext(colab, "Open in Colab " + i("ArrowUpRight", 16), "btn primary small")}
        ${file("./" + path, "Download notebook", "workshops-" + pad(lesson.chapter) + ".ipynb")}
        ${button("copy-workshop", "Copy code", "btn outline small")}
        ${button("save-workshop", "Download Python", "btn outline small")}
      </div>
      <pre tabindex="0"><code>${esc(w.code)}</code></pre>
    </details>
    <h3>Try a change</h3>
    <p>${esc(prompt)}</p>
    <details class="study-answer"><summary>Check your reasoning</summary>${paragraphs(solution)}</details>
  </section>`;
}

export function setupWorkshop(lesson) {
  const w = lesson.session.workshop;
  const choices = $$("#workshop [data-setting]");
  const feedback = $("#workshop-feedback");
  const solved = () => {
    for (const option of choices) option.disabled = true;
    choices[w.correct].classList.add("pass");
    $("#workshop-score").textContent = "Solved";
    $("#workshop-results").open = true;
  };
  if (state.solved.includes(lesson.slug + ":workshop")) {
    solved();
  } else {
    for (const choice of choices) {
      choice.onclick = () => {
        const correct = Number(choice.dataset.setting) === w.correct;
        feedback.hidden = false;
        feedback.className = correct ? "good" : "retry";
        feedback.textContent = correct
          ? "Correct. Compare the two measurements below."
          : "Try again. " + w.hint;
        if (!correct) {
          choice.classList.add("miss");
          choice.disabled = true;
          return;
        }
        answer(state, lesson.slug, "workshop", true);
        persist();
        solved();
        $("#workshop-results summary").focus({ preventScroll: true });
      };
    }
  }
  const metrics = $$("#workshop [data-column]");
  for (const selected of metrics) {
    selected.onclick = () => {
      for (const metric of metrics)
        metric.setAttribute("aria-pressed", String(metric === selected));
      $("#workshop-plot").innerHTML = chart(w, Number(selected.dataset.column));
    };
  }
  $('[data-act="copy-workshop"]').onclick = () =>
    copy(w.code, "Python code copied");
  $('[data-act="save-workshop"]').onclick = () =>
    download(w.code, lesson.slug + "-workshop.py", "text/x-python");
}
