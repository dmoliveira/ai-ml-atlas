"""Check every public programming task against good, empty and broken submissions."""
from importlib import import_module
from json import dumps, loads
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from curriculum import chapters
from public.python.grader import evaluate_json, matches

years = ["foundations", "classical", "deep", "advanced"]


def check(task):
    cases = task['cases']
    assert len(cases) >= 3 and len({c['call'] for c in cases}) == len(cases)
    assert task['goal'] and task['hint']
    payload = dumps({k: task[k] for k in ("entry", "cases")}, allow_nan=False)
    for label, source in [
        ('reference', task['solution']),
        ('starter', task['starter']),
        ('broken', task['starter'].replace('    pass\n', '    return 1 / 0\n'))
    ]:
        result = loads(evaluate_json(source, payload))
        assert len(result) == len(cases)
        if label == 'reference':
            for case, r in zip(cases, result):
                if not r["passed"]:
                    raise AssertionError((case['call'], r['actual'], case['display']))
        else:
            assert not all(r['passed'] for r in result)
    return len(cases)


if __name__ == "__main__":
    assert matches([0.3, [None, True]], (0.3, [None, True])) is False
    assert matches((0.1 + 0.2, [None, True]), [0.3, [None, True]])
    assert not matches(False, 0) and not matches(1, True)
    assert not matches(float("nan"), 1.5)
    assert not matches([], [1])
    count, total = 0, 0
    for year in sys.argv[1:] or years:
        tasks = import_module("curriculum.coding." + year).EXERCISES
        expected = [l['slug'] for c in chapters() if c['year'] == years.index(year)+1 for l in c['lessons']]
        assert list(tasks) == expected, (set(tasks) ^ set(expected))
        for name, t in tasks.items():
            total += check(t)
            count += 1
    print(f"Checked {count} coding tasks, {total} test cases and negative controls.")
