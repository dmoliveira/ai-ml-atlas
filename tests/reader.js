// The Python test extracts the verified archive to a temporary folder with spaces.
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const root = pathToFileURL(resolve(process.argv[2], "index.html")).href;
const browser = await chromium.launch();
try {
  const context = await browser.newContext({
    offline: true,
    javaScriptEnabled: false,
    viewport: { width: 1260, height: 960 },
  });
  const page = await context.newPage();
  page.setDefaultTimeout(45000);
  const problems = [];
  page.on("pageerror", (e) => problems.push(e.message));
  page.on("request", (r) => {
    if (/^https?:/.test(r.url())) problems.push(r.url());
  });
  await page.goto(root);
  assert.equal(await page.locator(".entry").count(), 16);
  await page.locator(".entry h2 a").first().click();
  await page.locator("#first-model").waitFor();
  await page.locator('a[href="#solution-first-model"]').click();
  assert.ok(page.url().endsWith("#solution-first-model"));
  await page.locator('a[href="#investigation-first-model"]').click();
  assert.ok(page.url().endsWith("#investigation-first-model"));
  await page.locator('a[href="#workshop-answer-first-model"]').click();
  assert.ok(page.url().endsWith("#workshop-answer-first-model"));
  await page.locator('a[href="#workshop-first-model"]').click();
  assert.ok(page.url().endsWith("#workshop-first-model"));
  assert.equal(await page.locator("audio").count(), 6);
  const play = async (el) => {
    await el.evaluate(async (e) => {
      e.muted = true;
      await e.play();
    });
    await page.waitForFunction(
      (e) => e.currentTime > 0,
      await el.elementHandle(),
    );
    await el.evaluate((e) => e.pause());
  };
  await play(page.locator("audio").first());
  const video = page.locator("video");
  const h264 = await video.evaluate(
    (e) => !!e.canPlayType('video/mp4; codecs="avc1.64001f, mp4a.40.2"'),
  );
  if (h264) {
    await play(video);
    await page.waitForFunction(
      () => document.querySelector("video").textTracks[0]?.cues?.length > 0,
    );
  }
  await page
    .locator('#first-model [href="#answer-first-model"]')
    .last()
    .click();
  assert.equal(
    await page.locator("#key-first-model .experiment-data tbody tr").count(),
    3,
  );
  await page
    .locator('#answer-first-model ~ p a[href="#experiment-first-model"]')
    .click();
  assert.ok(page.url().endsWith("#experiment-first-model"));
  await page
    .locator('#first-model [href="#answer-first-model"]')
    .first()
    .click();
  assert.ok(page.url().endsWith("#answer-first-model"));
  await page.locator('#key-first-model [href="#problem-first-model"]').click();
  assert.ok(page.url().endsWith("#problem-first-model"));
  await page.locator('[href="#key-first-model"]').click();
  assert.ok(page.url().endsWith("#key-first-model"));
  await page.locator("header .identity").click();
  await page.locator(".entry").first().waitFor();
  assert.equal(await page.locator("#tutorials li").count(), 10);
  await page
    .locator('#tutorials a[href="12.html#transformers-padding-mask"]')
    .click();
  await page.locator('#transformers-padding-mask a[href^="#answer-"]').click();
  assert.ok(page.url().endsWith("#answer-transformers-padding-mask"));
  await page.locator("header .identity").click();
  assert.equal(await page.locator("#glossary dt").count(), 96);
  await page.locator('#glossary a[href="12.html#attention"]').click();
  assert.ok(page.url().endsWith("12.html#attention"));
  assert.ok(
    (await page.locator("#attention").textContent()).includes(
      "Spot the mistake",
    ),
  );
  for (let i = 1; i <= 16; i++) {
    if (i === 1) await page.setViewportSize({ width: 320, height: 716 });
    const path = new URL(
      "reader/" + String(i).padStart(2, "0") + ".html",
      root,
    );
    await page.goto(path.href);
    assert.equal(await page.locator(".solutions article").count(), 6);
    assert.equal(await page.locator(".solutions .experiment-data").count(), 6);
    assert.equal(await page.locator('h3[id^="problem-"]').count(), 6);
    assert.equal(await page.locator('h3[id^="investigation-"]').count(), 6);
    assert.equal(await page.locator('h4[id^="solution-"]').count(), 6);
    if (i === 1) {
      assert.equal(await page.locator(".workshop-data").count(), 6);
      assert.equal(await page.locator('h3[id^="workshop-"]').count(), 6);
      assert.equal(await page.locator('h4[id^="workshop-answer-"]').count(), 6);
    }
    assert.equal(await page.locator('a[href$="?experiment=1"]').count(), 6);
    assert.equal(await page.locator(".cases").count(), 6);
    assert.equal(await page.locator(".check").count(), 6);
    assert.ok((await page.locator("#case-study tr").count()) >= 2);
    assert.equal(await page.locator("#case-study [download]").count(), 2);
    assert.equal(
      await page.locator("#case-answer a").getAttribute("href"),
      "#case-study",
    );
    assert.equal(await page.locator("video track").count(), 1);
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
      "Overflow in " + path,
    );
  }
  await page.emulateMedia({ media: "print" });
  assert.ok(await page.locator("audio").first().isHidden());
  assert.ok(await page.locator("#answers").isVisible());
  assert.deepEqual(problems, []);
  console.log(
    "Offline, script-free file navigation, answer links, audio and print styles passed at 320 px. H.264 and captions",
    h264 ? "passed" : "unavailable on this engine",
  );
} finally {
  await browser.close();
}
