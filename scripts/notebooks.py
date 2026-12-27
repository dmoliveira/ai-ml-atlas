"""Rebuild portable Jupyter notebooks from lesson material and percent-cell scripts."""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from curriculum import chapters
from curriculum.tutorials.bank import TUTORIALS
from scripts.tutorial_books import tutorial_book
from scripts.casebooks import case_book, script
from scripts.session_books import annotated_example, study_session
from scripts.practice import practice_book, verify_practice
from scripts.workshop_books import workshop_book

site = "https://dmoliveira.github.io/ai-ml-atlas/"
base = [line.strip() for line in (root / "public/python/requirements.txt").read_text().splitlines()
        if line.strip() and not line.startswith("#")]
extras = {7: "xgboost>=3,<4", 9: "torch>=2.5,<3", 10: "torch>=2.5,<3",
          11: "torch>=2.5,<3", 12: "torch>=2.5,<3 transformers>=4.48,<5",
          13: "faiss-cpu>=1.10,<2", 14: "torch>=2.5,<3"}


def new_book(prefix):
    cells = []

    def add(source, code=False):
        cell = dict(cell_type="code" if code else "markdown", metadata={},
                    id=f"atlas-{prefix}-{len(cells):03}",
                    source=source.strip().splitlines(keepends=True))
        if code:
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    book = dict(nbformat=4, nbformat_minor=5, cells=cells, metadata={
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"}})
    return book, add


def notebook(c, practice=False, case=False):
    book, add = new_book(f"{c['id']:02}")
    if case:
        case_book(c, add, site)
        return book
    if practice:
        practice_book(c, add)
        verify_practice(c, book["cells"])
        return book

    i = c["id"]
    add(f"# {i:02} · {c['title']}\n\n{c['summary']}\n\n[Chapter]({site}{c['paths']['chapter']}) · "
        f"[Live lab]({site}{c['paths']['lab']}) · [Project]({site}{c['paths']['project']})\n\n"
        "Trace the first example, predict the experiment’s outcome and work through the three questions in each investigation. "
        "Run the standard Python cells to check your results. "
        "Use the cells in order for the project. Save a copy for your work.")
    for j, lesson in enumerate(c["lessons"], 1):
        add(f"## {j}. {lesson['title']}\n\n**{lesson['session']['goal']}**\n\n"
            f"{lesson['lead']}\n\n{lesson['why']}\n\n"
            f"**Rule**\n\n{lesson['rule']}\n\n**First example**\n\n{lesson['worked']}")
        add(lesson["code"], True)
        concept = lesson["concept"]
        choices = concept["repairs"][::-1] if concept["reverse"] else concept["repairs"]
        prompt, result, reason = lesson["drills"][0]
        walk = annotated_example(lesson)
        add(f"{walk}\n\n**Check your reasoning**\n\n{prompt}\n\n"
            f"<details><summary>Worked answer</summary>\n\n{reason} Answer = {result:g}.\n\n</details>\n\n"
            f"**{concept['term']}**\n\n{concept['definition']}\n\n"
            f"**Spot the mistake**\n\n{concept['claim']}\n\n1. {choices[0]}\n2. {choices[1]}\n\n"
            f"<details><summary>Check your diagnosis</summary>\n\n"
            f"Choice {1+int(concept['reverse'])}. {concept['explanation']}\n\n</details>\n\n"
            f"[More practice]({site}lessons/{lesson['slug']}/) · "
            f"[Related concept]({site}lessons/{concept['related']}/)")
        study_session(lesson, add)
    add(f"## Project · {c['project']}\n\n{c['brief']}\n\n" +
        "\n".join(f"{j}. {task}" for j, task in enumerate(c["milestones"], 1)) +
        "\n\nInstall missing packages in your own notebook kernel. The next cell is commented out by default. "
        "Restart the kernel after changing existing package versions. Use Python 3.12 for the tested environment.")
    deps = base + extras.get(i, "").split()
    add("# %pip install " + " ".join(f'"{s}"' for s in deps), True)
    script = (root/"public/python"/f"{i:02}.py").read_text()
    for block in re.split(r"^# %% ", script, flags=re.MULTILINE)[1:]:
        name, body = block.split("\n", 1)
        add("### " + name)
        add(body, True)
    add("## Compare and extend\n\n**One CPU run**\n\n" + c["observed"] +
        "\n\nValues can vary with versions and hardware.\n\n**Research question**\n\n" + c["extension"])
    add("# Implement one controlled change. Keep the original split and baseline for comparison.", True)
    add("### Your report\n\n- Hypothesis and metric\n- Data, seed and environment\n- Baseline vs. change\n"
        "- Evidence and a failure case\n- Limitations and next experiment\n\n"
        "### References\n\n" + "\n".join(f"- [{title}]({url})" for title,url in c['reading']))
    if i in (8, 10):
        add((root/"public/plots/CREDITS.md").read_text().splitlines()[-1])
    return book


def write(path, data):
    for cell in data["cells"]:
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), path.name, "exec")
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    write_text(path, text)


def write_text(path, text):
    if "--check" in sys.argv:
        if path.read_text() != text:
            raise SystemExit(f"Out of date: {path}. Run npm run notebooks.")
    elif not path.exists() or path.read_text() != text:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text)


if __name__ == "__main__":
    for c in chapters():
        name = f"{c['id']:02}.ipynb"
        write(root/"public/notebooks"/name, notebook(c))
        if "workshop" in c["lessons"][0]["session"]:
            book, add = new_book(f"workshops-{c['id']:02}")
            workshop_book(c, add, site, base + extras.get(c["id"], "").split())
            write(root/"public/notebooks/workshops"/name, book)
        write(root/"public/notebooks/practice"/name, notebook(c, practice=True))
        write(root/"public/notebooks/cases"/name, notebook(c, case=True))
        write_text(root/"public/python/cases"/f"{c['id']:02}.py", script(c))
    for tutorial in TUTORIALS:
        book, add = new_book(tutorial["slug"])
        tutorial_book(tutorial, add, site)
        write(root/"public/notebooks/tutorials"/(tutorial["slug"]+".ipynb"), book)
    print("Verified project, practice, workshop, case and tutorial notebooks, their code cells and standalone cases.")
