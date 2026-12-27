# Verification record

## Python library workshops · 27 December 2026

The [workshop changes](https://github.com/dmoliveira/ai-ml-atlas/compare/193daf8...6eba646) connect each lesson’s calculation to a library program. Each comparison has a prediction, a hint, two measurements per setting and a worked change to try. Students can download the program or run all six exercises in the [chapter notebook](../public/notebooks/workshops).

| Check | Observed result |
| --- | --- |
| `python tests/workshops.py --execute` | All 96 programs ran separately on CPU. Both measurements matched the displayed results to four decimal places for 290 settings. The unknown-category exercise produced the expected scikit-learn warning. Matplotlib used the headless Agg backend. |
| Notebook execution | Ran all 96 exercise cells again from the 16 generated notebooks, in chapter order with one namespace per notebook. Every row matched the source. Verified that the first cell lists the required libraries for each chapter. |
| `npm test` and `npm run build` | Passed 28 JavaScript tests and the Python checks for the course, including all 74 notebooks. The shared course bundle is 438.27 kB before compression and 140.51 kB compressed. Each lesson loads its chapter’s additional material. |
| `npm run test:discovery` and `npm run test:reader` | Verified 196 discoverable pages, two personal views and 14,652 internal references. Matched every workshop prompt, solution and program to the initial HTML and printable chapter. The 41.7 MB archive contains 337 files with 2,524 local links. |
| Chromium, Firefox and WebKit at 320 px | Tested an incorrect prediction, its hint, the correct answer, both chart views, the table and the program in each lesson. Exported the 96 saved predictions and restored them in a fresh profile. The dashboard showed 96 of 672 checks solved. |
| `npm run test:browser` and `npm run test:a11y` | Checked all 170 chapter, lesson, lab, project, case and tutorial pages at phone width. The browser recorded all 96 workshop answers and ran the original 96 coding solutions in WebAssembly. The automated accessibility checks reported zero violations in the tested light and dark views. |
| `npm run test:media` | Decoded all 96 narrated introductions and 16 captioned videos. |

The first GitHub Actions run found a layout shift at 1,200 px. The static Print link fit on the first line, but the interactive Notes link wrapped. The lesson navigation now uses a fixed number of columns at each breakpoint. The entry test checks both versions for overflow and compares their introduction positions at seven widths from 320 to 1,440 px.

The library run used Python 3.12.16 with NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, Matplotlib 3.11.2, scikit-learn 1.10.0, NetworkX 3.7, XGBoost 3.5.0, PyTorch 2.16.0, Transformers 4.57.6 and FAISS CPU 1.16.1. The workshop notebooks include installation instructions for the relevant packages. Recheck version-sensitive measurements when upgrading.

## Guided investigations and code traces · 27 December 2026

The [lesson changes](https://github.com/dmoliveira/ai-ml-atlas/compare/8548be2...668b8a5) give each lesson a new scenario, a table, three linked questions, a worked extension and a Python calculation. The annotated trace explains the original example and the result of changing its inputs.

| Check | Observed result |
| --- | --- |
| `npm test` | Passed 28 JavaScript tests. The [Python checks](../tests/exercises.py) matched all 96 original program outputs and all 288 investigation answers. They also checked the 96 experiments, 384 numerical drills and 297 coding test cases. |
| `npm run notebooks` and `python3 scripts/notebooks.py --check` | Matched the project and practice books to the curriculum. Ran the first 18 code cells of each project notebook in order in a shared namespace. Checked the three answers from each investigation and confirmed its Python source also appears in the corresponding practice book. |
| `npm run build` and `npm run test:discovery` | Checked 196 discoverable pages, two private views and 14,043 internal references. Compared the investigation prompts, hints, solutions, code and trace annotations in the static pages and printable chapters. Verified mobile entry, navigation and metadata. |
| `npm run test:reader` and `npm run test:media` | Verified 321 archive entries and 2,300 local links. Followed investigation and solution links offline. Decoded all 96 narrated introductions and 16 captioned videos. |
| Chromium 161 at 320 px | Entered the 288 answers rounded to three decimal places in an isolated browser profile. Every form accepted its answer and opened the reasoning. The learning dashboard showed 288 of 576 checks solved. Reloading restored the saved answers and the investigation did not change the review schedule for numerical drills. |

The [Pages workflow](../.github/workflows/pages.yml) repeats the site, browser and accessibility checks before deployment. Run `python3 tests/published.py --assets` against the deployed commit to compare every public file with a clean local build.

## The 96 expanded lessons · 26 December 2026

Local checks covered [the lesson material and browser changes](https://github.com/dmoliveira/ai-ml-atlas/compare/bc2a771...a88d019). Each chapter now has six worked walkthroughs, six Python experiments and six problems with hints and solutions. The complete reading is in the first HTML response. The interactive course loads the six sessions of a chapter together, about 9–11 KB compressed per chapter in this build.

| Check | Observed result |
| --- | --- |
| `npm test` | Passed 28 JavaScript tests. Python ran all 96 introductory examples and compared all 390 rows from the 96 experiments with the reference tables. Verified 384 numerical answers, 96 coding tasks and 297 test cases. |
| `npm run build` and `npm run test:discovery` | Checked 196 public pages, two private views and 13,563 local references. Compared the explanations, steps, experiments, hints and solutions with the generated HTML and printable chapters. |
| `npm run test:browser` | Chromium, Firefox and WebKit ran all 96 experiments and function solutions in Pyodide. Checked the 170 course pages at 320 px with experiment tables, hints and solutions open. Tested switching between drafts, sharing a section link, going back and reloading. |
| `npm run test:reader` | Checked 321 archive entries, 2,108 local links, 96 audio introductions and 16 caption tracks. Followed links between problems, experiments and answers in an offline browser with scripting disabled. |
| `npm run test:a11y` and `npm run test:media` | axe found zero violations in 44 page and theme combinations, including the opened experiment results and worked solutions. FFmpeg decoded all 96 introductions and 16 videos. |
| Python 3.12 on CPU | Ran all 16 project notebooks and decoded their plots. Checked the 192 lesson cells in notebook order and matched the 390 reference rows. Verified that both notebook editions include all 96 prompts, hints and solutions. The ten tutorials also matched their 30 outputs and ten follow-up experiments. |

The browser tests used Chromium 161, Firefox 162 and WebKit 27.2. The [lesson checks](../tests/exercises.py) and [browser tests](../tests/browser.js) compare printed output with the displayed reference values. The [numerical checks](../tests/drills.py) independently recompute the short practice answers.

## Searchable course, Python cases, tutorials and discussions · 26 December 2026

The publication workflow passed for the [direct URLs and glossary](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51901511660), [case studies](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51903808504), [library tutorials](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51906409858) and [chapter discussions and mobile changes](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51908249308). These checks cover the course served at [4c1fc1f](https://github.com/dmoliveira/ai-ml-atlas/tree/4c1fc1fda7587d1cde18fbce91cfc349a9f99264). Earlier results below are snapshots of smaller releases.

| Check | Observed result |
| --- | --- |
| `npm test` | Passed 28 JavaScript tests, including every k-NN background cell for the six allowed values of k. Ran 96 examples, checked 96 coding tasks with 297 test cases and negative controls, and recalculated 384 numerical answers. Verified both versions of every case study and checked quantities in 32 discussion rounds. Checked the notebook sources and eight semester worksheets. |
| `npm run build` and `npm run test:discovery` | Built 181 application pages, 17 printable pages, one error page and 329 explicitly listed assets. Verified 196 sitemap URLs, two excluded personal views and 12,699 internal references. Tested 15 page templates with scripts disabled, classroom links, browser history, glossary filters and the new discussion links. |
| `npm run test:reader` | Verified 321 ZIP entries, 1,724 internal references, the 96 MP3 introductions and 16 caption tracks. Read the unpacked chapters and played audio, H.264 video and captions in an offline browser without JavaScript. |
| `npm run test:media` | Decoded all 96 MP3 files (51.1 minutes) and 16 captioned MP4s (6.9 minutes). Verified cue order and final timing. The checked-in [duration list](../src/data/durations.json) lets students see audio length before playback. |
| `npm run test:browser` | Passed in local Chromium 161, Firefox 162 and WebKit 27.2. Each run covered the 170 course items at 320 px, all 96 Python examples and reference solutions in WebAssembly, 32 case executions, tutorial hints, downloads, saved drafts, backups and storage restrictions. |
| `npm run test:a11y` | axe reported zero violations across 20 application views and two reader views in both themes, including open answer panels and interactive results. Also checked Mac and Linux keyboard hints. |
| Public browser run | With `ATLAS_URL=https://dmoliveira.github.io/ai-ml-atlas/` and `FULL_COURSE=1`, Chromium passed the entry tests and all 170 course items on GitHub Pages. No browser errors or failing requests were reported. |
| `python3 tests/published.py --assets` | Matched all 541 deployed files byte for byte (94,898,868 bytes), including the 38,103,214-byte offline archive. An unknown nested URL returned HTTP 404 and the error template. |

The full-library runs used Python 3.12 on Apple silicon. The standard website build needs no ML package installation. Run `python tests/projects.py` in the full environment for CPU project cells and `python tests/tutorials.py --execute` for library examples. The 16 project notebooks executed and produced decodable plots. All 30 library steps and ten follow-up cells matched their published outputs. The project tests used two batches because the restricted process could not run the native PyTorch compiler. The second batch completed with local native execution. The tested library set included NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, Matplotlib 3.11.2, NetworkX 3.7, scikit-learn 1.10.0, XGBoost 3.5.0, PyTorch 2.16.0, Transformers 4.57.6 and faiss-cpu 1.16.1. Hosted Colab execution was outside this check.

The [search review](search-review.md) includes the mobile measurements, scope and limitations. A separate Chromium comparison of two gradient-descent settings and two k-NN settings produced byte-identical PNGs before and after caching. Automated accessibility checks cover the sampled states. Work with students and assistive technology users to evaluate the reading experience in practice.

## Coding, lab challenges and offline edition · 26 December 2026

[The offline Pages build](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51894210282) for [91dfe87](https://github.com/dmoliveira/ai-ml-atlas/commit/91dfe877a524be0350ff548a6ed7fa32f5d8d1b9) passed on Linux with Node 24. A separate comparison fetched all 279 public files and matched the local production build byte for byte, including the ZIP. The same local tools listed below were used for the following checks.

| Check | Observed result |
| --- | --- |
| `npm test` | 20 JavaScript tests passed. Ran 96 Python examples and 96 reference implementations against 297 cases. Unfinished and intentionally broken functions failed as expected. Recalculated all 384 numerical answers directly from the text of the questions. |
| `python3 scripts/notebooks.py --check` and `python3 scripts/briefs.py --check` | All 32 notebooks and eight semester worksheets matched their source material. Each practice notebook ran with both starter functions and supplied solutions. |
| `npm run build` | The production build included 250 declared course assets, excluding Python bytecode and local caches. Generated the reader and the 37 MB ZIP from the same course sources. |
| `npm run test:reader` | Checked all 259 archive entries, 1,012 local links and each caption track. In an offline browser with JavaScript disabled, read the extracted edition through local file URLs, opened an answer key, played MP3 and H.264 media with captions, checked each chapter at 320 pixels and confirmed print styles keep the answers. |
| `npm run test:browser` | Ran all solutions in WebAssembly, checked per-case feedback, reload, separate drafts, download contents, progress, worksheet links and the 144 course routes. Alternating changes in a lesson and lab preserved both a note and a saved run. The dashboard picked up later edits. |
| `npm run test:a11y` | axe reported zero violations on 14 interactive views and two reader pages in each color scheme. These include a revealed coding solution, an expanded semester brief, lab calculations and a scrollable data table. |
| Targeted checks | Tested one successful configuration in each of the 16 labs, including save, reset, reload and a different follow-up setting. Inspected the reading edition on a desktop and phone. Checked all README image badges. |

One local WebKit preview initially appended a text suffix to a notebook. GitHub Pages served the correct notebook MIME type and file name. Setting explicit download names also preserved the extension in local preview. The tests now require the exact practice and project notebook filenames.

These checks use local study records in disposable browser profiles. The progress record does not synchronize between devices. Use a JSON export to move it. A later edit to the same note replaces an earlier one. The offline reader and standalone notebooks do not write to the progress record.

## First public build · 26 December 2026

[Pages run on GitHub](https://github.com/dmoliveira/ai-ml-atlas/actions/runs/51888922440) for [ed4942f](https://github.com/dmoliveira/ai-ml-atlas/commit/ed4942fde8c00e67c306cf001f9b04687a7ca35c) passed on the Linux runner with Node 24. The resulting [site](https://dmoliveira.github.io/ai-ml-atlas/) returned HTTP 200. All 235 published files matched the local production build byte for byte. One caption request returned a transient HTTP 503 before a successful retry.

Local checks used an Apple silicon Mac on macOS 26.4.1, Node 26.15.1, npm 11.21.3, Playwright 1.66.1, Python 3.12.16 for projects and FFmpeg 9.1. Checks ran from the project root.

| Command | Observation |
| --- | --- |
| `npm test` | 13 JavaScript tests passed. Executed 96 Python examples, checked 96 three-choice questions and 384 distinct numerical records. Regenerated notebook contents matched the tracked files. |
| `npm run build` | Built relative asset links for a project subdirectory. The browser requested the Python payload only after running code. |
| `npm run test:browser` | Chromium 161, WebKit 27.2 and Firefox 162 each passed the full route walk locally, including 320 px layout checks and internal links. Use `BROWSER=webkit` or `BROWSER=firefox` to select an engine. |
| `npm run test:a11y` | axe found zero violations on 12 representative pages in each color scheme. Search names and the header passed additional checks with both keyboard hints at 390 and 1280 px. |
| `python tests/projects.py` | Executed all 16 notebooks on CPU with the Hub offline. Each produced a nonempty PNG decoded by Pillow. |
| `npm run test:media` | Fully decoded 96 MP3 introductions (51.1 minutes) and 16 videos (6.9 minutes). Checked for audio and video streams plus ordered cues ending within 250 ms of video length. |
| `ATLAS_URL=https://dmoliveira.github.io/ai-ml-atlas/ FULL_COURSE=1 npm run test:browser` | Chromium passed the entire 144-page course walk on the public origin with no page errors or HTTP failures. All 96 examples ran in Pyodide. |

The interaction test covers keyboard search, filters, theme, audio playback and speed, an edited Python program, cancellation, exception feedback, concept feedback, numerical reviews, note escaping, completion, saved settings, 3D keyboard rotation, PNG and CSV downloads, video and captions, notebook and report downloads, invalid backups, cancellation, successful restoration and a browser with storage blocked. The visual review included desktop, tablet and phone screenshots. All 49 chapter reading links responded with HTTP 200 when checked with curl following redirects.

## Reference experiments

The project run used NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.1, scikit-learn 1.8.0, Matplotlib 3.10.8, NetworkX 3.7, XGBoost 3.5.0, PyTorch 2.16.0, Transformers 4.57.6, faiss-cpu 1.16.1 and Pillow 13.0.0.

| Experiment | Observed result on the included task |
| --- | --- |
| [Fault detector](../public/python/03.py) | A random split shared 48 device IDs and scored 89.6% accuracy. Holding out devices reduced it to 56.7%. |
| [Tree benchmark](../public/python/07.py) | Using identical training, validation and test rows, test MAE was 2.881 for a tree, 2.312 for a random forest and 2.201 for XGBoost gbtree. |
| [Sequence forecast](../public/python/11.py) | Seasonal, ridge and GRU one-step MAE were 1.194, 0.866 and 1.489 on this signal. |
| [Masked token](../public/python/12.py) | Correct on 8 of 8 held-out combinations with context and 4 of 8 when that context was masked. |
| [Vector retrieval](../public/python/13.py) | Top-five overlap with exact retrieval rose from 74.5% at one probe to 100% at eight probes. Precision on known queries was 83.6% at eight probes. |

See [all observations and extension prompts](../curriculum/outcomes.py). These small, seeded runs illustrate the lesson. They do not establish general model rankings. The study record is local and exportable. Browser checks used isolated profiles. No real posts, payments or account actions were made. Colab links are provided for convenience. Execution was verified locally, without a hosted Colab session. Automated accessibility checks do not cover every assistive technology or replace student feedback.
