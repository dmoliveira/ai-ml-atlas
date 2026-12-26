# Semester 6 · The price of longer context

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=6)

Does a longer history pay for its memory cost in a recurrent or attention-based forecaster?

## Starting material

- [Project 11 · Forecast an hourly load curve](https://dmoliveira.github.io/ai-ml-atlas/projects/gru-load-forecast/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/11.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/11.ipynb))
- [Project 12 · Teach a tiny transformer a grammar](https://dmoliveira.github.io/ai-ml-atlas/projects/train-a-tiny-bert/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/12.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/12.ipynb))

## Week 13 · Plan before looking at test outcomes

Use project 11’s hourly series for both models. Compare histories of 12, 24 and 48 hours on identical target timestamps starting at hour 48. Reserve days 36–40 for validation and 41–50 for the final test. Refit normalization on the first 35 days. Include the 24-hour seasonal copy as a reference.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Compare the GRU with a single self-attention block using a learned scalar input projection, position embeddings and a prediction head on the last history token. Only past readings may enter the window. Match examples, optimizer steps and seeds across the six runs. Record parameter counts, elapsed time and peak process memory in a fresh process per run.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Plot one-step test MAE against context length. Supply a table of measured resources, the memory measurement method and an error trace covering one day. Explain which past observations were available at each forecast time.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Check the first and last target indices in every run. Would any window include the target or normalize with a statistic computed in the future?

Ask a classmate to repeat one result from your instructions. For solo study, rerun it from a fresh directory.
Remove personal paths, secrets and private data before sharing.

**What the reviewer could reproduce …**

**What I changed after review …**

Award 0 for missing evidence, 1 for partial evidence and 2 for a clear demonstration.
An experiment with a negative result can earn all ten points.

| Criterion | Score out of 2 | Evidence or next improvement |
| --- | --- | --- |
| Testable question and prediction | | |
| Reproducible baseline | | |
| Controlled comparison | | |
| Interpretation of a figure | | |
| Limitation and follow-up | | |

## Optional extension

Add a shuffled-position control and compare it with the original model. Repeat with a fixed wall-clock budget and examine whether your recommendation changes.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
