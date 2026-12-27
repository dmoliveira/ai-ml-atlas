"""Guided investigations and annotated Python examples for each lesson."""
from importlib import import_module
from pathlib import Path


def checkpoint(title, context, prompt, result, hint, *solution):
    return dict(title=title, context=context, prompt=prompt, result=result, hint=hint, solution=solution)


def trace(output, change, *annotations):
    """An annotation ends at the given line of the original example, inclusive."""
    return dict(output=output, change=change, annotations=annotations)


def investigation(title, introduction, columns, rows, checks, extension, code, walkthrough):
    """The independent Python calculation produces the three answers in order."""
    return dict(title=title, introduction=introduction, columns=columns,
                rows=[[str(v) for v in row] for row in rows],
                checks=checks, extension=extension,
                code=code.strip() + '\n\nfor step, result in enumerate(answers, 1):\n'
                '    print(f"Step {step}", round(result, 6))\n',
                trace=walkthrough)


def attach(chapter, lessons, sessions):
    if not Path(__file__).with_name(chapter + ".py").exists():
        return
    studies = import_module(f"{__name__}.{chapter}").STUDIES
    if studies.keys() != sessions.keys():
        raise ValueError(f"Mismatched investigation identifiers in {chapter}")
    for lesson in lessons:
        slug = lesson["slug"]
        study = studies[slug].copy()
        lines = lesson["code"].splitlines(keepends=True)
        walkthrough = study.pop("trace").copy()
        parts = []
        start = 0
        for end, explanation in walkthrough.pop("annotations"):
            if not start < end <= len(lines):
                raise ValueError(f"Invalid code range for {slug}")
            parts.append(dict(code="".join(lines[start:end]).strip("\n"), text=explanation))
            start = end
        if start != len(lines):
            raise ValueError(f"Incomplete example annotation for {slug}")
        sessions[slug]["trace"] = dict(walkthrough, parts=parts)
        sessions[slug]["investigation"] = study
