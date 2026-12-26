"""Compile the authored Python curriculum into a read-only site asset."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters


def compile_course():
    items = list(chapters())
    target = ROOT / 'src' / 'data' / 'course.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(items, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if not target.exists() or target.read_text() != data:
        target.write_text(data)
    print(f"Compiled {len(items)} chapters with {sum(len(u['lessons']) for u in items)} lessons")


if __name__ == '__main__':
    compile_course()
