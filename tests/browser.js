import { withSession } from "../src/sessions.js";
import { href, routeOf } from "../src/urls.js";
// Run after npm run build. ATLAS_URL can point the same tests at the Pages site.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { chromium, firefox, webkit } from "playwright";
import { preview } from "vite";
import { chapters, lessons, byKey, tutorials } from "../src/data.js";
import { key } from "../src/study.js";
import { labs } from "../src/labs/catalog.js";

const engine = process.env.BROWSER || "chromium";
const browser = await { chromium, firefox, webkit }[engine].launch();
const server = process.env.ATLAS_URL
  ? null
  : await preview({
      base: "/ai-ml-atlas/",
      preview: { host: "127.0.0.1", port: 4587 },
    });
const base = process.env.ATLAS_URL || server.resolvedUrls.local[0];
const errors = [];
try {
  const context = await browser.newContext({
    viewport: { width: 1360, height: 930 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  console.log("Testing", base, "in", engine, browser.version());
  page.setDefaultTimeout(45000);
  page.on("pageerror", (err) => errors.push(page.url() + " " + err.stack));
  page.on("response", (res) => {
    if (res.status() >= 400) errors.push(res.status() + " " + res.url());
  });
  const $ = (s) => page.locator(s);
  const click = (s) => $(s).click();
  const act = (a) => click('[data-act="' + a + '"]');
  const record = () =>
    page.evaluate((k) => JSON.parse(localStorage.getItem(k)), key);
  const entered = async (selector) => $(selector).waitFor({ state: "visible" });
  async function checkWidth(tag) {
    const diff = await page.evaluate(
      () => document.documentElement.scrollWidth - innerWidth,
    );
    assert.ok(diff <= 1, tag + " overflowed by " + diff + "px");
  }
  async function visit(path, heading = byKey.get(path)?.title) {
    const target =
      path === "unknown" ? base + "#/unknown" : new URL(href(path), base).href;
    await page.goto(target, { waitUntil: "domcontentloaded" });
    await page.locator("html[data-ready]").waitFor({ state: "attached" });
    const title = $("#main h1");
    await title.waitFor();
    if (heading) {
      const actual = await title.innerText();
      assert.equal(actual.replace(/\s+/g, " ").trim(), heading, path);
    }
    await checkWidth(path);
  }
  async function getFile(trigger, name) {
    const [file] = await Promise.all([
      page.waitForEvent("download"),
      trigger(),
    ]);
    assert.match(file.suggestedFilename(), name);
    return readFile(await file.path());
  }
  await visit("", "AI & Machine Learning");
  assert.equal(await $(".chapter-card").count(), 4);
  assert.ok(
    await $(".hero img").evaluate(async (el) => {
      await el.decode();
      return el.naturalWidth >= 1700;
    }),
  );
  assert.equal(
    await page.evaluate(() =>
      performance
        .getEntriesByType("resource")
        .some((x) => /runtime\/|\.mp4|\.mp3/.test(x.name)),
    ),
    false,
  );
  await click('[data-year="4"]');
  await click('[data-key="chapter/13"]');
  await page.reload();
  assert.ok((await record()).saved.includes("chapter/13"));
  await act("theme");
  await page.reload();
  assert.equal(await $("html").getAttribute("data-theme"), "dark");
  await act("theme");
  await click('.wide-nav a[href="./curriculum/"]');
  await entered("#filter-query");
  assert.equal(await $(".lesson-link").count(), 96);
  await click('[data-year="2"]');
  assert.equal(await $(".lesson-link").count(), 24);
  await $("#filter-query").fill("xgboost");
  await entered('.unit-head a[href="./chapters/trees-and-gradient-boosting/"]');
  assert.ok((await $(".unit-row").count()) < 4);
  await page.keyboard.press("Control+k");
  await $("#course-query").fill("attention");
  await page.keyboard.press("ArrowDown");
  assert.equal(
    await page.evaluate(() => document.activeElement.getAttribute("href")),
    "./lessons/attention/",
  );
  await page.keyboard.press("Enter");
  await entered("#python");
  assert.equal(await $("#dialog").evaluate((el) => el.open), false);
  await visit("projects", "Projects");
  await $("#filter-kind").selectOption("PyTorch");
  assert.equal(
    await $(".project-card").count(),
    chapters.filter((c) => c.libraries.includes("PyTorch")).length,
  );
  await visit("labs", "Interactive labs");
  await $("#filter-kind").selectOption("3D");
  assert.equal(
    await $(".lab-card").count(),
    labs.filter((l) => l.spatial).length,
  );
  console.log("Navigation, filters, search, theme and bookmarks passed");

  await visit("lesson/first-model");
  assert.match(await $("#audio-time").textContent(), /^0:00 \/ \d+:\d\d$/);
  assert.equal(await $("#voice").getAttribute("preload"), "none");
  assert.equal(await $("#voice").evaluate((el) => el.readyState), 0);
  await $("#seek").evaluate((el) => {
    el.value = "200";
    el.dispatchEvent(new Event("input"));
  });
  await click("#speech-toggle");
  await page.waitForFunction(() => {
    const el = document.querySelector("audio");
    return !el.paused && el.currentTime > el.duration * 0.19;
  });
  await $("#speed").selectOption("1.5");
  assert.equal(await $("audio").evaluate((el) => el.playbackRate), 1.5);
  await click("#speech-toggle");
  assert.ok(await $("audio").evaluate((el) => el.paused));
  await act("bookmark");
  const expanded = await Promise.all(lessons.map(withSession));
  await click('.jumps [data-to="walkthrough"]');
  assert.match(page.url(), /#walkthrough$/);
  assert.equal(
    await $("#walkthrough").textContent(),
    expanded[0].session.example.title,
  );
  await click('[data-to="code"]');
  async function run(source) {
    if (source !== undefined) await $("#python").fill(source);
    await click("#run-code");
    await $("#run-code:not(.stopping)").waitFor({ timeout: 106000 });
    return $("#output").textContent();
  }
  assert.match(await run(), /Prediction: 8\.0\s+Absolute error: 3\.0/);
  assert.match(await run("print(6 * 7)"), /^42$/);
  assert.match(await run("print(1 / 0)"), /ZeroDivisionError/);
  await $("#python").fill("while True: pass");
  await click("#run-code");
  await click("#run-code.stopping");
  assert.equal(await $("#output").textContent(), "Run stopped.");
  // Each lesson executes in a fresh namespace. A sentinel ensures the last one ran.
  const batch = lessons
    .map((l) => "exec(" + JSON.stringify(l.code) + ", {})")
    .join("\n");
  const result = await run(batch + '\nprint("ALL EXAMPLES OK")');
  assert.ok(result.endsWith("ALL EXAMPLES OK"), result.slice(-500));
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  assert.equal(await $("#python").inputValue(), lessons[0].code);
  const source = await getFile(() => act("download-code"), /^first-model\.py$/);
  assert.equal(source.toString(), lessons[0].code);
  console.log(
    "Narration, editable Python, cancellation, errors and all 96 examples passed",
  );

  await act("open-experiment");
  const e = expanded[0].session.experiment;
  assert.equal(await $("#python").inputValue(), e.code);
  assert.match(page.url(), /\?experiment=1$/);
  assert.equal(await run(), e.rows.map((r) => r.join(" | ")).join("\n"));
  await click("#experiment-results summary");
  assert.equal(await $("#experiment-results tbody tr").count(), e.rows.length);
  const edited = e.code.replace("16, 8", "16, 22");
  assert.match(await run(edited), /6 \| 22 \| 11.2 \| 6/);
  await click('.jumps [data-to="problem"]');
  assert.match(page.url(), /\?experiment=1#problem$/);
  await $("#problem summary").first().click();
  await page.goBack();
  assert.match(page.url(), /\?experiment=1$/);
  assert.equal(await $("#problem details[open]").count(), 1);
  assert.equal(await $("#python").inputValue(), edited);
  await act("example");
  assert.equal(await $("#python").inputValue(), lessons[0].code);
  await act("experiment");
  await page.reload();
  await entered("#experiment");
  assert.equal(await $("#python").inputValue(), edited);
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  await act("example");
  console.log("New experiment, reference table, edited draft and reset passed");

  // Compare every reference run under the same Python runtime used by students.
  const runs = expanded.map(({ slug, session: { experiment } }) => [
    slug,
    experiment.code,
    experiment.rows.map((row) => row.join(" | ")),
  ]);
  const compare = `import io, contextlib
for slug, source, expected in ${JSON.stringify(runs)}:
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        exec(compile(source, slug, "exec"), {})
    assert log.getvalue().splitlines() == expected, slug
print("ALL EXPERIMENTS OK")`;
  assert.equal(await run(compare), "ALL EXPERIMENTS OK");
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  console.log("All 96 experiments matched their reference tables in Pyodide");

  const studies = expanded.map(({ slug, session: { investigation } }) => [
    slug,
    investigation.code,
    investigation.checks.map((q) => q.result),
  ]);
  assert.equal(studies.length, 96);
  const calculate = `import io, contextlib, math
for slug, source, expected in ${JSON.stringify(studies)}:
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(source, slug, "exec"), scope)
    assert len(expected) == len(scope["answers"]), slug
    for a, b in zip(expected, scope["answers"]):
        assert math.isclose(a, b, abs_tol=1e-8), slug
print("ALL INVESTIGATIONS OK")`;
  assert.equal(await run(calculate), "ALL INVESTIGATIONS OK");
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  console.log(
    studies.length,
    "investigations matched their answers in Pyodide",
  );

  const grade = await readFile("public/python/grader.py", "utf8");
  const tasks = expanded.map(({ exercise: t }) => [
    t.solution,
    t.entry,
    t.cases,
  ]);
  const suite =
    grade +
    "\ntasks = json.loads(" +
    JSON.stringify(JSON.stringify(tasks)) +
    ")\n" +
    'for source, entry, cases in tasks:\n    assert all(r["passed"] for r in evaluate(source, entry, cases)), entry\nprint("ALL SOLUTIONS OK")';
  const feedback = await run(suite);
  assert.equal(feedback, "ALL SOLUTIONS OK");
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  await act("exercise");
  await entered("#exercise-intro");
  assert.equal(await $("#python").inputValue(), expanded[0].exercise.starter);
  await run("def forecast(history):\n    return 8\n");
  assert.equal(await $(".case-list .failed").count(), 2);
  assert.deepEqual((await record()).coding, []);
  await page.reload();
  await entered("#exercise-intro");
  assert.match(await $("#python").inputValue(), /return 8/);
  assert.match(await run(expanded[0].exercise.solution), /All 3 cases passed/);
  assert.equal(await $(".case-list .passed").count(), 3);
  await act("example");
  assert.equal(await $("#python").inputValue(), lessons[0].code);
  await act("exercise");
  assert.equal(await $("#python").inputValue(), expanded[0].exercise.solution);
  assert.deepEqual((await record()).coding, ["first-model"]);
  await click('#exercise-checks [href="./learning/?tab=code"]');
  await entered(".coding-overview");
  assert.equal(await $(".coding-link").count(), 96);
  const practice = await getFile(
    () => click(".coding-chapter[open] a[download]"),
    /^01\.ipynb$/,
  );
  const practiceBook = JSON.parse(practice);
  assert.equal(practiceBook.nbformat, 4);
  assert.equal(
    practiceBook.cells.filter((c) => c.cell_type === "code").length,
    7,
  );
  assert.match(practice.toString(), /def forecast/);
  assert.match(
    await $(".coding-chapter[open] .practice-links .more").getAttribute("href"),
    /notebooks\/practice\/01\.ipynb$/,
  );
  await click('.coding-link[href="./lessons/first-model/?exercise=1"]');
  await entered("#exercise-intro");
  assert.match(await $("#code-credit").textContent(), /passed/);
  await act("example");
  console.log(
    "All 96 reference solutions in WebAssembly, partial feedback, separate drafts and coding progress passed",
  );

  await click('[data-choice="1"]');
  await entered("#quiz-feedback.retry");
  await click('[data-choice="0"]');
  await entered("#quiz-feedback.good");
  await $("#number").fill("18");
  await click("#number-form button");
  await entered("#number-feedback.retry");
  assert.equal(await $(".study-link .bubble").textContent(), "1");
  const note = "My <prediction> & error. </textarea><b>Not markup</b> 🧭";
  await $("#note").fill(note);
  await click("#complete");
  await page.reload();
  assert.equal(await $("#note").inputValue(), note);
  assert.equal(await $("#complete").getAttribute("aria-pressed"), "true");
  assert.match(await $("#drill h3").textContent(), /8, 10 and 15/);
  await visit("review", "Review practice");
  await act("reveal");
  assert.match(await $("#number-feedback").textContent(), /11/);
  await act("variant");
  await $("#number").fill("15");
  await click("#number-form button");
  await entered("#number-feedback.good");
  assert.equal(await $("#review-count").textContent(), "0 due");
  const prior = await record();
  assert.deepEqual(prior.solved, ["first-model:quiz", "first-model:number"]);
  await page.reload();
  await $("#number").fill("28");
  await click("#number-form button");
  await entered("#number-feedback.good");
  assert.equal(
    (await record()).reviews["first-model"].due,
    prior.reviews["first-model"].due,
  );
  await visit("", "AI & Machine Learning");
  assert.equal(
    await $(".hero .primary").getAttribute("href"),
    "./lessons/python-loops/",
  );
  console.log(
    "Quiz, numerical practice, notes, schedule, resume and reload passed",
  );

  const beforeInvestigation = await record();
  await visit("lesson/first-model");
  await click(".code-trace summary");
  const { investigation, trace } = expanded[0].session;
  assert.ok((await $(".code-trace").innerText()).includes(trace.output));
  await click('.jumps [data-to="investigation"]');
  assert.match(page.url(), /#investigation$/);
  const steps = $("#investigation form");
  await steps.first().locator("input").fill("9");
  await steps.first().locator("button").click();
  await entered(".step-status.retry");
  assert.equal(await $("#step-count").textContent(), "0 of 3 solved");
  for (const [n, form] of (await steps.all()).entries()) {
    await form
      .locator("input")
      .fill(String(investigation.checks[n].result).replace(".", ","));
    await form.locator("button").click();
  }
  assert.equal(await $("#step-count").textContent(), "3 of 3 solved");
  assert.equal(await $(".step-solution[open]").count(), 3);
  await act("open-analysis");
  assert.match(page.url(), /\?analysis=1$/);
  assert.equal(await $("#python").inputValue(), investigation.code);
  assert.equal(await run(), "Step 1 10.5\nStep 2 2.0\nStep 3 8");
  const modified = investigation.code.replace("4, 0, 1, 3", "0, 0, 1, 3");
  assert.match(await run(modified), /Step 1 9\.5/);
  await act("example");
  assert.equal(await $("#python").inputValue(), lessons[0].code);
  await act("analysis");
  await page.reload();
  await entered("#analysis");
  assert.equal(await $("#python").inputValue(), modified);
  assert.equal(await $("#step-count").textContent(), "3 of 3 solved");
  assert.deepEqual((await record()).reviews, beforeInvestigation.reviews);
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  assert.equal(await steps.locator("input[readonly]").count(), 3);
  assert.equal(await steps.first().locator("input").inputValue(), "10.5");
  assert.deepEqual(
    await $("#analysis ol a").allTextContents(),
    investigation.checks.map((q) => q.title),
  );
  await click('#analysis [data-to="step2-heading"]');
  assert.match(page.url(), /[?]analysis=1#step2-heading$/);
  await click('#analysis [data-to="investigation"]');
  assert.match(page.url(), /#investigation$/);
  console.log(
    "Investigation, trace, hints, feedback, draft and recorded steps passed",
  );

  const workshop = expanded[0].session.workshop;
  await click('.jumps [data-to="workshop"]');
  assert.match(page.url(), /#workshop$/);
  const choices = $("#workshop [data-setting]");
  await choices.first().click();
  assert.ok(
    (await $("#workshop-feedback").innerText()).includes(workshop.hint),
  );
  assert.ok(!(await record()).solved.includes("first-model:workshop"));
  await choices.nth(workshop.correct).click();
  await entered("#workshop-results[open]");
  assert.equal(
    await $("#workshop-plot figcaption").textContent(),
    workshop.columns[1],
  );
  await click('#workshop [data-column="2"]');
  assert.equal(
    await $("#workshop-plot figcaption").textContent(),
    workshop.columns[2],
  );
  assert.equal(
    await $("#workshop-plot .measures dt").count(),
    workshop.rows.length,
  );
  assert.equal(await $("#workshop-score").textContent(), "Solved");
  assert.ok((await record()).solved.includes("first-model:workshop"));
  await click("#workshop-code summary");
  const workshopSource = await getFile(
    () => act("save-workshop"),
    /^first-model-workshop\.py$/,
  );
  assert.equal(workshopSource.toString(), workshop.code);
  const workshopBook = await getFile(
    () => click("#workshop-code a[download]"),
    /^workshops-01\.ipynb$/,
  );
  assert.equal(
    JSON.parse(workshopBook).cells.filter(
      (cell) =>
        cell.cell_type === "code" && !cell.source[0].startsWith("# %pip"),
    ).length,
    6,
  );
  await page.reload();
  await entered("#workshop-results[open]");
  assert.equal(await $("#workshop-score").textContent(), "Solved");
  assert.equal(
    await $("#workshop [data-setting]:disabled").count(),
    workshop.rows.length,
  );
  console.log(
    "Workshop prediction, chart, script, notebook and stored answer passed",
  );

  await visit("lab/2?v=0.5,1", labs[1].name);
  assert.equal(await $("#out-0").textContent(), "0.5");
  assert.equal(await $(".readouts strong").first().textContent(), "1.125");
  assert.equal(await $(".goal-status").textContent(), "In progress");
  await click(".lab-target summary");
  await entered(".lab-target details p");
  await click("#calculation summary");
  await entered(".calculation-steps li:first-child");
  assert.match(await $(".calculation-steps").innerText(), /1\.125/);
  const derivation = await getFile(
    () => act("download-math"),
    /atlas-lab-02-math\.md/,
  );
  assert.match(
    derivation.toString(),
    /\/labs\/gradient-descent-3d\/\?v=0\.5,1/,
  );
  assert.match(derivation.toString(), /L = x²\/2 \+ y² ≈ 1\.125/);
  await act("back-controls");
  assert.equal(await page.evaluate(() => document.activeElement.id), "value-0");
  const scene = () => $("#scene").evaluate((c) => c.toDataURL());
  const before = await scene();
  await $("#scene").press("ArrowRight");
  assert.ok(before !== (await scene()));
  await act("save-run");
  await act("reset");
  await act("save-run");
  assert.equal(await $(".saved-run").count(), 2);
  await click('[data-load="1"]');
  assert.equal(await $("#out-1").textContent(), "1");
  await click('[data-remove="1"]');
  assert.equal(await $(".saved-run").count(), 1);
  await act("undo-run");
  assert.equal(await $(".saved-run").count(), 2);
  await act("enlarge");
  await entered("#experiment.expanded");
  await page.keyboard.press("Escape");
  assert.equal(await $("#experiment.expanded").count(), 0);
  await $("#value-0").press("ArrowRight");
  await $("#value-0").press("ArrowRight");
  for (let j = 0; j < 4; j++) await $("#value-1").press("ArrowRight");
  await entered(".goal-status.reached");
  assert.match(await $(".calculation-steps").innerText(), /4\.72e-4/);
  await entered(".lab-target .reflection");
  await act("save-run");
  assert.equal(await $(".saved-run .reached").count(), 1);
  await click('[data-load="2"]');
  assert.equal(await $(".goal-status.reached").count(), 0);
  await entered(".lab-target .reflection");
  const plot = await getFile(() => act("save-plot"), /atlas-lab-02\.png/);
  assert.ok(plot.length > 10000);
  await click("#live-data summary");
  await entered(".data-grid table");
  assert.equal(await $(".data-grid tbody tr").count(), 2);
  const csv = await getFile(() => act("csv"), /atlas-lab-02\.csv/);
  assert.match(csv.toString(), /control_learning_rate,control_steps/);
  assert.match(csv.toString(), /1\.125,0\.5,1/);
  await act("animate");
  await page.waitForFunction(
    () => document.querySelector("#value-1").value !== "1",
  );
  await act("animate");
  assert.equal(
    await $("[data-act=animate]").getAttribute("aria-pressed"),
    "false",
  );
  await click(".watch summary");
  await click('[data-shot="3"]');
  assert.equal(await $("#out-0").textContent(), "1.05");
  assert.equal(await $("track").getAttribute("kind"), "captions");
  const canWatch = await $("video").evaluate(
    (el) => !!el.canPlayType('video/mp4; codecs="avc1.64001f, mp4a.40.2"'),
  );
  if (canWatch) {
    await $("video").evaluate(async (el) => {
      el.muted = true;
      await el.play();
    });
    await page.waitForFunction(
      () => document.querySelector("video").currentTime > 0,
    );
    await $("video").evaluate((el) => el.pause());
    await page.waitForFunction(
      () => document.querySelector("video").textTracks[0]?.cues?.length > 0,
    );
  }
  console.log(
    "3D, animation, history, plots, table, CSV and presets passed. H.264 playback",
    canWatch ? "passed" : "unavailable on this engine",
  );
  await visit("project/7");
  await click('[data-step="7:0"]');
  await page.reload();
  assert.ok(await $('[data-step="7:0"]').isChecked());
  assert.equal(await $("#step-count").textContent(), "1 of 3");
  const report = await getFile(() => act("report"), /atlas-project-07\.md/);
  assert.match(report.toString(), /Baseline, metrics and controlled change/);
  await $("#main figure img").evaluate((el) => el.decode());
  assert.ok(
    (await $(".downloads .primary").getAttribute("href")).endsWith(
      "public/notebooks/07.ipynb",
    ),
  );
  const nb = await getFile(
    () => click('.downloads [download][href$="ipynb"]'),
    /^07\.ipynb$/,
  );
  assert.equal(JSON.parse(nb.toString()).nbformat, 4);
  await visit("learning", "My learning");
  assert.equal(
    await $(".stats progress").evaluateAll((els) =>
      els.map((el) => el.value).join(","),
    ),
    "1,6,1,1",
  );
  const exportFile = await getFile(() => act("export"), /^ai-ml-atlas-.*json$/);
  assert.deepEqual(JSON.parse(exportFile), await record());
  await click('a[href="./learning/?tab=notes"]');
  assert.equal(await $(".study-note p").textContent(), note);
  assert.equal(await $(".study-note p b").count(), 0);
  await click('a[href="./learning/?tab=log"]');
  await entered('a[aria-current="page"][href="./learning/?tab=log"]');
  assert.equal(await $(".study-note").count(), 3);
  assert.equal(
    await $(".study-note").filter({ hasText: "Target reached" }).count(),
    1,
  );
  await click('a[href="./learning/?tab=saved"]');
  await entered('[data-key="chapter/13"]');
  await click('[data-key="chapter/13"]');
  assert.equal((await record()).saved.length, 1);
  const upload = (buffer) =>
    $("#import-file").setInputFiles({
      name: "record.json",
      mimeType: "application/json",
      buffer,
    });
  await upload(Buffer.from('{"version":1}'));
  await entered("#dialog-title");
  assert.match(await $("#dialog-title").textContent(), /Could not restore/);
  await act("close-dialog");
  assert.equal((await record()).saved.length, 1);
  await upload(exportFile);
  await entered("[data-act=restore]");
  await click(".confirm [data-act=close-dialog]");
  assert.equal((await record()).saved.length, 1);
  await upload(exportFile);
  await act("restore");
  await entered('[data-key="chapter/13"]');
  assert.deepEqual(await record(), JSON.parse(exportFile));
  console.log("Milestones, notebook, report and backup round trip passed");

  await visit("case-studies", "Python case studies");
  assert.equal(await $(".case-card:visible").count(), chapters.length);
  await click('[data-year="3"]');
  assert.equal(await $(".case-card:visible").count(), 4);
  await page.reload();
  await entered(".case-progress");
  assert.equal(await $(".case-card:visible").count(), 4);
  const cache = chapters[11].caseStudy;
  await click('.case-card h3 [href="./case-studies/kv-cache-memory/"]');
  await entered(".case-side");
  assert.equal(await $("#python").inputValue(), cache.code);
  assert.match(await run(), /32 KV heads\s+2048/);
  const values = () => $(".measures dd:not(.tracks) .trial").allTextContents();
  assert.deepEqual(await values(), [
    "Your run 2,048",
    "Your run 512",
    "Your run 64",
  ]);
  await act("variant");
  assert.deepEqual(await values(), []);
  assert.equal(
    await $("#python").inputValue(),
    cache.code.replace(cache.edit.before, cache.edit.after),
  );
  assert.match(await run(), /8 KV heads\s+3072/);
  assert.deepEqual(await values(), [
    "Your run 12,288",
    "Your run 3,072",
    "Your run 384",
  ]);
  const data = JSON.parse(
    await getFile(
      () => click(".case-files [href$=ipynb]"),
      /^kv-cache-memory\.ipynb$/,
    ),
  );
  assert.equal(
    data.cells.find((cell) => cell.cell_type === "code").source.join(""),
    cache.code.trim(),
  );
  assert(
    (await getFile(() => act("download-code"), /^kv-cache-memory-changed\.py$/))
      .toString()
      .includes("batch = 4"),
  );
  await run('print("Unstructured output")');
  assert.equal((await values()).length, 0);
  assert.match(await $(".case-status").textContent(), /up to 12/);
  await run('print("<b>label</b>\\t-1")');
  assert.equal(await $(".measures dt b").count(), 0);
  assert.match(await $(".measures dt").last().textContent(), /<b>label/);
  await run("1/0");
  assert.equal((await values()).length, 0);
  await act("baseline");
  assert.equal(await $("#python").inputValue(), cache.code);
  await act("variant");
  assert.equal(await $("#python").inputValue(), "1/0");
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  assert.match(await $("#python").inputValue(), /batch = 4/);
  await act("baseline");

  // Run every published case and intervention in WebAssembly. A Python
  // namespace per script keeps variables from passing between experiments.
  const cases = chapters.map(({ caseStudy: d }) => [
    d.code,
    d.code.replace(d.edit.before, d.edit.after),
    d.rows,
  ]);
  const checkCases = `from io import StringIO
from contextlib import redirect_stdout
from math import isclose, isfinite
for a, b, expected in ${JSON.stringify(cases)}:
    for source in [a, b]:
        ns = {}
        with redirect_stdout(StringIO()) as out:
            exec(source, ns)
        rows = ns["rows"]
        assert len(out.getvalue().splitlines()) == len(rows)
        assert all(isfinite(v) for k,v in rows)
        if source == a:
            assert len(rows) == len(expected)
            assert all(k == name and isclose(v,x,rel_tol=1e-8) for (k,v),(name,x) in zip(rows,expected))
print("ALL CASES OK")`;
  assert.equal(await run(checkCases), "ALL CASES OK");
  page.once("dialog", (dlg) => dlg.accept());
  await act("reset-code");
  await act("finish-case");
  await act("bookmark");
  await visit("learning", "My learning");
  assert.match(await $(".case-overview").textContent(), /1 of 16/);
  const caseFile = await getFile(() => act("export"), /^ai-ml-atlas-.*json$/);
  assert.deepEqual(JSON.parse(caseFile).cases, [12]);
  await upload(exportFile);
  await act("restore");
  assert.deepEqual((await record()).cases, []);
  await upload(caseFile);
  await act("restore");
  await click('a[href="./learning/?tab=saved"]');
  await click('.learning-card [href="./case-studies/kv-cache-memory/"]');
  await entered(".case-side");
  assert.equal(
    await $('[data-act="finish-case"]').getAttribute("aria-pressed"),
    "true",
  );
  assert.equal(
    await $('[data-act="bookmark"]').getAttribute("aria-pressed"),
    "true",
  );
  console.log(
    "All 32 case runs, tab drafts, chart updates, downloads and case backups passed",
  );

  await visit("tutorials", "Python library tutorials");
  assert.equal(await $(".library-tile").count(), tutorials.length);
  await click('.library-tile a[href="./tutorials/faiss-cosine-search/"]');
  await entered("#step-1 [data-act=wrap-cell]");
  assert.equal(await $(".tutorial-step[id^=step-]").count(), 3);
  const wrap = $("#step-2 [data-act=wrap-cell]");
  const cell = $("#step-2 .tutorial-code code");
  const originalCell = await cell.textContent();
  await wrap.click();
  assert.equal(await wrap.getAttribute("aria-pressed"), "false");
  assert.equal(await cell.textContent(), originalCell);
  await wrap.click();
  assert.equal(await wrap.getAttribute("aria-pressed"), "true");
  await click('.tutorial-nav [href$="#knowledge-check"]');
  await click('[data-choice="0"]');
  await entered("#tutorial-feedback.retry");
  assert.match(await $("#tutorial-feedback").textContent(), /inner product/);
  assert.deepEqual((await record()).tutorials, []);
  await click('[data-choice="1"]');
  await entered("#tutorial-feedback.good");
  assert.deepEqual((await record()).tutorials, ["faiss-cosine-search"]);
  await click('.tutorial-nav [href$="#step-2"]');
  assert.match(page.url(), /#step-2$/);
  assert.equal(await $("#tutorial-score").textContent(), "Passed");
  await page.reload();
  await entered(".tutorial #step-1 [data-act=wrap-cell]");
  assert.equal(await $("#tutorial-score").textContent(), "Passed");
  await act("bookmark");
  const book = JSON.parse(
    await getFile(
      () => click(".tutorial-hero [href$=ipynb][download]"),
      /^faiss-cosine-search\.ipynb$/,
    ),
  );
  assert(book.cells.some((c) => c.source.join("") === originalCell));
  const snippet = await getFile(
    () => click(".tutorial-hero [href$=py][download]"),
    /^faiss-cosine-search\.py$/,
  );
  assert(snippet.toString().includes(originalCell));
  await click('.crumbs [href="./tutorials/"]');
  await $("#pending-tutorials").check();
  assert.equal(await $(".library-tile:visible").count(), tutorials.length - 1);
  await visit("learning", "My learning");
  assert.match(await $(".tutorial-overview h2").textContent(), /1 of 10/);
  const tutorialFile = await getFile(
    () => act("export"),
    /^ai-ml-atlas-.*json$/,
  );
  assert.deepEqual(JSON.parse(tutorialFile).tutorials, ["faiss-cosine-search"]);
  assert.ok(
    JSON.parse(tutorialFile).saved.includes("tutorial/faiss-cosine-search"),
  );
  console.log(
    "Tutorial hints, section links, progress, bookmarks, filtering, notebook and script passed",
  );

  for (const [width, height] of [
    [990, 840],
    [1120, 875],
    [768, 960],
    [390, 844],
    [320, 690],
  ]) {
    await page.setViewportSize({ width, height });
    await visit("", "AI & Machine Learning");
    await checkWidth("Home at " + width);
    const art = await $(".hero img").evaluate(async (el) => {
      await el.decode();
      return el.currentSrc;
    });
    assert.equal(
      art,
      new URL("art/" + (width <= 740 ? "small/" : "") + "atlas.webp", base)
        .href,
    );
  }
  await act("menu");
  await click('#menu [href="./guide/"]');
  await entered(".guide > h1, .guide .page-head h1");
  assert.equal(await $(".semester").count(), 8);
  await click("#semester-1 summary");
  await entered("#semester-1 .brief-body");
  await checkWidth("Expanded semester brief");
  const brief = await getFile(
    () => click("#semester-1 [download]"),
    /^atlas-semester-01\.md$/,
  );
  assert.match(brief.toString(), /\#\# Peer review/);
  assert.match(brief.toString(), /days 22–28/);
  await click('[data-semester="1"]');
  await entered("#semester-1 .semester-check");
  await visit("guide?semester=8", "Study guide");
  await entered("#semester-8 .brief-body");
  assert.ok(await $('[data-semester="1"]').isChecked());
  assert.deepEqual((await record()).capstones, [1]);
  await click(
    '#semester-8 .starting-projects a[href="./projects/rover-q-learning/"]',
  );
  await entered('[data-step="15:0"]');
  await visit("learning", "My learning");
  assert.match(await $(".semester-progress").textContent(), /1 of 8/);
  console.log(
    "Semester briefs, report download, progress, project and deep links passed",
  );
  await visit("lesson/attention");
  await act("chapter-menu");
  await entered("#chapter-nav");
  await click('.chapter-side a[href="./labs/attention-mask/"]');
  await entered("#scene");
  await checkWidth("Phone lab");
  await visit("project/12");
  await visit("learning", "My learning");
  await visit("community", "Community");
  assert.equal(await $('a[href*="discussions/categories"]').count(), 4);
  await visit("unknown", "Page not found");

  if (!process.env.ATLAS_URL || process.env.FULL_COURSE) {
    const broken = new Set();
    const map = await page.request.get(new URL("sitemap.xml", base).href);
    assert.equal(map.status(), 200);
    assert.match(
      await map.text(),
      /<loc>https:\/\/dmoliveira.github.io\/ai-ml-atlas\/lessons\/first-model\/<\/loc>/,
    );
    async function inspect(path) {
      await visit(path);
      const links = await page
        .locator("a[href]:not([download])")
        .evaluateAll((list) => list.map((el) => el.href));
      for (const link of links) {
        if (!link.startsWith(base)) continue;
        const relative = link.slice(base.length);
        if (relative === "sitemap.xml") continue;
        if (/^(reader\/|plots\/|notebooks\/|python\/)/.test(relative)) continue;
        const u = new URL(link);
        if (routeOf(u, new URL(base)) === undefined || u.hash.startsWith("#/"))
          broken.add(link);
      }
    }
    for (const c of chapters) {
      await inspect("chapter/" + c.id);
      assert.equal(await $(".lesson-link").count(), 6);
      assert(
        (await $(".chapter-prep").boundingBox()).y <
          (await $(".lesson-list").boundingBox()).y,
      );
      await click(".peer-start a");
      await page.waitForURL("**/*#discussion");
      const problem = $("#discussion");
      assert.equal(await $("#peer-question").textContent(), c.discussion.title);
      for (const summary of await problem.locator("summary").all())
        await summary.click();
      assert.equal(await problem.locator("details[open]").count(), 2);
      assert.ok((await problem.innerText()).includes(c.discussion.result));
      await checkWidth("Discussion " + c.id);
      await inspect("case/" + c.id);
      const d = c.caseStudy;
      assert.equal(await $(".measures dt").count(), d.rows.length);
      assert.equal(await $("#python").inputValue(), d.code);
      await act("variant");
      assert.equal(
        await $("#python").inputValue(),
        d.code.replace(d.edit.before, d.edit.after),
      );
      await click(".case-answer summary");
      assert((await $(".case-answer").textContent()).includes(d.answer));
      await checkWidth("Case " + c.id);
      await inspect("project/" + c.id);
      assert.equal(await $("[data-step]").count(), 3);
      await inspect("lab/" + c.id);
      await entered("#scene");
      assert.equal(await $("[data-control]").count(), c.lab.controls.length);
      assert.equal(await $("[data-shot]").count(), 4);
      assert.ok((await scene()).length > 8000);
      await click("#live-data summary");
      await entered(".data-grid table");
      await click("#calculation summary");
      await entered(".calculation-steps li:first-child");
      assert.ok((await $(".calculation-steps li").count()) >= 3);
      await checkWidth("Table and worked calculation " + c.id);
      for (const l of c.lessons) {
        await inspect("lesson/" + l.slug);
        assert.equal(await $("#python").inputValue(), l.code);
        assert.equal(await $("[data-choice]").count(), 3);
        assert.equal(await $("[data-repair]").count(), 2);
        assert.equal(
          await $(".definition p").textContent(),
          l.concept.definition,
        );
        assert.equal(
          await $("#voice").getAttribute("src"),
          "./audio/" + l.slug + ".mp3",
        );
        const { goal, example, experiment, problem } = expanded[l.idx].session;
        assert.equal(await $(".study-goal span").textContent(), goal);
        assert.equal(
          await $(".study-reading ol li").count(),
          example.steps.length,
        );
        const study = expanded[l.idx].session.investigation;
        assert.equal(await $("#investigation h2").textContent(), study.title);
        assert.equal(await $("#investigation form").count(), 3);
        const data = await $("#investigation tbody tr").evaluateAll((trs) =>
          trs.map((tr) => Array.from(tr.cells, (cell) => cell.textContent)),
        );
        assert.deepEqual(data, study.rows, l.slug);
        await act("analysis");
        assert.equal(await $("#python").inputValue(), study.code);
        await checkWidth("Investigation " + l.slug);
        await act("experiment");
        assert.equal(await $("#python").inputValue(), experiment.code);
        await click("#experiment-results summary");
        const rows = await $("#experiment-results tbody tr").evaluateAll(
          (trs) =>
            trs.map((tr) => Array.from(tr.cells, (cell) => cell.textContent)),
        );
        assert.deepEqual(rows, experiment.rows, l.slug);
        await $("#problem summary").first().click();
        assert.ok((await $("#problem").innerText()).includes(problem.hint));
        await $("#problem summary").last().click();
        assert.ok(
          (await $("#problem").innerText()).includes(problem.solution[0]),
        );
        const w = expanded[l.idx].session.workshop;
        assert.equal(await $("#workshop h2").textContent(), w.title);
        assert.equal(await $("#workshop [data-setting]").count(), w.rows.length);
        if (await $("#workshop-results:not([open])").count()) {
          await click('#workshop [data-setting="' + w.correct + '"]');
          await entered("#workshop-results[open]");
        }
        assert.equal(await $("#workshop-score").textContent(), "Solved");
        await click('#workshop [data-column="2"]');
        assert.equal(
          await $("#workshop-plot figcaption").textContent(),
          w.columns[2],
        );
        await click("#workshop-code summary");
        assert.equal(await $("#workshop-code code").textContent(), w.code);
        await checkWidth("Expanded lesson " + l.slug);
      }
    }
    const progress = await record();
    assert.equal(
      progress.solved.filter((id) => id.endsWith(":workshop")).length,
      lessons.length,
    );
    for (const t of tutorials) {
      await inspect(t.key);
      await $(".tutorial-figure img").evaluate((img) => img.decode());
      assert.equal(await $(".tutorial-figure img").getAttribute("alt"), t.alt);
      assert.equal(await $(".tutorial-step[id^=step-]").count(), 3);
      assert.equal(await $(".tutorial .answer").count(), 3);
      await click(".tutorial .case-answer summary");
      await checkWidth("Tutorial " + t.slug);
    }
    assert.deepEqual([...broken], []);
    console.log(
      "All 170 chapter, lesson, lab, project, case and tutorial pages and internal links passed at 320px",
    );
  }
  // A student can jump between a lesson, experiment and dashboard without
  // a stale copy of the study record erasing a different tab's work.
  const second = await context.newPage();
  second.on("pageerror", (err) => errors.push(err.stack));
  await visit("lesson/pipeline");
  await second.goto(base + "#/lab/5");
  await second.locator("#scene").waitFor();
  await $("#note").fill("Training mean only.");
  await second.locator('[data-act="save-run"]').click();
  assert.equal((await record()).notes.pipeline, "Training mean only.");
  await click("#complete");
  assert.equal((await record()).runs[5].length, 1);
  await second.goto(base + "#/learning?tab=notes");
  await second.getByText("Training mean only.", { exact: true }).waitFor();
  await $("#note").fill("Subtract the training mean.");
  await second
    .getByText("Subtract the training mean.", { exact: true })
    .waitFor();
  await second.close();
  console.log(
    "Separate lesson, experiment and dashboard tabs retained notes and runs",
  );
  const limited = await context.newPage();
  await limited.addInitScript(() =>
    Object.defineProperty(window, "localStorage", {
      get() {
        throw new Error("Storage blocked");
      },
    }),
  );
  await limited.goto(base + "#/lesson/first-model");
  await limited.locator("#storage-warning").waitFor();
  await limited.locator("#complete").click();
  assert.equal(
    await limited.locator("#complete").getAttribute("aria-pressed"),
    "true",
  );
  await limited.close();
  assert.deepEqual(errors, []);
  console.log(
    "Small screens and temporary storage passed. No page errors or HTTP failures.",
  );
} catch (error) {
  if (errors.length) console.error(errors.slice(0, 8));
  throw error;
} finally {
  await browser.close();
  await server?.close();
}
