import assert from "node:assert/strict";
import { chromium } from "playwright";
import { preview } from "vite";
import { href, absolute } from "../src/urls.js";
import { metadata } from "../src/metadata.js";
import { chapters, byKey } from "../src/data.js";
const server = process.env.ATLAS_URL
  ? null
  : await preview({
      base: "/test/ai-atlas/",
      preview: { host: "127.0.0.1", port: 4673 },
    });
const base = process.env.ATLAS_URL || server.resolvedUrls.local[0];
const browser = await chromium.launch();
const errors = [];
async function tab(js) {
  const page = await browser.newPage({
    javaScriptEnabled: js,
    viewport: { width: 320, height: 800 },
    reducedMotion: "reduce",
  });
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (res) => {
    if (res.status() >= 400) errors.push([res.status(), res.url()]);
  });
  return page;
}
async function check(page, key) {
  if (page.url().includes("#/"))
    await page.waitForURL((url) => !url.hash.startsWith("#/"));
  const m = metadata(key);
  if (byKey.has(key))
    await page
      .getByRole("heading", {
        level: 1,
        name: byKey.get(key).title,
        exact: true,
      })
      .waitFor();
  assert.equal(await page.title(), m.title, key);
  assert.equal(
    await page.locator("link[rel=canonical]").getAttribute("href"),
    absolute(key),
    key,
  );
  assert.equal(
    await page.locator('[property="og:url"]').getAttribute("content"),
    absolute(key),
    key,
  );
  assert.equal(
    await page.locator("[name=description]").getAttribute("content"),
    m.description,
    key,
  );
  assert.equal(await page.locator("h1").count(), 1, key);
  const data = JSON.parse(
    await page.locator("script[type='application/ld+json']").textContent(),
  );
  assert.equal((data["@graph"]?.[0] || data).url, absolute(key));
  const over = await page.evaluate(
    () => document.documentElement.scrollWidth - innerWidth,
  );
  assert(over <= 1, key + " overflow " + over);
}
try {
  const read = await tab(false);
  const samples = [
    "",
    "curriculum",
    "glossary",
    "case-studies",
    "tutorials",
    "tutorial/scipy-paired-bootstrap",
    "case/12",
    "labs",
    "projects",
    "community",
    "guide",
    "lesson/attention",
    "lab/2",
    "chapter/13",
    "project/12",
  ];
  for (const key of samples) {
    const url = new URL(href(key), base).href;
    const r = await read.goto(url, { waitUntil: "load" });
    assert.equal(r.status(), 200, url);
    await check(read, key);
    assert.equal(
      await read.locator("button,canvas,input,textarea").count(),
      0,
      key,
    );
    if (key.startsWith("tutorial/")) {
      assert.equal(await read.locator(".tutorial-output").count(), 4);
      await read.locator('.tutorial-nav [href$="#step-3"]').click();
      assert.ok(read.url().endsWith("#step-3"));
    }
    if (key === "case/12") {
      assert.equal(
        (await read.locator("#code pre").textContent()).trim(),
        chapters[11].caseStudy.code.trim(),
      );
      assert.equal(await read.locator(".measures dt").count(), 3);
    }
    if (key === "lesson/attention") {
      const l = chapters[11].lessons[2];
      assert.ok((await read.locator("main").innerText()).includes(l.worked));
      assert.equal(
        (await read.locator("#code pre").first().textContent()).trim(),
        l.code.trim(),
      );
    }
    if (key === "lab/2")
      assert((await read.locator(".calculation-steps li").count()) > 1);
  }
  await read.goto(new URL("curriculum/", base).href);
  await read.locator('[href="./lessons/attention/"]').first().click();
  await check(read, "lesson/attention");
  await read.locator('main [href="./labs/attention-mask/"]').last().click();
  await check(read, "lab/12");
  console.log(
    "Mobile HTML without JavaScript",
    samples.length,
    "templates and curriculum → lesson → lab passed",
  );
  const page = await tab(true);
  await read.locator(".initial-menu summary").click();
  await read.locator('#menu [href="./tutorials/"]').click();
  await check(read, "tutorials");
  for (const width of [320, 412, 768, 1041, 1200, 1210, 1440]) {
    const positions = [];
    for (const p of [read, page]) {
      await p.setViewportSize({ width, height: 860 });
      await p.goto(new URL(href("lesson/attention"), base).href);
      if (p === page)
        await p
          .locator('html[data-ready="lesson/attention"]')
          .waitFor({ state: "attached" });
      await p.evaluate(() => document.fonts.ready);
      positions.push((await p.locator("#read .lead").boundingBox()).y);
      assert.ok(
        await p
          .locator(".jumps")
          .evaluate((nav) => nav.scrollWidth <= nav.clientWidth + 1),
        "Lesson links overflow at " + width,
      );
      assert.equal(
        await p.evaluate(() =>
          performance
            .getEntriesByType("resource")
            .some((r) => r.name.endsWith(".mp3")),
        ),
        false,
      );
    }
    assert(
      Math.abs(positions[0] - positions[1]) < 4,
      "Intro moved at " + width + " · " + positions,
    );
  }
  for (const p of [read, page])
    await p.setViewportSize({ width: 320, height: 800 });
  await read.locator('.jumps a[href$="#walkthrough"]').click();
  assert(read.url().endsWith("#walkthrough"));
  assert((await read.locator("#walkthrough").boundingBox()).y < 170);
  await read.locator('.jumps a[href$="#problem"]').click();
  assert(read.url().endsWith("#problem"));
  assert((await read.locator("#problem").boundingBox()).y < 170);
  await read.locator('.jumps a[href$="#code"]').click();
  assert(read.url().endsWith("#code"));
  assert((await read.locator("#code").boundingBox()).y < 170);
  console.log(
    "Initial lesson layout, deferred audio and mobile navigation passed",
  );
  for (const key of [
    "lesson/attention?exercise=1",
    "lab/2?v=0.5,1",
    "guide?semester=6",
    "chapter/10",
    "project/13",
  ]) {
    await page.goto(base + "#/" + key, { waitUntil: "domcontentloaded" });
    const route = key.split("?")[0];
    await page
      .locator('html[data-ready="' + route + '"]')
      .waitFor({ state: "attached" });
    assert.equal(page.url(), new URL(href(key), base).href);
    await check(page, route);
    if (key.includes("?exercise"))
      await page.locator("#exercise-intro").waitFor();
    if (key.includes("?v="))
      assert.equal(await page.locator("#out-0").textContent(), "0.5");
    if (key.includes("?semester"))
      assert.equal(
        await page.locator("#semester-6 details").getAttribute("open"),
        "",
      );
    await page.reload();
    await check(page, route);
  }
  await page.goto(new URL(href("lesson/attention"), base).href);
  await page.locator('main [href="./labs/attention-mask/"]').last().click();
  await page.waitForURL(new URL(href("lab/12"), base).href);
  await check(page, "lab/12");
  await page.goBack();
  await check(page, "lesson/attention");
  await page.goForward();
  await check(page, "lab/12");
  await page.reload();
  await page.locator("#scene").waitFor();
  await check(page, "lab/12");
  console.log(
    "Upgraded classroom links, page metadata, back, forward and reload passed",
  );
  await page.goto(new URL(href("glossary"), base).href);
  await page.locator("#term-query").fill("RAG");
  assert.equal(await page.locator(".term").count(), 1);
  await page.locator("#term-rag .concept-path a").last().click();
  await page.locator("#diagnosis").waitFor();
  await page.click('[data-repair="1"]');
  await page.locator("#repair-feedback.retry").waitFor();
  await page.click('[data-repair="0"]');
  await page.locator("#repair-feedback.good").waitFor();
  await page.reload();
  await page.locator("#repair-score").getByText("Solved").waitFor();
  await page.locator(".definition a").click();
  await page.locator("#term-rag").waitFor();
  await page.click('[data-act="reset-glossary"]');
  await page.check("#untried");
  assert.equal(await page.locator(".term").count(), 95);
  await page.selectOption("#term-year", "4");
  assert.equal(await page.locator(".term").count(), 23);
  await page.reload();
  assert.equal(await page.locator(".term").count(), 23);
  console.log(
    "Glossary search, diagnosis, retry, follow-up, progress and filters passed",
  );
  for (const p of [read, page]) {
    await p.goto(new URL(href("community"), base).href);
    if (p === page)
      await p.locator("html[data-ready]").waitFor({ state: "attached" });
    const questions = p.locator(".peer-directory .topic-prompt");
    assert.equal(await questions.count(), chapters.length);
    await questions.first().click();
    await p.waitForURL("**/*#discussion");
    if (p === page)
      await p
        .locator('html[data-ready="chapter/1"]')
        .waitFor({ state: "attached" });
    await check(p, "chapter/1");
    await p.evaluate(() => document.fonts.ready);
    const start = await p.locator("#discussion").boundingBox();
    assert.ok(
      start.y >= 65 && start.y <= 150,
      "Discussion not visible at " + start.y,
    );
    if (p === page) {
      // Press the visible sticky button directly. Locator.click can scroll it first.
      const target = await p.locator("[data-act=theme]").boundingBox();
      const before = await p.locator("html").getAttribute("data-theme");
      await p.mouse.click(
        target.x + target.width / 2,
        target.y + target.height / 2,
      );
      assert.notEqual(
        await p.locator("html").getAttribute("data-theme"),
        before,
      );
      assert.ok(
        Math.abs((await p.locator("#discussion").boundingBox()).y - start.y) <
          3,
      );
    }
    await p.locator("#discussion summary").last().click();
    assert.ok(
      (await p.locator("#discussion").innerText()).includes(
        chapters[0].discussion.result,
      ),
    );
  }
  console.log(
    "Direct group links and both reading modes passed, including theme changes at the question.",
  );
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
  await server?.close();
}
