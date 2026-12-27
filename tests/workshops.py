"""Validate all workshop material. Use --execute with the course libraries installed."""
import argparse
import contextlib
import io
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters


def verify(lesson, execute):
    slug = lesson["slug"]
    item = lesson["session"]["workshop"]
    assert all(item[field] for field in ("library", "title", "prompt", "hint", "explanation")), slug
    assert len(item["introduction"]) >= 2 and len(item["extension"]) >= 2, slug
    assert len(item["columns"]) == 3, slug
    rows = item["rows"]
    assert 3 <= len(rows) <= 6 and len({row[0] for row in rows}) == len(rows), slug
    assert 0 <= item["correct"] < len(rows), slug
    for label, first, second in rows:
        assert label and isinstance(label, str) and "|" not in label, slug
        assert math.isfinite(first) and math.isfinite(second), slug
    program = compile(item["code"], f"{slug}-workshop.py", "exec")
    if not execute:
        return
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        exec(program, {})
    actual = [line.split(" | ") for line in output.getvalue().splitlines()]
    assert len(actual) == len(rows), (slug, actual)
    for (name, a, b), (label, x, y) in zip(actual, rows):
        assert name == label and float(a) == x and float(b) == y, (slug, (name, a, b), (label, x, y))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapters", nargs="*", type=int, default=list(range(1, 17)))
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    n = 0
    for chapter in chapters():
        if chapter["id"] not in args.chapters:
            continue
        for lesson in chapter["lessons"]:
            if "workshop" not in lesson["session"]:
                continue
            verify(lesson, args.execute)
            n += 1
        if args.execute:
            print(f"Checked {chapter['id']:02} · {chapter['title']}", flush=True)
    print(f"Checked {n} Python workshops" + (" against the reference measurements." if args.execute else "."))


if __name__ == "__main__":
    main()
