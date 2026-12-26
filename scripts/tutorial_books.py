"""Turn each commented script and its teaching notes into a portable workshop."""


def tutorial_book(t, add, site):
    slug = t["slug"]
    deps = " ".join(f'"{p}"' for p in t["packages"])
    add(f"# {t['title']}\n\n{t['lead']}\n\n**{t['rule']}**\n\n"
        f"[Illustrated tutorial]({site}tutorials/{slug}/)\n\n"
        "Use a Python 3.12 kernel. The install cell is commented out. If you need the packages, "
        "uncomment it, run it with internet access and restart your kernel. Run the remaining cells in order.")
    add("# %pip install " + deps, True)
    for n, step in enumerate(t["steps"], 1):
        add(f"## {n}. {step['title']}\n\n{step['intro']}")
        add(step["code"], True)
        add(f"**One reference run**\n\n```text\n{step['output']}\n```\n\n{step['explain']}")
    choices = "\n".join(f"{n}. {choice}" for n, choice in enumerate(t["choices"], 1))
    add(f"## Where this can go wrong\n\n{t['caution']}\n\n"
        f"### Check your understanding\n\n{t['question']}\n\n{choices}\n\n"
        "<details><summary>Check your answer</summary>\n\n"
        f"Choice {t['answer']+1}. {t['feedback']}\n\n</details>")
    add(f"## Try a change\n\n{t['challenge']}\n\n"
        "Make a prediction before you run the next cell. Record the evidence for your answer.")
    add("# Write your experiment here. Reuse the variables from the previous steps.", True)
    add("### One solution\n\nCompare your result with this calculation after trying your own.")
    add(t["change"], True)
    source, url = t["source"]
    lessons = " · ".join(f"[{s.replace('-', ' ')}]({site}lessons/{s}/)" for s in t["lessons"])
    add(f"```text\n{t['expected']}\n```\n\n{t['why']}\n\n"
        f"**Review** · {lessons}\n\n**Reference** · [{source}]({url})")
