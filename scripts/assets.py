"""Publish only files the course uses, even if the public tree has local caches."""
from pathlib import Path
from shutil import copyfile
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.tutorials.bank import TUTORIALS

PUBLIC = ROOT / "public"
OUTPUT = ROOT / "dist"


def materials(units):
    yield "icon.svg"
    yield "art/atlas.webp"
    yield "plots/CREDITS.md"
    yield "python/requirements.txt"
    yield "python/requirements-all.txt"
    yield "python/grader.py"
    for t in TUTORIALS:
        slug = t["slug"]
        yield f"plots/tutorials/{slug}.png"
        yield f"notebooks/tutorials/{slug}.ipynb"
        yield f"python/tutorials/{slug}.py"
    for c in units:
        n = c["id"]
        yield f"art/{n}.webp"
        yield f"notebooks/{n:02}.ipynb"
        yield f"notebooks/practice/{n:02}.ipynb"
        if "workshop" in c["lessons"][0]["session"]:
            yield f"notebooks/workshops/{n:02}.ipynb"
        yield f"notebooks/cases/{n:02}.ipynb"
        yield f"python/cases/{n:02}.py"
        yield f"python/{n:02}.py"
        yield f"plots/{n:02}.png"
        for extension in ("mp4", "vtt", "webp"):
            yield f"video/{n}.{extension}"
        for lesson in c["lessons"]:
            yield f"audio/{lesson['slug']}.mp3"
        if c["capstone"]:
            yield f"semesters/atlas-semester-{c['semester']:02}.md"


def browser_files():
    yield "art/small/atlas.webp"
    for n in range(1, 17):
        yield f"art/small/{n}.webp"
    yield "python-worker.js"
    for name in ("cpython", "dm-sans", "jetbrains-mono", "lucide", "manrope", "pyodide"):
        yield f"licenses/{name}.txt"
    for name in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"):
        yield f"runtime/{name}"


def publish():
    if not (OUTPUT / "index.html").is_file():
        raise RuntimeError("Build the application with Vite first.")
    files = [*materials(chapters()), *browser_files()]
    for relative in files:
        source = PUBLIC / relative
        if not source.resolve().is_relative_to(PUBLIC.resolve()) or not source.is_file():
            raise FileNotFoundError(relative)
        dest = OUTPUT / relative
        dest.parent.mkdir(exist_ok=True, parents=True)
        copyfile(source, dest)
    print(f"Copied {len(files)} declared course assets.")


if __name__ == "__main__":
    publish()
