"""Produce a self-contained library workbook for each chapter."""
from ast import Import, ImportFrom, parse

from scripts.session_books import table


def packages(items, requirements):
    names = {"sklearn": "scikit-learn", "faiss": "faiss-cpu"}
    needed = set()
    for item in items:
        for node in parse(item["code"]).body:
            if isinstance(node, Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ImportFrom):
                modules = [node.module]
            else:
                continue
            for module in modules:
                top = module.split(".")[0]
                needed.add(names.get(top, top))
    return [spec for spec in requirements if spec.split(">=")[0] in needed]


def workshop_book(chapter, add, site, requirements):
    lessons = chapter["lessons"]
    items = [lesson["session"]["workshop"] for lesson in lessons]
    deps = packages(items, requirements)
    add(f"# {chapter['title']} · Python workshops\n\n"
        "Each exercise runs independently on a CPU. Read the question and make a prediction before "
        "running its code. The output gives the setting followed by the two measurements in the "
        "order shown in the reference table. Change one input at a time and compare the results.\n\n"
        "Use Python 3.12. If you need the libraries, uncomment the installation cell and restart "
        "the kernel after installation. Save a copy before editing.")
    add("# %pip install " + " ".join(f'"{dep}"' for dep in deps), True)
    for n, (lesson, item) in enumerate(zip(lessons, items), 1):
        title, lib = item["title"], item["library"]
        url = f"{site}lessons/{lesson['slug']}/#workshop"
        intro = "\n\n".join(item["introduction"])
        choices = "\n".join(f"- {row[0]}" for row in item["rows"])
        add(f"## {n}. {title}\n\n[{lib} · {lesson['title']}]({url})\n\n"
            f"{intro}\n\n**{item['prompt']}**\n\n{choices}\n\n"
            f"<details><summary>Hint</summary>\n\n{item['hint']}\n\n</details>")
        add(item["code"], True)
        result = {"columns": item["columns"], "rows": [[str(x) for x in row] for row in item["rows"]]}
        choice = item["rows"][item["correct"]][0]
        explanation = "\n\n".join(item["explanation"])
        prompt, *answer = item["extension"]
        solution = "\n\n".join(answer)
        add(f"<details><summary>Compare your results</summary>\n\n{table(result)}\n\n"
            f"**{choice}**\n\n{explanation}\n\n</details>\n\n"
            f"### Try a change\n\n{prompt}\n\n"
            f"<details><summary>Check your reasoning</summary>\n\n{solution}\n\n</details>")
