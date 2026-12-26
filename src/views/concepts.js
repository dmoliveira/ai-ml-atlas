// Short definitions, decisions and counterexamples use the same data across editions.
import {
  chapter,
  lessonById,
  lessons,
  normalize,
  matchesWord,
  pad,
} from "../data.js";
import { state } from "../study.js";
import { href } from "../urls.js";
import {
  $,
  $$,
  button,
  esc,
  ext,
  eyebrow,
  i,
  link,
  pageHead,
  persist,
  staticPage,
} from "../ui.js";

export function definition(l) {
  const { term, definition } = l.concept;
  return `<aside class="definition">
 <div>${i("BookText", 19)}${link("glossary?term=" + l.slug, esc(term) + i("ArrowUpRight", 15))}</div>
 <p>${esc(definition)}</p></aside>`;
}
export function diagnosis(l) {
  const { claim, repairs, explanation, related, source, reverse } = l.concept;
  const options = reverse ? [1, 0] : [0, 1];
  const solved = state.diagnosed.includes(l.slug);
  const choices = options
    .map((n, j) => {
      const answer = esc(repairs[n]);
      return staticPage
        ? `<li>${answer}</li>`
        : button(
            "diagnose",
            "<span>" + (j ? "B" : "A") + "</span>" + answer,
            "answer",
            `data-repair="${n}"`,
          );
    })
    .join("");
  const answer = staticPage
    ? `<ol type="A">${choices}</ol><details><summary>Check your diagnosis</summary><p>${esc(repairs[0])} ${esc(explanation)}</p></details>`
    : `<div class="answers">${choices}</div><p id="repair-feedback" role="status" hidden></p>`;
  const other = lessonById.get(related);
  return `<section id="diagnosis" class="question panel">
 <div class="q-meta">${eyebrow("Spot the mistake", "Lightbulb")}<span id="repair-score">${solved ? "Solved" : ""}</span></div>
 <p>${esc(claim)}</p><h3>Which correction would you make?</h3>
 ${answer}
 <div class="concept-path">${link("lesson/" + related, "Connect with " + esc(other.concept.term) + i("ArrowRight", 15), "more")}
 ${source ? ext(source[1], esc(source[0]) + i("ArrowUpRight", 15), "more") : ""}</div></section>`;
}
export function setupDiagnosis(l, params) {
  const feedback = $("#repair-feedback");
  for (const button of $$("[data-repair]")) {
    button.onclick = () => {
      const correct = button.dataset.repair === "0";
      if (correct) {
        if (!state.diagnosed.includes(l.slug)) state.diagnosed.push(l.slug);
        persist();
        $("#repair-score").textContent = "Solved";
        for (const other of $$("[data-repair]")) other.disabled = true;
      }
      button.disabled = true;
      button.classList.add(correct ? "pass" : "miss");
      feedback.hidden = false;
      feedback.className = correct ? "good" : "retry";
      feedback.textContent =
        (correct ? "Correct. " : "Try the other correction. ") +
        l.concept.explanation;
    };
  }
  if (params.get("practice") === "diagnosis" && !location.hash) {
    const section = $("#diagnosis");
    requestAnimationFrame(() => {
      if (!section.isConnected) return;
      section.querySelector("button").focus({ preventScroll: true });
      section.scrollIntoView({ block: "start" });
    });
  }
}

const sorted = [...lessons].sort((a, b) =>
  a.concept.term.localeCompare(b.concept.term, "en"),
);
function entry(l) {
  const t = l.concept,
    c = chapter(l.chapter),
    solved = state.diagnosed.includes(l.slug);
  return `<article class="panel term" id="term-${l.slug}">
 <div class="term-line">${link("chapter/" + c.id, "Year " + c.year + " · " + esc(c.title))}
 ${solved ? "<span>" + i("CircleCheck", 15) + " Solved</span>" : ""}</div>
 <h2>${link("lesson/" + l.slug, esc(t.term))}</h2>
 <p>${esc(t.definition)}</p>
 <div class="concept-path">
 ${link("lesson/" + l.slug, "Read lesson " + pad(c.id) + "." + l.no + i("ArrowRight", 15), "more")}
 ${link("lesson/" + l.slug + "?practice=diagnosis", "Spot the mistake", "more")}
 </div></article>`;
}

function filters() {
  return `<div class="filters term-filters">
 <label class="filter-search">${i("Search")}<input id="term-query" type="search" aria-label="Search the glossary" placeholder="Search a term, idea or abbreviation"></label>
 <label class="select-control"><span class="sr">Filter glossary by year</span>${i("ListFilter", 16)}
 <select id="term-year"><option value="">All years</option>${[1, 2, 3, 4].map((y) => `<option value="${y}">Year ${y}</option>`).join("")}</select></label>
 <label class="term-remaining"><input type="checkbox" id="untried"> Unsolved only</label>
 ${button("reset-glossary", "Clear filters", "more")}
 </div>`;
}
export function glossaryMarkup() {
  return `<div class="frame browse glossary">
 ${pageHead(eyebrow("Reference · A–Z", "BookText"), "AI and machine learning glossary", "Find a definition, follow the worked example and spot a mistake in a realistic decision. Each term links to a Python lesson.", link("curriculum", "All lessons " + i("ArrowRight", 18), "btn outline"))}
 ${staticPage ? "" : filters()}
 <p class="term-count" role="status"></p>
 <div id="terms" class="grid two">${staticPage ? sorted.map(entry).join("") : ""}</div></div>`;
}

export function glossary(params) {
  $("#main").innerHTML = glossaryMarkup();
  const query = $("#term-query"),
    year = $("#term-year"),
    remaining = $("#untried");
  const term = lessonById.get(params.get("term"));
  function show(sync = true) {
    const words = normalize(query.value).split(/\s+/).filter(Boolean);
    const hits = sorted.filter((l) => {
      const t = l.concept,
        c = chapter(l.chapter);
      const haystack = normalize(
        [t.term, t.aliases, l.title, c.title, t.definition].join(" "),
      );
      return (
        (!year.value || +year.value === c.year) &&
        (!remaining.checked || !state.diagnosed.includes(l.slug)) &&
        words.every((w) => matchesWord(haystack, w))
      );
    });
    const exact = hits.findIndex(
      (l) => normalize(l.concept.term) === normalize(query.value),
    );
    if (exact > 0) hits.unshift(...hits.splice(exact, 1));
    $("#terms").innerHTML =
      hits.map(entry).join("") ||
      '<p class="empty panel">No matching terms. Try fewer words or clear the filters.</p>';
    $(".term-count").textContent =
      hits.length +
      " of " +
      lessons.length +
      " terms · " +
      state.diagnosed.length +
      " diagnoses solved";
    if (sync) {
      const target = new URL(href("glossary"), document.baseURI);
      if (query.value.trim()) target.searchParams.set("q", query.value.trim());
      if (year.value) target.searchParams.set("year", year.value);
      if (remaining.checked) target.searchParams.set("unsolved", "1");
      history.replaceState(null, "", target.href);
    }
  }
  query.value = term?.concept.term || params.get("q") || "";
  year.value = ["1", "2", "3", "4"].includes(params.get("year"))
    ? params.get("year")
    : "";
  remaining.checked = params.get("unsolved") === "1";
  query.oninput = year.onchange = remaining.onchange = () => show();
  $('[data-act="reset-glossary"]').onclick = () => {
    query.value = year.value = "";
    remaining.checked = false;
    show();
    query.focus();
  };
  show(false);
}
