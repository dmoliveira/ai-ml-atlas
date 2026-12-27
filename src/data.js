import catalog from "./data/tutorial-index.json" with { type: "json" };
import units from "./data/course.json" with { type: "json" };
import { labs } from "./labs/catalog.js";
export const repo = "https://github.com/dmoliveira/ai-ml-atlas";
export const site = "https://dmoliveira.github.io/ai-ml-atlas/";
export const donate = "https://buy.stripe.com/8x200i8bSgVe3Vl3g8bfO00";
export const pad = (n) => String(n).padStart(2, "0");
export const years = [
  "Foundations",
  "Machine learning",
  "Deep learning",
  "Advanced AI",
];
export const chapters = units.map((u) => ({
  ...u,
  lab: labs[u.id - 1],
  lessons: u.lessons.map((l, n) => ({
    ...l,
    no: n + 1,
    chapter: u.id,
    idx: (u.id - 1) * 6 + n,
  })),
}));
export const semesters = chapters
  .filter((c) => c.capstone)
  .map((c) => ({
    id: c.semester,
    year: c.year,
    ...c.capstone,
  }));
export const lessons = chapters.flatMap((c) => c.lessons);
export const lessonById = new Map(lessons.map((l) => [l.slug, l]));
export const chapter = (id) => chapters[+id - 1];
export const tutorials = catalog.map((t) => ({
  ...t,
  key: "tutorial/" + t.slug,
}));
export const tutorialById = new Map(tutorials.map((t) => [t.slug, t]));
export const items = chapters.flatMap((c) =>
  [
    {
      type: "Chapter",
      key: "chapter/" + c.id,
      title: c.title,
      description: c.summary,
      more: [c.discussion.goal, c.discussion.title, c.discussion.prompt].join(
        " ",
      ),
    },
    ...c.lessons.map((l) => ({
      type: "Lesson",
      key: "lesson/" + l.slug,
      title: l.title,
      description: c.title + " · " + l.concept.term,
      aliases: l.concept.aliases,
      more: [
        l.concept.aliases,
        l.concept.definition,
        l.lead,
        l.rule,
        l.why,
        l.exercise.goal,
        l.exercise.entry,
        l.activity,
        l.workshop,
      ].join(" "),
    })),
    {
      type: "Lab",
      key: "lab/" + c.id,
      title: c.lab.name,
      description: c.lab.question,
      more: (c.lab.spatial ? "3D spatial " : "2D ") + c.preview.experiment,
    },
    {
      type: "Case study",
      key: "case/" + c.id,
      title: c.caseStudy.title,
      description: c.caseStudy.topic,
      more: [
        "Python",
        c.caseStudy.slug,
        c.caseStudy.summary,
        c.caseStudy.question,
      ].join(" "),
    },
    {
      type: "Project",
      key: "project/" + c.id,
      title: c.project,
      description: c.libraries.join(" · "),
      more: c.brief,
    },
  ].map((a) => ({ ...a, year: c.year, id: c.id })),
);
for (const t of tutorials) {
  items.push({
    type: "Library tutorial",
    key: t.key,
    id: t.chapter,
    year: chapter(t.chapter).year,
    title: t.title,
    description: t.library + " · Python notebook",
    more: [t.slug, t.summary, t.alt].join(" "),
  });
}
export const byKey = new Map(items.map((item) => [item.key, item]));
export function normalize(text) {
  return text
    .toLowerCase()
    .replace(/['’]/gu, "")
    .replace(/[^\p{L}\p{N}*+]+/gu, " ")
    .trim();
}
// Short abbreviations must stand alone. "RAG" should not match "average".
export function matchesWord(text, word) {
  return word.length <= 3
    ? (" " + text + " ").includes(" " + word + " ")
    : text.includes(word);
}
export function findItems(query, rows = items) {
  const terms = normalize(query).trim().split(/\s+/).filter(Boolean);
  if (!terms.length) return rows;
  return rows
    .map((item) => {
      const title = normalize(item.title),
        tags = normalize(item.description);
      const other = normalize(
        [item.type, item.key, "year " + item.year, item.more].join(" "),
      );
      const scores = terms.map((t) =>
        title.startsWith(t) && matchesWord(title, t)
          ? 10
          : matchesWord(title, t)
            ? 6
            : matchesWord(tags, t)
              ? 3
              : matchesWord(other, t)
                ? 1
                : 0,
      );
      const exact =
        title === terms.join(" ") ||
        item.key.split("/")[1] === terms.join("-") ||
        (terms.length === 1 &&
          terms[0].length <= 5 &&
          normalize(item.aliases || "")
            .split(" ")
            .includes(terms[0]));
      return {
        item,
        score: scores.includes(0)
          ? 0
          : scores.reduce((s, n) => s + n, exact ? 12 : 0),
      };
    })
    .filter((v) => v.score)
    .sort((a, b) => b.score - a.score)
    .map((v) => v.item);
}
