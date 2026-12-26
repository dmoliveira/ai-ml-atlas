import { chapters, tutorials, site } from "./data.js";

// Saved records refer to stable keys. Never infer new URLs from editable titles.
export const routes = new Map([["", ""]]);
for (const name of [
  "curriculum",
  "labs",
  "projects",
  "guide",
  "community",
  "glossary",
  "case-studies",
  "tutorials",
  "learning",
  "review",
])
  routes.set(name, name + "/");
for (const c of chapters) {
  for (const [kind, path] of Object.entries(c.paths))
    routes.set(kind + "/" + c.id, path);
  for (const l of c.lessons)
    routes.set("lesson/" + l.slug, "lessons/" + l.slug + "/");
}
for (const t of tutorials) routes.set(t.key, "tutorials/" + t.slug + "/");
const reverse = new Map([...routes].map(([key, value]) => [value, key]));
if (routes.size !== reverse.size) throw Error("Duplicate public URLs");
export const personal = new Set(["learning", "review"]);

export function href(route) {
  const [key, query] = route.split("?");
  if (!routes.has(key)) throw Error("Unknown route " + key);
  return "./" + routes.get(key) + (query ? "?" + query : "");
}
export const absolute = (route) => new URL(href(route), site).href;

export function routeOf(url, root) {
  if (url.origin !== root.origin || !url.pathname.startsWith(root.pathname))
    return;
  const path = url.pathname
    .slice(root.pathname.length)
    .replace(/(^|\/)index\.html$/, "$1");
  return reverse.get(path);
}

// Support URLs in the first edition and existing saved experiment links.
export function readRoute(url, root) {
  if (url.hash.startsWith("#/")) {
    const [key, query] = url.hash.slice(2).split("?");
    if (routes.has(key)) {
      const target = new URL(href(key), root);
      // Set search separately. Fragments must never control the URL's origin or path.
      target.search = query || "";
      return { key, params: target.searchParams, redirect: target.href };
    }
    return { key: null, params: new URLSearchParams() };
  }
  return { key: routeOf(url, root) ?? null, params: url.searchParams };
}
