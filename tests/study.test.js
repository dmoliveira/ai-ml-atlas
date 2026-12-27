import test from "node:test";
import assert from "node:assert/strict";
import {
  chapters,
  semesters,
  byKey,
  lessons,
  lessonById,
  items,
  findItems,
} from "../src/data.js";
import {
  answer,
  due,
  fresh,
  intervals,
  mergeEdits,
  nextLesson,
  parseRecord,
  toggle,
  validControls,
} from "../src/study.js";
const first = lessons[0].slug;
const day = 86400000;
test("All lessons and lab links resolve in the right year and chapter", () => {
  assert.equal(chapters.length, 16);
  assert.equal(items.length, 170);
  assert.equal(
    findItems("numpy broadcasting")[0].key,
    "tutorial/numpy-broadcasting",
  );
  assert.equal(findItems("kv cache")[0].key, "case/12");
  assert.equal(findItems("Simpson’s paradox")[0].key, "case/1");
  assert.equal(byKey.size, items.length);
  for (const c of chapters) {
    assert.equal(c.year, Math.ceil(c.id / 4));
    assert.equal(lessonById.get(c.lab.concept).chapter, c.id);
    c.lessons.forEach((l) => assert.equal(lessons[l.idx].slug, l.slug));
  }
  assert.equal(findItems("attENtion")[0].key, "lesson/attention");
  assert.equal(findItems("how sharply")[0].key, "lesson/attention");
  assert.equal(findItems("grouped convolution")[0].key, "lesson/convolution");
  assert.equal(findItems("fit a noise predictor")[0].key, "lesson/reverse-noise");
  assert.equal(findItems("FAISS")[0].id, 13);
  assert.equal(findItems("gradient DESCENT 3D")[0].key, "lab/2");
  assert.equal(findItems("no-such-library").length, 0);
});
test("Continue follows the learner’s chosen starting point, wraps and handles graduation", () => {
  const s = fresh();
  assert.equal(nextLesson(s), first);
  s.recent = [lessons[52].slug, first];
  assert.equal(nextLesson(s), s.recent[0]);
  s.done = [s.recent[0], lessons[53].slug];
  assert.equal(nextLesson(s), lessons[54].slug);
  s.recent = [lessons.at(-1).slug];
  s.done.push(...s.recent);
  assert.equal(nextLesson(s), first);
  s.done = lessons.map((l) => l.slug);
  assert.equal(nextLesson(s), s.recent[0]);
});
test("One score per exercise, future due dates survive early correct answers", () => {
  const s = fresh(),
    now = 1000;
  answer(s, first, "quiz", false, 0, now);
  assert.deepEqual(s.solved, []);
  answer(s, first, "quiz", true, 0, now);
  answer(s, first, "quiz", true, 0, now);
  assert.deepEqual(s.solved, [first + ":quiz"]);
  assert.deepEqual(s.reviews, {});
  answer(s, first, "number", true, 0, now);
  answer(s, first, "number", true, 1, now + 1);
  assert.deepEqual(s.solved, [first + ":quiz", first + ":number"]);
  assert.deepEqual(s.reviews[first], { stage: 1, due: now + day, variant: 2 });
  assert.deepEqual(due(s, now + day - 1), []);
  assert.deepEqual(due(s, now + day), [first]);
  answer(s, first, "number", true, 2, now + day);
  assert.deepEqual(s.reviews[first], {
    stage: 2,
    due: now + 4 * day,
    variant: 3,
  });
  answer(s, first, "number", false, 3, now + day + 10);
  assert.deepEqual(s.reviews[first], {
    stage: 0,
    due: now + day + 10,
    variant: 0,
  });
  assert.deepEqual(due(s, now + day + 10), [first]);
  answer(s, first, "number", true, 0, now + day + 10);
  assert.equal(s.reviews[first].stage, 1);
});
test("A long review streak caps the interval and due problems sort oldest first", () => {
  const s = fresh();
  let now = 5000;
  for (let n = 0; n < 20; n++) {
    answer(s, first, "number", true, n % 4, now);
    const r = s.reviews[first];
    assert.equal(r.stage, Math.min(n + 1, intervals.length));
    assert.equal(r.due - now, intervals[r.stage - 1] * day);
    now = r.due;
  }
  answer(s, lessons[1].slug, "number", false, 0, now - 100);
  assert.deepEqual(due(s, now), [lessons[1].slug, first]);
});
test("Export and restore preserve notes, bookmarks, reviews, milestones and runs", () => {
  const s = fresh();
  assert.ok(toggle(s.saved, "lesson/" + first));
  assert.ok(!toggle(s.saved, "lesson/" + first));
  s.saved = items.map((item) => item.key);
  s.recent = [first];
  s.done = [first];
  s.coding = [first];
  s.capstones = [1, 8];
  s.cases = [1, 16];
  s.tutorials = ["numpy-broadcasting"];
  s.notes[first] = "User text </textarea> λ & π";
  s.milestones = ["1:0", "16:2"];
  answer(s, first, "number", true, 3, 1234);
  answer(s, first, "step1", true);
  answer(s, first, "step1", true);
  assert.equal(s.solved.filter((id) => id.endsWith(":step1")).length, 1);
  answer(s, first, "workshop", true);
  assert.ok(s.solved.includes(first + ":workshop"));
  for (const c of chapters) {
    s.runs[c.id] = c.lab.shots.map(([values], ts) => ({ values, ts }));
    assert.ok(!validControls(c.id, []));
  }
  assert.deepEqual(parseRecord(JSON.stringify(s)), s);
  const extended = { ...s, arbitrary: true, done: [first, first] };
  assert.deepEqual(parseRecord(JSON.stringify(extended)), s);
});
test("Invalid versions, study IDs, timestamps, controls and unsafe field names fail closed", () => {
  for (const fields of [
    { version: 3 },
    { solved: [first + ":step4"] },
    { coding: ["unknown"] },
    { cases: ["1"] },
    { tutorials: ["unknown"] },
    { tutorials: [1] },
    { cases: [0] },
    { cases: [17] },
    { capstones: ["1"] },
    { capstones: [9] },
    { capstones: [0] },
    { done: ["alien"] },
    { saved: ["javascript:alert(1)"] },
    { solved: [first + ":no"] },
    { diagnosed: ["unknown-topic"] },
    { notes: { [first]: "x".repeat(4001) } },
    { notes: { constructor: "unsafe" } },
    { notes: { ["__proto__"]: { x: 1 } } },
    { runs: { 17: [] } },
    { runs: { 2: [{ ts: 0, values: [0.17, 5] }] } },
    { runs: { 6: [{ ts: 0, values: [2, 3, 4] }] } },
    { runs: { 2: [{ ts: -1, values: [0.35, 4] }] } },
    { runs: { 1: Array(9).fill({ ts: 0, values: [15, 8] }) } },
    { milestones: ["1:3"] },
    { reviews: { [first]: { stage: 1, due: 20, variant: 4 } } },
    { reviews: { [first]: { stage: 10, due: 20, variant: 0 } } },
    { recent: [null] },
    { saved: null },
  ])
    assert.throws(() => parseRecord(JSON.stringify({ ...fresh(), ...fields })));
  assert.equal({}.x, undefined);
  assert.throws(() => parseRecord("{"));
});

test("Earlier study backups gain empty activity records without losing progress", () => {
  const record = fresh();
  record.done.push(first);
  const { coding, capstones, diagnosed, cases, tutorials, ...legacy } = record;
  assert.deepEqual(parseRecord(JSON.stringify(legacy)), record);
});

test("Each challenge closes a pair of chapters and has unique evidence and peer review prompts", () => {
  assert.deepEqual(
    semesters.map((s) => s.id),
    [1, 2, 3, 4, 5, 6, 7, 8],
  );
  for (const s of semesters) {
    const pair = chapters.filter((c) => c.semester === s.id);
    assert.equal(pair.length, 2);
    assert.ok(pair.every((c) => c.year === s.year));
  }
  for (const key of [
    "title",
    "question",
    "prepare",
    "experiment",
    "evidence",
    "peer",
    "extend",
  ]) {
    assert.equal(new Set(semesters.map((s) => s[key])).size, semesters.length);
  }
});

test("A stale tab applies only its own edits after another tab updates a study record", () => {
  const base = fresh(),
    other = lessons[1].slug;
  base.done = [first];
  base.saved = ["lab/2"];
  base.notes[first] = "original";
  base.runs[2] = [{ ts: 1, values: [0.35, 6] }];
  const local = structuredClone(base),
    latest = structuredClone(base);
  latest.done = [];
  latest.saved.push("project/7");
  latest.notes[other] = "new note";
  latest.coding.push(other);
  latest.runs[2].unshift({ ts: 2, values: [0.5, 1] });
  latest.recent = [other];
  local.recent = [first];
  local.saved = [];
  local.capstones.push(8);
  delete local.notes[first];
  local.runs[2] = [{ ts: 3, values: [0.6, 5] }];
  answer(local, first, "number", true, 1, 1);
  const result = mergeEdits(base, local, latest);
  assert.deepEqual(result.saved, ["project/7"]);
  assert.deepEqual(result.coding, [other]);
  assert.deepEqual(result.capstones, [8]);
  assert.deepEqual(result.done, []);
  assert.deepEqual(result.recent, [first, other]);
  assert.deepEqual(result.notes, { [other]: "new note" });
  assert.deepEqual(result.reviews, local.reviews);
  assert.deepEqual(
    result.runs[2].map((r) => r.ts),
    [3, 2],
  );
  assert.deepEqual(parseRecord(JSON.stringify(result)), result);
  assert.deepEqual(mergeEdits(base, base, fresh()), fresh());
});
test("Two labs keep a bounded history with one entry for a repeated setting", () => {
  const base = fresh(),
    local = fresh(),
    latest = fresh();
  latest.runs[2] = Array.from({ length: 8 }, (_, i) => ({
    ts: 10 - i,
    values: [0.2, i],
  }));
  local.runs[2] = [
    { ts: 22, values: [0.2, 3] },
    { ts: 21, values: [0.5, 2] },
  ];
  const result = mergeEdits(base, local, latest);
  assert.deepEqual(
    result.runs[2].map((r) => r.ts),
    [22, 21, 10, 9, 8, 6, 5, 4],
  );
  assert.deepEqual(parseRecord(JSON.stringify(result)), result);
});

test("A diagnosis survives an unrelated edit in another tab and a backup", () => {
  const earlier = fresh(),
    a = fresh(),
    b = fresh();
  a.diagnosed.push(first);
  a.cases.push(8);
  b.tutorials.push("numpy-broadcasting");
  b.notes[first] = "Keep the evaluation independent.";
  const next = mergeEdits(earlier, a, b);
  assert.deepEqual(next.diagnosed, [first]);
  assert.deepEqual(next.cases, [8]);
  assert.deepEqual(next.tutorials, ["numpy-broadcasting"]);
  assert.equal(next.notes[first], b.notes[first]);
  assert.deepEqual(parseRecord(JSON.stringify(next)), next);
});
test("Short acronyms match terms and aliases without unrelated word fragments", () => {
  for (const [q, slug] of [
    ["RAG", "rag"],
    ["LLM", "language-loss"],
    ["KNN", "neighbors"],
    ["BPE", "tokenization"],
    ["A*", "a-star"],
    ["PCA", "principal-components"],
    ["MLP", "neuron"],
    ["MLOps", "release"],
    ["Q-learning", "q-learning"],
    ["q learning", "q-learning"],
  ]) {
    assert.equal(findItems(q)[0].key, "lesson/" + slug, q);
  }
  assert.equal(findItems("RAG").length, 1);
  assert.equal(findItems("LLM").length, 1);
  assert(
    findItems("Bayes' rule").some(
      (item) => item.key === "lesson/conditional-probability",
    ),
  );
});
test("All 96 concepts have unique definitions and questions with a valid follow-up", () => {
  for (const property of ["term", "definition", "claim", "explanation"]) {
    assert.equal(
      new Set(lessons.map((l) => l.concept[property])).size,
      lessons.length,
    );
  }
  for (const l of lessons) {
    const t = l.concept;
    assert(t.definition.length <= 165 && t.definition.length > 70, t.term);
    assert.equal(new Set(t.repairs).size, 2);
    assert(lessonById.has(t.related) && t.related !== l.slug);
    assert(
      findItems(t.term).some((row) => row.key === "lesson/" + l.slug),
      t.term,
    );
  }
});
