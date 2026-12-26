import { withSession } from "./sessions.js";
import { showTutorials } from "./views/tutorials.js";
import { cases, showCase } from "./views/cases.js";
import { glossary } from "./views/concepts.js";
import { setHead } from "./metadata.js";
import { readRoute, routeOf } from "./urls.js";
import "./styles.css";
import "./reading.css";
import "./cases.css";
import "./tutorials.css";
import {
  items,
  pad,
  semesters,
  byKey,
  chapter,
  lessonById,
  findItems,
} from "./data.js";
import { state, toggle, refresh, key } from "./study.js";
import {
  $,
  $$,
  esc,
  i,
  link,
  bookmark,
  modal,
  persist,
  shell,
  notify,
  copy,
  itemIcon,
} from "./ui.js";
import { home, browse, showChapter, community, guide } from "./views/browse.js";
import { lesson, review } from "./views/lesson.js";
import { project, learning } from "./views/studio.js";

// Freeze the document base before history changes the current directory.
const root = new URL(document.baseURI);
document.querySelector("base").href = root.href;
let cleanup,
  route,
  serial = 0;
const searchPages = [
  {
    type: "Page",
    title: "Python library tutorials",
    description: "Ten step-by-step examples with diagrams, code and notebooks",
    key: "tutorials",
  },
  {
    type: "Page",
    title: "Python case studies",
    description: "16 decisions to investigate with paired experiments",
    key: "case-studies",
  },
  {
    type: "Page",
    title: "AI and machine learning glossary",
    description: "96 definitions and diagnostic questions",
    key: "glossary",
  },
  ...semesters.map((s) => ({
    type: "Semester challenge",
    year: s.year,
    title: s.title,
    description: "Semester " + s.id + " · " + s.question,
    more: [s.prepare, s.experiment, s.evidence, s.extend].join(" "),
    key: "guide?semester=" + s.id,
  })),
  {
    type: "Page",
    title: "Coding exercises",
    description: "Practice Python with feedback on test cases",
    key: "learning?tab=code",
  },
  {
    type: "Page",
    title: "My learning",
    description: "Bookmarks, notes, progress and backups",
    key: "learning",
  },
  {
    type: "Page",
    title: "Review practice",
    description: "Spaced repetition",
    key: "review",
  },
  {
    type: "Page",
    title: "Study guide",
    description: "Four-year plan and semester challenges",
    key: "guide",
  },
  {
    type: "Page",
    title: "Community",
    description: "Ask questions and share results on GitHub",
    key: "community",
  },
];
function search() {
  modal(
    "Search the course",
    '<label class="search-input">' +
      i("Search", 22) +
      '<input type="search" autocomplete="off" autofocus placeholder="Search lessons, libraries, labs…" aria-label="Search the course" id="course-query"></label><div class="result-count" role="status"></div><div class="search-results"></div>',
    "search-dialog",
  );
  const input = $("#course-query"),
    results = $(".search-results");
  function show() {
    const q = input.value.trim();
    const hits = q
      ? findItems(q, [...items, ...searchPages])
      : [
          byKey.get("lesson/first-model"),
          byKey.get("lab/2"),
          byKey.get("project/7"),
          byKey.get("lesson/attention"),
          ...searchPages,
        ];
    $(".result-count").textContent = q
      ? hits.length + " matching results"
      : "Suggested starting points";
    results.innerHTML = hits.length
      ? hits
          .map((h) =>
            link(
              h.key,
              i(itemIcon[h.type] || "Compass", 22) +
                "<span><small>" +
                h.type +
                (h.year ? " · Year " + h.year : "") +
                "</small><b>" +
                esc(h.title) +
                "</b><span>" +
                esc(h.description) +
                "</span></span>" +
                i("ArrowRight", 18),
              "result",
            ),
          )
          .join("")
      : '<p class="empty">Try “gradient”, “vision” or “FAISS”.</p>';
    results.scrollTop = 0;
  }
  input.oninput = show;
  input.onkeydown = (e) => {
    if (e.key === "Enter" || e.key === "ArrowDown") {
      e.preventDefault();
      if (e.key === "Enter") $(".result", results)?.click();
      else $(".result", results)?.focus();
    }
  };
  results.onkeydown = (e) => {
    if (!["ArrowUp", "ArrowDown"].includes(e.key)) return;
    e.preventDefault();
    const prev = e.target.closest(".result")?.previousElementSibling;
    const next = e.target.closest(".result")?.nextElementSibling;
    if (e.key === "ArrowUp") (prev || input).focus();
    else next?.focus();
  };
  show();
  input.focus();
}
function closeMenu() {
  const menu = $("#menu"),
    b = $('[data-act="menu"]');
  if (menu.hidden) return;
  menu.hidden = true;
  b.setAttribute("aria-expanded", "false");
  b.setAttribute("aria-label", "Open navigation");
  b.innerHTML = i("Menu");
}
export async function render(keepPosition = false) {
  delete document.documentElement.dataset.ready;
  cleanup?.();
  cleanup = null;
  refresh();
  const token = ++serial;
  $("#dialog").close();
  const { key, params, redirect } = readRoute(new URL(location.href), root);
  if (redirect) history.replaceState(null, "", redirect);
  const path = key ?? "missing";
  const [kind, id] = path.split("/");
  route = path;
  const main = $("#main");
  shell(path);
  setHead(path);
  $(".skip").href = location.pathname + location.search + "#main";
  document.body.classList.remove("unhydrated");
  if (!keepPosition) {
    window.scrollTo(0, 0);
    main.focus({ preventScroll: true });
  }
  if (path === "") cleanup = home();
  else if (["curriculum", "labs", "projects"].includes(path))
    cleanup = browse(kind, params);
  else if (path === "glossary") glossary(params);
  else if (path === "case-studies") cases(params);
  else if (path === "tutorials") showTutorials();
  else if (byKey.has(path) && kind === "tutorial") {
    // Preserve the ready-to-read initial HTML while loading the full walkthrough.
    const initial = main.querySelector(".tutorial")?.dataset.tutorial === id;
    if (!initial)
      main.innerHTML =
        '<p class="empty" role="status">Opening Python tutorial…</p>';
    try {
      const { showTutorial } = await import("./views/tutorial.js");
      if (token !== serial) return;
      showTutorial(id);
    } catch (err) {
      console.error(err);
      if (token !== serial) return;
      if (!initial)
        main.innerHTML =
          '<section class="empty"><h1>Could not open this tutorial</h1><p>Reload to retry or ' +
          link("tutorials", "browse Python tutorials") +
          ".</p></section>";
    }
  } else if (byKey.has(path) && kind === "case")
    cleanup = showCase(chapter(id));
  else if (path === "community") community();
  else if (path === "guide") guide(params);
  else if (path === "learning") learning(params, () => render(true));
  else if (path === "review") review(params);
  else if (byKey.has(path) && kind === "chapter") showChapter(chapter(id));
  else if (byKey.has(path) && kind === "lesson") {
    const initial =
      main.querySelector(".lesson.initial")?.dataset.lesson === id;
    if (!initial)
      main.innerHTML = '<p class="empty" role="status">Opening lesson…</p>';
    try {
      const full = await withSession(lessonById.get(id));
      if (token !== serial) return;
      cleanup = lesson(full, params);
    } catch (error) {
      if (token !== serial) return;
      console.error(error);
      if (!initial)
        main.innerHTML = `<section class="empty"><h1>${esc(lessonById.get(id).title)}</h1>
          <p>Reload to read the lesson or open <a class="text-link" href="./reader/${pad(lessonById.get(id).chapter)}.html#${id}">the printable edition</a>.</p></section>`;
    }
    if (["#problem", "#practice", "#read", "#code"].includes(location.hash))
      $(location.hash)?.scrollIntoView({ block: "start" });
  } else if (byKey.has(path) && kind === "project") project(chapter(id));
  else if (byKey.has(path) && kind === "lab") {
    if (!main.querySelector(".initial.lab-page"))
      main.innerHTML = '<p class="empty" role="status">Opening experiment…</p>';
    try {
      const { lab } = await import("./views/lab.js");
      if (token === serial) cleanup = lab(chapter(id), params);
    } catch (err) {
      console.error(err);
      if (token === serial)
        main.innerHTML =
          '<div class="empty">Could not load the lab. Reload to retry or ' +
          link("labs", "choose another experiment") +
          ".</div>";
    }
  } else
    main.innerHTML =
      '<section class="frame empty"><h1>Page not found</h1><p>This link does not match a chapter or activity.</p>' +
      link("curriculum", "Browse the curriculum", "btn primary") +
      "</section>";
  if (kind === "chapter" && location.hash === "#discussion")
    $("#discussion")?.scrollIntoView();
  document.documentElement.dataset.ready = path;
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-act]"),
    anchor = e.target.closest("a");
  if (anchor?.matches(".skip")) {
    e.preventDefault();
    $("#main").focus();
    return;
  }
  if (anchor && $("#dialog").open && anchor.closest("#dialog"))
    $("#dialog").close();
  // The href itself always opens a complete document. Enhance plain clicks
  // only, leaving downloads, new tabs, external sites and in-page links alone.
  if (
    anchor?.hasAttribute("href") &&
    !anchor.target &&
    !anchor.hasAttribute("download") &&
    !e.defaultPrevented &&
    e.button === 0 &&
    !e.metaKey &&
    !e.ctrlKey &&
    !e.altKey &&
    !e.shiftKey
  ) {
    const url = new URL(anchor.href);
    if (!url.hash && routeOf(url, root) !== undefined) {
      e.preventDefault();
      closeMenu();
      if (url.href === location.href) window.scrollTo(0, 0);
      else {
        history.pushState(null, "", url.href);
        render();
      }
      return;
    }
  }
  if (!b) {
    if (!e.target.closest("#header")) closeMenu();
    return;
  }
  switch (b.dataset.act) {
    case "search":
      search();
      break;
    case "close-dialog":
      $("#dialog").close();
      break;
    case "copy-link":
      copy(location.href, "Link copied");
      break;
    case "menu": {
      const menu = $("#menu");
      if (!menu.hidden) {
        closeMenu();
        break;
      }
      menu.hidden = false;
      b.setAttribute("aria-expanded", "true");
      b.setAttribute("aria-label", "Close navigation");
      b.innerHTML = i("X");
      break;
    }
    case "theme": {
      const root = document.documentElement;
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try {
        localStorage.setItem("aiml-atlas-theme", root.dataset.theme);
      } catch {}
      shell(route);
      $('[data-act="theme"]').focus({ preventScroll: true });
      break;
    }
    case "bookmark": {
      const k = b.dataset.key;
      const saved = toggle(state.saved, k);
      persist();
      const focussed = document.activeElement === b;
      const nodes = $$('[data-act="bookmark"]').filter(
        (n) => n.dataset.key === k,
      );
      const pos = nodes.indexOf(b);
      nodes.forEach((n) => (n.outerHTML = bookmark(k)));
      if (focussed)
        $$('[data-act="bookmark"]')
          .filter((n) => n.dataset.key === k)
          [pos]?.focus({ preventScroll: true });
      if (route === "learning") render(true);
      notify(saved ? "Bookmarked in My learning" : "Bookmark removed");
      break;
    }
  }
});
$("#dialog").addEventListener("click", (e) => {
  if (e.target !== $("#dialog")) return;
  const r = e.target.getBoundingClientRect();
  if (
    e.clientX < r.left ||
    e.clientX > r.right ||
    e.clientY < r.top ||
    e.clientY > r.bottom
  )
    e.target.close();
});
window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeMenu();
  if (
    (e.metaKey || e.ctrlKey) &&
    e.key.toLowerCase() === "k" &&
    !$("#dialog").open
  ) {
    e.preventDefault();
    search();
  }
});
window.addEventListener("popstate", () => {
  // Native fragment scrolling should preserve open answers and in-progress checks.
  if (
    (route?.startsWith("tutorial/") ||
      route?.startsWith("chapter/") ||
      route?.startsWith("lesson/")) &&
    route === routeOf(new URL(location.href), root) &&
    !location.hash.startsWith("#/")
  )
    return;
  render();
});
window.addEventListener("hashchange", () => {
  if (location.hash.startsWith("#/")) render();
});
// Refresh the dashboard without interrupting a lesson, lab or import preview.
window.addEventListener("storage", (event) => {
  if (
    (event.key === key || event.key === null) &&
    route === "learning" &&
    !$("#dialog").open &&
    refresh()
  )
    render(true);
});
window.addEventListener("pageshow", () => {
  if ($("#storage-warning") && !navigator.onLine)
    document.documentElement.classList.add("offline");
});
render();
