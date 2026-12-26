"""Small function-writing exercises with public inputs and independent expected values."""
from inspect import cleandoc
from textwrap import indent


def task(signature, goal, hint, body, cases):
    """The last item of each case is the expected return value."""
    header = f"def {signature}:\n"
    name = signature.split("(")[0]
    checks = []
    for *args, expected in cases:
        call = name + "(" + ", ".join(map(repr, args)) + ")"
        checks.append(dict(args=args, call=call, expected=expected, display=repr(expected)))
    return dict(entry=name, goal=goal, hint=hint, cases=checks,
                starter=header + "    # Replace pass with your code.\n    pass\n",
                solution=header + indent(cleandoc(body), "    ") + "\n")


def exercises():
    """Load course-year collections only after the shared task helper exists."""
    from . import foundations, classical, deep, advanced
    return {key: value for year in (foundations, classical, deep, advanced)
            for key, value in year.EXERCISES.items()}
