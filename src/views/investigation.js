import { answer, state } from "../study.js";
import { href } from "../urls.js";
import { $, $$, button, esc, i, persist, staticPage } from "../ui.js";
import { dataTable, paragraphs } from "./session.js";

const key = (n) => "step" + (n + 1);

export function traceExample(l) {
  const t = l.session.trace;
  if (!t) return "";
  return `<details class="study-answer code-trace">
    <summary>Trace the original program</summary>
    ${t.parts.map(({ code, text }) => `<pre tabindex="0"><code>${esc(code)}</code></pre><p>${esc(text)}</p>`).join("")}
    <strong>Expected output</strong>
    <pre tabindex="0"><code>${esc(t.output)}</code></pre>
  </details>`;
}

export function traceChange(l) {
  const t = l.session.trace;
  return t
    ? `<details class="study-answer"><summary>Check the change</summary><p>${esc(t.change)}</p></details>`
    : "";
}

function checkpoint(l, q, n) {
  const id = key(n);
  const solved = state.solved.includes(l.slug + ":" + id);
  return `<section class="investigation-step" aria-labelledby="${id}-heading">
    <h3 id="${id}-heading">${esc(q.title)}${solved ? i("CircleCheck", 19) : ""}</h3>
    <p>${esc(q.context)}</p>
    <p class="step-question" id="${id}-prompt">${esc(q.prompt)}</p>
    ${
      staticPage
        ? ""
        : `<form>
      <input type="text" inputmode="text" autocomplete="off" required maxlength="45"
        aria-labelledby="${id}-prompt" placeholder="Your answer">
      <button class="btn primary small" type="submit">Check answer</button>
    </form>
    <p role="status" class="step-status">${solved ? "Solved" : ""}</p>`
    }
    <details class="study-answer"><summary>Get a hint</summary><p>${esc(q.hint)}</p></details>
    <details class="study-answer step-solution">
      <summary>Show the reasoning</summary>
      ${paragraphs(q.solution)}
    </details>
  </section>`;
}

export function investigation(l) {
  const study = l.session.investigation;
  if (!study) return "";
  const [title, prompt, ...solution] = study.extension;
  const action = staticPage
    ? `<details class="study-answer"><summary>Check your calculations in Python</summary>
       <pre tabindex="0"><code>${esc(study.code)}</code></pre></details>`
    : button(
        "open-analysis",
        "Check your calculations in Python " + i("ArrowRight", 17),
        "more",
      );
  return `<section id="investigation" class="lesson-section investigation" tabindex="-1">
    <div class="q-meta">
      <span class="eyebrow">${i("FlaskConical", 18)} Guided investigation</span>
      ${staticPage ? "" : '<span id="step-count"></span>'}
    </div>
    <h2>${esc(study.title)}</h2>
    ${paragraphs(study.introduction)}
    ${dataTable(study.columns, study.rows, "Observations")}
    ${staticPage ? "" : '<p class="hint">Enter numbers in the units requested. Round to three decimal places if needed.</p>'}
    ${study.checks.map((q, n) => checkpoint(l, q, n)).join("")}
    <div class="investigation-end">
      <h3>${esc(title)}</h3>
      <p>${esc(prompt)}</p>
      <details class="study-answer"><summary>Compare your reasoning</summary>${paragraphs(solution)}</details>
      ${action}
    </div>
  </section>`;
}

export function analysisIntro(l) {
  const study = l.session.investigation;
  if (!study) return "";
  return `<h3>${esc(study.title)}</h3>
    <p>Run the calculation to check each step. Change one input and see which answers move.</p>
    <a class="more" data-to="investigation" href="${href("lesson/" + l.slug)}#investigation">Return to the questions</a>`;
}

export function setupInvestigation(l) {
  const study = l.session.investigation;
  if (!study) return;
  const update = () => {
    const count = study.checks.filter((_, n) =>
      state.solved.includes(l.slug + ":" + key(n)),
    ).length;
    $("#step-count").textContent =
      count + " of " + study.checks.length + " solved";
  };
  for (const [n, form] of $$("#investigation form").entries()) {
    const input = $("input", form);
    const feedback = $(".step-status", form.parentElement);
    const solution = $(".step-solution", form.parentElement);
    const q = study.checks[n];
    form.onsubmit = (event) => {
      event.preventDefault();
      const raw = input.value.trim().replace("−", "-").replace(",", ".");
      const guess = Number(raw);
      const correct =
        raw && Number.isFinite(guess) && Math.abs(q.result - guess) <= 0.00051;
      feedback.className = "step-status " + (correct ? "good" : "retry");
      if (!correct) {
        feedback.textContent =
          raw && Number.isFinite(guess)
            ? "Try again. " + q.hint
            : "Enter a number, such as 0.75 or −2.";
        input.focus();
        input.select();
        return;
      }
      answer(state, l.slug, key(n), true);
      persist();
      update();
      feedback.textContent = "Correct.";
      solution.open = true;
      input.readOnly = true;
      $("button", form).disabled = true;
    };
  }
  update();
}
