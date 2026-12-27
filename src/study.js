import {
  byKey,
  lessonById,
  tutorialById,
  chapter,
  chapters,
  lessons,
  semesters,
} from "./data.js";
export const key = "aiml-atlas-study-v1";
const validLesson = (s) => typeof s === "string" && lessonById.has(s);
const validId = (id) => chapters.some((c) => String(c.id) === id);
const isObj = (o) => o !== null && typeof o === "object" && !Array.isArray(o);
const finiteTime = (x) =>
  Number.isSafeInteger(x) && x >= 0 && x <= 8640000000000000;
export const intervals = [1, 3, 7, 14, 30, 60, 120, 240, 365];
export function fresh() {
  return {
    version: 1,
    done: [],
    saved: [],
    solved: [],
    coding: [],
    diagnosed: [],
    cases: [],
    tutorials: [],
    capstones: [],
    recent: [],
    notes: {},
    reviews: {},
    milestones: [],
    runs: {},
  };
}
function demand(value) {
  if (!value)
    throw new Error("This file is not a valid AI/ML Atlas v1 study backup.");
}
export function validControls(id, values) {
  const controls = chapter(id)?.lab.controls;
  return (
    !!controls &&
    Array.isArray(values) &&
    values.length === controls.length &&
    controls.every(([, lo, hi, step], i) => {
      const n = values[i],
        fraction = (n - lo) / step;
      return (
        Number.isFinite(n) &&
        n >= lo &&
        n <= hi &&
        Math.abs(fraction - Math.round(fraction)) < 0.0001
      );
    })
  );
}
// Whitelist fields and course identifiers before any imported text reaches the UI.
export function parseRecord(input) {
  const obj = JSON.parse(input);
  demand(isObj(obj) && obj.version === 1);
  const out = fresh();
  const valid = {
    done: validLesson,
    saved: (s) => byKey.has(s),
    solved: (s) =>
      typeof s === "string" &&
      /^[a-z0-9-]+:(quiz|number|step[1-3]|workshop)$/.test(s) &&
      validLesson(s.split(":")[0]),
    recent: validLesson,
    milestones: (s) =>
      typeof s === "string" &&
      /^\d+:[0-2]$/.test(s) &&
      validId(s.split(":")[0]),
  };
  for (const [k, allowed] of Object.entries(valid)) {
    demand(Array.isArray(obj[k]) && obj[k].every(allowed));
    out[k] = [...new Set(obj[k])];
  }
  // These activities were added after the first v1 records.
  for (const [field, allowed] of Object.entries({
    coding: validLesson,
    diagnosed: validLesson,
    tutorials: (s) => typeof s === "string" && tutorialById.has(s),
    cases: (n) => chapters.some((c) => c.id === n),
    capstones: (n) => semesters.some((s) => s.id === n),
  })) {
    if (!Object.hasOwn(obj, field)) continue;
    demand(Array.isArray(obj[field]) && obj[field].every(allowed));
    out[field] = [...new Set(obj[field])];
  }
  out.recent = out.recent.slice(0, 8);
  for (const k of ["notes", "reviews", "runs"]) demand(isObj(obj[k]));
  for (const [s, n] of Object.entries(obj.notes)) {
    demand(validLesson(s) && typeof n === "string" && n.length <= 4000);
    if (n.trim()) out.notes[s] = n;
  }
  for (const [s, r] of Object.entries(obj.reviews)) {
    demand(
      validLesson(s) &&
        isObj(r) &&
        finiteTime(r.due) &&
        Number.isInteger(r.stage) &&
        r.stage >= 0 &&
        r.stage <= intervals.length &&
        Number.isInteger(r.variant) &&
        r.variant >= 0 &&
        r.variant < 4,
    );
    out.reviews[s] = { due: r.due, stage: r.stage, variant: r.variant };
  }
  for (const [id, runs] of Object.entries(obj.runs)) {
    demand(validId(id) && Array.isArray(runs) && runs.length <= 8);
    out.runs[id] = runs.map((run) => {
      demand(isObj(run) && finiteTime(run.ts) && validControls(id, run.values));
      return { ts: run.ts, values: run.values };
    });
  }
  return out;
}
// Prefer the lesson just opened. If it is done, move forward from that point.
export function nextLesson(state) {
  const start = lessonById.get(state.recent[0])?.idx ?? 0;
  for (let n = 0; n < lessons.length; n++) {
    const l = lessons[(start + n) % lessons.length];
    if (!state.done.includes(l.slug)) return l.slug;
  }
  return state.recent[0] ?? lessons[0].slug;
}
export function due(state, now = Date.now()) {
  return Object.entries(state.reviews)
    .filter(([, r]) => r.due <= now)
    .sort((a, b) => a[1].due - b[1].due)
    .map(([slug]) => slug);
}
export function answer(state, slug, kind, correct, idx = 0, now = Date.now()) {
  const id = slug + ":" + kind;
  if (correct && !state.solved.includes(id)) state.solved.push(id);
  if (kind !== "number") return;
  const prev = state.reviews[slug];
  if (correct && prev?.due > now) {
    prev.variant = (idx + 1) % 4;
    return;
  }
  const stage = correct
    ? Math.min((prev?.stage || 0) + 1, intervals.length)
    : 0;
  const days = stage ? intervals[stage - 1] : 0;
  state.reviews[slug] = {
    due: now + days * 86400000,
    stage,
    variant: (idx + 1) % 4,
  };
}
export function toggle(arr, id) {
  const index = arr.indexOf(id);
  if (index === -1) arr.push(id);
  else arr.splice(index, 1);
  return index === -1;
}
// A student can edit a lab and a lesson in different tabs. Apply just the
// changes since this tab last read the record, preserving unrelated edits,
// deletions and backups restored in another tab.
export function mergeEdits(before, local, latest) {
  const merged = { ...latest };
  for (const field of [
    "saved",
    "done",
    "coding",
    "diagnosed",
    "cases",
    "tutorials",
    "solved",
    "capstones",
    "milestones",
  ]) {
    const original = new Set(before[field]),
      now = new Set(local[field]);
    const kept = latest[field].filter((x) => !original.has(x) || now.has(x));
    const added = local[field].filter((x) => !original.has(x));
    merged[field] = [...new Set([...kept, ...added])];
  }
  if (local.recent[0] && local.recent[0] !== before.recent[0])
    merged.recent = [...new Set([local.recent[0], ...latest.recent])].slice(
      0,
      8,
    );
  // A note or review is one edit. A later edit of the same entry wins.
  for (const field of ["notes", "reviews"]) {
    const base = before[field],
      edit = local[field];
    merged[field] = { ...latest[field] };
    for (const id of new Set([...Object.keys(base), ...Object.keys(edit)])) {
      if (JSON.stringify(base[id]) === JSON.stringify(edit[id])) continue;
      if (Object.hasOwn(edit, id)) merged[field][id] = edit[id];
      else delete merged[field][id];
    }
  }
  merged.runs = { ...latest.runs };
  for (const id of new Set([
    ...Object.keys(before.runs),
    ...Object.keys(local.runs),
  ])) {
    const was = before.runs[id] || [],
      now = local.runs[id] || [];
    if (JSON.stringify(was) === JSON.stringify(now)) continue;
    const same = (a, b) => a.ts === b.ts && a.values.join() === b.values.join();
    const added = now.filter((r) => !was.some((p) => same(p, r)));
    const removed = was.filter((r) => !now.some((p) => same(p, r)));
    const kept = (latest.runs[id] || []).filter(
      (r) =>
        !removed.some((p) => same(r, p)) &&
        !added.some((n) => n.values.join() === r.values.join()),
    );
    merged.runs[id] = [...added, ...kept]
      .sort((a, b) => b.ts - a.ts)
      .slice(0, 8);
  }
  return merged;
}

export let state = fresh();
let unavailable = false,
  snapshot = null;
const read = (raw) => (raw === null ? fresh() : parseRecord(raw));

export function refresh() {
  if (unavailable || typeof window === "undefined") return false;
  try {
    const latest = window.localStorage.getItem(key);
    if (latest === snapshot) return false;
    state = read(latest);
    snapshot = latest;
    return true;
  } catch {
    unavailable = true;
    return false;
  }
}
refresh();
export const isTemporary = () => unavailable;
export function save(replace = false) {
  if (unavailable) return false;
  try {
    const storage = globalThis.localStorage;
    if (!replace) {
      const latest = storage.getItem(key);
      if (latest !== snapshot)
        state = mergeEdits(read(snapshot), state, read(latest));
    }
    const text = JSON.stringify(state);
    if (replace || text !== snapshot) storage.setItem(key, text);
    snapshot = text;
    return true;
  } catch {
    unavailable = true;
    return false;
  }
}
export function restore(next) {
  state = parseRecord(JSON.stringify(next));
  unavailable = false;
  return save(true);
}
