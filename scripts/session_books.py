"""Render the extra reading, executable experiment and practice problem in Jupyter."""


def question(problem):
    solution = "\n\n".join(problem["solution"])
    return (
        f"### {problem['title']}\n\n{problem['prompt']}\n\n"
        f"<details><summary>Hint</summary>\n\n{problem['hint']}\n\n</details>\n\n"
        f"<details><summary>Worked solution</summary>\n\n{solution}\n\n</details>"
    )


def study_session(lesson, add):
    session = lesson["session"]
    theory, example = session["theory"], session["example"]
    activity = session["experiment"]
    paragraphs = "\n\n".join(theory["paragraphs"])
    steps = "\n".join(f"{i}. {text}" for i, text in enumerate(example["steps"], 1))
    add(
        f"**{session['goal']}**\n\n### {theory['title']}\n\n{paragraphs}\n\n"
        f"### {example['title']}\n\n{example['setup']}\n\n{steps}\n\n{example['insight']}\n\n"
        f"### {activity['title']}\n\n{activity['predict']}"
    )
    add(activity["code"], True)
    headings = activity["columns"]
    rows = [headings, ["---"] * len(headings), *activity["rows"]]
    table = "\n".join("| " + " | ".join(row) + " |" for row in rows)
    add(
        f"<details><summary>Compare your results</summary>\n\n{table}\n\n"
        f"{activity['interpretation']}\n\n</details>\n\n"
        f"**Change the experiment**\n\n{activity['change']}\n\n"
        + question(session["problem"])
    )
