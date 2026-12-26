# Verification record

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
