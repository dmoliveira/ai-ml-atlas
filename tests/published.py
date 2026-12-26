"""Read-only comparison of a fresh production build with its GitHub Pages deployment.

Run manually after a successful Pages deployment, from the exact checkout it used.
By default check the HTML, sitemap and a missing route. Add --assets for every file.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from filecmp import cmp
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1] / "dist"
SITE = "https://dmoliveira.github.io/ai-ml-atlas/"


def check(path, missing=False):
    address = path.relative_to(ROOT).as_posix()
    if path.name == "index.html":
        address = address.removesuffix("index.html")
    if missing:
        address = "missing/no-such-lesson/"
    with TemporaryDirectory(prefix="atlas-page-") as tmp:
        output = Path(tmp) / "response"
        status = check_output(
            [
                "curl",
                "--silent",
                "--show-error",
                "--compressed",
                "--retry",
                "2",
                "--connect-timeout",
                "15",
                "--max-time",
                "600",
                "--header",
                "Cache-Control: no-cache",
                "--output",
                str(output),
                "--write-out",
                "%{http_code}",
                SITE + quote(address),
            ],
            text=True,
        )
        expected = "404" if missing else "200"
        if status != expected:
            raise ValueError(f"{address} returned HTTP {status}, expected {expected}")
        if not cmp(path, output, shallow=False):
            raise ValueError(f"{address} differs from {path.relative_to(ROOT)}")
    return path.stat().st_size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--assets", action="store_true", help="Include media, scripts, fonts and the ZIP"
    )
    args = parser.parse_args()
    if not (ROOT / "index.html").is_file() or not (ROOT / "sitemap.xml").is_file():
        parser.error("Run npm run build first.")
    paths = sorted(
        p
        for p in ROOT.rglob("*")
        if p.is_file() and (args.assets or p.suffix == ".html" or p.name == "sitemap.xml")
    )
    print(f"Checking {len(paths)} published files at {SITE}", flush=True)
    # Four concurrent GETs at most. A redirect to the home page must fail.
    with ThreadPoolExecutor(max_workers=4) as pool:
        total = sum(pool.map(check, paths))
    check(ROOT / "404.html", missing=True)
    print(
        f"Matched {len(paths)} files ({total:,} bytes). The unknown path returned the expected 404."
    )


if __name__ == "__main__":
    main()
