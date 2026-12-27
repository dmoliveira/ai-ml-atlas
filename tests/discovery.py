"""Crawl the real HTML responses with no DOM, framework or network.

The site must also resolve on a non-root host where '/ai-ml-atlas/' is not
the preview base. Inspect the head separately from the human-readable body.
"""
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree
import json

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "dist"
SITE = "https://dmoliveira.github.io/ai-ml-atlas/"
MOUNT = "https://preview.example/path/atlas/"


class Page(HTMLParser):
    def __init__(self, source, address):
        super().__init__()
        self.address = self.base = address
        self.content = {k: [] for k in ["title", "h1", "main", "schema"]}
        self.links, self.assets, self.meta, self.canonical, self.ids = [], [], {}, [], set()
        self.active = set()
        self.route = None
        self.head = False
        self.feed(source)
        self.close()
        self.data = {k: " ".join("".join(v).split()) for k, v in self.content.items()}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "head":
            self.head = True
            self.route = attrs.get("data-route")
        if tag == "base":
            assert self.head
            self.base = urljoin(self.address, attrs["href"])
            assert self.base == MOUNT
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.address, attrs["id"])
            self.ids.add(attrs["id"])
        if tag == "script" and attrs.get("type") == "application/ld+json":
            assert self.head
            self.active.add("schema")
        if tag in ("main", "title", "h1"):
            assert tag not in self.active and not self.content[tag], (tag, self.address)
            self.active.add(tag)
        if tag == "a":
            assert attrs.get("href") and not attrs["href"].startswith("#/")
            self.links.append(urljoin(self.base, attrs["href"]))
        if tag == "img":
            assert "alt" in attrs, self.address
        if tag == "link" and attrs.get("rel") == "canonical":
            assert self.head
            self.canonical.append(attrs["href"])
        elif tag == "link" and "href" in attrs:
            self.assets.append(urljoin(self.base, attrs["href"]))
        if "srcset" in attrs:
            for variant in attrs["srcset"].split(","):
                self.assets.append(urljoin(self.base, variant.split()[0]))
        for attribute in ("src", "poster"):
            if attribute in attrs and not attrs[attribute].startswith("data:"):
                self.assets.append(urljoin(self.base, attrs[attribute]))
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                assert self.head and key not in self.meta, (key, self.address)
                self.meta[key] = attrs["content"]

    def handle_endtag(self, tag):
        if tag == "head":
            self.head = False
        if tag == "script":
            self.active.discard("schema")
        self.active.discard(tag)

    def handle_data(self, data):
        for key in self.active:
            self.content[key].append(data)


def page_path(path):
    return path[:-len("index.html")] if path.endswith("/index.html") or path == "index.html" else path


def audit():
    paths = [p for p in BUILD.rglob("*.html") if p.name != "404.html"]
    pages = {page_path(p.relative_to(BUILD).as_posix()):
             Page(p.read_text(), MOUNT + p.relative_to(BUILD).as_posix()) for p in paths}
    assert len(paths) == len(pages)
    missing = (BUILD / "404.html").read_text()
    assert "noindex" in missing and 'rel="canonical"' not in missing
    tree = ElementTree.parse(BUILD / "sitemap.xml")
    urls = [el.text for el in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    public = set(pages) - {"learning/", "review/"}
    assert len(urls) == len(set(urls))
    assert sorted(urls) == sorted(SITE + p for p in public)
    titles, descriptions, graph = set(), set(), {}
    checked = 0
    for path, page in pages.items():
        graph[path] = set()
        data, meta = page.data, page.meta
        assert data["title"] and data["h1"] and data["main"] and meta["description"], path
        for key, records in [(data["title"], titles), (meta["description"], descriptions)]:
            assert key not in records, (path, key)
            records.add(key)
        if path in public:
            assert "noindex" not in meta.get("robots", ""), path
            assert page.canonical == [SITE + path] == [meta["og:url"]], path
            assert data["title"] == meta["og:title"]
            assert meta["description"] == meta["og:description"]
            assert meta["og:image"].startswith(SITE) and meta["og:image:alt"]
            assert (BUILD / meta["og:image"][len(SITE):]).is_file()
            assert meta["twitter:card"] == "summary_large_image"
            assert len(data["main"]) > 200, path
            if not path.startswith("reader/"):
                schema = json.loads(data["schema"])
                assert schema["@context"] == "https://schema.org"
                if path:
                    resource, crumbs = schema["@graph"]
                    links = crumbs["itemListElement"]
                    assert crumbs["@type"] == "BreadcrumbList"
                    assert links[0]["item"] == SITE and links[-1]["item"] == SITE + path
                    assert len(links) >= 2
                    for n, link in enumerate(links, 1):
                        assert link["item"] in urls and link["position"] == n and link["name"]
                else:
                    resource = schema
                    assert resource["@type"] == "Course"
                    assert all(c["url"] in urls for c in resource["hasPart"])
                assert resource["url"] == SITE + path
                assert resource["description"] == meta["description"]
                assert resource["isAccessibleForFree"] is True
        else:
            assert "noindex" in meta["robots"] and not page.canonical and not data["schema"]
        for link in page.assets + page.links:
            if link.startswith(SITE):
                link = MOUNT + link[len(SITE):]
            if not link.startswith(MOUNT):
                assert link not in page.assets and urlsplit(link).scheme == "https" and not link.startswith("https://preview.example"), (path, link)
                continue
            checked += 1
            parsed = urlsplit(link[len(MOUNT):])
            dest = page_path(unquote(parsed.path))
            assert not parsed.fragment.startswith("/"), (path, link)
            if dest in pages:
                graph[path].add(dest)
                if parsed.fragment:
                    assert unquote(parsed.fragment) in pages[dest].ids, (path, dest, parsed.fragment)
            else:
                assert (BUILD / dest).is_file(), (path, link)
    # Private dashboards must never be the only path to a course page.
    depth, queue = {"": 0}, deque([""])
    while queue:
        src = queue.popleft()
        for dest in (graph[src] & public) - depth.keys():
            depth[dest] = depth[src] + 1
            queue.append(dest)
    assert depth.keys() == public, sorted(public - depth.keys())
    assert max(depth.values()) <= 2, {p: d for p, d in depth.items() if d > 2}
    units = json.loads((ROOT / "src/data/course.json").read_text())
    tutorials = json.loads((ROOT / "src/data/tutorials.json").read_text())
    for t in tutorials:
        path = "tutorials/" + t["slug"] + "/"
        page = pages[path]
        content = page.data["main"]
        assert path in graph["tutorials/"] and path in graph[""]
        assert path in graph[units[t["chapter"]-1]["paths"]["project"]]
        for slug in t["lessons"]:
            lesson_path = f"lessons/{slug}/"
            assert lesson_path in graph[path] and path in graph[lesson_path], (slug, path)
        assert page.meta["description"] == t["summary"]
        assert page.meta["og:image"] == SITE + "plots/tutorials/" + t["slug"] + ".png"
        assert page.meta["og:image:alt"] == t["alt"]
        for key in ("lead", "question", "change", "feedback", "challenge", "expected", "why"):
            assert " ".join(t[key].split()) in content, (path, key)
        for cell in t["steps"]:
            for key, value in cell.items():
                assert " ".join(value.split()) in content, (path, key)
    for c in units:
        q = c["discussion"]
        hub = c["paths"]["chapter"]
        assert pages[hub].meta["description"] == q["goal"]
        assert MOUNT + hub + "#discussion" in pages["community/"].links
        assert q["title"] in pages["community/"].data["main"]
        for p in (hub, f'reader/{c["id"]:02}.html'):
            assert "discussion" in pages[p].ids
            for key in ("title", "goal", "prompt", "change", "reasoning", "result"):
                assert q[key] in pages[p].data["main"], (p, key)
        sessions = json.loads((ROOT / f'src/data/sessions/{c["id"]}.json').read_text())
        assert sessions.keys() == {l["slug"] for l in c["lessons"]}
        reader = pages[f'reader/{c["id"]:02}.html']
        for l in c["lessons"]:
            slug = l["slug"]
            lesson = pages["lessons/" + slug + "/"]
            content = lesson.data["main"]
            session = sessions[slug]
            assert "session" not in l and "goal" not in l
            assert set(l["exercise"]) == {"entry", "goal"}
            assert set(session["coding"]) == {"hint", "cases", "starter", "solution"}
            assert " ".join(session["coding"]["starter"].split()) in content
            assert l["activity"] == session["experiment"]["title"]
            assert {"problem", "experiment"}.issubset(lesson.ids)
            assert {"problem-" + slug, "answer-" + slug}.issubset(reader.ids)
            for part in ("theory", "example", "experiment", "problem"):
                for field, value in session[part].items():
                    if field == "rows":
                        continue
                    lines = [value] if isinstance(value, str) else value
                    for line in lines:
                        text = " ".join(line.split())
                        assert text in content, (slug, part, field, line)
                        assert text in reader.data["main"], (slug, part, field, line)
            assert session["goal"] in content and session["goal"] in reader.data["main"]
            study = session["investigation"]
            trace = session["trace"]
            assert "investigation" in lesson.ids
            assert {"investigation-" + slug, "solution-" + slug}.issubset(reader.ids)
            texts = [study["title"], *study["introduction"], *study["extension"],
                     study["code"], trace["output"], trace["change"]]
            texts.extend(part["text"] for part in trace["parts"])
            for step in study["checks"]:
                texts.extend([step["title"], step["context"], step["prompt"], step["hint"], *step["solution"]])
            for value in texts:
                text = " ".join(value.split())
                assert text in content and text in reader.data["main"], (slug, text)
            w = session["workshop"]
            assert "workshop" in lesson.ids
            assert {"workshop-" + slug, "workshop-answer-" + slug}.issubset(reader.ids)
            assert l["workshop"] == f"{w['library']} · {w['title']}"
            texts = [w["title"], w["library"], w["code"], w["prompt"], w["hint"],
                     *w["introduction"], *w["explanation"], *w["extension"]]
            for value in texts:
                text = " ".join(value.split())
                assert text in content and text in reader.data["main"], (slug, text)
            for key in ("definition", "claim", "explanation"):
                assert l["concept"][key] in content, (l["slug"], key)
            assert pages["lessons/" + l["slug"] + "/"].meta["description"] == l["concept"]["definition"]
            for key in ("lead", "worked", "code", "question"):
                assert " ".join(l[key].split()) in content, (l["slug"], key)
        case = c["caseStudy"]
        case_path = c["paths"]["case"]
        case_text = pages[case_path].data["main"]
        assert case_path in graph["case-studies/"] and case_path in graph[c["paths"]["chapter"]]
        assert pages[case_path].meta["description"] == case["summary"]
        for key in ("question", "context", "method", "code", "result", "decision", "change", "answer"):
            assert " ".join(case[key].split()) in case_text, (case_path, key)
        for slug in case["lessons"]:
            assert f"lessons/{slug}/" in graph[case_path]
        assert c["observed"] in pages[c["paths"]["project"]].data["main"], c["id"]
        lab = pages[c["paths"]["lab"]]
        assert "Show the math" in lab.data["main"]
        assert lab.meta["description"] == c["preview"]["experiment"]
        for kind, file, alt in (
            ("lab", f'video/{c["id"]}.webp', c["preview"]["diagram"]),
            ("project", f'plots/{c["id"]:02}.png', c["observed"]),
            ("chapter", f'art/{c["id"]}.webp', c["preview"]["cover"]),
        ):
            page = pages[c["paths"][kind]]
            assert page.meta["og:image"] == SITE + file
            assert page.meta["og:image:alt"] == alt
    print(f"Verified {len(public)} discoverable pages, {len(pages)-len(public)} private views and {checked} internal references without JavaScript.")
    print(f"Every public page is reachable in {max(depth.values())} links or fewer from home.")


if __name__ == "__main__":
    audit()
