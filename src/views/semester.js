import { href } from "../urls.js";
import { byKey, chapters, pad, semesters } from "../data.js";
import { state, toggle } from "../study.js";
import {
  $,
  staticPage,
  $$,
  button,
  copy,
  esc,
  eyebrow,
  file,
  i,
  learningCard,
  link,
  persist,
  progress,
} from "../ui.js";

export function semesterProgress() {
  const finished = state.capstones.length;
  return (
    '<div class="semester-progress"><h2>' +
    finished +
    " of " +
    semesters.length +
    " semester challenges complete</h2>" +
    progress(finished, semesters.length, "Semester challenges completed") +
    "</div>"
  );
}
function brief(study) {
  const parts = [
    ["Week 13 · Plan the experiment", study.prepare],
    ["Week 14 · Run the comparison", study.experiment],
    ["What to submit", study.evidence],
    ["Peer review", study.peer],
    ["Optional extension", study.extend],
  ];
  return parts
    .map(
      ([label, content]) => "<h3>" + label + "</h3><p>" + esc(content) + "</p>",
    )
    .join("");
}
export function semesterCard(study) {
  const { id, year, title, question } = study;
  const pair = chapters.filter((c) => c.semester === id);
  const done = state.capstones.includes(id);
  return (
    '<section class="semester panel" id="semester-' +
    id +
    '">' +
    eyebrow("Year " + year + " · Semester " + id) +
    "<h2>" +
    esc(title) +
    '</h2><div class="pair">' +
    pair
      .map((c) => learningCard(byKey.get("chapter/" + c.id), i("ArrowRight")))
      .join("") +
    '</div><p class="investigation">' +
    esc(question) +
    "</p>" +
    '<details class="brief"><summary>Project brief and worksheet' +
    '<span class="semester-check" ' +
    (done ? "" : "hidden") +
    ">" +
    i("CircleCheck", 16) +
    " Complete</span></summary>" +
    '<div class="brief-body"><div class="starting-projects">' +
    pair
      .map((c) =>
        link(
          "project/" + c.id,
          i("FolderCode", 18) +
            "<span>Project " +
            pad(c.id) +
            " · " +
            esc(c.project) +
            "</span>",
          "more",
        ),
      )
      .join("") +
    "</div>" +
    brief(study) +
    '<div class="inline">' +
    file(
      "./semesters/atlas-semester-" + pad(id) + ".md",
      "Download worksheet",
    ) +
    button(
      "share-brief",
      i("Share2", 16) + " Copy brief link",
      "more",
      'data-brief="' + id + '"',
    ) +
    "</div>" +
    (staticPage
      ? ""
      : '<label class="task"><input type="checkbox" data-semester="' +
        id +
        '"' +
        (done ? " checked" : "") +
        "><span><b>Mark challenge complete</b>I recorded my results and reviewed the evidence.</span></label>") +
    "</div></details></section>"
  );
}
export function setupSemesters(params) {
  $$("[data-semester]").forEach((el) => {
    el.onchange = () => {
      const id = Number(el.dataset.semester);
      if (el.checked !== state.capstones.includes(id))
        toggle(state.capstones, id);
      persist();
      $("#semester-" + id + " .semester-check").hidden = !el.checked;
      $(".semester-progress").outerHTML = semesterProgress();
    };
  });
  $$("[data-brief]").forEach((el) => {
    el.onclick = () => {
      const url = new URL(
        href("guide?semester=" + el.dataset.brief),
        document.baseURI,
      );
      copy(url.href, "Semester link copied");
    };
  });
  const n = Number(params.get("semester"));
  if (!semesters.some((s) => s.id === n)) return;
  const card = $("#semester-" + n);
  card.querySelector("details").open = true;
  requestAnimationFrame(() => {
    if (!card.isConnected) return;
    card.querySelector("summary").focus({ preventScroll: true });
    card.scrollIntoView({ block: "start" });
  });
}
