"""Small library tutorials. Keep the published script runnable as a normal Python file."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


def tutorial(slug, library, packages, chapter, lessons, title, summary, lead, rule,
             steps, caution, quiz, exercise, source):
    name = ROOT / "public" / "python" / "tutorials" / (slug + ".py")
    sections = re.split(r"^# %% (.+)$", name.read_text(), flags=re.MULTILINE)
    if len(sections) != 7 or len(steps) != 3:
        raise ValueError(f"Keep three numbered steps for {slug}")
    cells = []
    for j, (intro, output, explain) in enumerate(steps):
        code = sections[2*j + 2].strip()
        cells.append(dict(title=sections[2*j + 1], code=code, intro=intro,
                          output=output.strip(), explain=explain))
    question, choices, answer, feedback = quiz
    challenge, change, expected, why = exercise
    return dict(slug=slug, library=library, packages=packages, chapter=chapter,
                lessons=lessons, title=title, summary=summary, lead=lead, rule=rule,
                steps=cells, caution=caution, question=question, choices=choices,
                answer=answer, feedback=feedback, challenge=challenge, change=change,
                expected=expected, why=why, source=source)
