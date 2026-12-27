"""Applied exercises with reference measurements from real Python libraries."""
from importlib import import_module
from pathlib import Path


def workshop(library, title, introduction, columns, rows, question, extension, code):
    prompt, hint, choice, *explanation = question
    settings = [name for name, _, _ in rows]
    return dict(
        library=library, title=title, introduction=introduction,
        columns=columns, rows=rows, prompt=prompt, hint=hint, correct=settings.index(choice),
        explanation=explanation, extension=extension,
        code=code.strip() + '\n\nfor setting, first, second in rows:\n'
        '    print(setting, round(float(first), 4), round(float(second), 4), sep=" | ")\n',
    )


def attach(chapter, sessions):
    if not Path(__file__).with_name(chapter + ".py").exists():
        return
    workshops = import_module(f"{__name__}.{chapter}").WORKSHOPS
    if workshops.keys() != sessions.keys():
        raise ValueError(f"Mismatched workshop identifiers in {chapter}")
    for slug, item in workshops.items():
        sessions[slug]["workshop"] = item
