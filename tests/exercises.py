"""Execute every lesson in a fresh scope and validate its numerical problems."""
import contextlib
import io
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters

def verify():
    slugs = set()
    texts = set()
    drills = set()
    for number, unit in enumerate(chapters(), 1):
        assert number == unit['id']
        assert all(0 < i < number for i in unit["requires"])
        assert len(unit["lessons"]) == 6
        assert len(unit["milestones"]) == 3
        for title, url in unit["reading"]:
            assert title and url.startswith("https://")
        for lesson in unit["lessons"]:
            slug = lesson["slug"]
            assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug), slug
            assert slug not in slugs and all(lesson.values()), slug
            slugs.add(slug)
            assert len(set(lesson['choices'])) == 3
            for key in ['lead', 'why', 'worked', 'question', 'tryIt', 'code']:
                assert lesson[key] not in texts, (slug, key)
                texts.add(lesson[key])
            assert len(lesson["drills"]) == 4
            assert len(set(d[1] for d in lesson['drills'])) > 1, slug
            for prompt, result, reason in lesson["drills"]:
                assert math.isfinite(result) and reason and prompt not in drills, slug
                drills.add(prompt)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(compile(lesson["code"], f"{slug}.py", "exec"), {})
            assert 0 < len(out.getvalue().strip()) < 2000, slug
            if "--details" in sys.argv:
                print(slug, out.getvalue().strip().replace("\n", " | "))
    print(f"Passed {len(slugs)} Python examples, {len(slugs)} concept checks, {len(drills)} drill records")

if __name__ == '__main__':
    verify()
