import test from "node:test";
import assert from "node:assert/strict";
import { href, routes, readRoute, routeOf, absolute } from "../src/urls.js";
import { byKey, site } from "../src/data.js";

test("Every stable study key has a unique, reversible public address", () => {
  const root = new URL(site);
  for (const key of byKey.keys()) assert(routes.has(key), key);
  for (const [key, path] of routes) {
    assert.match(path, /^(?:[a-z0-9-]+\/)*$/);
    assert.equal(absolute(key), site + path);
    for (const suffix of ["", "index.html", "?v=0.1,4"]) {
      const url = new URL(path + suffix, root);
      assert.equal(routeOf(url, root), key);
    }
    const old = readRoute(new URL("#/" + key + "?exercise=1", root), root);
    assert.equal(old.key, key);
    assert.equal(old.redirect, site + path + "?exercise=1");
  }
  assert.throws(() => href("missing"));
});
test("Aliases never take over the path, base directory or origin", () => {
  const root = new URL("https://example.com/course/");
  for (const relative of ["../", "https://example.net/course/", "missing/"]) {
    assert.equal(routeOf(new URL(relative, root), root), undefined);
  }
  for (const frag of [
    "#///example.net",
    "#/../../",
    "#/toString",
    "#/lesson/unknown",
  ]) {
    const { key, redirect } = readRoute(new URL(frag, root), root);
    assert.equal(key, null);
    assert.equal(redirect, undefined);
  }
  const { params, redirect } = readRoute(
    new URL("#/lab/2?v=0.3,8", root),
    root,
  );
  assert.equal(params.get("v"), "0.3,8");
  assert.equal(
    redirect,
    "https://example.com/course/labs/gradient-descent-3d/?v=0.3,8",
  );
});
