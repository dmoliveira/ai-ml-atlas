"""Run the Atlas practice cases in the browser worker or a local test process.

Only use this module with code you trust. These are public self-checks, not
a security sandbox or an exam system.
"""
import json
import math
from copy import deepcopy


def matches(actual, expected):
    if type(expected) in (int, float):
        return type(actual) in (int, float) and math.isclose(
            actual, expected, rel_tol=1e-6, abs_tol=1e-7)
    if isinstance(expected, list):
        return (isinstance(actual, (list, tuple)) and len(actual) == len(expected)
                and all(matches(a, b) for a, b in zip(actual, expected)))
    return type(actual) is type(expected) and actual == expected


def evaluate(source, entry, cases):
    local = {"__name__": "__exercise__"}
    exec(compile(source, "exercise.py", "exec"), local)
    fn = local.get(entry)
    if not callable(fn):
        raise ValueError(f"Define a function named {entry}. Check the spelling and indentation.")
    results = []
    for case in cases:
        try:
            value = fn(*deepcopy(case["args"]))
            passed = matches(value, case["expected"])
            actual = repr(value)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
            passed = False
        results.append(dict(passed=passed, actual=actual[:300]))
    return results


def evaluate_json(source, task):
    data = json.loads(task)
    return json.dumps(evaluate(source, data["entry"], data["cases"]))
