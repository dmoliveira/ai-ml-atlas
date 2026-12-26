import { href } from "./urls.js";
import {
  ArrowRight,
  ArrowLeft,
  ArrowUpRight,
  Search,
  Sun,
  Moon,
  BookOpen,
  Bookmark,
  FlaskConical,
  GraduationCap,
  Library,
  Headphones,
  Play,
  Pause,
  RotateCcw,
  MessagesSquare,
  Download,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  ChevronUp,
  CircleCheck,
  Check,
  Menu,
  X,
  CodeXml,
  Copy,
  Save,
  NotebookPen,
  Clock3,
  Layers,
  Box,
  ChartNoAxesColumn,
  Map as MapIcon,
  Compass,
  CircleHelp,
  FileText,
  FolderCode,
  SquareTerminal,
  Heart,
  Share2,
  TriangleAlert,
  ListChecks,
  Info,
  CalendarDays,
  TimerReset,
  Trash2,
  Upload,
  MousePointer2,
  Globe,
  Send,
  Lightbulb,
  Flag,
  PenLine,
  Plus,
  Minus,
  Maximize2,
  Minimize2,
  Volume2,
  BookOpenCheck,
  ListFilter,
  Rotate3d,
  PanelLeft,
  RefreshCw,
  Square,
  LayoutGrid,
  List,
  SlidersHorizontal,
  Undo2,
  ClipboardCheck,
  Route,
  BookText,
  Video,
  ChartSpline,
  Braces,
  Milestone,
  FolderOpen,
  Users,
  Atom,
  ChevronsUpDown,
  Target,
  Trophy,
} from "lucide";
import { chapter, byKey, pad, repo, donate, years } from "./data.js";
import { state, due, save, isTemporary, nextLesson } from "./study.js";
const icons = {
  ArrowRight,
  ArrowLeft,
  ArrowUpRight,
  Search,
  Sun,
  Moon,
  BookOpen,
  Bookmark,
  FlaskConical,
  GraduationCap,
  Library,
  Headphones,
  Play,
  Pause,
  RotateCcw,
  MessagesSquare,
  Download,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  ChevronUp,
  CircleCheck,
  Check,
  Menu,
  X,
  CodeXml,
  Copy,
  Save,
  NotebookPen,
  Clock3,
  Layers,
  Box,
  ChartNoAxesColumn,
  Map: MapIcon,
  Compass,
  CircleHelp,
  FileText,
  FolderCode,
  SquareTerminal,
  Heart,
  Share2,
  TriangleAlert,
  ListChecks,
  Info,
  CalendarDays,
  TimerReset,
  Trash2,
  Upload,
  MousePointer2,
  Globe,
  Send,
  Lightbulb,
  Flag,
  PenLine,
  Plus,
  Minus,
  Maximize2,
  Minimize2,
  Volume2,
  BookOpenCheck,
  ListFilter,
  Rotate3d,
  PanelLeft,
  RefreshCw,
  Square,
  LayoutGrid,
  List,
  SlidersHorizontal,
  Undo2,
  ClipboardCheck,
  Route,
  BookText,
  Video,
  ChartSpline,
  Braces,
  Milestone,
  FolderOpen,
  Users,
  Atom,
  ChevronsUpDown,
  Target,
  Trophy,
};
export const $ = (sel, scope = document) => scope.querySelector(sel);
export const $$ = (sel, scope = document) => [...scope.querySelectorAll(sel)];
export const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (l) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        l
      ],
  );
const cache = new Map();
// Render the same licensed Lucide paths in the static document and the UI.
export const staticPage = typeof document === "undefined";
export function i(name, size = 19) {
  const k = name + size;
  if (!cache.has(k)) {
    const shapes = icons[name]
      .map(([tag, attrs]) => {
        const list = Object.entries(attrs)
          .map(([attr, value]) => attr + '="' + esc(value) + '"')
          .join(" ");
        return "<" + tag + " " + list + "/>";
      })
      .join("");
    cache.set(
      k,
      `<svg xmlns="http://www.w3.org/2000/svg" class="icon ${name}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${shapes}</svg>`,
    );
  }
  return cache.get(k);
}
export const link = (path, label, cls = "") =>
  '<a href="' + esc(href(path)) + '" class="' + cls + '">' + label + "</a>";
export const ext = (url, label, cls = "") =>
  '<a href="' +
  esc(url) +
  '" target="_blank" rel="noopener noreferrer" class="' +
  cls +
  '">' +
  label +
  "</a>";
export const button = (act, label, cls = "", extra = "") =>
  staticPage
    ? ""
    : '<button type="button" class="' +
      cls +
      '" data-act="' +
      act +
      '" ' +
      extra +
      ">" +
      label +
      "</button>";
export const iconbtn = (act, icon, title, extra = "", size = 20) =>
  button(
    act,
    i(icon, size),
    "iconbtn",
    'aria-label="' + esc(title) + '" title="' + esc(title) + '" ' + extra,
  );
export const stepLink = (path, label) =>
  link(path, label + i("ArrowRight", 18), "more");
export const crumb = (...pairs) =>
  '<nav class="crumbs" aria-label="Breadcrumb">' +
  [["", "Home"], ...pairs]
    .map(([k, t]) =>
      k === null
        ? '<span aria-current="page">' + esc(t) + "</span>"
        : link(k, esc(t)),
    )
    .join(i("ChevronRight", 15)) +
  "</nav>";
export const progress = (n, total, label = "Completed") =>
  '<progress value="' +
  n +
  '" max="' +
  total +
  '" aria-label="' +
  esc(label) +
  '"></progress>';
export const eyebrow = (text, icon) =>
  '<div class="eyebrow">' + (icon ? i(icon, 18) : "") + text + "</div>";
export function figure(c, fullSize = false) {
  if (fullSize)
    return `<img alt="" src="./art/${c.id}.webp" width="882" height="438" fetchpriority="high">`;
  return `<img alt="" src="./art/small/${c.id}.webp" width="576" height="287" loading="lazy" decoding="async" fetchpriority="low">`;
}
export const tags = (list) =>
  '<div class="tags">' +
  list.map((t) => "<span>" + esc(t) + "</span>").join("") +
  "</div>";
export const count = (c) =>
  c.lessons.filter((l) => state.done.includes(l.slug)).length;
export const completedSteps = (c) =>
  c.milestones.filter((_, n) => state.milestones.includes(c.id + ":" + n))
    .length;
export const pageHead = (label, title, desc, action = "") =>
  '<div class="page-head"><div>' +
  label +
  "<h1>" +
  esc(title) +
  "</h1><p>" +
  esc(desc) +
  "</p></div>" +
  action +
  "</div>";
export const date = (ts) =>
  new Date(ts).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
export function yearTabs(year, extra = false) {
  if (staticPage) return "";
  return (
    '<div class="tabs" role="group" aria-label="Study year">' +
    (extra
      ? button(
          "year",
          "All years",
          "",
          "data-year=0 aria-pressed=" + (year === 0),
        )
      : "") +
    years
      .map((n, j) =>
        button(
          "year",
          "Year " + (j + 1),
          "",
          'data-year="' +
            (j + 1) +
            '" aria-pressed="' +
            (year === j + 1) +
            '" title="' +
            n +
            '"',
        ),
      )
      .join("") +
    "</div>"
  );
}
export const file = (url, label, name = url.split("/").at(-1)) =>
  '<a class="btn outline" href="' +
  esc(url) +
  '" download="' +
  esc(name) +
  '">' +
  i("Download", 17) +
  label +
  "</a>";
export const brand = () =>
  link(
    "",
    '<img src="./icon.svg" alt="" width="38" height="38">AI/ML Atlas',
    "brand",
  );
export const resume = () => "lesson/" + nextLesson(state);
export const bookmark = (key) => {
  const saved = state.saved.includes(key),
    title =
      (saved ? "Remove bookmark for " : "Bookmark ") + byKey.get(key).title;
  return iconbtn(
    "bookmark",
    "Bookmark",
    title,
    'data-key="' + key + '" aria-pressed="' + saved + '"',
  );
};
export const actions = (key) =>
  '<div class="action-row">' +
  bookmark(key) +
  iconbtn("copy-link", "Share2", "Copy link") +
  "</div>";
export function lessonLink(l, active = false) {
  const checked = state.done.includes(l.slug);
  return (
    '<a class="lesson-link ' +
    (active ? "active" : "") +
    '" href="' +
    href("lesson/" + l.slug) +
    '" ' +
    (active ? 'aria-current="page"' : "") +
    '><span class="seq ' +
    (checked ? "tick" : "") +
    '">' +
    (checked
      ? i("CircleCheck", 18) + '<span class="sr">Completed</span>'
      : pad(l.no)) +
    "</span><span>" +
    esc(l.title) +
    "</span>" +
    i("ChevronRight", 16) +
    "</a>"
  );
}
export const itemIcon = {
  Chapter: "Library",
  Lesson: "BookOpen",
  Lab: "FlaskConical",
  Project: "FolderCode",
  "Case study": "ChartSpline",
  "Library tutorial": "Braces",
};
export function reading(c) {
  return (
    '<section class="reading panel"><h2>' +
    i("Library", 22) +
    " Further reading</h2>" +
    c.reading
      .map(([name, url]) =>
        ext(url, esc(name) + i("ArrowUpRight", 18), "resource"),
      )
      .join("") +
    "</section>"
  );
}
export function learningCard(item, right = "") {
  return (
    '<div class="learning-card">' +
    link(
      item.key,
      '<span class="badge-icon">' +
        i(itemIcon[item.type], 23) +
        "</span><span><small>" +
        (item.type === "Chapter"
          ? "Chapter " + pad(item.id) + " · Year " + item.year
          : item.type + " · " + esc(chapter(item.id).title)) +
        "</small><b>" +
        esc(item.title) +
        "</b></span>",
    ) +
    right +
    "</div>"
  );
}
export function headerMarkup(route) {
  const root = route.split("/")[0],
    active =
      {
        chapter: "curriculum",
        lesson: "curriculum",
        lab: "labs",
        project: "projects",
        case: "projects",
        "case-studies": "projects",
        tutorial: "projects",
        tutorials: "projects",
        review: "learning",
        guide: "curriculum",
        glossary: "curriculum",
      }[root] ?? root;
  const links = [
    ["", "Home"],
    ["curriculum", "Curriculum"],
    ["labs", "Labs"],
    ["projects", "Projects"],
    ["community", "Community"],
  ];
  const navLinks = links
    .map(
      ([k, l]) =>
        '<a href="' +
        href(k) +
        '"' +
        (active === k ? ' aria-current="page"' : "") +
        ">" +
        l +
        "</a>",
    )
    .join("");
  const dark = !staticPage && document.documentElement.dataset.theme === "dark";
  const shortcut =
    !staticPage && navigator.platform?.includes("Mac") ? "⌘K" : "Ctrl K";
  const mine = link(
    "learning",
    i("Bookmark", 18) +
      "<span>My learning</span>" +
      (due(state).length
        ? '<b class="bubble">' + due(state).length + "</b>"
        : ""),
    "btn study-link " + (active === "learning" ? "selected" : ""),
  );
  const mobileNav =
    '<nav class="mobile-nav frame" id="menu" aria-label="Mobile"' +
    (staticPage ? ">" : " hidden>") +
    navLinks +
    link("learning", "My learning") +
    link("guide", "Study guide") +
    link("glossary", "Glossary") +
    link("case-studies", "Case studies") +
    link("tutorials", "Python tutorials") +
    "</nav>";
  return (
    '<div class="frame topbar">' +
    brand() +
    '<nav class="wide-nav" aria-label="Primary">' +
    navLinks +
    '</nav><div class="tools">' +
    button(
      "search",
      i("Search", 18) + "<span>Search</span> <kbd>" + shortcut + "</kbd>",
      "search-btn",
      'title="Search the course" aria-keyshortcuts="Meta+k Control+k"',
    ) +
    iconbtn(
      "theme",
      dark ? "Sun" : "Moon",
      dark ? "Switch to light mode" : "Switch to dark mode",
      "",
      21,
    ) +
    mine +
    iconbtn(
      "menu",
      "Menu",
      "Open navigation",
      'aria-expanded="false" aria-controls="menu"',
    ) +
    "</div>" +
    (staticPage
      ? '<details class="initial-menu"><summary>Menu</summary>' +
        mobileNav +
        "</details>"
      : "") +
    "</div>" +
    (staticPage ? "" : mobileNav) +
    '<div id="storage-warning" role="status" ' +
    (isTemporary() ? "" : "hidden") +
    ">Progress is temporary in this tab. " +
    link("learning", "Export a backup before leaving.") +
    "</div>"
  );
}
export function footerMarkup() {
  return (
    '<div class="frame footer-main"><div>' +
    brand() +
    "<p>Open education by " +
    ext("https://github.com/dmoliveira", "Diego Marinho") +
    '.</p></div><nav aria-label="Footer">' +
    link("guide", "Study guide") +
    link("glossary", "Glossary") +
    link("case-studies", "Case studies") +
    link("tutorials", "Python tutorials") +
    '<a href="./reader/">Read &amp; print</a>' +
    link("community", "Community") +
    '<a href="./sitemap.xml">Sitemap</a>' +
    ext(repo, "GitHub " + i("ArrowUpRight", 15)) +
    ext(donate, i("Heart", 16) + " Support the project", "support") +
    "</nav></div>"
  );
}
export function shell(route) {
  $("#header").innerHTML = headerMarkup(route);
  $("#footer").innerHTML = footerMarkup();
}
let popup;
export function notify(message) {
  const el = $("#toast");
  el.textContent = message;
  el.classList.add("visible");
  clearTimeout(popup);
  popup = setTimeout(() => el.classList.remove("visible"), 3100);
}
export function persist() {
  if (!save()) $("#storage-warning")?.removeAttribute("hidden");
  const icon = $(".study-link");
  if (!icon) return;
  const n = due(state).length;
  const bubble = $(".bubble", icon);
  if (!n) bubble?.remove();
  else if (bubble) bubble.textContent = n;
  else icon.insertAdjacentHTML("beforeend", '<b class="bubble">' + n + "</b>");
}
export async function copy(text, ok = "Copied") {
  try {
    await navigator.clipboard.writeText(text);
    notify(ok);
  } catch {
    modal(
      "Copy this text",
      '<textarea readonly rows="4">' + esc(text) + "</textarea>",
    );
    $("#dialog textarea").select();
  }
}
export function modal(title, body, kind = "") {
  const dialog = $("#dialog");
  dialog.className = kind;
  dialog.innerHTML =
    '<div class="modal-head"><h2 id="dialog-title">' +
    esc(title) +
    "</h2>" +
    iconbtn("close-dialog", "X", "Close") +
    "</div>" +
    body;
  if (!dialog.open) dialog.showModal();
}
export function download(content, name, type = "text/plain") {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([content], { type }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
