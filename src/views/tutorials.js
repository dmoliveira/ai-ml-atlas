// The index and these lesson links are small. Load the full programs on first use.
import { byKey, tutorials } from "../data.js";
import { state } from "../study.js";
import {
  $,
  $$,
  bookmark,
  esc,
  eyebrow,
  i,
  learningCard,
  link,
  pageHead,
  progress,
  staticPage,
  stepLink,
} from "../ui.js";

export function libraryLinks(list = tutorials) {
  return `<div class="library-links">${list.map((t) => link(t.key, esc(t.library) + i("ArrowUpRight", 14), "topic-link")).join("")}</div>`;
}
export function lessonTutorials(slug) {
  return tutorials
    .filter((t) => t.lessons.includes(slug))
    .map((t) => learningCard(byKey.get(t.key), i("ChevronRight", 18)))
    .join("");
}

export function projectTutorials(c) {
  const list = tutorials.filter((t) => c.libraries.includes(t.library));
  return !list.length
    ? ""
    : `<section class="panel project-tutorials">
    <h2>${i("Braces", 21)} Library tutorials</h2><p>Try a short example with the tools in this project.</p>
    ${libraryLinks(list)}
    ${stepLink("tutorials", "All Python tutorials")}</section>`;
}

export function tutorialSummary() {
  const n = state.tutorials.length;
  return `<section class="panel coding-overview tutorial-overview"><div>
      <h2>${i("Braces", 21)}${n} of ${tutorials.length} tutorial checks passed</h2>
      ${progress(n, tutorials.length, "Tutorial checks passed")}</div>
    ${link("tutorials", "Python tutorials " + i("ArrowRight", 17), "btn outline")}</section>`;
}
const card = (t) => {
  const solved = state.tutorials.includes(t.slug);
  return `<article class="tile library-tile" data-attempt="${solved ? "passed" : "open"}">
    <div class="library-cover"><img src="./plots/tutorials/${t.slug}.png" width="1200" height="630" alt="${esc(t.alt)}" loading="lazy"></div>
    <div class="library-copy">
      ${eyebrow(esc(t.library), "Braces")}
      <h2>${link(t.key, esc(t.title), "stretched")}</h2>
      <p>${esc(t.summary)}</p>
      <div class="case-card-tail"><span>${solved ? i("CircleCheck", 17) + " Check passed" : "3 steps · Notebook"}</span>${i("ArrowRight", 18)}</div>
    </div>${bookmark(t.key)}</article>`;
};

export function tutorialsMarkup() {
  const count = state.tutorials.length;
  return `<div class="frame library-index">
    ${pageHead(
      eyebrow("10 guided experiments", "Braces"),
      "Python library tutorials",
      "Trace a small program from input to output, then test a change. Each tutorial includes a diagram, a Python script and a notebook you can run on a CPU.",
      link("projects", i("FolderCode", 17) + " Python projects", "btn outline"),
    )}
    ${
      staticPage
        ? ""
        : `<div class="filters">
      <label class="tutorial-toggle"><input id="pending-tutorials" type="checkbox"> Only checks left to pass</label>
      <div class="case-progress"><b>${count} of ${tutorials.length} passed</b>${progress(count, tutorials.length, "Tutorial checks passed")}</div></div>`
    }
    <div class="grid three library-grid">${tutorials.map(card).join("")}</div>
    ${staticPage ? "" : '<p class="empty" role="status" hidden>All checks passed. Clear the filter to revisit a tutorial.</p>'}
    </div>`;
}

export function showTutorials() {
  $("#main").innerHTML = tutorialsMarkup();
  const check = $("#pending-tutorials");
  check.onchange = () => {
    for (const el of $$('[data-attempt="passed"]')) el.hidden = check.checked;
    $(".library-index .empty").hidden =
      !check.checked || state.tutorials.length < tutorials.length;
  };
}
