"""Rebuild portable Jupyter notebooks from lesson material and percent-cell scripts."""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from curriculum import chapters

site = "https://dmoliveira.github.io/ai-ml-atlas/"
extras = {7: "xgboost>=3,<4", 9: "torch>=2.5,<3", 10: "torch>=2.5,<3",
          11: "torch>=2.5,<3", 12: "torch>=2.5,<3 transformers>=4.48,<5",
          13: "faiss-cpu>=1.10,<2", 14: "torch>=2.5,<3"}


def notebook(c):
    cells = []

    def add(source, code=False):
        cell = dict(cell_type="code" if code else "markdown", metadata={},
                    id=f"atlas-{c['id']:02}-{len(cells):03}",
                    source=source.strip().splitlines(keepends=True))
        if code:
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    i = c["id"]
    add(f"# {i:02} · {c['title']}\n\n{c['summary']}\n\n[Chapter]({site}#/chapter/{i}) · "
        f"[Live lab]({site}#/lab/{i}) · [Project]({site}#/project/{i})\n\n"
        "The first six experiments use the Python standard library. Predict each result before running it. "
        "Use the cells in order for the project. Save a copy for your work.")
    for j, lesson in enumerate(c["lessons"], 1):
        add(f"## {j}. {lesson['title']}\n\n{lesson['lead']}\n\n{lesson['why']}\n\n"
            f"**Rule**\n\n{lesson['rule']}\n\n**Worked example**\n\n{lesson['worked']}")
        add(lesson["code"], True)
        prompt, result, reason = lesson["drills"][0]
        add(f"**Change one thing**\n\n{lesson['tryIt']}\n\n**Check your reasoning**\n\n{prompt}\n\n"
            f"<details><summary>Worked answer</summary>\n\n{reason} Answer = {result:g}.\n\n</details>\n\n"
            f"[More practice]({site}#/lesson/{lesson['slug']})")
    add(f"## Project · {c['project']}\n\n{c['brief']}\n\n" +
        "\n".join(f"{j}. {task}" for j, task in enumerate(c["milestones"], 1)) +
        "\n\nInstall missing packages in your own notebook kernel. The next cell is commented out by default. "
        "Restart the kernel after changing existing package versions. Use Python 3.12 for the tested environment.")
    deps = ["numpy>=2,<3", "matplotlib>=3.9,<4", "pandas>=2.2,<4", "scipy>=1.14,<2",
            "scikit-learn>=1.6,<2", "networkx>=3.2,<4"] + extras.get(i, "").split()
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
    return dict(nbformat=4, nbformat_minor=5, cells=cells, metadata={
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"}})


if __name__ == "__main__":
    for c in chapters():
        path = root/f"public/notebooks/{c['id']:02}.ipynb"
        nb = notebook(c)
        data = json.dumps(nb, ensure_ascii=False, indent=1) + "\n"
        for cell in nb["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), path.name, "exec")
        if "--check" in sys.argv:
            if path.read_text() != data:
                raise SystemExit(f"Out of date: {path}. Run npm run notebooks.")
        else:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(data)
    print("Notebook sources and executable cells verified.")
