"""Compile the authored Python curriculum into a read-only site asset."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.tutorials.bank import TUTORIALS


def write(name, items):
    target = ROOT / 'src' / 'data' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(items, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if not target.exists() or target.read_text() != data:
        target.write_text(data)


def compile_course():
    items = list(chapters())
    # Keep long-form lessons out of the homepage and the search index.
    for chapter in items:
        sessions = {}
        for lesson in chapter["lessons"]:
            session = lesson.pop("session")
            # Search and the study dashboard need only the exercise goal and function name.
            exercise = lesson["exercise"]
            session["coding"] = {key: exercise.pop(key) for key in ("hint", "cases", "starter", "solution")}
            lesson["activity"] = session["experiment"]["title"]
            w = session["workshop"]
            lesson["workshop"] = f"{w['library']} · {w['title']}"
            sessions[lesson["slug"]] = session
        write(f"sessions/{chapter['id']}.json", sessions)
    write("course.json", items)
    # Keep code and explanations out of the initial load on other pages.
    fields = ("slug", "library", "chapter", "title", "summary", "alt", "lessons")
    write("tutorial-index.json", [{k: t[k] for k in fields} for t in TUTORIALS])
    write("tutorials.json", TUTORIALS)
    print(f"Compiled {len(TUTORIALS)} library tutorials")
    print(f"Compiled {len(items)} chapters with {sum(len(u['lessons']) for u in items)} lessons")


if __name__ == '__main__':
    compile_course()
