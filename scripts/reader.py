"""Build a printable edition and an offline pack with no account or JS requirement."""
from base64 import b64encode
from html import escape as esc
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.tutorials.bank import TUTORIALS
from curriculum.addresses import paths
from scripts.assets import PUBLIC, OUTPUT, materials

URL = "https://dmoliveira.github.io/ai-ml-atlas/"
REPO = "https://github.com/dmoliveira/ai-ml-atlas"
PACK = "ai-ml-atlas-offline.zip"


def a(path, label, css=""):
    download = ""
    if not path.startswith("https:") and path.endswith((".ipynb", ".py", ".md")):
        name = path.split("/")[-1]
        if any(folder in path for folder in ("/cases/", "/practice/", "/workshops/")):
            name = path.split("/")[-2] + "-" + name
        download = f' download="{esc(name)}"'
    return f'<a href="{esc(path)}" class="{css}"{download}>{esc(label)}</a>'


def pre(text, style=""):
    return f'<pre class="{style}"><code>{esc(text.rstrip())}</code></pre>'


def ordered(strings, css=""):
    return f'<ol class="{css}">' + "".join(f"<li>{s}</li>" for s in strings) + "</ol>"


def wrap(title, content, root=False, unit=None):
    media, reading = ("", "reader/") if root else ("../", "")
    canonical = URL + "reader/" + (f"{unit['id']:02}.html" if unit else "")
    heading = (title + " · Exercises and solutions" if unit else "Printable AI and machine learning course") + " | AI/ML Atlas"
    image = str(unit["id"]) if unit else "atlas"
    alt = unit["preview"]["cover"] if unit else "A field robot reads a book above an alpine lake."
    description = (unit["summary"] + " Read six lessons with Python exercises, worked answers and a lab transcript."
                   if unit else "Read and print 16 chapters with Python exercises, answer keys and lab calculations. Download a complete offline edition with audio and video.")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(heading)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(heading)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="{'article' if unit else 'website'}">
<meta property="og:site_name" content="AI/ML Atlas">
<meta property="og:image" content="{URL}art/{image}.webp">
<meta property="og:image:alt" content="{esc(alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{reading}reader.css">
<link rel="icon" href="{media}icon.svg" type="image/svg+xml"></head>
<body><a class="skip" href="#main">Skip to main content</a>
<header><a href="{reading}index.html" class="identity"><img src="{media}icon.svg" alt="">AI/ML Atlas</a>
<nav aria-label="Reader"><a href="{reading}index.html">Chapters</a>
<a class="pill" href="{URL}">Interactive course ↗</a></nav></header>
<main id="main">{content}</main>
<footer><span>AI/ML Atlas · Diego Marinho</span><nav aria-label="Resources">
<a href="{REPO}/blob/main/docs/credits.md">Credits</a>
<a href="{REPO}/blob/main/LICENSE">MIT license</a>
<a href="{REPO}/discussions">Discuss online</a></nav></footer></body></html>
"""


def index(units, root=False):
    media, reading = ("", "reader/") if root else ("../", "")
    cards = []
    for c in units:
        n = c["id"]
        cards.append(f"""<section class="entry">
<img alt="" loading="lazy" src="{media}art/{n}.webp">
<p class="tag">Year {c['year']} · Chapter {n:02}</p>
<h2>{a(f'{reading}{n:02}.html', c['title'])}</h2><p>{esc(c['summary'])}</p>
<p>{a(f'{reading}{n:02}.html#lab', 'Lab')} · {a(f'{reading}{n:02}.html#project','Project')} ·
{a(f'{reading}{n:02}.html#case-study',c['caseStudy']['topic'])} ·
{a(f'{media}notebooks/practice/{n:02}.ipynb','Practice notebook')}
{' · ' + a(f'{media}notebooks/workshops/{n:02}.ipynb','Workshop notebook') if 'workshop' in c['lessons'][0]['session'] else ''}</p>
</section>""")
    tutorial_links = ordered(a(reading+f"{t['chapter']:02}.html#"+t["slug"],t["title"]) for t in TUTORIALS)
    terms = sorted((l["concept"]["term"], l["concept"]["definition"], c["id"], l["slug"])
                   for c in units for l in c["lessons"])
    glossary = "".join(f'<dt>{a(reading+f"{n:02}.html#"+slug, name)}</dt><dd>{esc(text)}</dd>'
                       for name, text, n, slug in terms)
    return wrap("Course library", f"""
<img class="banner" src="{media}art/atlas.webp" alt="A small field robot reads above an alpine lake">
<p class="tag">Reading and print edition</p><h1>AI &amp; Machine Learning</h1>
<p class="intro">Each lesson takes you from a worked calculation to a Python experiment and a new problem.
Predict the results, try the problem on paper and compare your reasoning with the answer key at the end of the chapter.</p>
<aside><strong>Studying offline</strong>
<p>Read, print and play the local recordings in a browser. Run the examples, experiments and coding exercises in Jupyter with a Python 3 kernel.
The larger experiments need their {a(media+'python/requirements-all.txt','Python packages')} installed in advance.
The online course adds live controls, a Python editor, bookmarks and progress tracking.
The reader does not change your online record.</p></aside>
<nav aria-label="Guide"><a href="#chapters">16 chapters</a><a href="#tutorials">Python tutorials</a><a href="#semesters">8 semester challenges</a><a href="#glossary">Glossary</a>
<a href="{URL}{PACK}">Download offline ZIP · 41.0 MB ↗</a>
<a href="{URL}guide/">Interactive study guide ↗</a></nav>
<div id="chapters" class="chapters">{''.join(cards)}</div>
<section id="tutorials" class="unit"><h2>Python library tutorials</h2>
<p>Follow each program in three steps with printed results. Download a notebook or script for your own experiments. These examples need their listed Python packages.</p>
{tutorial_links}</section>
<section id="semesters" class="unit"><h2>Semester challenges</h2>
<p>Work through two chapters over twelve weeks. Allow two more weeks to test one question and review the evidence.
Open a Markdown worksheet with any text editor.</p>
{ordered(a(media+f"semesters/atlas-semester-{c['semester']:02}.md",c["capstone"]["title"]) for c in units if c["capstone"])}
</section><section id="glossary" class="unit"><h2>AI and machine learning glossary</h2>
<p>Open any term to read its worked example and try a diagnosis.</p>
<dl>{glossary}</dl></section>""", root)


def table(data, caption, css="experiment-data"):
    headings = "".join(f'<th scope="col">{esc(col)}</th>' for col in data["columns"])
    rows = "".join(
        f'<tr><th scope="row">{esc(row[0])}</th>'
        + "".join(f"<td>{esc(str(cell))}</td>" for cell in row[1:]) + "</tr>"
        for row in data["rows"]
    )
    return (f'<table class="{css}"><caption>{esc(caption)}</caption>'
            f'<thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>')


def investigation(item):
    study = item["session"]["investigation"]
    trace = item["session"]["trace"]
    slug = item["slug"]
    intro = "".join(f"<p>{esc(text)}</p>" for text in study["introduction"])
    steps = "".join(
        f"<h4>{esc(q['title'])}</h4><p>{esc(q['context'])}</p>"
        f"<p><b>{esc(q['prompt'])}</b></p><p><b>Hint</b> {esc(q['hint'])}</p>"
        for q in study["checks"]
    )
    title, prompt, *solution = study["extension"]
    problems = f"""<h3 id="investigation-{slug}">{esc(study['title'])}</h3>
{intro}{table(study, "Observations")}
{steps}
<h4>{esc(title)}</h4><p>{esc(prompt)}</p>
<p class="online">{a('#solution-'+slug,'Check the investigation')} ·
{a(URL+'lessons/'+slug+'/#investigation','Try it online ↗')}</p>"""
    reasoning = "".join(f"<h4>{esc(q['title'])}</h4>" +
                        "".join(f"<p>{esc(text)}</p>" for text in q["solution"])
                        for q in study["checks"])
    extension = "".join(f"<p>{esc(text)}</p>" for text in solution)
    parts = "".join(f"{pre(part['code'])}<p>{esc(part['text'])}</p>" for part in trace["parts"])
    answers = f"""<h4 id="solution-{slug}">{esc(study['title'])}</h4>
{reasoning}<h4>{esc(title)}</h4>{extension}
<h4>Check the calculation in Python</h4>{pre(study['code'])}
<p class="online">{a('#investigation-'+slug,'Back to the investigation')}</p>
<h4>Trace the original program</h4>{parts}
<h4>Expected output</h4>{pre(trace['output'])}<p>{esc(trace['change'])}</p>"""
    return problems, answers


def library_exercise(item):
    w = item["session"].get("workshop")
    if not w:
        return "", ""
    slug = item["slug"]
    intro = "".join(f"<p>{esc(text)}</p>" for text in w["introduction"])
    options = ordered(esc(row[0]) for row in w["rows"])
    choice = w["rows"][w["correct"]][0]
    explanation = "".join(f"<p>{esc(text)}</p>" for text in w["explanation"])
    prompt, *solution = w["extension"]
    extra = "".join(f"<p>{esc(text)}</p>" for text in solution)
    task = f"""<h3 id="workshop-{slug}">{esc(w['title'])}</h3>
<p class="tag">{esc(w['library'])} workshop</p>{intro}
<p><b>{esc(w['prompt'])}</b></p>{options}<p><b>Hint</b> {esc(w['hint'])}</p>
{pre(w['code'])}
<h4>Try a change</h4><p>{esc(prompt)}</p>
<p class="online">{a('#workshop-answer-'+slug,'Compare results')} ·
{a(URL+'lessons/'+slug+'/#workshop','Open the workshop ↗')}</p>"""
    key = f"""<h4 id="workshop-answer-{slug}">{esc(w['title'])}</h4>
{table(w, w['library'] + ' results', "workshop-data")}<p><strong>{esc(choice)}</strong></p>
{explanation}<h4>Try a change</h4>{extra}
<p class="online">{a('#workshop-'+slug,'Back to the workshop')}</p>"""
    return task, key


def study_session(item):
    session = item["session"]
    theory, example = session["theory"], session["example"]
    activity, task = session["experiment"], session["problem"]
    slug = item["slug"]
    paragraphs = "".join(f"<p>{esc(text)}</p>" for text in theory["paragraphs"])
    solutions = "".join(f"<p>{esc(text)}</p>" for text in task["solution"])
    study = f"""<h3>{esc(theory['title'])}</h3>{paragraphs}
<h3>{esc(example['title'])}</h3><p>{esc(example['setup'])}</p>
{ordered(map(esc, example["steps"]))}<p>{esc(example['insight'])}</p>"""
    prompts = f"""<h3 id="experiment-{slug}">{esc(activity['title'])}</h3><p>{esc(activity['predict'])}</p>
{pre(activity['code'])}<p>{esc(activity['change'])}</p>
<p class="online">{a(URL+'lessons/'+slug+'/?experiment=1','Run this experiment online ↗')}
· {a('#answer-'+slug,'Check the results')}</p>
<h3 id="problem-{slug}">{esc(task['title'])}</h3><p>{esc(task['prompt'])}</p>
<p><b>Hint</b> {esc(task['hint'])}</p>
<p class="online">{a('#answer-'+slug, 'Compare your results and check the solution')}</p>"""
    answers = f"""<h4 id="answer-{slug}">{esc(activity['title'])}</h4>
{table(activity, "Reference run")}
<p>{esc(activity['interpretation'])}</p>
<p class="online">{a('#experiment-'+slug,'Back to this experiment')}</p>
<h4>{esc(task['title'])}</h4>{solutions}
<p class="online">{a('#problem-'+slug, 'Back to this problem')}</p>"""
    return study, prompts, answers


def lesson(item, number, idx, references):
    slug = item["slug"]
    study, prompts, extra_answers = study_session(item)
    investigation_text, investigation_answers = investigation(item)
    exercise_text, exercise_answers = library_exercise(item)
    task = item["exercise"]
    concept = item["concept"]
    options = concept["repairs"][::-1] if concept["reverse"] else concept["repairs"]
    destination, label = references[concept["related"]]
    correct = (idx * 7 + len(slug)) % 3
    choices = item["choices"][1:]
    choices.insert(correct, item["choices"][0])
    cases = (f"<code>{esc(c['call'])} → {esc(c['display'])}</code>" for c in task["cases"])
    content = f"""
<article class="unit" id="{slug}">
<p class="tag">Lesson {number} of 6</p><h2>{esc(item['title'])}</h2>
<p><b>{esc(item['session']['goal'])}</b></p>
<audio controls preload="none" aria-label="Listen to the introduction to {esc(item['title'])}" src="../audio/{slug}.mp3"></audio>
<p class="intro">{esc(item['lead'])}</p><p>{esc(item['why'])}</p>
{pre(item["rule"],"math")}
<h3>First example</h3><p>{esc(item['worked'])}</p>
<aside><strong>{esc(concept['term'])}</strong><p>{esc(concept['definition'])}</p>
{a('index.html#glossary','Full glossary')}</aside>
{study}
{investigation_text}
<h3>Predict the output</h3>{pre(item["code"])}
<p>{esc(item['tryIt'])}</p>
{prompts}
<h3>Write a function</h3><p>{esc(task['goal'])}</p>{pre(task["starter"])}
<strong>Test your return values</strong>{ordered(cases,"cases")}
<p><strong>Hint</strong> {esc(task['hint'])}</p>
<div class="check"><h3>Concept check</h3><p>{esc(item['question'])}</p>
{ordered(esc(choice) for choice in choices)}
<h3>Numerical practice</h3>
{ordered(esc(prompt) for prompt, _, _ in item["drills"])}
<h3>Spot the mistake</h3><p>{esc(concept['claim'])}</p><p>Which correction would you make?</p>
{ordered(esc(option) for option in options)}
</div>{exercise_text}
<div class="actions">{a('#key-'+slug,'Check answers')}
{a(URL+'lessons/'+slug+'/?exercise=1','Run tests online ↗')}{a('#contents','Chapter contents')}</div></article>"""
    drills = (f"{esc(reason)} <b>Answer = {answer:g}</b>" for _, answer, reason in item["drills"])
    answers = f"""<article id="key-{slug}">
<h3>{number}. {esc(item['title'])}</h3>
<p><strong>Choice {correct+1} · {esc(item['choices'][0])}.</strong> {esc(item['reason'])}</p>
{ordered(drills)}
<p><strong>Correction {1+int(concept["reverse"])} · {esc(concept['repairs'][0])}</strong> {esc(concept['explanation'])}</p>
<p>Connect with {a(destination, label)}.</p>
<strong>One working implementation</strong>{pre(task['solution'])}
{extra_answers}
{investigation_answers}
{exercise_answers}
<p class="online">{a('#'+slug,'Back to this lesson')}</p></article>"""
    return content, answers


def experiment(n, lab):
    captions = b64encode((PUBLIC / f"video/{n}.vtt").read_bytes()).decode("ascii")
    walkthrough = ordered(f"<b>{esc(settings)}</b><p>{esc(text)}</p>" for settings,text in lab["transcript"])
    math = ordered(f"<b>{esc(label)}</b>{pre(expr,'math')}<p>{esc(why)}</p>" for label,expr,why in lab["steps"])
    t = lab["task"]
    return f"""<section class="unit" id="lab"><p class="tag">Visual experiment</p>
<h2>{esc(lab['name'])}</h2><p class="intro">{esc(lab['question'])}</p>
<p>{esc(lab['model'])}</p>
<video aria-label="{esc(lab['name'])} demonstration" preload="none" controls playsinline poster="../video/{n}.webp" src="../video/{n}.mp4">
<track kind="captions" srclang="en" label="English" default src="data:text/vtt;base64,{captions}"></video>
<h3>Transcript and settings</h3>{walkthrough}
<h3>Show the math</h3><p>{esc(lab['settings'])}. Displayed values are rounded.</p>{math}
<aside><strong>Lab challenge</strong><p>{esc(t['goal'])}</p>
<p><strong>Hint</strong> {esc(t['hint'])}</p><p>{esc(t['reflect'])}</p></aside>
<div class="actions">{a(URL+paths(n)['lab'],'Open interactive lab ↗')}{a('#contents','Chapter contents')}</div></section>"""


def project(c):
    n = c["id"]
    credit = ""
    if n in (8,10):
        credit = ('<p><small>Optical Recognition of Handwritten Digits by E. Alpaydin and C. Kaynak, UCI, 1998. '
                  + a('../plots/CREDITS.md','Source, CC BY 4.0 license and transformations') + '</small></p>')
    return f"""<section class="unit" id="project">
<p class="tag">Python project</p><h2>{esc(c['project'])}</h2>
<p>{esc(c['brief'])}</p><p><b>Libraries</b> · {esc(', '.join(c['libraries']))}</p>
<div class="actions">{a(f'../python/{n:02}.py','Python script')}{a(f'../notebooks/{n:02}.ipynb','Project notebook')}{a(f'../notebooks/practice/{n:02}.ipynb','Practice notebook')}</div>
<h3>Reproduce, compare and investigate</h3>{ordered(map(esc,c["milestones"]))}
<p>Use Python 3.12 and a fresh environment. Install the dependencies while connected.
From the unpacked course directory with the environment active, run</p>
{pre('python -m pip install -r python/requirements-all.txt'+chr(10)+f'python python/{n:02}.py')}
<figure><img src="../plots/{n:02}.png" alt="Reference experiment for {esc(c['project'])}. Results follow in the caption." loading="lazy">
<figcaption><b>One reference run</b> · {esc(c["observed"])}</figcaption></figure>{credit}
<h3>Go further</h3><p>{esc(c['extension'])}</p>
<p>{a(f"../semesters/atlas-semester-{c['semester']:02}.md","Semester challenge worksheet")}</p>
<h3>Further reading online</h3>{ordered(a(url,title) for title,url in c["reading"])}
</section>"""


def case_study(c, references):
    n, d = c["id"], c["caseStudy"]
    rows = "".join(f'<tr><th scope="row">{esc(label)}</th><td>{value:,.8g}</td></tr>'
                   for label, value in d["rows"])
    links = " · ".join(a(*references[s]) for s in d["lessons"])
    source, address = d["source"]
    return f"""<section class="unit" id="case-study">
<p class="tag">Case study · {esc(d['topic'])}</p><h2>{esc(d['title'])}</h2>
<p><strong>{esc(d['question'])}</strong></p><p>{esc(d['context'])}</p>
<p>Review the concepts · {links}</p>
<h3>Make a prediction</h3><p>{esc(d['method'])}</p>
{pre(d['rule'], 'math')}
<div class="actions">{a(f'../python/cases/{n:02}.py','Case script')}{a(f'../notebooks/cases/{n:02}.ipynb','Case notebook')}
{a(URL+c['paths']['case'],'Run in the browser ↗')}</div>
{pre(d['code'])}
<table><caption>Reference run · {esc(d['unit'])}</caption><tbody>{rows}</tbody></table>
<p>{esc(d['result'])}</p><h3>Make a decision</h3><p>{esc(d['decision'])}</p>
<aside><b>Limitations</b><p>{esc(d['caution'])}</p></aside>
<h3>Change one thing</h3><p>{esc(d['change'])}</p>
<p>{a('#case-answer','Check your reasoning')} · {a(address, source)}</p>
</section>"""


def workshop(t, references):
    name = t["slug"]
    source, address = t["source"]
    links = " · ".join(a(*references[s]) for s in t["lessons"])
    steps = "".join(f"""<h3>{i}. {esc(step['title'])}</h3>
<p>{esc(step['intro'])}</p>{pre(step['code'])}
<p><b>Reference output</b></p>{pre(step['output'], 'math')}<p>{esc(step['explain'])}</p>"""
                    for i, step in enumerate(t["steps"], 1))
    install = "python -m pip install " + " ".join(f'"{dep}"' for dep in t["packages"])
    problem = f"""<section class="unit" id="{name}">
<p class="tag">Python tutorial · {esc(t['library'])}</p><h2>{esc(t['title'])}</h2>
<p>{esc(t['lead'])}</p><aside><b>{esc(t['rule'])}</b></aside>
<figure><img src="../plots/tutorials/{name}.png" alt="{esc(t['alt'])}" loading="lazy"></figure>
<p>Review · {links}</p>
<div class="actions">{a(f'../notebooks/tutorials/{name}.ipynb','Notebook')}
{a(f'../python/tutorials/{name}.py','Python script')}{a(URL+'tutorials/'+name+'/','Online tutorial ↗')}</div>
<h3>Set up the experiment</h3>
<p>Use a Python 3.12 environment. Install the packages before going offline and run the steps in order.</p>
{pre(install)}{steps}
<aside><b>What to watch for</b><p>{esc(t['caution'])}</p></aside>
<h3>Check your understanding</h3><p>{esc(t['question'])}</p>
{ordered(map(esc, t['choices']))}
<h3>Try a change</h3><p>{esc(t['challenge'])}</p>
<p>{a('#answer-'+name,'Check your reasoning')} · {a(address,source)}</p>
</section>"""
    answer = f"""<div class="tutorial-solution" id="answer-{name}">
<h3>{esc(t['library'])} · {esc(t['title'])}</h3>
<p>Choice {1+t['answer']}. {esc(t['feedback'])}</p>
{pre(t['change'])}{pre(t['expected'],'math')}<p>{esc(t['why'])}</p>
{a('#'+name,'Back to the tutorial')}</div>"""
    return problem, answer


def chapter(c, lab, count, references):
    n = c["id"]
    items = c["lessons"]
    q = c["discussion"]
    sections, keys = zip(*(lesson(item, i+1, (n-1)*6+i, references) for i,item in enumerate(items)))
    guides = [t for t in TUTORIALS if t["chapter"] == n]
    topics = "".join(a("#"+t["slug"], t["library"]+" tutorial") for t in guides)
    workshops = [workshop(t,references) for t in guides]
    neighbors = []
    if n > 1:
        neighbors.append(a(f"{n-1:02}.html", "← Previous chapter"))
    neighbors.append(a("index.html", "All chapters"))
    if n < count:
        neighbors.append(a(f"{n+1:02}.html", "Next chapter →"))
    return wrap(c["title"], f"""<div class="hero"><div>
<p class="tag">Year {c['year']} · Chapter {n:02}</p><h1>{esc(c['title'])}</h1>
<p class="intro">{esc(q['goal'])}</p></div><img src="../art/{n}.webp" alt=""></div>
<nav id="contents" aria-label="Chapter contents"><div><h2>In this chapter</h2>
{ordered((a('#'+item['slug'],item['title']) for item in items),'grid')}
<div class="actions">{a('#lab','Visual lab')}{a('#project','Project')}{a('#case-study','Case study')}{a('#discussion','Discussion')}{topics}{a('#answers','Answer key')}
{a(URL+paths(n)['chapter'],'Interactive chapter ↗')}</div></div></nav>
{''.join(sections)}
{experiment(n,lab)}
{project(c)}
{case_study(c, references)}
<section class="unit" id="discussion"><p class="tag">Discuss with a classmate</p>
<h2>{esc(q['title'])}</h2>
<p><b>First round</b> · {esc(q['prompt'])}</p>
<p><b>Change one assumption</b> · {esc(q['change'])}</p>
<p>Write down your answers independently. Compare your steps before looking at the key.</p>
<div class="actions">{a('#discussion-answer','Check both answers')}{a('#'+q['focus'],'Review the lesson')}{a('#contents','Chapter contents')}</div></section>
{''.join(problem for problem, answer in workshops)}
<section class="unit solutions" id="answers"><h2>Answer key</h2>
<p>Compare your reasoning as well as your results. Try a new input that would expose a mistake in a plausible implementation.</p>
{''.join(keys)}
<div id="case-answer"><h3>Case study · {esc(c['caseStudy']['topic'])}</h3>
<p>{esc(c['caseStudy']['answer'])}</p>{a('#case-study','Back to the case study')}</div>
<div id="discussion-answer"><h3>Discussion · {esc(q['title'])}</h3>
<p>{esc(q['reasoning'])}</p><p><b>After the change</b> · {esc(q['result'])}</p>
{a('#discussion','Back to the discussion')}</div>
{''.join(answer for problem, answer in workshops)}</section>
<nav class="last" aria-label="Other chapters">{''.join(neighbors)}</nav>""", unit=c)


def add(z, name, data):
    # Identical bytes across checkouts and platforms. Never store local paths or timestamps.
    info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    z.writestr(info, data, compress_type=ZIP_STORED)


def build(output):
    units = list(chapters())
    models = json.loads(subprocess.check_output(["node", "scripts/reader-data.js"], cwd=ROOT))
    assert len(units) == len(models)
    pages = {"index.html": index(units), "reader.css": (ROOT / "src/reader.css").read_text()}
    references = {l["slug"]: (f"{c['id']:02}.html#{l['slug']}", l["concept"]["term"])
                  for c in units for l in c["lessons"]}
    for c, model in zip(units, models):
        pages[f"{c['id']:02}.html"] = chapter(c, model, len(units), references)
    reading = output / "reader"
    reading.mkdir(exist_ok=True, parents=True)
    for name, text in pages.items():
        (reading / name).write_bytes(text.encode("utf-8"))
    instructions = f"""AI/ML Atlas · Offline edition
Extract the entire archive and open index.html in a browser. No server is required.
Keep the directories together. Print a chapter to get the exercises and its answer key.
The interactive editor, tracking and live labs are online at {URL}

The chapter examples, lesson experiments, guided investigations, case studies and practice notebooks run with the Python standard library in a Jupyter kernel.
For library workshops, tutorials and larger projects install the dependencies before going offline. Read Python code
before running it. Scripts write their figures into runs/ in the working directory.

Course by Diego Marinho. See LICENSE. Artwork created with GPT Image.
Narration generated locally with Kokoro (af_heart). Plots 08 and 10 use the UCI
digits data. See plots/CREDITS.md for attribution and license information.
Sources and detailed credits at {REPO}/blob/main/docs/credits.md
"""
    with ZipFile(output / PACK, "w") as z:
        add(z, "index.html", index(units, root=True))
        add(z, "README.txt", instructions)
        add(z, "LICENSE", (ROOT / "LICENSE").read_bytes())
        for name, text in pages.items():
            add(z, "reader/" + name, text)
        for name in materials(units):
            add(z, name, (PUBLIC / name).read_bytes())
    print(f"Built {len(units)} printable chapters and an offline study pack of {(output/PACK).stat().st_size/1e6:.1f} MB.")


if __name__ == "__main__":
    build(PUBLIC if "--dev" in sys.argv else OUTPUT)
