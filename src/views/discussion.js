import { chapters, lessonById, pad, years } from "../data.js";
import { href } from "../urls.js";
import { esc, eyebrow, i, link } from "../ui.js";

// The problem lives in its chapter. The directory and classroom links point to
// the same section even in a browser with no scripts.
export function topicLink(c, label = c.discussion.title) {
  return `<a class="topic-prompt" href="${href("chapter/" + c.id)}#discussion">${esc(label)}${i("ArrowRight", 15)}</a>`;
}

export function topicDirectory() {
  return `<section class="panel peer-directory">
    ${eyebrow("16 pair exercises", "Users")}
    <h2>Questions for a study group</h2>
    <p>Pick a question. Work it out separately, then compare your steps. Take turns explaining what happens when one assumption changes. Studying solo? Write down a prediction before opening each answer.</p>
    <nav aria-label="Discussion questions by year">${years
      .map(
        (name, j) => `<div><h3>Year ${j + 1} · ${esc(name)}</h3>
        <ol>${chapters
          .filter((c) => c.year === j + 1)
          .map((c) => `<li><span>${pad(c.id)}</span>${topicLink(c)}</li>`)
          .join("")}</ol></div>`,
      )
      .join("")}</nav></section>`;
}

export function chapterDiscussion(c) {
  const q = c.discussion;
  const lesson = lessonById.get(q.focus);
  return `<section class="panel peer-problem" id="discussion" aria-labelledby="peer-question" tabindex="-1">
    ${eyebrow("Discuss with a classmate", "Users")}
    <h2 id="peer-question">${esc(q.title)}</h2>
    <p>${esc(q.prompt)}</p>
    <details class="case-answer"><summary>Check the reasoning</summary><p>${esc(q.reasoning)}</p></details>
    <h3>Change one assumption</h3>
    <p>${esc(q.change)}</p>
    <details class="case-answer"><summary>Compare your answer</summary><p>${esc(q.result)}</p></details>
    <div class="inline">
      ${link("lesson/" + lesson.slug, i("BookOpen", 17) + esc(lesson.title), "more")}
      <a class="more" href="./reader/${pad(c.id)}.html#discussion">${i("BookText", 17)} Print questions</a>
    </div>
  </section>`;
}
