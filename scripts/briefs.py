"""Produce standalone Markdown worksheets from the semester challenges."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.capstones import CAPSTONES

BASE = "https://dmoliveira.github.io/ai-ml-atlas/"
FOLDER = ROOT / "public" / "semesters"


def worksheet(number, units, study):
    links = "\n".join(
        f"- [Project {c['id']:02} · {c['project']}]({BASE}{c['paths']['project']}) "
        f"([Python]({BASE}python/{c['id']:02}.py), "
        f"[notebook]({BASE}notebooks/{c['id']:02}.ipynb))"
        for c in units
    )
    return f"""# Semester {number} · {study['title']}

[Open this investigation on AI/ML Atlas]({BASE}guide/?semester={number})

{study['question']}

## Starting material

{links}

## Week 13 · Plan before looking at test outcomes

{study['prepare']}

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

{study['experiment']}

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

{study['evidence']}

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

{study['peer']}

Ask a classmate to repeat one result from your instructions. For solo study, rerun it from a fresh directory.
Remove personal paths, secrets and private data before sharing.

**What the reviewer could reproduce …**

**What I changed after review …**

Award 0 for missing evidence, 1 for partial evidence and 2 for a clear demonstration.
An experiment with a negative result can earn all ten points.

| Criterion | Score out of 2 | Evidence or next improvement |
| --- | --- | --- |
| Testable question and prediction | | |
| Reproducible baseline | | |
| Controlled comparison | | |
| Interpretation of a figure | | |
| Limitation and follow-up | | |

## Optional extension

{study['extend']}

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    units = list(chapters())
    assert len(CAPSTONES) * 2 == len(units)
    assert len({s["title"] for s in CAPSTONES}) == len(CAPSTONES)
    if not check:
        FOLDER.mkdir(exist_ok=True)
    for n, study in enumerate(CAPSTONES, 1):
        pair = units[n * 2 - 2:n * 2]
        assert all(c["semester"] == n for c in pair)
        assert pair[1]["capstone"] == study and pair[0]["capstone"] is None
        assert all(study.values())
        path = FOLDER / f"atlas-semester-{n:02}.md"
        text = worksheet(n, pair, study)
        if check:
            assert path.read_text(encoding="utf-8") == text, f"Regenerate {path.name} with npm run briefs"
        else:
            path.write_text(text, encoding="utf-8")
    print(f"{'Verified' if check else 'Wrote'} {len(CAPSTONES)} semester worksheets and project links.")


if __name__ == "__main__":
    main()
