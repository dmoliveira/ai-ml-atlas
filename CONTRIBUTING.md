# Contributing to AI/ML Atlas

A good correction gives the reader a way to test the claim. Report an error [in an issue](https://github.com/dmoliveira/ai-ml-atlas/issues/new/choose), ask questions and propose topics in [Discussions](https://github.com/dmoliveira/ai-ml-atlas/discussions), or send a focused pull request. Please follow our [community guidelines](CODE_OF_CONDUCT.md).

## Work locally

Use Node.js 24 or newer and Python 3.12. Run these commands in the checkout.

```bash
npm ci
npm run dev
```

The prebuild steps compile the Python-authored course and copy the pinned Pyodide files to a local runtime directory. Do not commit those generated directories. Edit the source and restart the dev server after changing Python material.

## Improve a lesson

1. Find its module in [curriculum](curriculum). Keep its slug stable because bookmarks, notes, links and reviews use it. Write a concrete example, a rule with its assumptions and a change the student can test.
2. Keep each lesson’s code self-contained. Use the Python standard library, bound loops and print the result. The browser starts each run in a fresh worker and stops long-running code. Use external libraries in the workshop and chapter project.
3. In `L(...)`, supply one concept question, a correct choice, two plausible distractors and an explanation. The client reorders the choices. Write four numerical problems with units, a numeric answer and a worked reason. Independently check the arithmetic and the displayed rounding. Use percentage points consistently. Add an independent check to [the numerical tests](tests/drills.py) using the values the learner sees.
4. Add a matching task by slug in [curriculum/coding](curriculum/coding). Include the required signature, a precise goal, a hint, a working implementation and at least three calls with answers. Cover a normal input and a boundary condition. The [checker](public/python/grader.py) and the generated practice book use the same numeric tolerance. Keep functions deterministic and testable with the standard library.
5. Match the lesson slug in [curriculum/sessions](curriculum/sessions). State what the learner can do, explain why the method works and give a worked example with the assumptions, intermediate steps and interpretation. Write an independent problem with a hint and a complete solution. Use the [first prediction](curriculum/sessions/01_python.py) as a model.
6. For the experiment, ask the reader to predict the result and specify a change to try after the first run. Print one row per line with `sep=" | "`. Use the same precision in the reference rows and explain the pattern. [The lesson checks](tests/exercises.py) compare every line. [The browser tests](tests/browser.js) repeat that comparison in Pyodide.
7. Add an entry under the same slug in [curriculum/investigations](curriculum/investigations). Introduce a new scenario, give a small table of observations and ask three connected numerical questions. Include units, a hint and the reasoning behind each answer. Finish with a change to the scenario and a worked response. The standalone Python calculation must assign the three values to `answers` in question order. The helper prints them for the reader.
8. Annotate the original example in `trace`. Give its exact output, explain the change suggested in the lesson and label consecutive code blocks by their last line number, counting blank lines. [The Python checks](tests/exercises.py) compare all three computed answers and the original output. Rebuild the project and practice notebooks with `npm run notebooks`.
9. In [curriculum/workshops](curriculum/workshops), show how a library implements the lesson’s idea. Give three to six named settings, two numeric measurements, one prediction with a unique answer, a hint and a worked extension. Write a self-contained CPU program that assigns `rows` a list of triples in the same order as the reference table. The helper prints both values rounded to four decimal places. Check the measurements with `npm run test:workshops` in the full Python environment.
10. For a chapter project, edit the numbered [Python script](public/python). Each `# %% Heading` starts a notebook cell. State the dataset, seed, split and metric. Compare a baseline on the same examples and keep tuning out of the final test. Run the experiment and update [the observed results](curriculum/outcomes.py) and the relevant plot when needed.
11. Run `npm run notebooks` and include changed notebooks. The notebook check executes each practice cell twice, once with a starter and once with a solution. If the `lead` or `why` fields change, rebuild the affected audio. If a lab changes, keep the chart, numerical table, captions, presets, motion and reference calculations consistent.

## Extend concepts and cases

- Add each definition, short topic title and two possible corrections to [the concept bank](curriculum/concepts). Check that the related lesson teaches a useful next step. The glossary, lesson, print chapter and notebook all use that entry.
- Write a small, reproducible decision in [the case bank](curriculum/cases). Separate the question, assumptions, calculation, evidence, decision and limitations. Link two relevant lessons and an authoritative source. The code should leave a short list of unique labels and numeric results in `rows`. The helper adds the tab-separated print loop.
- Define one controlled change in [bank.py](curriculum/cases/bank.py). Calculate both sets of answers independently and cover the new outcome in [the case tests](tests/cases.py). Run `npm run notebooks` and include the matching Python scripts and case notebooks. The case browser check runs both programs in WebAssembly and verifies that each draft survives switching.
- Keep published URLs stable in [the chapter map](curriculum/addresses.py) and the case and lesson slugs. Add static content and structured data for every new public route. [The discovery checks](tests/discovery.py) inspect the produced HTML without scripts, compare it with the curriculum, and follow links from the homepage.

## Write a library tutorial

- Pick one behavior a student can reproduce on a CPU. Put three percent cells in [the tutorial scripts](public/python/tutorials). Keep inputs small enough to trace by hand. Use a fixed seed where needed and state the package constraints.
- Add to [the tutorial bank](curriculum/tutorials). Include the starting problem, each step’s purpose and observed output, a wrong-answer hint, one controlled change, a worked solution and a link to the primary documentation. Choose two lessons that lead naturally into the experiment.
- Draw the result in [tutorial_figures.py](scripts/tutorial_figures.py). Describe the comparison in words in [the figure metadata](curriculum/tutorials/bank.py). The same figure appears in the article, reading edition and link preview. Run `python scripts/tutorial_figures.py` in the project environment and inspect small and large renderings.
- Run `npm run notebooks` to update the five notebook series. The normal checks compare notebook cells with their sources. Run `npm run test:tutorials` with the full Python environment active to execute the three examples and the follow-up cell for each library and compare stdout with the displayed answers.

## Add a chapter discussion

Write a learning goal and two connected problems in [the discussion bank](curriculum/discussion). Give the reader enough information to calculate a number and defend a decision. Change one assumption, show the new answer and identify a limitation. Link a lesson in the chapter. [The checks](tests/discussion.py) recompute key values. Open both disclosures and verify the direct `#discussion` link from the community directory. Check the separate answer key in the [print edition](https://dmoliveira.github.io/ai-ml-atlas/reader/).

## Maintain the worksheets and reading edition

- Edit [the investigation briefs](curriculum/capstones.py) and run `npm run briefs` to regenerate the Markdown worksheets. Each one pairs two chapters. Keep the examples compatible with the corresponding Python projects.
- [The reader generator](scripts/reader.py) uses the lesson sources, lab calculations, transcript, plots and original recordings. The development server prepares a local copy under public. The production build writes the reader and archive directly into dist. Commit the source files only.
- [The publication list](scripts/assets.py) explicitly selects every public file that goes in the course. Add shared resources under materials and interactive-only dependencies under browser_files. The archive test checks every local file link, anchor and caption track.

## Test before submitting

```bash
npm test
npm run build
npx playwright install chromium --only-shell
npm run test:discovery
npm run test:reader
npm run test:browser
npm run test:a11y
```

The browser tests serve the production site below a project subdirectory. Finish the build before starting a test. On Linux, add `--with-deps` if Chromium needs operating-system packages. For an optional cross-engine check, install Firefox or WebKit through Playwright and set `BROWSER=firefox` or `BROWSER=webkit` for the browser command. For a deployment, set `ATLAS_URL` to the site URL ending in a slash. Add `FULL_COURSE=1` to walk every unit remotely.

For workshops, tutorials and projects, use a clean environment. The workshop check runs each program in a fresh namespace and compares both columns with the published measurements. The project test executes every notebook code cell in a separate process per notebook, writes into a temporary folder and checks the resulting plot. Run only code you have reviewed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r public/python/requirements-all.txt
python tests/projects.py 7 12 13
python tests/projects.py
python tests/tutorials.py --execute
python tests/workshops.py --execute
```

## Update a lab or recording

- [catalog.js](src/labs/catalog.js) holds the controls, descriptions, four demonstration presets and narration. [models.js](src/labs/models.js) computes the values. [draw.js](src/labs/draw.js) projects the scene and [tables.js](src/labs/tables.js) supplies the accessible table and CSV. Update [the lab targets](src/labs/targets.js) and [worked calculations](src/labs/calculations.js) alongside changes to the models.
- Keep a numerical control for any point that can be moved by clicking a chart. Use a small case with a known answer in [the lab tests](tests/labs.test.js). Verify that keyboard interaction, saved runs, table rows and the settings link agree.
- Rebuilding media is optional for normal development. Use FFmpeg with ffprobe, libmp3lame and libx264, the `cwebp` command, Chromium and a separate Python environment with `kokoro-onnx==0.6.1`. Supply the external files `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` from the [Kokoro ONNX releases](https://github.com/thewh1teagle/kokoro-onnx/releases) in a directory of your choice. Set `KOKORO_DIR` to that directory. The example below regenerates chapter two.

```bash
python scripts/narrate.py "$KOKORO_DIR" --chapters 2 --force
python scripts/narrate.py "$KOKORO_DIR" --videos --chapters 2 --force
npm run videos -- 2
npm run test:media -- --write-durations
```

The media check verifies every file. Use `--write-durations` after changing any lesson audio and include [the updated durations](src/data/durations.json). This lets the player display the length before loading an MP3. Run `npm run test:media` without the flag to check the committed values.

The narrator skips existing recordings unless `--force` is given. The video command reads local cue WAVs in `.work/speech`, then writes an MP4, a VTT file and a WebP poster. Watch the changed clip with captions on and check mathematical labels against the live diagram. See [credits and licenses](docs/credits.md).

### Responsive artwork

Use `bash scripts/responsive-art.sh` after replacing a chapter illustration or the wide banner. This optional step needs `dwebp` and `cwebp`. Commit both sizes and check the subject at phone and desktop widths. The reading edition and large chapter views use the original images. New public assets need an entry in [the distribution list](scripts/assets.py).

## Review and publication

Describe the learning goal, your change, the commands you ran and any limits. Include a narrow and wide screenshot for visible changes. Leave out tokens, model weights, personal directories, student notes and backup files. For a new dataset, document permission, attribution, transformations and reproducible access.

The [Pages workflow](.github/workflows/pages.yml) tests changes on pull requests. Only a successful build of the default branch can publish to the configured Pages environment.

To compare the live release with a fresh build of the deployed commit, run `python3 tests/published.py`. The manual check needs curl. It requests each HTML URL, the sitemap and a missing path. Use `--assets` to check the offline archive, notebooks, media and other build resources. A local change, an older deployment or a cached response may cause a mismatch. Keep personal files out of the build directory.

## Public pages and study links

Use stable lesson IDs. The identifiers in [the route map](src/urls.js) also identify study records and old classroom links. Keep them independent of headlines. [Public addresses](curriculum/addresses.py) set permanent paths for chapters, labs and projects. Set the explanatory title and project description in [titles.py](curriculum/concepts/titles.py).

Write one [glossary entry](curriculum/concepts) per lesson with a short definition, searchable aliases, a realistic mistake, two possible repairs, a worked explanation and a different lesson to follow. Supply the effective repair first. The renderer varies the displayed order in all editions. Regenerate notebooks after editing a lesson or glossary entry.

Run `npm run build` followed by `npm run test:discovery` to check the built HTML, project-relative asset paths, structured data, sitemap, old fragment links, browser history and no-script navigation. The [search review](docs/search-review.md) describes the baseline and verification. Maintain the [lab descriptions and image text](curriculum/previews.py) alongside the corresponding experiments. A title or summary should help someone choosing between lessons. Avoid promises about grades, rankings or measured performance without evidence.
