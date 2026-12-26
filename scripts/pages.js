// Publish real directories for GitHub Pages. Use paths relative to the course
// root so the same files also work under an arbitrary local preview prefix.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chapters, site, pad } from "../src/data.js";
import { routes, personal } from "../src/urls.js";
import { headMarkup } from "../src/metadata.js";
import { headerMarkup, footerMarkup, esc } from "../src/ui.js";
import { content } from "./static.js";

const shell = readFileSync("dist/index.html", "utf8");
function fill(html, match, replacement) {
  if (!html.includes(match)) throw Error("Missing page marker " + match);
  return html.replace(match, () => replacement);
}

const publicPaths = [];
for (const [key, path] of routes) {
  const base = "../".repeat(path.split("/").length - 1) || "./";
  let html = fill(shell, '<base href="/" />', `<base href="${base}">`);
  html = fill(html, "<head>", `<head data-route="${esc(key)}">`);
  html = fill(html, "<title data-page>AI/ML Atlas</title>", headMarkup(key));
  html = fill(html, 'href="#main"', `href="./${path}#main"`);
  for (const [tag, attrs, body] of [
    ["header", "", headerMarkup(key)],
    ["main", ' tabindex="-1"', await content(key)],
    ["footer", "", footerMarkup()],
  ]) {
    const opening = `<${tag} id="${tag}"${attrs}>`;
    html = fill(
      html,
      opening + "</" + tag + ">",
      opening + body + "</" + tag + ">",
    );
  }
  if (!personal.has(key)) publicPaths.push(path);
  const folder = join("dist", path);
  mkdirSync(folder, { recursive: true });
  writeFileSync(join(folder, "index.html"), html);
}
publicPaths.push(
  "reader/",
  ...chapters.map((c) => "reader/" + pad(c.id) + ".html"),
);
writeFileSync(
  "dist/sitemap.xml",
  `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${publicPaths.map((p) => "  <url><loc>" + esc(site + p) + "</loc></url>").join("\n")}
</urlset>
`,
);
// A missing directory must stay a real 404 even if it is many levels deep.
writeFileSync(
  "dist/404.html",
  `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
${headMarkup("missing")}<base href="${site}"><link rel="icon" href="icon.svg">
<style>body{font:1.12rem/1.6 system-ui;max-width:42rem;margin:8vh auto;padding:1.4rem;background:#fafbf9;color:#112b32}a{color:#006d63}img{width:100%;border-radius:1rem}</style></head>
<body><main><a href="./">AI/ML Atlas</a><h1>Page not found</h1>
<p>This address does not match a course page. Find a topic in the <a href="curriculum/">curriculum</a>, explore the <a href="labs/">labs</a> or open the <a href="reader/">reading edition</a>.</p>
<img src="art/atlas.webp" alt="A robot reading above an alpine lake"></main></body></html>`,
);
console.log(
  "Published",
  routes.size,
  "course pages and",
  publicPaths.length,
  "sitemap URLs.",
);
