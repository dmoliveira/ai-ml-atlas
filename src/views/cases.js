import {
  byKey,
  chapter,
  chapters,
  lessonById,
  pad,
  years,
  repo,
} from "../data.js";
import { href } from "../urls.js";
import { state, toggle } from "../study.js";
import {
  $,
  $$,
  i,
  esc,
  actions,
  bookmark,
  button,
  crumb,
  eyebrow,
  ext,
  file,
  learningCard,
  link,
  notify,
  pageHead,
  persist,
  progress,
  staticPage,
  stepLink,
  yearTabs,
} from "../ui.js";
import { codeBox, setupEditor } from "./editor.js";
import { plot, readRows } from "./comparison.js";

const complete = (c) => state.cases.includes(c.id);

export function caseCard(c, featured = false) {
  const d = c.caseStudy;
  const top = Math.max(...d.rows.map(([, n]) => n), Number.EPSILON);
  const bars = d.rows
    .map(([, n]) => `<span style="height:${(100 * n) / top}%"></span>`)
    .join("");
  const key = "case/" + c.id;
  return `<article class="tile case-card">
    <div class="case-thumb tint-${c.year}" aria-hidden="true">${bars}</div>
    <div class="case-card-text">
      ${eyebrow("Case " + pad(c.id) + " · " + esc(d.topic))}
      <h3>${link(key, esc(d.title), "stretched")}</h3>
      <p>${esc(featured ? d.question : d.summary)}</p>
      <div class="case-card-tail"><span>${complete(c) ? i("CircleCheck", 17) + " Completed" : "Year " + c.year + " · " + esc(years[c.year - 1])}</span>
      ${i("ArrowRight", 18)}</div>
    </div>${bookmark(key)}</article>`;
}

export function casesMarkup(year = 0) {
  const count = state.cases.length;
  const sections = years
    .map((name, j) => {
      const group = chapters.filter((c) => c.year === j + 1);
      return `<section class="case-year" data-group="${j + 1}" ${year && year !== j + 1 ? "hidden" : ""}>
      <h2>Year ${j + 1} · ${esc(name)}</h2>
      <div class="grid two">${group.map((c) => caseCard(c)).join("")}</div></section>`;
    })
    .join("");
  const record = staticPage
    ? ""
    : `<div class="case-progress">
    <b>${count} of ${chapters.length} complete</b>${progress(count, chapters.length, "Case studies complete")}</div>`;
  return `<div class="frame case-index">
    ${pageHead(
      eyebrow("16 experiments · Standard library", "ChartSpline"),
      "Python case studies",
      "Start with a decision. Predict the result, run two versions of a small experiment and explain what changed. Each case includes a notebook and a worked answer.",
      link("projects", i("FolderCode", 17) + " Python projects", "btn outline"),
    )}
    <div class="filters">${yearTabs(year, true)}${record}</div>
    ${sections}
    </div>`;
}
export function cases(params) {
  const year = Number(params.get("year"));
  $("#main").innerHTML = casesMarkup(years[year - 1] ? year : 0);
  for (const tab of $$("[data-year]")) {
    tab.onclick = () => {
      const selected = Number(tab.dataset.year);
      for (const b of $$("[data-year]"))
        b.setAttribute("aria-pressed", String(b === tab));
      for (const group of $$("[data-group]"))
        group.hidden = !!selected && selected !== Number(group.dataset.group);
      history.replaceState(
        null,
        "",
        href("case-studies" + (selected ? "?year=" + selected : "")),
      );
    };
  }
}

function exercise(c) {
  const d = c.caseStudy,
    n = pad(c.id);
  const controls = staticPage
    ? `<pre tabindex="0"><code>${esc(d.code.trimEnd())}</code></pre>
        <noscript><p>Enable JavaScript to edit and run the experiment here, or use Python 3 on your computer.</p></noscript>`
    : `<div class="code-modes"><div class="tabs" role="group" aria-label="Experiment settings">
        ${button("baseline", "Original", "", "aria-pressed=true")}
        ${button("variant", esc(d.edit.name), "", "aria-pressed=false")}</div></div>
      <p class="case-instruction">Each version keeps its own edits in this tab. Run either to compare it with the published values.</p>
      ${codeBox()}`;
  return `<section id="code" class="case-part" tabindex="-1">
    <h2>${i("SquareTerminal", 22)} Run the experiment</h2>
    <p>${esc(d.change)}</p>
    ${controls}
    <div class="inline case-files">
      ${file("./notebooks/cases/" + n + ".ipynb", "Case notebook", d.slug + ".ipynb")}
      ${file("./python/cases/" + n + ".py", "Original script", d.slug + ".py")}
    </div></section>`;
}

const completionText = (c) =>
  complete(c)
    ? i("CircleCheck", 18) + " Completed"
    : i("Check", 18) + " Mark case complete";
export function caseMarkup(c) {
  const d = c.caseStudy;
  const next = chapter(c.id + 1);
  const reviews = d.lessons
    .map((s) =>
      link("lesson/" + s, esc(lessonById.get(s).concept.term), "topic-link"),
    )
    .join("");
  const [source, address] = d.source;
  const key = "case/" + c.id;
  return `<div class="frame inner case-page${staticPage ? " initial" : ""}">
    ${crumb(["case-studies", "Case studies"], [null, d.topic])}
    <article>
      <div class="case-head">
        <div class="topline">${eyebrow("Case " + pad(c.id) + " · Year " + c.year + " · " + esc(d.topic), "ChartSpline")}${actions(key)}</div>
        <h1>${esc(d.title)}</h1>
        <p>${esc(d.question)}</p>
      </div>
      <div class="case-body">
        <div class="case-problem">
          <h2>The decision</h2><p>${esc(d.context)}</p>
          <div class="inline case-reviews"><b>Review</b>${reviews}</div>
          <h2>Make a prediction</h2><p>${esc(d.method)}</p>
          <div class="case-rule">${esc(d.rule)}</div>
        </div>
        ${exercise(c)}
        <aside class="case-side">
          <div class="panel">
            <h2>${i("ChartNoAxesColumn", 21)} Compare results</h2>
            <figure id="case-plot">${plot(d)}</figure>
            ${staticPage ? "" : '<p class="case-status" role="status"></p>' + button("goto-code", i("CodeXml", 17) + " Open Python editor", "btn soft case-jump")}
          </div>
        </aside>
        <div class="case-explanation">
          <section class="case-part"><h2>Read the reference run</h2><p>${esc(d.result)}</p></section>
          <section class="case-part"><h2>What would you recommend?</h2><p>${esc(d.decision)}</p>
          <aside class="case-limit"><h3>${i("TriangleAlert", 19)} Limits of this example</h3><p>${esc(d.caution)}</p></aside>
          <details class="case-answer"><summary>Check your prediction</summary><p>${esc(d.change)}</p><p>${esc(d.answer)}</p></details>
          </section>
          <section class="case-part case-links"><h2>Explore further</h2>
            ${ext(address, esc(source) + i("ArrowUpRight", 16), "more")}
            ${learningCard(byKey.get("chapter/" + c.id), i("ChevronRight", 18))}
            ${learningCard(byKey.get("lab/" + c.id), i("ChevronRight", 18))}
            ${learningCard(byKey.get("project/" + c.id), i("ChevronRight", 18))}
            <div class="inline case-finish">
              ${button("finish-case", completionText(c), "btn primary", 'aria-pressed="' + complete(c) + '"')}
              ${ext(repo + "/discussions", i("MessagesSquare", 17) + " Discuss results", "btn outline")}
            </div>
          </section>
        </div>
      </div>
      <div class="next-row">${next ? stepLink("case/" + next.id, "Next case · " + esc(next.caseStudy.topic)) : stepLink("case-studies", "Browse all case studies")}</div>
    </article></div>`;
}
export function showCase(c) {
  $("#main").innerHTML = caseMarkup(c);
  const finish = $('[data-act="finish-case"]');
  finish.onclick = () => {
    toggle(state.cases, c.id);
    persist();
    finish.innerHTML = completionText(c);
    finish.setAttribute("aria-pressed", String(complete(c)));
    notify(complete(c) ? "Case marked complete" : "Case marked incomplete");
  };
  $('[data-act="goto-code"]').onclick = () => {
    $("#code").focus({ preventScroll: true });
    $("#code").scrollIntoView({ block: "start" });
  };
  const report = (text) => {
    const trial = readRows(text);
    $("#case-plot").innerHTML = plot(c.caseStudy, trial);
    $(".case-status").textContent =
      text === null
        ? "The chart starts with the original results."
        : trial
          ? "Your run is shown beside the reference. Both use the same scale."
          : "The chart shows only the reference. To compare, print up to 12 unique labels, each followed by a tab and a number, one pair per line.";
  };
  return setupEditor(c.caseStudy, false, report);
}
