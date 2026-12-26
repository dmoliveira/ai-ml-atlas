import { withSession } from "../src/sessions.js";
import {
  experimentIntro,
  observations,
  transferProblem,
} from "../src/views/session.js";
import { href } from "../src/urls.js";
import { lessonTutorials, tutorialsMarkup } from "../src/views/tutorials.js";
import { tutorialMarkup } from "../src/views/tutorial.js";
import { casesMarkup, caseMarkup } from "../src/views/cases.js";
// Unenhanced versions of the interactive workspaces. Build from the same models,
// worked steps, exercises and transcripts as the live views. No browser at build time.
import { byKey, chapter, lessonById, lessons, pad } from "../src/data.js";
import {
  link,
  esc,
  crumb,
  pageHead,
  eyebrow,
  learningCard,
  file,
} from "../src/ui.js";
import {
  homeMarkup,
  chapterMarkup,
  browseMarkup,
  guideMarkup,
  communityMarkup,
} from "../src/views/browse.js";
import { diagnosis, glossaryMarkup } from "../src/views/concepts.js";
import { projectMarkup } from "../src/views/studio.js";
import { chapterNav, explanation } from "../src/views/lesson.js";
import { walkthrough, calculationSteps } from "../src/views/lab.js";
import { targets } from "../src/labs/targets.js";
import { simulate, fmt } from "../src/labs/models.js";

const code = (text) =>
  `<pre tabindex="0"><code>${esc(text.trimEnd())}</code></pre>`;
const related = (key) => learningCard(byKey.get(key));

function lessonText(l) {
  const c = chapter(l.chapter),
    t = l.exercise,
    next = lessons[l.idx + 1];
  const [prompt, answer, why] = l.drills[0];
  return `<div class="frame inner">
    ${crumb(["curriculum", "Curriculum"], ["chapter/" + c.id, c.title], [null, "Lesson " + l.no])}
    <div class="lesson-layout"><aside class="chapter-side">
      ${link("chapter/" + c.id, "Chapter lessons", "btn outline")}${chapterNav(l)}
    </aside>
    <article class="lesson initial" data-lesson="${esc(l.slug)}">
    <div class="topline">${eyebrow("Lesson " + pad(l.no) + " of 06 · Year " + c.year)}</div>
    <h1>${esc(l.title)}</h1>
    <nav class="jumps" aria-label="In this lesson">
      ${["Read", "Code", "Practice"].map((label) => `<a href="${href("lesson/" + l.slug)}#${label.toLowerCase()}">${label}</a>`).join("")}
      <a href="./reader/${pad(c.id)}.html#${l.slug}">Print</a>
    </nav>
    <section id="read">
      <div class="listen"><audio controls preload="none" aria-label="Listen to the introduction" src="./audio/${l.slug}.mp3"></audio></div>
      ${explanation(l)}
    </section>
    <section id="code" class="lesson-section">
      <h2>Try it in Python</h2>
      ${code(l.code)}<p>${esc(l.tryIt)}</p>
      ${
        l.session
          ? `<section id="experiment" class="study-program">
        ${experimentIntro(l.session.experiment)}
        ${code(l.session.experiment.code)}
        ${observations(l.session.experiment)}
        <p>${esc(l.session.experiment.change)}</p>
        </section>`
          : ""
      }
      <h3>Coding exercise</h3><p>${esc(t.goal)}</p>${code(t.starter)}
      <details><summary>See the test cases and a hint</summary>
      ${code(t.cases.map((x) => x.call + " → " + x.display).join("\n"))}<p>${esc(t.hint)}</p></details>
      <noscript><p>Use the notebook or enable JavaScript to run Python in this page.</p></noscript>
      ${file("./notebooks/practice/" + pad(c.id) + ".ipynb", "Practice notebook")}
    </section>
    <section id="practice" class="lesson-section">
      <h2>Check your understanding</h2><p>${esc(l.question)}</p>
      <details><summary>Check your reasoning</summary><p>${esc(l.choices[0])}. ${esc(l.reason)}</p></details>
      <h3>Numerical practice</h3><p>${esc(prompt)}</p>
      <details><summary>Show solution</summary><p>${esc(why)} Answer = ${esc(answer)}.</p></details>
    ${diagnosis(l)}
    </section>
    ${transferProblem(l)}
    <section class="related panel"><h2>Keep exploring</h2>
      ${l.no !== 6 ? related("lesson/" + next.slug) : ""}
      ${related("lab/" + c.id)}${related("project/" + c.id)}${related("case/" + c.id)}
      ${lessonTutorials(l.slug)}
      <a class="more" href="./reader/${pad(c.id)}.html#${l.slug}">Print chapter and check all answers</a>
    </section>
    </article></div></div>`;
}

function labText(c) {
  const { lab, id } = c,
    task = targets[id - 1];
  const values = lab.controls.map((control) => control[4]);
  const settings = lab.controls
    .map(
      ([name, min, , , value, labels]) =>
        name + " = " + (labels?.[value - min] ?? fmt(value)),
    )
    .join(" · ");
  return `<div class="frame lab-page initial">
    ${crumb(["labs", "Labs"], ["chapter/" + id, c.title], [null, "Lab " + pad(id)])}
    ${pageHead(eyebrow((lab.spatial ? "3D" : "2D") + " experiment · Year " + c.year), lab.name, lab.question)}
    <div class="lab-details"><div class="stack">
      ${walkthrough(c)}
      <section class="panel"><h2>How to read the lab</h2><p>${esc(lab.model)}</p></section>
      <noscript><p>Enable JavaScript to change the simulation settings and export measurements.</p></noscript>
    </div><div class="stack">
      <section class="panel"><h2>Lab challenge</h2><p>${esc(task.goal)}</p>
      <details><summary>Hint and follow-up</summary><p>${esc(task.hint)}</p><p>${esc(task.reflect)}</p></details></section>
      <section class="panel"><h2>Show the math</h2><p>${esc(settings)}. Displayed values are rounded.</p>
      <ol class="calculation-steps">${calculationSteps(id, simulate(id, values), values)}</ol></section>
    </div></div>
    <div class="pair panel">${related("lesson/" + lab.concept)}${related("project/" + id)}</div></div>`;
}

export async function content(key) {
  const [kind, id] = key.split("/");
  switch (kind) {
    case "":
      return homeMarkup();
    case "curriculum":
    case "labs":
    case "projects":
      return browseMarkup(kind);
    case "guide":
      return guideMarkup();
    case "tutorials":
      return tutorialsMarkup();
    case "tutorial":
      return tutorialMarkup(id);
    case "case-studies":
      return casesMarkup();
    case "case":
      return caseMarkup(chapter(id));
    case "glossary":
      return glossaryMarkup();
    case "community":
      return communityMarkup();
    case "chapter":
      return chapterMarkup(chapter(id));
    case "project":
      return projectMarkup(chapter(id));
    case "lesson":
      return lessonText(await withSession(lessonById.get(id)));
    case "lab":
      return labText(chapter(id));
    case "learning":
    case "review":
      return `<section class="frame empty"><h1>${kind === "review" ? "Review practice" : "My learning"}</h1>
        <p>Enable JavaScript to use the private study record saved in this browser.</p>
        ${link("curriculum", "Browse all lessons", "btn primary")}</section>`;
    default:
      throw Error("Missing template " + key);
  }
}
