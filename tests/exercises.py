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

def verify_investigation(lesson):
    slug = lesson["slug"]
    study = lesson["session"]["investigation"]
    trace = lesson["session"]["trace"]
    assert len(trace["parts"]) >= 2 and trace["change"], slug
    assert all(part["text"] and part["code"] for part in trace["parts"]), slug
    assert len(study["introduction"]) >= 2 and len(study["extension"]) >= 3, slug
    assert len(study["rows"]) >= 2 and all(len(row) == len(study["columns"]) for row in study["rows"]), slug
    assert len(study["checks"]) == 3, slug
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(study["code"], f"{slug}-investigation.py", "exec"), scope)
    assert len(scope["answers"]) == len(study["checks"]), slug
    for check, computed in zip(study["checks"], scope["answers"]):
        assert all(check[key] for key in ("context", "prompt", "hint", "solution")), slug
        assert math.isclose(check["result"], computed, abs_tol=1e-8), (slug, check["result"], computed)


def verify_session(lesson):
    slug = lesson["slug"]
    session = lesson["session"]
    for part in ("theory", "example", "experiment", "problem"):
        section = session[part]
        assert all(section.values()), (slug, part)
    assert session["goal"].strip(), slug
    assert len(session["theory"]["paragraphs"]) >= 2, slug
    assert len(session["example"]["steps"]) >= 3, slug
    assert len(session["problem"]["solution"]) >= 2, slug
    experiment = session["experiment"]
    rows = experiment["rows"]
    assert len(rows) >= 2 and all(len(r) == len(experiment["columns"]) for r in rows), slug
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(experiment["code"], f"{slug}-experiment.py", "exec"), {})
    expected = [" | ".join(row) for row in rows]
    assert out.getvalue().splitlines() == expected, (slug, out.getvalue(), expected)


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
            verify_session(lesson)
            verify_investigation(lesson)
            assert out.getvalue().strip() == lesson["session"]["trace"]["output"], slug
            if "--details" in sys.argv:
                print(slug, out.getvalue().strip().replace("\n", " | "))
    print(f"Matched {len(slugs)} original program traces and {len(slugs)} investigations with all three answers.")
    print(f"Matched {len(slugs)} additional Python experiments with their reference tables.")
    print(f"Passed {len(slugs)} Python examples, {len(slugs)} concept checks, {len(drills)} drill records")

if __name__ == '__main__':
    verify()
