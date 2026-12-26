# Semester 4 · Is compression worth its cost?

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=4)

Can a lower-dimensional sensor representation speed up a boosted model without losing predictive signal?

## Starting material

- [Project 07 · Benchmark tree ensembles](https://dmoliveira.github.io/ai-ml-atlas/projects/xgboost-vs-random-forest/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/07.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/07.ipynb))
- [Project 08 · Map the shapes of digits](https://dmoliveira.github.io/ai-ml-atlas/projects/clustering-handwritten-digits/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/08.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/08.ipynb))

## Week 13 · Plan before looking at test outcomes

Keep the features, target and row split from project 07. Create a 32-channel array by multiplying the four inputs by a fixed 4 × 32 Gaussian matrix drawn with seed 23. Add independent Gaussian noise with standard deviation 0.05. Record the matrix and use the same expanded rows for every method.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Fit XGBoost gbtree to the four original inputs, all 32 channels and PCA projections with 2, 4 and 8 components. Fit PCA on training rows only. Reuse the depth grid, seed, thread count and validation budget across methods. Measure test MAE and 30 warmed prediction times at one fixed batch size. Include the transform in each timed call.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Plot median latency against MAE and show timing variation. Mark configurations for which no alternative is better on both axes. Record hardware, versions and the batch size.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Time a single batch from raw channels to predictions. Did the original comparison accidentally exclude PCA work or include model fitting?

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

Inject a useful signal with low variance. Test whether retaining most of the variance still preserves the information needed to predict the target.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
