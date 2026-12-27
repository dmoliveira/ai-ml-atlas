import { topicDirectory, topicLink, chapterDiscussion } from "./discussion.js";
import { libraryLinks } from "./tutorials.js";
import { caseCard } from "./cases.js";
import {
  chapters,
  semesters,
  chapter,
  lessons,
  years,
  pad,
  repo,
  findItems,
  byKey,
  donate,
} from "../data.js";
import { state } from "../study.js";
import { simulate } from "../labs/models.js";
import {
  i,
  staticPage,
  $,
  $$,
  esc,
  link,
  ext,
  file,
  button,
  stepLink,
  yearTabs,
  crumb,
  progress,
  eyebrow,
  figure,
  tags,
  count,
  completedSteps,
  pageHead,
  bookmark,
  actions,
  lessonLink,
  reading,
  resume,
  learningCard,
} from "../ui.js";

import { semesterCard, semesterProgress, setupSemesters } from "./semester.js";
export function chapterCard(c) {
  const completed = count(c);
  return (
    '<article class="chapter-card tile"><div class="cover">' +
    figure(c) +
    bookmark("chapter/" + c.id) +
    '</div><div class="tile-body">' +
    eyebrow("Chapter " + pad(c.id)) +
    "<h3>" +
    link("chapter/" + c.id, esc(c.title), "stretched") +
    "</h3><p>" +
    esc(c.summary) +
    "</p>" +
    '<div class="tile-bottom">' +
    (completed
      ? progress(completed, 6, c.title) + "<span>" + completed + " / 6</span>"
      : "<span>" +
        i("BookOpen", 16) +
        " 6 lessons</span><span>" +
        i(c.lab.spatial ? "Box" : "FlaskConical", 16) +
        (c.lab.spatial ? " 3D lab" : " Lab") +
        "</span><span>" +
        i("FolderCode", 16) +
        " Project</span>") +
    "</div></div></article>"
  );
}
function preview(c, h = "h3") {
  return (
    '<article class="lab-card tile"><div class="plot-mini">' +
    (staticPage
      ? `<img loading="lazy" alt="" src="./video/${c.id}.webp" width="768" height="432">`
      : `<canvas data-thumb="${c.id}" width="768" height="432" aria-hidden="true"></canvas>`) +
    '</div><div class="tile-body">' +
    eyebrow(
      (c.lab.spatial ? "3D" : "2D") + " experiment",
      c.lab.spatial ? "Box" : "FlaskConical",
    ) +
    "<" +
    h +
    ">" +
    link("lab/" + c.id, esc(c.lab.name), "stretched") +
    "</" +
    h +
    "><p>" +
    esc(c.lab.question) +
    "</p></div>" +
    bookmark("lab/" + c.id) +
    "</article>"
  );
}
let thumbnails;
async function paintThumbs(elements) {
  thumbnails?.disconnect();
  if (!elements.length) return;
  const { draw } = await import("../labs/draw.js");
  if (!elements[0].isConnected) return;
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        const el = entry.target;
        if (!el.isConnected || entry.isIntersecting) observer.unobserve(el);
        if (!entry.isIntersecting) continue;
        const id = Number(el.dataset.thumb);
        draw(
          el,
          id,
          simulate(
            id,
            chapter(id).lab.controls.map((c) => c[4]),
          ),
        );
      }
    },
    { rootMargin: "250px" },
  );
  thumbnails = observer;
  for (const el of elements) observer.observe(el);
}
const heading = (title, extra) =>
  '<div class="section-head"><h2>' + title + "</h2>" + extra + "</div>";
export function homeMarkup() {
  const next = resume(),
    visited = state.recent.length > 0 || state.done.length > 0;
  const year = visited ? byKey.get(next).year : 1;
  const hero =
    '<section class="hero"><picture><source media="(max-width: 740px)" srcset="./art/small/atlas.webp"><img src="./art/atlas.webp" width="2172" height="724" fetchpriority="high" alt=""></picture><div class="hero-copy">' +
    eyebrow("An interactive course", "GraduationCap") +
    '<h1>AI &amp; Machine<br>Learning</h1><p>Learn the theory, write Python, and build models in a four-year course for CS and engineering students.</p><div class="hero-buttons">' +
    link(
      next,
      (visited ? "Continue learning" : "Start learning") + i("ArrowRight", 20),
      "btn primary large",
    ) +
    link("labs", i("FlaskConical", 19) + "Explore labs", "btn glass large") +
    "</div></div></section>";
  const summary =
    '<div class="course-facts">' +
    [
      ["BookOpen", "96 lessons"],
      ["FlaskConical", "16 interactive labs"],
      ["FolderCode", "16 Python projects"],
      ["Headphones", "Audio & video"],
    ]
      .map(([ic, t]) => "<span>" + i(ic, 20) + t + "</span>")
      .join("") +
    "</div>";
  const returning = visited
    ? '<div class="returning panel"><div>' +
      eyebrow(
        state.done.length + " of " + lessons.length + " lessons complete",
        "ChartNoAxesColumn",
      ) +
      stepLink(next, esc(byKey.get(next).title)) +
      "</div>" +
      progress(state.done.length, lessons.length, "Course progress") +
      link("learning", i("Bookmark", 17) + " My learning", "btn outline") +
      "</div>"
    : "";
  return (
    '<div class="frame home">' +
    hero +
    returning +
    '<section class="collection">' +
    heading(
      "Course chapters",
      '<div class="year-picker">' +
        yearTabs(year) +
        '<span class="separator"></span>' +
        stepLink("curriculum", "View all") +
        "</div>",
    ) +
    '<div class="grid four" id="chapters" aria-live="polite">' +
    yearCards(year) +
    "</div></section>" +
    summary +
    '<section class="collection">' +
    heading("Inside the labs", stepLink("labs", "All 16 labs")) +
    '<div class="grid three">' +
    [2, 6, 12].map((id) => preview(chapter(id))).join("") +
    "</div></section>" +
    '<section class="home-tutorials panel"><div class="section-head"><h2>' +
    i("Braces", 22) +
    " Python library tutorials</h2>" +
    stepLink("tutorials", "All 10 tutorials") +
    '</div><p>Trace an example in three steps. Each lesson also has a workshop where you compare results and run the code. <a class="text-link" href="./lessons/attention/#workshop">Try attention in PyTorch.</a></p>' +
    libraryLinks() +
    "</section>" +
    '<section class="collection home-cases">' +
    heading("Python case studies", stepLink("case-studies", "All 16 cases")) +
    '<div class="grid three">' +
    [1, 6, 12].map((id) => caseCard(chapter(id), true)).join("") +
    "</div></section>" +
    '<section class="strip"><div><h2>Plan your studies</h2><p>Follow eight semesters, choose a starting point or bring a project to the community.</p></div>' +
    link("guide", "Open study guide " + i("ArrowRight", 18), "btn primary") +
    "</section></div>"
  );
}
function yearCards(year) {
  return chapters
    .filter((c) => c.year === year)
    .map(chapterCard)
    .join("");
}
export function home() {
  $("#main").innerHTML = homeMarkup();
  const select = (n) => {
    $$("[data-year]").forEach((el) =>
      el.setAttribute("aria-pressed", String(+el.dataset.year === n)),
    );
    $("#chapters").innerHTML = yearCards(n);
  };
  $$("[data-year]").forEach(
    (el) => (el.onclick = () => select(+el.dataset.year)),
  );
  paintThumbs($$("[data-thumb]"));
  return () => thumbnails?.disconnect();
}
function contents(c, found) {
  const units = found || c.lessons;
  return (
    '<article class="unit-row panel"><div class="unit-head">' +
    figure(c) +
    "<div>" +
    eyebrow("Chapter " + pad(c.id)) +
    "<h3>" +
    link("chapter/" + c.id, esc(c.title)) +
    "</h3><p>" +
    esc(c.summary) +
    "</p></div>" +
    bookmark("chapter/" + c.id) +
    '</div><div class="unit-list">' +
    units.map((l) => lessonLink(l)).join("") +
    '</div><div class="unit-tail">' +
    link("lab/" + c.id, i("FlaskConical", 16) + esc(c.lab.name)) +
    link("project/" + c.id, i("FolderCode", 16) + esc(c.project)) +
    link("case/" + c.id, i("ChartSpline", 16) + esc(c.caseStudy.topic)) +
    "</div></article>"
  );
}
function projectCard(c) {
  const steps = completedSteps(c);
  return (
    '<article class="tile project-card"><div class="cover">' +
    figure(c) +
    bookmark("project/" + c.id) +
    '</div><div class="tile-body">' +
    eyebrow("Project " + pad(c.id) + " · Year " + c.year) +
    "<h3>" +
    link("project/" + c.id, esc(c.project), "stretched") +
    "</h3><p>" +
    esc(c.brief) +
    "</p>" +
    tags(c.libraries) +
    (steps ? progress(steps, 3, c.project) : "") +
    "</div></article>"
  );
}
export function browseMarkup(type, year = 0) {
  const info = {
    curriculum: [
      "All 96 lessons",
      "Curriculum",
      "Follow the four-year sequence or jump straight to a topic. Each chapter has six lessons, one visual lab and a Python project.",
    ],
    labs: [
      "16 visual experiments",
      "Interactive labs",
      "Change one variable, compare results and watch a narrated walkthrough. Drag the 3D views to see the geometry from a new angle.",
    ],
    projects: [
      "16 Python notebooks",
      "Projects",
      "Use real libraries on your own computer or in Colab. Reproduce a baseline, change one assumption and explain what happens.",
    ],
  }[type];
  const [caption, title, description] = info;
  const options =
    type === "labs"
      ? ["All dimensions", "2D", "3D"]
      : type === "projects"
        ? ["All libraries", ...new Set(chapters.flatMap((c) => c.libraries))]
        : [];
  return (
    '<div class="frame browse">' +
    pageHead(
      eyebrow(caption),
      title,
      description,
      '<div class="inline catalog-actions">' +
        (type === "curriculum"
          ? link("glossary", i("BookText") + " Glossary", "btn outline")
          : type === "projects"
            ? link(
                "case-studies",
                i("ChartSpline") + " Case studies",
                "btn outline",
              )
            : "") +
        (type === "projects"
          ? link("tutorials", i("Braces") + " Python tutorials", "btn outline")
          : link("guide", i("Compass") + " Study guide", "btn outline")) +
        "</div>",
    ) +
    (staticPage
      ? browseRows(type, chapters, null)
      : '<div class="filters">' +
        yearTabs(year, true) +
        (options.length
          ? '<label class="select-control"><span class="sr">Filter by ' +
            (type === "labs" ? "dimension" : "library") +
            "</span>" +
            i("ListFilter", 18) +
            '<select id="filter-kind">' +
            options.map((t) => "<option>" + esc(t) + "</option>").join("") +
            "</select></label>"
          : '<label class="filter-search">' +
            i("Search", 18) +
            '<input id="filter-query" type="search" aria-label="Filter curriculum" placeholder="Filter by topic or library"></label>') +
        '</div><div id="results" aria-live="polite"></div>') +
    "</div>"
  );
}
function browseRows(type, rows, matched) {
  return years
    .map((name, j) => {
      const units = rows.filter((c) => c.year === j + 1);
      if (!units.length) return "";
      const cards = units.map((c) => {
        if (type === "labs") return preview(c);
        if (type === "projects") return projectCard(c);
        const found = matched
          ? c.lessons.filter((l) =>
              matched.some((m) => m.key === "lesson/" + l.slug),
            )
          : null;
        return contents(c, found?.length ? found : null);
      });
      return (
        '<section><div class="year-title"><h2>Year ' +
        (j + 1) +
        " · " +
        name +
        "</h2><span>Semesters " +
        (j * 2 + 1) +
        "–" +
        (j * 2 + 2) +
        '</span></div><div class="grid ' +
        (type === "curriculum" ? "two" : "four") +
        '">' +
        cards.join("") +
        "</div></section>"
      );
    })
    .join("");
}
export function browse(type, params) {
  let year = [1, 2, 3, 4].includes(+params.get("year"))
    ? +params.get("year")
    : 0;
  $("#main").innerHTML = browseMarkup(type, year);
  const refresh = () => {
    const query = $("#filter-query")?.value.trim();
    const matched = query ? findItems(query) : null;
    const selected = $("#filter-kind");
    const rows = chapters.filter((c) => {
      if (year && c.year !== year) return false;
      if (matched && !matched.some((a) => a.id === c.id)) return false;
      if (!selected?.selectedIndex) return true;
      if (type === "labs")
        return selected.value === (c.lab.spatial ? "3D" : "2D");
      return c.libraries.includes(selected.value);
    });
    $$("[data-year]").forEach((el) =>
      el.setAttribute("aria-pressed", String(+el.dataset.year === year)),
    );
    const html = browseRows(type, rows, matched);
    $("#results").innerHTML =
      html ||
      '<div class="panel empty">No matches. Try a different year or filter.</div>';
    paintThumbs($$("[data-thumb]"));
  };
  $$("[data-year]").forEach(
    (b) =>
      (b.onclick = () => {
        year = +b.dataset.year;
        refresh();
      }),
  );
  $("#filter-query")?.addEventListener("input", refresh);
  $("#filter-kind")?.addEventListener("change", refresh);
  refresh();
  return () => thumbnails?.disconnect();
}
export function showChapter(c) {
  $("#main").innerHTML = chapterMarkup(c);
}
export function chapterMarkup(c) {
  const completed = count(c),
    next = c.lessons.find((l) => !state.done.includes(l.slug)) || c.lessons[0];
  const meta = eyebrow(
    "Year " + c.year + " · " + years[c.year - 1] + " · Chapter " + pad(c.id),
  );
  const pre = c.requires.length
    ? c.requires
        .map((id) => link("chapter/" + id, esc(chapter(id).title)))
        .join(" · ")
    : "No prerequisites. You can run Python here in the browser.";
  return (
    '<div class="frame inner">' +
    crumb(["curriculum", "Curriculum"], [null, c.title]) +
    '<section class="chapter-hero panel"><div>' +
    meta +
    "<h1>" +
    esc(c.title) +
    "</h1><p>" +
    esc(c.discussion.goal) +
    "</p>" +
    tags(c.libraries) +
    '<div class="inline">' +
    link(
      "lesson/" + next.slug,
      (completed === 6 ? "Revisit" : completed ? "Continue" : "Start chapter") +
        i("ArrowRight"),
      "btn primary",
    ) +
    actions("chapter/" + c.id) +
    "</div></div>" +
    figure(c, true) +
    "</section>" +
    '<div class="split chapter-body">' +
    '<section class="panel chapter-prep"><h2>' +
    i("Route", 22) +
    ' Before you start</h2><p class="prose">' +
    pre +
    '</p><div class="peer-start">' +
    eyebrow("Chapter discussion", "Users") +
    topicLink(c) +
    "</div></section>" +
    '<div class="stack chapter-work"><section class="panel lesson-list">' +
    heading(
      "Lessons",
      '<span class="muted">' + completed + " / 6 complete</span>",
    ) +
    progress(completed, 6) +
    c.lessons.map((l) => lessonLink(l)).join("") +
    '</section><section class="panel"><h2>Apply what you learned</h2>' +
    ["lab", "project", "case"]
      .map((k) => learningCard(byKey.get(k + "/" + c.id), i("ChevronRight")))
      .join("") +
    "</section>" +
    chapterDiscussion(c) +
    "</div>" +
    '<aside class="stack chapter-resources">' +
    reading(c) +
    '<a class="btn outline" href="./reader/' +
    pad(c.id) +
    '.html">' +
    i("BookText", 17) +
    " Printable chapter</a>" +
    file("./notebooks/" + pad(c.id) + ".ipynb", "Chapter notebook") +
    file("./notebooks/practice/" + pad(c.id) + ".ipynb", "Coding practice") +
    file("./notebooks/workshops/" + pad(c.id) + ".ipynb", "Python workshops") +
    "</aside></div>" +
    (c.id < chapters.length
      ? '<div class="next-row">' +
        stepLink(
          "chapter/" + (c.id + 1),
          "Next chapter · " + chapter(c.id + 1).title,
        ) +
        "</div>"
      : "") +
    "</div>"
  );
}
export function guide(params) {
  $("#main").innerHTML = guideMarkup();
  setupSemesters(params);
}
export function guideMarkup() {
  return (
    '<div class="frame guide">' +
    pageHead(
      eyebrow("Eight semesters", "Compass"),
      "Study guide",
      "Start with a lesson that matches your experience. Work through two chapters each semester and test your ideas in a project.",
    ) +
    '<div class="grid three">' +
    [
      [
        "New to Python",
        "Predict how many bikes students will borrow. Compare two forecasts and calculate the cost of running out of bikes.",
        "lesson/first-model",
        "First lesson",
      ],
      [
        "Know the basics",
        "Check your split strategy and your understanding of thresholds before moving to full models.",
        "lesson/honest-splits",
        "Test your assumptions",
      ],
      [
        "Ready to research",
        "Choose a measured baseline. Reproduce it, change one variable and report both wins and failures.",
        "projects?year=4",
        "Advanced projects",
      ],
    ]
      .map(
        ([h, p, k, n]) =>
          '<section class="panel"><h2>' +
          h +
          "</h2><p>" +
          p +
          "</p>" +
          stepLink(k, n) +
          "</section>",
      )
      .join("") +
    "</div>" +
    '<section class="panel offline-kit"><h2>Take the course offline</h2><p>Unzip the folder and open index.html. Read or print every chapter, play the recordings and check your answers. The practice notebooks need a Python 3 kernel. Install the libraries for workshops, tutorials and projects before disconnecting. Offline reading does not update your progress.</p><div class="inline">' +
    file("./ai-ml-atlas-offline.zip", "Offline ZIP · 41.7 MB") +
    '<a class="more" href="./reader/">Read and print ' +
    i("ArrowRight", 16) +
    "</a></div></section>" +
    '<section class="panel prose"><h2>How to spend a semester</h2><p>Use six weeks per chapter, one lesson per week. Reserve two more weeks for the semester challenge and a peer review.</p>' +
    "<p><strong>Early in the week</strong> read the lesson and reconstruct the walkthrough on paper. Trace the Python example one block at a time. Use the investigation table to answer three questions, then run the calculation and compare your results.</p>" +
    "<p><strong>Later in the week</strong> predict the experiment’s results, then change an input and record what happens. Solve the new problem before opening its hint or solution. Write the function, add an edge case and complete a numerical check to schedule a review. Compare two settings in the chapter lab. In the workshop, choose a setting, switch between the two measures and run the code in the notebook.</p>" +
    "<p><strong>Assess a project out of 10.</strong> Award up to two points each for a testable question, a reproducible baseline, a controlled comparison, interpretation of a plot and an honest limitation with a follow-up test. A negative result can earn full marks.</p>" +
    semesterProgress() +
    "</section>" +
    semesters.map(semesterCard).join("") +
    '<div class="next-row">' +
    stepLink("community", "Find a study partner") +
    "</div></div>"
  );
}
export function community() {
  $("#main").innerHTML = communityMarkup();
}
export function communityMarkup() {
  const discussions = repo + "/discussions";
  return (
    '<div class="frame guide">' +
    pageHead(
      eyebrow("GitHub Discussions", "MessagesSquare"),
      "Community",
      "Ask for a second pair of eyes, share a result or suggest an improvement. Reading is public. You’ll need a GitHub account to post.",
    ) +
    '<div class="grid three">' +
    [
      [
        "CircleHelp",
        "Ask a question",
        "Include the lesson link, your prediction and a small example that shows where you got stuck.",
        "q-a",
        "Open Q&A",
      ],
      [
        "FolderOpen",
        "Show your work",
        "Share a notebook, a plot or an unexpected result. Explain your baseline and one limitation.",
        "show-and-tell",
        "Show and tell",
      ],
      [
        "Lightbulb",
        "Suggest a topic",
        "Describe what you want to learn, the background you have and the experiment you’d like to try.",
        "ideas",
        "Browse ideas",
      ],
    ]
      .map(
        ([ic, t, p, key, label]) =>
          '<article class="panel"><span class="badge-icon">' +
          i(ic, 26) +
          "</span><h2>" +
          t +
          "</h2><p>" +
          p +
          "</p>" +
          ext(
            discussions + "/categories/" + key,
            label + i("ArrowUpRight", 17),
            "more",
          ) +
          "</article>",
      )
      .join("") +
    "</div>" +
    '<section class="panel prose"><h2>Run a reading group</h2><p>Pick one ' +
    link("guide", "semester challenge") +
    " and agree on a shared test set. Compare predictions before running the code. Swap reports and see whether a partner can reproduce the result without asking for missing settings.</p>" +
    '<p>Keep private datasets, credentials, course backups and personal details off the public forum. Share synthetic examples and mark solutions as spoilers. Critique the method and explain your evidence.</p><div class="inline">' +
    ext(
      discussions + "/categories/general",
      "Find a study group " + i("ArrowUpRight", 16),
      "btn primary",
    ) +
    ext(
      repo + "/issues/new/choose",
      "Report an issue " + i("ArrowUpRight", 16),
      "btn outline",
    ) +
    "</div></section>" +
    topicDirectory() +
    '<section class="strip"><div><h2>Keep the course free</h2><p>Optional contributions help fund new lessons, accessible media and maintenance.</p></div>' +
    ext(donate, i("Heart", 18) + " Donate via Stripe", "btn primary") +
    "</section></div>"
  );
}
