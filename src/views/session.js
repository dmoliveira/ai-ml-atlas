import { href } from "../urls.js";
import { button, esc, i, staticPage } from "../ui.js";

export const paragraphs = (items) =>
  items.map((text) => `<p>${esc(text)}</p>`).join("");

export function studyReading(lesson) {
  const { theory, example, experiment, problem, workshop } = lesson.session;
  const open = staticPage
    ? `<a href="${href("lesson/" + lesson.slug)}#experiment" class="more">Read the experiment</a>`
    : button(
        "open-experiment",
        "Open experiment " + i("ArrowRight", 17),
        "more",
      );
  return `<div class="study-reading">
    <h2>${esc(theory.title)}</h2>
    ${paragraphs(theory.paragraphs)}
    <h2 id="walkthrough">${esc(example.title)}</h2>
    <p>${esc(example.setup)}</p>
    <ol>${example.steps.map((step) => `<li>${esc(step)}</li>`).join("")}</ol>
    <p>${esc(example.insight)}</p>
    <nav class="study-links" aria-label="Apply this lesson">
      <div>${open}<p>${esc(experiment.title)}</p></div>
      <div><a href="${href("lesson/" + lesson.slug)}#problem" data-to="problem" class="more">Solve a problem ${i("ArrowRight", 17)}</a>
        <p>${esc(problem.title)}</p></div>
      <div><a href="${href("lesson/" + lesson.slug)}#workshop" data-to="workshop" class="more">${esc(workshop.library)} workshop ${i("ArrowRight", 17)}</a>
        <p>${esc(workshop.title)}</p></div>
    </nav>
  </div>`;
}

export function experimentIntro(e) {
  return `<h3>${esc(e.title)}</h3><p>${esc(e.predict)}</p>`;
}

export function dataTable(columns, rows, title) {
  const head = columns
    .map((label) => `<th scope="col">${esc(label)}</th>`)
    .join("");
  const body = rows
    .map(
      ([label, ...values]) =>
        `<tr><th scope="row">${esc(label)}</th>${values.map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`,
    )
    .join("");
  return `<div class="data-grid" tabindex="0" role="region" aria-label="${esc(title)}">
      <table><caption>${esc(title)}</caption><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>
    </div>`;
}

export function observations(e) {
  return `<details class="study-answer">
    <summary>Check the original results</summary>
    ${dataTable(e.columns, e.rows, e.title)}
    <p>${esc(e.interpretation)}</p>
  </details>`;
}

export function transferProblem(lesson) {
  const p = lesson.session.problem;
  return `<section id="problem" class="lesson-section study-problem" tabindex="-1">
    <h2>${i("PenLine", 21)}${esc(p.title)}</h2>
    <p>${esc(p.prompt)}</p>
    <details class="study-answer"><summary>Get a hint</summary><p>${esc(p.hint)}</p></details>
    <details class="study-answer"><summary>Show the worked solution</summary>${paragraphs(p.solution)}</details>
  </section>`;
}
