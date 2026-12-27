import { href } from "../src/urls.js";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { preview } from "vite";
import AxeBuilder from "@axe-core/playwright";
const server = await preview({
  base: "/ai-ml-atlas/",
  preview: { host: "127.0.0.1", port: 4531 },
});
const browser = await chromium.launch();
const issues = [];
try {
  const page = await (
    await browser.newContext({ reducedMotion: "reduce" })
  ).newPage();
  page.on("pageerror", (e) => issues.push(e.message));
  const paths = [
    "",
    "curriculum",
    "glossary",
    "case-studies",
    "tutorials",
    "tutorial/scipy-paired-bootstrap",
    "case/12",
    "lesson/rag?practice=diagnosis",
    "chapter/11",
    "lesson/attention",
    "lesson/first-model",
    "lesson/bellman?exercise=1",
    "learning?tab=code",
    "lab/2",
    "projects",
    "project/12",
    "labs",
    "learning",
    "guide?semester=6",
    "community",
    "review",
  ];
  for (const theme of ["light", "dark"]) {
    if (theme === "dark") await page.click("[data-act=theme]");
    for (const path of paths) {
      await page.goto(new URL(href(path), server.resolvedUrls.local[0]).href);
      await page.locator("html[data-ready] #main h1").waitFor();
      if (path.startsWith("chapter/")) {
        for (const summary of await page.locator("#discussion summary").all())
          await summary.click();
      }
      if (path.startsWith("tutorial/")) {
        await page.click('[data-choice="1"]');
        await page.click("#try-a-change summary");
        await page.click("#step-2 [data-act=wrap-cell]");
      }
      if (path === "case/12") {
        await page.click(".case-answer summary");
        await page.click("[data-act=variant]");
        await page.click("#run-code");
        await page
          .locator("#case-plot .trial")
          .first()
          .waitFor({ timeout: 106000 });
      }
      if (path === "lesson/first-model") {
        await page.click(".code-trace summary");
        const step = page.locator(".investigation-step").first();
        const input = step.locator("input");
        if (theme === "light") {
          await input.fill("10.5");
          await step.locator("button").click();
        } else {
          // The second pass reopens the same solved lesson in the same profile.
          assert.equal(await input.inputValue(), "10.5");
          assert.equal(await input.isEditable(), false);
          await step.locator(".step-solution summary").click();
        }
        await step.locator(".step-solution[open]").waitFor();
        if (theme === "light") await page.click('#workshop [data-setting="1"]');
        await page.locator("#workshop-results[open]").waitFor();
        assert.equal(
          await page.locator("#workshop-score").textContent(),
          "Solved",
        );
        await page.click('#workshop [data-column="2"]');
        await page.click("#workshop-code summary");
      }
      if (path === "lesson/attention") {
        await page.click("[data-act=open-experiment]");
        await page.click("#experiment-results summary");
        for (const summary of await page.locator("#problem summary").all())
          await summary.click();
      }
      if (path.includes("?practice")) await page.click('[data-repair="1"]');
      if (path.includes("?exercise")) {
        await page.locator("#exercise-intro").waitFor();
        await page.locator(".solution-tip summary").click();
      }
      if (path.startsWith("guide?"))
        await page.locator("#semester-6 .brief-body").waitFor();
      if (path === "lab/2") {
        await page.click(".lab-target summary");
        await page.click("#calculation summary");
        await page.locator(".calculation-steps li").first().waitFor();
        await page.click("#live-data summary");
        await page.locator(".data-grid table").waitFor();
      }
      assert.equal(
        await page.evaluate(
          () => document.documentElement.dataset.theme || "light",
        ),
        theme,
      );
      const r = await new AxeBuilder({ page }).analyze();
      for (const v of r.violations)
        issues.push({
          path,
          theme,
          id: v.id,
          impact: v.impact,
          selector: v.nodes[0].target,
          issue: v.nodes[0].failureSummary,
        });
      console.log(theme, path || "home", r.violations.length, "axe violations");
    }
  }
  for (const theme of ["light", "dark"]) {
    await page.emulateMedia({ colorScheme: theme });
    for (const path of ["reader/index.html", "reader/12.html"]) {
      await page.goto(server.resolvedUrls.local[0] + path);
      await page.locator("main h1").waitFor();
      const r = await new AxeBuilder({ page }).analyze();
      for (const v of r.violations)
        issues.push({
          path,
          theme,
          id: v.id,
          selector: v.nodes[0].target,
          issue: v.nodes[0].failureSummary,
        });
      console.log(theme, path, r.violations.length, "axe violations");
    }
  }
  // Both accelerator strings must be readable, even when only the icon fits.
  for (const platform of ["MacIntel", "Linux x86_64"]) {
    const context = await browser.newContext({ reducedMotion: "reduce" });
    const tab = await context.newPage();
    await tab.addInitScript(
      (value) => Object.defineProperty(navigator, "platform", { value }),
      platform,
    );
    await tab.goto(server.resolvedUrls.local[0]);
    await tab.locator(".search-btn").waitFor();
    for (const width of [1280, 390]) {
      await tab.setViewportSize({ width, height: 850 });
      const label =
        width === 390
          ? "Search"
          : platform === "MacIntel"
            ? "Search ⌘K"
            : "Search Ctrl K";
      assert.equal(
        await tab.getByRole("button", { name: label, exact: true }).count(),
        1,
        label,
      );
      const result = await new AxeBuilder({ page: tab })
        .include("#header")
        .analyze();
      issues.push(...result.violations.map((v) => [platform, width, v.id]));
    }
    await context.close();
    console.log(platform, "search names and header checks passed");
  }
  assert.deepEqual(issues, []);
} finally {
  await browser.close();
  await server.close();
}
