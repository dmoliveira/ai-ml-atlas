import { projectTutorials, tutorialSummary } from "./tutorials.js";
import { href, absolute } from "../urls.js";
import {
  chapters,
  chapter,
  lessons,
  byKey,
  years,
  repo,
  pad,
} from "../data.js";
import { state, due, parseRecord, restore, toggle, refresh } from "../study.js";
import {
  $,
  staticPage,
  $$,
  i,
  esc,
  button,
  iconbtn,
  link,
  ext,
  file,
  stepLink,
  crumb,
  progress,
  eyebrow,
  bookmark,
  actions,
  completedSteps,
  reading,
  pageHead,
  modal,
  persist,
  copy,
  date,
  notify,
  download,
  count,
  learningCard,
  tags,
  resume,
} from "../ui.js";
import { semesterProgress } from "./semester.js";
import { targets } from "../labs/targets.js";
import { fmt, simulate } from "../labs/models.js";

const opts = {
  7: '"xgboost>=3,<4"',
  9: "torch",
  10: "torch",
  11: "torch",
  12: 'torch "transformers>=4.48,<5"',
  13: '"faiss-cpu>=1.10,<2"',
  14: "torch",
};
function setup(c) {
  const id = pad(c.id),
    extra = opts[c.id] || "";
  const deps =
    "numpy scipy pandas matplotlib scikit-learn networkx" +
    (extra ? " " + extra : "");
  const command = "python -m pip install " + deps + "\npython " + id + ".py";
  return (
    '<section class="panel setup"><h2>' +
    i("SquareTerminal", 22) +
    " Run the experiment</h2><ol><li>Open the chapter notebook in Colab or download it. The examples, experiments and guided investigations use standard Python.</li>" +
    "<li>For the project, continue in the notebook or download the script. To run the script locally, use Python 3.12 in a new virtual environment and run these commands from its folder.</li></ol>" +
    '<div class="snippet"><pre id="command" tabindex="0">' +
    esc(command) +
    "</pre>" +
    iconbtn("copy-command", "Copy", "Copy commands") +
    '</div><p class="muted">Each script writes a plot to <code>runs/' +
    id +
    ".png</code>. In a notebook, install any missing packages in the current kernel and run the cells in order. No model download or GPU is required.</p></section>"
  );
}
const colab = (id, folder = "") =>
  "https://colab.research.google.com/github/dmoliveira/ai-ml-atlas/blob/main/public/notebooks/" +
  folder +
  pad(id) +
  ".ipynb";
export function projectMarkup(c) {
  const id = pad(c.id);
  const material =
    '<div class="inline downloads">' +
    ext(colab(c.id), "Open in Colab " + i("ArrowUpRight", 16), "btn primary") +
    file("./notebooks/" + id + ".ipynb", "Notebook") +
    file("./python/" + id + ".py", "Python script") +
    "</div>";
  const tasks = c.milestones
    .map((task, n) => {
      if (staticPage)
        return (
          '<p class="task"><span><b>' +
          ["Reproduce", "Compare", "Investigate"][n] +
          "</b>" +
          esc(task) +
          "</span></p>"
        );
      const key = c.id + ":" + n;
      return (
        '<label class="task"><input type="checkbox" data-step="' +
        key +
        '" ' +
        (state.milestones.includes(key) ? "checked" : "") +
        "><span><b>" +
        ["Reproduce", "Compare", "Investigate"][n] +
        "</b>" +
        esc(task) +
        "</span></label>"
      );
    })
    .join("");
  return (
    '<div class="frame inner project">' +
    crumb(["projects", "Projects"], [null, "Project " + id]) +
    pageHead(
      eyebrow("Year " + c.year + " · " + c.title),
      c.project,
      c.brief,
      actions("project/" + c.id),
    ) +
    tags(c.libraries) +
    material +
    '<div class="split"><div class="stack"><section class="panel"><div class="section-head"><h2>Project milestones</h2><span id="step-count" class="muted"></span></div><div id="step-progress"></div>' +
    tasks +
    "</section>" +
    '<figure class="panel reference"><h2>Reference run</h2><p>Compare with a CPU run of the included script. Your numbers may vary.</p><a href="./plots/' +
    id +
    '.png" target="_blank" rel="noopener" aria-label="Open reference plot at full size"><img width="1100" alt="' +
    esc(c.observed) +
    '" src="./plots/' +
    id +
    '.png"></a><figcaption>' +
    esc(c.observed) +
    "</figcaption>" +
    ([8, 10].includes(c.id)
      ? "<small>Digit data by E. Alpaydin and C. Kaynak, 1998 · " +
        ext("https://doi.org/10.24432/C50P49", "UCI") +
        " · " +
        ext("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0") +
        ". Normalized and transformed.</small>"
      : "") +
    "</figure>" +
    '<section class="panel prose"><h2>' +
    i("Lightbulb", 21) +
    " Go further</h2><p>" +
    esc(c.extension) +
    "</p></section></div>" +
    '<aside class="stack">' +
    setup(c) +
    projectTutorials(c) +
    '<section class="panel"><h2>Report your findings</h2><p>Submit a reproducible plot, one unexpected error and a limitation. Keep sensitive data out of public reports.</p><div class="stack-buttons">' +
    button("report", i("Download", 16) + " Report template", "btn outline") +
    ext(
      repo +
        "/discussions/new?category=show-and-tell&title=" +
        encodeURIComponent(c.project + " · My experiment"),
      "Share a result " + i("ArrowUpRight", 17),
      "btn soft",
    ) +
    "</div></section>" +
    '<section class="panel">' +
    stepLink(
      "guide?semester=" + c.semester,
      "Semester " + c.semester + " challenge",
    ) +
    learningCard(byKey.get("chapter/" + c.id), i("ChevronRight", 17)) +
    learningCard(byKey.get("lab/" + c.id), i("ChevronRight", 17)) +
    learningCard(byKey.get("case/" + c.id), i("ChevronRight", 17)) +
    "</section>" +
    reading(c) +
    "</aside></div>" +
    '<div class="next-row">' +
    (chapter(c.id + 1)
      ? stepLink(
          "chapter/" + (c.id + 1),
          "Continue to " + chapter(c.id + 1).title,
        )
      : stepLink("guide", "Choose a semester challenge")) +
    "</div></div>"
  );
}
export function project(c) {
  const id = pad(c.id);
  $("#main").innerHTML = projectMarkup(c);
  const report = [
    c.project,
    "",
    absolute("project/" + c.id),
    "",
    c.brief,
    "",
    "## Question and hypothesis",
    "",
    "## Dataset, split and environment",
    "",
    "## Baseline, metrics and controlled change",
    "",
    "## Results and error analysis",
    "",
    "## Limits and the next test",
    "",
    "## Checklist",
    ...c.milestones.map((t) => "- [ ] " + t),
  ].join("\n");
  function sync() {
    $("#step-count").textContent = completedSteps(c) + " of 3";
    $("#step-progress").innerHTML = progress(
      completedSteps(c),
      3,
      "Completed project milestones",
    );
  }
  sync();
  $$("[data-step]").forEach(
    (el) =>
      (el.onchange = () => {
        toggle(state.milestones, el.dataset.step);
        persist();
        sync();
      }),
  );
  $('[data-act="copy-command"]').onclick = () =>
    copy($("#command").textContent, "Commands copied");
  $('[data-act="report"]').onclick = () =>
    download("# " + report, "atlas-project-" + id + ".md", "text/markdown");
}
function stats() {
  const values = [
    ["BookOpenCheck", state.done.length, lessons.length, "Lessons complete"],
    [
      "CircleCheck",
      state.solved.length + state.diagnosed.length,
      lessons.length * 6 + lessons.filter((l) => l.workshop).length,
      "Checks solved",
    ],
    [
      "FlaskConical",
      Object.values(state.runs).filter((v) => v.length).length,
      chapters.length,
      "Labs with runs",
    ],
    [
      "Milestone",
      state.milestones.length,
      chapters.length * 3,
      "Project milestones",
    ],
  ];
  return (
    '<div class="grid four stats">' +
    values
      .map(
        ([ic, v, n, t]) =>
          '<div class="panel">' +
          i(ic, 21) +
          "<b>" +
          v +
          "<span> / " +
          n +
          "</span></b><p>" +
          t +
          "</p>" +
          progress(v, n, t) +
          "</div>",
      )
      .join("") +
    "</div>"
  );
}
function codeSummary(full = false) {
  const n = state.coding.length;
  return (
    '<section class="panel coding-overview"><div>' +
    eyebrow("Python practice", "CodeXml") +
    "<h2>" +
    n +
    " of " +
    lessons.length +
    " coding exercises passed</h2>" +
    progress(n, lessons.length, "Python exercises passed") +
    (full
      ? "<p>Write a function, run its test cases and compare your approach with a worked solution. Your record keeps passed exercises. Download the source to keep your code.</p>"
      : "") +
    "</div>" +
    (full
      ? ""
      : link(
          "learning?tab=code",
          "Browse exercises " + i("ArrowRight", 17),
          "btn outline",
        )) +
    "</section>"
  );
}
function codeList() {
  const active = lessons.find((l) => l.slug === state.recent[0]) ?? lessons[0];
  return (
    codeSummary(true) +
    chapters
      .map((c) => {
        const finished = c.lessons.filter((l) =>
          state.coding.includes(l.slug),
        ).length;
        return (
          '<details class="panel coding-chapter" ' +
          (active.chapter === c.id ? "open" : "") +
          "><summary>" +
          pad(c.id) +
          " · " +
          esc(c.title) +
          " <span>" +
          finished +
          " / 6</span></summary>" +
          c.lessons
            .map((l) => {
              const passed = state.coding.includes(l.slug);
              return link(
                "lesson/" + l.slug + "?exercise=1",
                "<div><b>" +
                  esc(l.title) +
                  "</b><code>" +
                  esc(l.exercise.entry) +
                  "()</code></div>" +
                  (passed
                    ? i("CircleCheck") + '<span class="sr">Passed</span>'
                    : i("ChevronRight")),
                "coding-link",
              );
            })
            .join("") +
          '<div class="inline practice-links">' +
          file(
            "./notebooks/practice/" + pad(c.id) + ".ipynb",
            "Practice notebook",
          ) +
          ext(
            colab(c.id, "practice/"),
            "Practice in Colab " + i("ArrowUpRight", 16),
            "more",
          ) +
          "</div></details>"
        );
      })
      .join("")
  );
}
function summaryList() {
  const next = resume();
  const queue = due(state);
  const forecast = Object.values(state.reviews)
    .map((r) => r.due)
    .filter((ts) => ts > Date.now())
    .sort((a, b) => a - b);
  const panels =
    '<div class="grid two"><section class="panel">' +
    eyebrow("Continue learning", "BookOpen") +
    learningCard(byKey.get(next), i("ArrowRight")) +
    "</section>" +
    '<section class="panel">' +
    eyebrow("Spaced practice", "CalendarDays") +
    "<h2>" +
    queue.length +
    " due today</h2><p>" +
    (queue.length
      ? "Try a new version of each problem in your queue."
      : forecast.length
        ? "Next review on " + date(forecast[0]) + "."
        : "Answer a numerical problem to schedule your first review.") +
    "</p>" +
    stepLink("review", queue.length ? "Start review" : "Practice now") +
    "</section></div>";
  const overview = years
    .map((name, j) => {
      const rows = chapters.filter((c) => c.year === j + 1);
      return (
        '<section class="panel overview"><h2>Year ' +
        (j + 1) +
        " · " +
        name +
        "</h2>" +
        rows
          .map((c) =>
            link(
              "chapter/" + c.id,
              "<span>" +
                pad(c.id) +
                "</span><b>" +
                esc(c.title) +
                "</b>" +
                progress(count(c), 6, c.title) +
                "<span>" +
                count(c) +
                " / 6</span>",
              "overview-link",
            ),
          )
          .join("") +
        "</section>"
      );
    })
    .join("");
  return (
    panels +
    codeSummary() +
    tutorialSummary() +
    '<section class="panel coding-overview case-overview"><div><h2>' +
    i("ChartSpline", 21) +
    state.cases.length +
    " of " +
    chapters.length +
    " case studies complete</h2>" +
    progress(state.cases.length, chapters.length, "Case studies complete") +
    "</div>" +
    link("case-studies", "Case studies " + i("ArrowRight", 17), "btn outline") +
    "</section>" +
    '<section class="panel coding-overview semester-overview">' +
    semesterProgress() +
    link("guide", "Study guide " + i("ArrowRight", 17), "btn outline") +
    "</section>" +
    (state.recent.length
      ? '<section class="panel"><h2>Recently opened</h2>' +
        state.recent
          .slice(0, 4)
          .map((s) =>
            learningCard(
              byKey.get("lesson/" + s),
              i(state.done.includes(s) ? "CircleCheck" : "ChevronRight"),
            ),
          )
          .join("") +
        "</section>"
      : "") +
    '<div class="grid two">' +
    overview +
    "</div>"
  );
}
function bookmarks() {
  if (!state.saved.length)
    return (
      '<div class="panel empty"><h2>Save your next stop</h2><p>Use the bookmark icon on a chapter, lesson, lab or project.</p>' +
      stepLink("curriculum", "Browse the curriculum") +
      "</div>"
    );
  return (
    '<section class="panel">' +
    [...state.saved]
      .reverse()
      .map((k) => learningCard(byKey.get(k), bookmark(k)))
      .join("") +
    "</section>"
  );
}
function noteList() {
  const entries = lessons.filter((l) => state.notes[l.slug]);
  if (!entries.length)
    return (
      '<div class="panel empty"><h2>Keep a study journal</h2><p>Notes you write inside a lesson will appear here.</p>' +
      stepLink(resume(), "Open a lesson") +
      "</div>"
    );
  return entries
    .map(
      (l) =>
        '<article class="panel study-note">' +
        eyebrow(chapter(l.chapter).title) +
        "<h2>" +
        link("lesson/" + l.slug, esc(l.title) + i("ArrowUpRight", 17)) +
        "</h2><p>" +
        esc(state.notes[l.slug]) +
        "</p></article>",
    )
    .join("");
}
function labList() {
  const runs = Object.entries(state.runs)
    .flatMap(([id, list]) => list.map((r) => ({ ...r, id })))
    .sort((a, b) => b.ts - a.ts);
  return (
    runs
      .map(({ id, values, ts }) => {
        const c = chapter(id),
          model = simulate(c.id, values),
          metrics = model.metrics,
          reached = targets[c.id - 1].reached(model, values);
        return (
          '<article class="panel study-note">' +
          eyebrow(
            "Lab " +
              pad(c.id) +
              " · " +
              date(ts) +
              (reached ? " · Target reached" : ""),
          ) +
          "<h2>" +
          link(
            "lab/" + id + "?v=" + values.join(","),
            esc(c.lab.name) + i("ArrowUpRight", 17),
          ) +
          "</h2><p>" +
          c.lab.controls
            .map(
              ([name, min, , , , labels], j) =>
                name + " " + (labels ? labels[values[j] - min] : values[j]),
            )
            .join(" · ") +
          "</p>" +
          tags(Object.entries(metrics).map(([k, v]) => k + " " + fmt(v))) +
          "</article>"
        );
      })
      .join("") ||
    '<section class="panel empty"><h2>Compare experiments</h2><p>Use Save run inside a lab. Your latest eight runs per lab appear here.</p>' +
      stepLink("labs", "Explore labs") +
      "</section>"
  );
}
async function importData(file, redraw) {
  try {
    if (!file || file.size > 3500000)
      throw Error("Select an Atlas JSON backup smaller than 3.5 MB.");
    const data = parseRecord(await file.text());
    modal(
      "Restore your study record?",
      "<p>This backup has " +
        data.done.length +
        " completed lessons, " +
        data.saved.length +
        " bookmarks, " +
        data.coding.length +
        " passed coding exercises, " +
        data.diagnosed.length +
        " diagnoses, " +
        data.solved.filter((id) => id.includes(":step")).length +
        " investigation steps, " +
        data.solved.filter((id) => id.endsWith(":workshop")).length +
        " workshop checks, " +
        data.tutorials.length +
        " tutorial checks, " +
        data.cases.length +
        " completed case studies, " +
        data.capstones.length +
        " semester challenges and " +
        Object.keys(data.notes).length +
        ' notes. Restoring replaces the study record in this browser.</p><div class="inline confirm">' +
        button("close-dialog", "Cancel", "btn outline") +
        button("restore", "Replace my record", "btn primary") +
        "</div>",
    );
    $('[data-act="restore"]').onclick = () => {
      const stored = restore(data);
      $("#dialog").close();
      redraw();
      notify(
        stored
          ? "Study record restored"
          : "Restored in this tab only. Keep your backup.",
      );
    };
  } catch {
    modal(
      "Could not restore backup",
      "<p>Select an unmodified AI/ML Atlas JSON export under 3.5 MB. Your current work is unchanged.</p>",
    );
  }
}
export function learning(params, redraw) {
  const tabs = [
    ["overview", "Overview", summaryList],
    ["saved", "Bookmarks", bookmarks],
    ["notes", "Notes", noteList],
    ["log", "Lab runs", labList],
    ["code", "Coding", codeList],
  ];
  const active = tabs.find(([id]) => params.get("tab") === id) ?? tabs[0];
  $("#main").innerHTML =
    '<div class="frame dashboard">' +
    pageHead(
      eyebrow("Private study record", "Bookmark"),
      "My learning",
      "Your progress lives in this browser. Export a backup before clearing data or changing devices.",
      '<div class="inline">' +
        button("export", i("Download", 17) + "Export", "btn outline") +
        button("import", i("Upload", 17) + "Import", "btn outline") +
        '<input type="file" id="import-file" accept=".json,application/json" hidden></div>',
    ) +
    stats() +
    '<nav class="subnav" aria-label="My learning">' +
    tabs
      .map(
        ([id, title]) =>
          '<a href="' +
          href("learning?tab=" + id) +
          '" ' +
          (id === active[0] ? 'aria-current="page"' : "") +
          ">" +
          title +
          (id === "saved" ? " (" + state.saved.length + ")" : "") +
          "</a>",
      )
      .join("") +
    '</nav><div class="stack learn-tab">' +
    active[2]() +
    "</div></div>";
  $('[data-act="export"]').onclick = () => {
    refresh();
    download(
      JSON.stringify(state, null, 2),
      "ai-ml-atlas-" + new Date().toISOString().slice(0, 10) + ".json",
      "application/json",
    );
  };
  $('[data-act="import"]').onclick = () => $("#import-file").click();
  $("#import-file").onchange = (e) => {
    const f = e.target.files[0];
    e.target.value = "";
    if (f) importData(f, redraw);
  };
}
