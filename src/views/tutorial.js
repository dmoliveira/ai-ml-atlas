import tutorials from "../data/tutorials.json" with { type: "json" };
import { byKey, chapter, lessonById, pad } from "../data.js";
import { href } from "../urls.js";
import { state } from "../study.js";
import {
  $,
  $$,
  actions,
  button,
  copy,
  crumb,
  esc,
  ext,
  eyebrow,
  file,
  i,
  iconbtn,
  learningCard,
  link,
  persist,
  staticPage,
  stepLink,
} from "../ui.js";

const get = (s) => tutorials.find((t) => t.slug === s);
const solved = (t) => state.tutorials.includes(t.slug);
const install = (t) =>
  "python -m pip install " + t.packages.map((p) => '"' + p + '"').join(" ");
function snippet(label, text, language = "Python") {
  return `<div class="tutorial-code"><div><b>${esc(language)}</b>
    <span class="snippet-actions">
    ${button("wrap-cell", "Wrap lines", "wrap-cell", 'aria-pressed="true"')}
    ${iconbtn("copy-cell", "Copy", "Copy " + label, "", 17)}</span>
    </div><pre tabindex="0"><code>${esc(text)}</code></pre></div>`;
}
const output = (s) =>
  `<div class="tutorial-output"><b>Reference output</b><pre tabindex="0"><code>${esc(s)}</code></pre></div>`;
function quiz(t) {
  const answers = t.choices
    .map((text, j) =>
      staticPage
        ? `<li>${esc(text)}</li>`
        : button(
            "tutorial-choice",
            "<span>" + "ABC"[j] + "</span>" + esc(text),
            "answer",
            `data-choice="${j}"`,
          ),
    )
    .join("");
  const response = staticPage
    ? `<ol type="A">${answers}</ol><details><summary>Check your reasoning</summary><p>${esc(t.choices[t.answer])}. ${esc(t.feedback)}</p></details>`
    : `<div class="answers">${answers}</div><p role="status" id="tutorial-feedback" hidden></p>`;
  return `<section class="question panel" id="knowledge-check">
    <div class="q-meta">${eyebrow("Check your understanding", "ListChecks")}
      <span id="tutorial-score">${solved(t) ? "Passed" : ""}</span></div>
    <h2>${esc(t.question)}</h2>${response}</section>`;
}

export function tutorialMarkup(slug) {
  const t = get(slug),
    key = "tutorial/" + slug;
  const unit = chapter(t.chapter);
  const fileName = slug + ".ipynb";
  const path = "notebooks/tutorials/" + fileName;
  const colab =
    "https://colab.research.google.com/github/dmoliveira/ai-ml-atlas/blob/main/public/" +
    path;
  const graphic = "./plots/tutorials/" + slug + ".png";
  const sections = t.steps
    .map(
      (step, j) =>
        `<section class="tutorial-step" id="step-${j + 1}">${eyebrow("Step " + (j + 1) + " of 3")}
      <h2>${esc(step.title)}</h2><p>${esc(step.intro)}</p>
      ${snippet("step " + (j + 1), step.code)}${output(step.output)}
      <p>${esc(step.explain)}</p>
    </section>`,
    )
    .join("");
  const [source, url] = t.source;
  const next = tutorials[tutorials.indexOf(t) + 1];
  const related = t.lessons
    .map((s) =>
      link("lesson/" + s, esc(lessonById.get(s).concept.term), "topic-link"),
    )
    .join("");
  const contents = [
    ...t.steps.map((step, n) => ["step-" + (n + 1), step.title]),
    ["knowledge-check", "Check your understanding"],
    ["try-a-change", "Try a change"],
  ];
  return `<article class="frame inner tutorial" data-tutorial="${slug}">
    ${crumb(["tutorials", "Python tutorials"], [null, t.library])}
    <header class="tutorial-hero">
      <div><div class="topline">${eyebrow(esc(t.library) + " · Python tutorial", "Braces")}${actions(key)}</div>
      <h1>${esc(t.title)}</h1><p>${esc(t.lead)}</p>
      <div class="inline">
        ${ext(colab, "Open in Colab " + i("ArrowUpRight", 16), "btn primary")}
        ${file("./" + path, "Notebook")}
        ${file("./python/tutorials/" + slug + ".py", "Script")}
      </div></div>
      <a class="tutorial-figure" href="${graphic}" target="_blank" rel="noopener noreferrer">
        <img width="1200" height="630" src="${graphic}" alt="${esc(t.alt)}">
        <span>${i("Maximize2", 15)} View full diagram</span>
      </a>
    </header>
    <div class="tutorial-grid">
      <div class="tutorial-text">
        <section class="tutorial-start"><h2>Set up the experiment</h2>
          <p>Use a Python 3.12 environment or a notebook kernel with the packages below. Run the three steps in order. They share variables and use local data.</p>
          ${snippet("install command", install(t), "Terminal")}
          <div class="tutorial-rule">${esc(t.rule)}</div>
        </section>
        ${sections}
        <aside class="case-limit"><h2>${i("TriangleAlert", 19)} What to watch for</h2><p>${esc(t.caution)}</p></aside>
        ${quiz(t)}
        <section class="tutorial-step" id="try-a-change">
          <h2>Try a change</h2><p>${esc(t.challenge)}</p>
          <details class="case-answer"><summary>Compare with one solution</summary>
            ${snippet("solution", t.change)}${output(t.expected)}
            <p>${esc(t.why)}</p></details>
        </section>
        <section class="case-links"><h2>Explore further</h2>
          ${ext(url, esc(source) + i("ArrowUpRight", 17), "more")}
          ${learningCard(byKey.get("project/" + unit.id), i("ChevronRight", 18))}
          ${learningCard(byKey.get("case/" + unit.id), i("ChevronRight", 18))}
        </section>
      </div>
      <aside class="tutorial-nav"><div class="panel">
        <h2>In this tutorial</h2>
        <nav aria-label="Tutorial sections">
        ${contents.map(([id, title], j) => `<a href="${href(key)}#${id}"><span>${j < 3 ? pad(j + 1) : i(j === 3 ? "ListChecks" : "Braces", 16)}</span>${esc(title)}</a>`).join("")}</nav>
        <h3>Related lessons</h3><div class="library-links">${related}</div>
        <a class="more" href="./reader/${pad(unit.id)}.html#${slug}">${i("BookText", 17)} Print with chapter ${pad(unit.id)}</a>
      </div></aside>
    </div>
    <div class="next-row">${next ? stepLink("tutorial/" + next.slug, "Next tutorial · " + esc(next.title)) : stepLink("tutorials", "Browse all Python tutorials")}</div>
    </article>`;
}

export function showTutorial(slug) {
  const t = get(slug);
  $("#main").innerHTML = tutorialMarkup(slug);
  for (const b of $$('[data-act="wrap-cell"]')) {
    b.onclick = () => {
      const unwrapped = b.closest(".tutorial-code").classList.toggle("no-wrap");
      b.setAttribute("aria-pressed", String(!unwrapped));
    };
  }
  for (const b of $$('[data-act="copy-cell"]')) {
    b.onclick = () =>
      copy(
        b.closest(".tutorial-code").querySelector("code").textContent,
        "Copied to clipboard",
      );
  }
  for (const b of $$('[data-act="tutorial-choice"]')) {
    b.onclick = () => {
      const correct = +b.dataset.choice === t.answer;
      b.disabled = true;
      b.classList.add(correct ? "pass" : "miss");
      const feedback = $("#tutorial-feedback");
      feedback.hidden = false;
      feedback.className = correct ? "good" : "retry";
      feedback.textContent = correct
        ? "Correct. " + t.feedback
        : "Try again. " + t.hint;
      if (!correct) return;
      for (const other of $$('[data-act="tutorial-choice"]'))
        other.disabled = true;
      if (!solved(t)) {
        state.tutorials.push(t.slug);
        persist();
      }
      $("#tutorial-score").textContent = "Passed";
    };
  }
  if (location.hash) {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.closest(".tutorial")) target.scrollIntoView({ block: "start" });
  }
}
