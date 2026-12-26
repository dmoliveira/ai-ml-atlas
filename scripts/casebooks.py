"""Build the case notebook and standalone experiment from the same lesson record."""


def script(c):
    d = c["caseStudy"]
    header = "\n".join("# " + text for text in [d["title"], d["question"], d["unit"], d["change"]])
    return header + "\n\n" + d["code"]


def case_book(c, add, site):
    d = c["caseStudy"]
    link = site + c["paths"]["case"]
    source, url = d["source"]
    add(f"# {d['topic']}\n\n## {d['title']}\n\n**{d['question']}**\n\n"
        f"{d['context']}\n\n[Interactive case]({link}) · [Chapter]({site}{c['paths']['chapter']})\n\n"
        "This notebook uses the Python standard library. Run it in order and keep the first result "
        "to compare with your change.")
    add(f"## Predict the result\n\n{d['method']}\n\n```text\n{d['rule']}\n```\n\n"
        f"Write down an estimate in the following units before running the code. **{d['unit']}**")
    add(d["code"], True)
    add("## Check the reference run\n\nA check on each value catches accidental changes to the example. "
        "The published values below belong to the original inputs.")
    checks = "\n".join(f"    {key!r}: {value:.10g}," for key, value in d["rows"])
    add("from math import isclose\n\nexpected = {\n" + checks +
        "\n}\nreference = dict(rows)\nassert len(rows) == len(expected)\n"
        "assert reference.keys() == expected.keys()\n"
        "for label, value in reference.items():\n"
        "    assert isclose(value, expected[label], rel_tol=1e-8, abs_tol=1e-12), label\n"
        "print('All reference values agree.')", True)
    add(f"{d['result']}\n\n## Decide\n\n{d['decision']}\n\n**Limitations**\n\n{d['caution']}\n\n"
        f"## Change one thing\n\n{d['change']}\n\n"
        "Copy the initial experiment into the next cell. Make the proposed change and run the comparison. "
        "Record which differences you predicted and explain any surprise.")
    add("# Paste your modified experiment below. Keep the results in rows.\nrows = []", True)
    add("if not rows:\n    print('Complete the previous cell to compare your run.')\n"
        "else:\n    trial = dict(rows)\n    print('Label | reference | new run')\n"
        "    for key in dict.fromkeys([*reference, *trial]):\n"
        "        print(key, reference.get(key, 'absent'), trial.get(key, 'absent'), sep=' | ')", True)
    lessons = " · ".join(f"[{s.replace('-', ' ')}]({site}lessons/{s}/)" for s in d["lessons"])
    add(f"<details><summary>Check your reasoning</summary>\n\n{d['answer']}\n\n</details>\n\n"
        f"## Follow up\n\nWhat extra measurement would change your decision?\n\n"
        f"**Lessons** · {lessons}\n\n**Read further** · [{source}]({url})")
