"""Long-form lesson material, keyed by the stable lesson slug."""

from importlib import import_module
from pathlib import Path


def session(goal, theory, example, experiment, problem):
    return dict(goal=goal, theory=theory, example=example, experiment=experiment, problem=problem)


def explain(title, *paragraphs):
    return dict(title=title, paragraphs=paragraphs)


def worked(title, setup, steps, insight):
    return dict(title=title, setup=setup, steps=steps, insight=insight)


def experiment(title, predict, code, columns, rows, interpretation, change):
    """Each row is one printed line. Keep display precision explicit."""
    return dict(title=title, predict=predict, code=code.strip() + "\n",
                columns=columns, rows=[[str(value) for value in row] for row in rows],
                interpretation=interpretation, change=change)


def problem(title, prompt, hint, *solution):
    return dict(title=title, prompt=prompt, hint=hint, solution=solution)


def sessions_for(chapter, lessons):
    """Load the chapter's material and check its one-to-one correspondence."""
    if not Path(__file__).with_name(chapter + ".py").exists():
        return {}
    sessions = import_module(f"{__name__}.{chapter}").SESSIONS
    if sessions.keys() != {lesson["slug"] for lesson in lessons}:
        raise ValueError(f"Mismatched lesson identifiers in {chapter}")
    return sessions
