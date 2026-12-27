"""Render the extra reading, executable experiment and practice problem in Jupyter."""


def question(problem):
    solution = "\n\n".join(problem["solution"])
    return (
        f"### {problem['title']}\n\n{problem['prompt']}\n\n"
        f"<details><summary>Hint</summary>\n\n{problem['hint']}\n\n</details>\n\n"
        f"<details><summary>Worked solution</summary>\n\n{solution}\n\n</details>"
    )


def table(data):
    headings = data["columns"]
    rows = [headings, ["---"] * len(headings), *data["rows"]]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def annotated_example(lesson):
    trace = lesson["session"].get("trace")
    if not trace:
        return ""
    parts = "\n\n".join(f"```python\n{part['code'].rstrip()}\n```\n\n{part['text']}"
                        for part in trace["parts"])
    return (f"<details><summary>Trace the original program</summary>\n\n{parts}\n\n"
            f"**Expected output**\n\n```text\n{trace['output']}\n```\n\n</details>\n\n"
            f"**Change one thing**\n\n{lesson['tryIt']}\n\n"
            f"<details><summary>Check the change</summary>\n\n{trace['change']}\n\n</details>")


def guided_study(lesson, add, practice=False):
    study = lesson["session"].get("investigation")
    if not study:
        return
    opening = "\n\n".join(study["introduction"])
    checks = "\n\n".join(f"{q['context']}\n\n{question(q)}" for q in study["checks"])
    title, prompt, *solution = study["extension"]
    closing = "\n\n".join(solution)
    add(f"### {study['title']}\n\n{opening}\n\n{table(study)}\n\n"
        f"{checks}\n\n### {title}\n\n{prompt}\n\n"
        f"<details><summary>Compare your reasoning</summary>\n\n{closing}\n\n</details>")
    if practice:
        add(f"<details><summary>Check the calculation in Python</summary>\n\n"
            f"```python\n{study['code']}```\n\n</details>")
    else:
        add(study["code"], True)


def study_session(lesson, add):
    session = lesson["session"]
    theory, example = session["theory"], session["example"]
    activity = session["experiment"]
    paragraphs = "\n\n".join(theory["paragraphs"])
    steps = "\n".join(f"{i}. {text}" for i, text in enumerate(example["steps"], 1))
    add(
        f"### {theory['title']}\n\n{paragraphs}\n\n"
        f"### {example['title']}\n\n{example['setup']}\n\n{steps}\n\n{example['insight']}\n\n"
        f"### {activity['title']}\n\n{activity['predict']}"
    )
    add(activity["code"], True)
    add(
        f"<details><summary>Compare your results</summary>\n\n{table(activity)}\n\n"
        f"{activity['interpretation']}\n\n</details>\n\n"
        f"**Change the experiment**\n\n{activity['change']}\n\n"
        + question(session["problem"])
    )
    guided_study(lesson, add)
