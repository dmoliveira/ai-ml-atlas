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
    "chapter/11",
    "lesson/attention",
    "lab/2",
    "projects",
    "project/12",
    "labs",
    "learning",
    "guide",
    "community",
    "review",
  ];
  for (const theme of ["light", "dark"]) {
    if (theme === "dark") await page.click("[data-act=theme]");
    for (const path of paths) {
      await page.goto(server.resolvedUrls.local[0] + "#/" + path);
      await page.locator("#main h1").waitFor();
      if (path === "lab/2") {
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
  assert.deepEqual(issues, []);
} finally {
  await browser.close();
  await server.close();
}
