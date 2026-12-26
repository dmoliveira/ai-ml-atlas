"""Verify the produced archive independently of the site router and app state."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import posixpath
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from scripts.assets import materials
from scripts.reader import PACK


class Page(HTMLParser):
    def __init__(self, data):
        super().__init__()
        self.ids = set()
        self.paths = []
        self.captions = []
        self.canonicals = []
        self.feed(data.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        assert tag not in {"script", "iframe"}
        attrs = dict(attributes)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, attrs["id"]
            self.ids.add(attrs["id"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs["href"])
            return  # Reference only. The reader must never fetch an external asset.
        if tag == "track":
            assert attrs["src"].startswith("data:text/vtt;base64,")
            self.captions.append(b64decode(attrs["src"].split(",", 1)[1], validate=True))
            return
        for k in ("src", "href", "poster"):
            if k in attrs:
                self.paths.append(attrs[k])
                if k != "href" or tag == "link":
                    assert not urlsplit(attrs[k]).scheme, (tag, attrs[k])


def check_links(pages, names):
    n = 0
    for source, page in pages.items():
        for href in page.paths:
            dest = urlsplit(href)
            if dest.scheme == "https":
                continue
            assert not dest.scheme and not dest.netloc
            target = (posixpath.normpath(posixpath.join(posixpath.dirname(source), dest.path))
                      if dest.path else source)
            assert target in names, (source, href)
            if dest.fragment:
                assert dest.fragment in pages[target].ids, (source, href)
            n += 1
    return n


def main():
    dist = ROOT / "dist"
    units = list(chapters())
    with ZipFile(dist / PACK) as z:
        names = set(z.namelist())
        assert len(names) == len(z.namelist()) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts and
                   "\\" not in n and "__pycache__" not in n for n in names)
        assert names == {"index.html", "README.txt", "LICENSE", "reader/reader.css", "reader/index.html",
                          *(f"reader/{c['id']:02}.html" for c in units), *materials(units)}
        for name in names - {"index.html", "LICENSE", "README.txt"}:
            assert z.read(name) == (dist / name).read_bytes(), name
        pages = {p: Page(z.read(p)) for p in names if p.endswith(".html")}
        for name, page in pages.items():
            leaf = "" if name.endswith("index.html") else name.split("/")[-1]
            assert page.canonicals == ["https://dmoliveira.github.io/ai-ml-atlas/reader/" + leaf]
        n = check_links(pages, names)
        for c in units:
            i = c["id"]
            page = pages[f"reader/{i:02}.html"]
            assert page.captions == [z.read(f"video/{i}.vtt")]
            for l in c["lessons"]:
                assert {l["slug"], "key-" + l["slug"]}.issubset(page.ids)
        print(f"Checked {len(names)} archive entries, {n} local links, all audio introductions and 16 caption tracks.", flush=True)
        if "--browser" in sys.argv:
            with TemporaryDirectory(prefix="Atlas offline test ") as temp:
                z.extractall(temp)
                subprocess.run(["node", "tests/reader.js", temp], check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
