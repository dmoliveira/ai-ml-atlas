"""Course authors write one Python module per chapter. No build dependencies."""
from pathlib import Path
import runpy

from .outcomes import OUTCOMES
from .previews import PREVIEWS
from .addresses import paths
from .coding import exercises
from .concepts.bank import lookup
from .concepts.titles import PROJECTS
from .capstones import CAPSTONES
from .cases.bank import study
from .discussion.bank import QUESTIONS
from .sessions import sessions_for
from .investigations import attach
from .workshops import attach as attach_workshops


def L(slug, title, lead, why, rule, worked, code, try_it, check, drills):
    """The first choice is correct. The client permutes choices before display."""
    question, right, other, third, reason = check
    return dict(slug=slug, title=title, lead=lead, why=why, rule=rule, worked=worked,
                code=code.strip() + "\n", tryIt=try_it, question=question,
                choices=[right, other, third], reason=reason, drills=drills)


def chapters():
    coding = exercises()
    for file in sorted(Path(__file__).parent.glob("[0-9][0-9]_*.py")):
        fields = runpy.run_path(str(file))
        number = int(file.name[:2])
        observed, extension = OUTCOMES[number-1]
        sessions = sessions_for(file.stem, fields["lessons"])
        attach(file.stem, fields["lessons"], sessions)
        attach_workshops(file.stem, sessions)
        for lesson in fields["lessons"]:
            lesson["session"] = sessions[lesson["slug"]]
            lesson["exercise"] = coding[lesson["slug"]]
            lesson["concept"] = lookup(number, lesson["slug"])
        case = study(number)
        addresses = paths(number)
        addresses["case"] = f"case-studies/{case['slug']}/"
        yield dict(id=number, paths=addresses, projectDescription=PROJECTS[number-1],
                   caseStudy=case, preview=PREVIEWS[number], discussion=QUESTIONS[number],
                   observed=observed, extension=extension, year=(number - 1) // 4 + 1,
                   semester=(number - 1) // 2 + 1,
                   capstone=CAPSTONES[number // 2 - 1] if number % 2 == 0 else None,
                   **{k: fields[k] for k in (
                       "title", "summary", "libraries", "requires", "reading",
                       "project", "brief", "milestones", "lessons")})
