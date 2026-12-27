# Reviewing the course implementation

The [commit history](https://github.com/dmoliveira/ai-ml-atlas/commits/main/) records the course in small changes. The links below group related commits by topic. Source links open the current implementation.

| Review scope | Where to start |
| --- | --- |
| [Artwork and project setup](https://github.com/dmoliveira/ai-ml-atlas/commit/3cde00162ae78886c48f95ff49a1c6578673bc61) | Open [the banner](../public/art/atlas.webp) and [illustration notes](art.md). The source tree separates teaching material, browser code and downloadable files. |
| [Four years of lesson material](https://github.com/dmoliveira/ai-ml-atlas/compare/3cde00162ae78886c48f95ff49a1c6578673bc61...b5430ea8e028ff1e48cfa2525fec0dac44ed9539) | Read the Python modules in [curriculum](../curriculum). Each chapter has six lessons with worked examples, questions, explanations and numerical variants. |
| [Spoken introductions](https://github.com/dmoliveira/ai-ml-atlas/compare/b5430ea8e028ff1e48cfa2525fec0dac44ed9539...923f35575561a291d37183ba7bc2c82b29e9a5c7) | Review [the narrator](../scripts/narrate.py) and compare [the first recording](../public/audio/first-model.mp3) with its source paragraphs. |
| [CPU projects and notebooks](https://github.com/dmoliveira/ai-ml-atlas/compare/923f35575561a291d37183ba7bc2c82b29e9a5c7...449f8385ae2d59598ca188b67156509b070f31d3) | Start with [a tree benchmark](../public/python/07.py) and [its plot](../public/plots/07.png). Compare the validation procedure and test split across estimators. |
| [Live experiments and videos](https://github.com/dmoliveira/ai-ml-atlas/compare/449f8385ae2d59598ca188b67156509b070f31d3...a69732436d5764b37af208a3ed00079d21237cc1) | The [simulation models](../src/labs/models.js) drive both the charts and the [narrated movies](../scripts/videos.js). Check a preset against its plotted values. |
| [Website, study record and Python runtime](https://github.com/dmoliveira/ai-ml-atlas/compare/a69732436d5764b37af208a3ed00079d21237cc1...028590f8b2eb2b426411b0ce70d7e9b0cf86d1de) | Review [the navigation](../src/main.js), [study data](../src/study.js) and [Python worker](../public/python-worker.js). Follow one bookmarked lesson through a reload. |
| [Community, checks and deployment](https://github.com/dmoliveira/ai-ml-atlas/compare/028590f8b2eb2b426411b0ce70d7e9b0cf86d1de...017b02fe36b790d6b287ecad5a6288a026dbcdc3) | Inspect [the discussion forms](../.github/DISCUSSION_TEMPLATE), [Pages workflow](../.github/workflows/pages.yml), community guidelines and release checks. |
| [Programming tasks by year](https://github.com/dmoliveira/ai-ml-atlas/compare/017b02fe36b790d6b287ecad5a6288a026dbcdc3...9fe3c171702c1a1a106fb873d8a789f26747f6a4) | Find a topic in [the exercise bank](../curriculum/coding) and inspect its function signature, hint, examples, edge cases and solution. |
| [Exercise feedback and independent checks](https://github.com/dmoliveira/ai-ml-atlas/compare/9fe3c171702c1a1a106fb873d8a789f26747f6a4...d7362e060145833681eabca59dc235cf35ade42e) | Try [the coding editor](../src/views/editor.js). Check how [the numerical tests](../tests/drills.py) recompute answers from the question text. |
| [Simulation challenges](https://github.com/dmoliveira/ai-ml-atlas/compare/d7362e060145833681eabca59dc235cf35ade42e...c06ae793cfcd36e63964f72e538343efa9a94888) | Change a setting to meet [a target](../src/labs/targets.js). Save it, reset and load the same run again. |
| [Semester investigations](https://github.com/dmoliveira/ai-ml-atlas/compare/c06ae793cfcd36e63964f72e538343efa9a94888...1d42dd744a7b76dcdda70eba5bcff1ebe8fd610b) | Compare [the authored questions](../curriculum/capstones.py) with [the worksheets](../public/semesters). Each includes a peer review and a controlled comparison. |
| [Progress across tabs](https://github.com/dmoliveira/ai-ml-atlas/compare/1d42dd744a7b76dcdda70eba5bcff1ebe8fd610b...f7d02e1294ab4b2ebac8ff74aa6e9e89a7441ce6) | Change a lesson note, save a run in another tab and check both changes. [Study tests](../tests/study.test.js) cover stale writes and older backup formats. |
| [Worked mathematics](https://github.com/dmoliveira/ai-ml-atlas/compare/f7d02e1294ab4b2ebac8ff74aa6e9e89a7441ce6...7a3a0975be24ddacfc2c9b72f97d183252366bb2) | Trace the [live calculation](../src/labs/calculations.js) in a lab. Export the result, reopen its link and compare settings. |
| [Print and offline edition](https://github.com/dmoliveira/ai-ml-atlas/compare/7a3a0975be24ddacfc2c9b72f97d183252366bb2...68311159471be43ebcb63033375d8213979347b1) | Review [the asset list](../scripts/assets.py), [reader generator](../scripts/reader.py) and [archive checks](../tests/reader.py). The ZIP includes raw inputs, worked examples, media and answer keys. |

## Search, study resources and performance

Start with the [discovery audit](search-review.md). These ranges separate URL and publication changes from the new teaching material.

| Review scope | Where to start |
| --- | --- |
| [Direct lesson links, static HTML and the glossary](https://github.com/dmoliveira/ai-ml-atlas/compare/a1651abd4ed91a15d14c23a0c1d7377694257bc2...d5fa3b1c7d10ca89d40052a98153b1115db07b96) | Follow an old classroom link through [the route map](../src/urls.js). Compare the [authored concepts](../curriculum/concepts) with the [initial content](../scripts/static.js), [metadata](../src/metadata.js) and [HTML crawl](../tests/discovery.py). |
| [Sixteen paired Python experiments](https://github.com/dmoliveira/ai-ml-atlas/compare/d5fa3b1c7d10ca89d40052a98153b1115db07b96...b9724eb509d9b42eda7293896a48f3f259a24b3e) | Compare the [cases](../curriculum/cases), [scenario tests](../tests/cases.py) and [live comparisons](../src/views/comparison.js). Check two drafts, a shared chart scale and the matching [case notebook](../public/notebooks/cases/12.ipynb). |
| [Ten illustrated library tutorials](https://github.com/dmoliveira/ai-ml-atlas/compare/b9724eb509d9b42eda7293896a48f3f259a24b3e...e95026a726bde17d999cd00ccee8975b30497323) | Pick a [library](../curriculum/tutorials), trace its [program](../public/python/tutorials) and check the [figure](../scripts/tutorial_figures.py). [Notebook tests](../tests/tutorials.py) compare outputs with each published step. |
| [Chapter discussions and lighter mobile pages](https://github.com/dmoliveira/ai-ml-atlas/compare/e95026a726bde17d999cd00ccee8975b30497323...4c1fc1fda7587d1cde18fbce91cfc349a9f99264) | Check [paired problems](../curriculum/discussion) and [answers](../tests/discussion.py). Inspect the [mobile layout checks](../tests/entry.js), [small image generator](../scripts/responsive-art.sh) and [diagram renderer](../src/labs/draw.js). |

## Longer lessons and experiments

| Review scope | Where to start |
| --- | --- |
| [Lesson format, editor and reading editions](https://github.com/dmoliveira/ai-ml-atlas/compare/bc2a771...7e55d8e) | Follow the first prediction from [the source](../curriculum/sessions/01_python.py) through [the lesson view](../src/views/session.js), [the notebook cells](../scripts/session_books.py) and [the answer key](../scripts/reader.py). |
| [Chapters 2–16](https://github.com/dmoliveira/ai-ml-atlas/compare/7e55d8e...c746037) | Review one chapter per commit. Each adds six walkthroughs, experiments and problems with the corresponding notebook changes. |
| [Navigation, checks and refinements](https://github.com/dmoliveira/ai-ml-atlas/compare/c746037...b9f4786) | Open [the attention experiment](https://dmoliveira.github.io/ai-ml-atlas/lessons/attention/?experiment=1). Change the temperature, open the problem and return to the editor. [The browser checks](../tests/browser.js) verify that the draft survives. |

## Guided investigations and program traces

| Review scope | Where to start |
| --- | --- |
| [First six investigations and lesson interface](https://github.com/dmoliveira/ai-ml-atlas/compare/8548be2...caa4ec9) | Trace demand at a bike station from the [Python source](../curriculum/investigations/01_python.py) through [the browser checks](../src/views/investigation.js), [the practice notebook](../public/notebooks/practice/01.ipynb) and [the printable answers](../scripts/reader.py). |
| [Chapters 2–16](https://github.com/dmoliveira/ai-ml-atlas/compare/caa4ec9...716d78f) | Each commit adds six scenarios, 18 numerical checks, six calculations and six annotations of the original programs. To review an advanced lesson, compare [the attention exercise](../curriculum/investigations/12_transformers.py) with [its Python editor](https://dmoliveira.github.io/ai-ml-atlas/lessons/attention/?analysis=1). |
| [Results, progress and coverage](https://github.com/dmoliveira/ai-ml-atlas/compare/716d78f...80025d2) | Use [the lesson checks](../tests/exercises.py) for the calculations and exact output. The [browser tests](../tests/browser.js) exercise hints, retries, links from output steps to questions, saved answers and separate drafts. |

## Python workshops in all 96 lessons

| Review scope | Where to start |
| --- | --- |
| [First six workshops and browser controls](https://github.com/dmoliveira/ai-ml-atlas/compare/193daf8...0f044e6) | Trace [the bike forecast](../curriculum/workshops/01_python.py) through [the prediction and charts](../src/views/workshop.js), [the notebook generator](../scripts/workshop_books.py) and [the printed answer key](../scripts/reader.py). |
| [Workshops for chapters 2–16](https://github.com/dmoliveira/ai-ml-atlas/compare/0f044e6...0380af6) | Each chapter adds six comparisons and a [workshop notebook](../public/notebooks/workshops). Try [the XGBoost penalty](../curriculum/workshops/07_ensembles.py), [attention gradients](../curriculum/workshops/12_transformers.py) or [the FAISS index](../curriculum/workshops/13_retrieval.py). |
| [Search, progress and mobile reading](https://github.com/dmoliveira/ai-ml-atlas/compare/0380af6...6eba646) | Check [the course compiler](../scripts/course.py) and [the lesson loader](../src/sessions.js). They keep the searchable titles in the shared index and load the worked code by chapter. [Browser checks](../tests/browser.js) record all 96 predictions. [Python checks](../tests/workshops.py) compare both measurements for every setting. |

For the commands and expected outcomes, see [the contributor guide](../CONTRIBUTING.md) and [verification record](validation.md).
