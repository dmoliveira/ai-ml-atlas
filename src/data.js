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
export const items = chapters.flatMap((c) =>
  [
    {
      type: "Chapter",
      key: "chapter/" + c.id,
      title: c.title,
      description: c.summary,
    },
    ...c.lessons.map((l) => ({
      type: "Lesson",
      key: "lesson/" + l.slug,
      title: l.title,
      description: c.title,
      more: [l.lead, l.rule, l.why, l.exercise.goal, l.exercise.entry].join(
        " ",
      ),
    })),
    {
      type: "Lab",
      key: "lab/" + c.id,
      title: c.lab.name,
      description: c.lab.question,
      more: c.lab.spatial ? "3D spatial" : "2D",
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
export const byKey = new Map(items.map((item) => [item.key, item]));
export function findItems(query, rows = items) {
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  if (!terms.length) return rows;
  return rows
    .map((item) => {
      const title = item.title.toLowerCase(),
        tags = item.description.toLowerCase();
      const other = [item.type, item.key, "year " + item.year, item.more]
        .join(" ")
        .toLowerCase();
      const scores = terms.map((t) =>
        title.startsWith(t)
          ? 10
          : title.includes(t)
            ? 6
            : tags.includes(t)
              ? 3
              : other.includes(t)
                ? 1
                : 0,
      );
      const exact =
        title === terms.join(" ") || item.key.split("/")[1] === terms.join("-");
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
