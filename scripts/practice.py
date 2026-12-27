"""Portable practice books. Learners only need Jupyter with a Python kernel."""
from contextlib import redirect_stdout
from inspect import getsource
from io import StringIO
from public.python.grader import matches
from scripts.session_books import guided_study, question


def check(function, cases):
    """Compare lists, Booleans and numbers with the same rules as the website."""
    passed = 0
    for args, expected in cases:
        signature = function.__name__ + "(" + ", ".join(map(repr, args)) + ")"
        try:
            actual = function(*args)
            ok = matches(actual, expected)
        except Exception as error:
            actual = f"{type(error).__name__} {error}"
            ok = False
        print("✓" if ok else "×", signature, "→", actual, "  expected", expected)
        passed += int(ok)
    print(f"{passed}/{len(cases)} cases passed")
    return passed == len(cases)


def practice_book(c, add):
    add(f"# {c['id']:02} · {c['title']} · Coding practice\n\n"
        "Six coding exercises and six guided investigations for a Python 3 kernel. "
        "For the coding exercises, run the first code cell once. Replace each "
        "starter function’s pass statement and rerun the cell to test your work. Save a copy "
        "before editing. These checks work offline. They do not update your browser record.\n\n"
        "An initially failing case is expected. Returning None can already satisfy a few "
        "boundary cases. Try one extra edge case of your own before opening a solution.\n\n"
        "For each investigation, use the table to work out three answers. Open the hints as needed. "
        "Copy the calculation into a new code cell to check your work.")
    add("import math\n\n" + getsource(matches) + "\n" + getsource(check), True)
    for j, lesson in enumerate(c["lessons"], 1):
        t = lesson["exercise"]
        url = "https://dmoliveira.github.io/ai-ml-atlas/lessons/" + lesson["slug"] + "/?exercise=1"
        add(f"## {j}. {lesson['title']}\n\n{t['goal']}\n\n"
            f"[Open this exercise on the course site]({url})\n\n"
            f"<details><summary>Hint</summary>\n\n{t['hint']}\n\n</details>")
        tests = "\n".join(f"    ({case['args']!r}, {case['expected']!r})," for case in t["cases"])
        add(t["starter"] + f"\ncases = [\n{tests}\n]\npassed = check({t['entry']}, cases)", True)
        fence = chr(96) * 3
        add("<details><summary>Compare with a working solution</summary>\n\n"
            f"{fence}python\n{t['solution']}{fence}\n\n</details>")
        add(question(lesson["session"]["problem"]))
        guided_study(lesson, add, practice=True)
    add("## Reflect\n\nWhich input exposed a bug in your reasoning? Write a new test that "
        "distinguishes your first attempt from the corrected one. State one assumption your "
        "function makes about the input.")


def verify_practice(c, cells):
    """Execute every practice cell in both its starter and solved forms."""
    sources = ["".join(cell["source"]) for cell in cells if cell["cell_type"] == "code"]
    assert len(sources) == len(c["lessons"]) + 1
    for solved in (False, True):
        scope = {}
        exec(sources[0], scope)
        with redirect_stdout(StringIO()):
            for lesson, source in zip(c["lessons"], sources[1:]):
                task = lesson["exercise"]
                assert task["starter"] in source
                if solved:
                    source = source.replace(task["starter"], task["solution"], 1)
                exec(source, scope)
                assert scope["passed"] is solved, lesson["slug"]
