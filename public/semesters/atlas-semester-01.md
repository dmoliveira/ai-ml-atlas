# Semester 1 · A forecast that admits uncertainty

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=1)

How much does a weekday calendar help a bike station plan for the morning rush, and how often does the true count fall outside your forecast band?

## Starting material

- [Project 01 · Forecast a bike station](https://dmoliveira.github.io/ai-ml-atlas/projects/bike-demand-forecast/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/01.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/01.ipynb))
- [Project 02 · Tune a sensor by gradient descent](https://dmoliveira.github.io/ai-ml-atlas/projects/gradient-descent-sensor-calibration/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/02.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/02.ipynb))

## Week 13 · Plan before looking at test outcomes

Use the 28 days in project 01. Fit three rules on days 1–14 only. Try a single mean, a single median and separate weekday and weekend means. Predict the next seven days. For each rule, use the largest absolute error on days 15–21 as its band half-width. Write down which rule you expect to win before looking at the last week.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Keep the rules and bands fixed. Plot forecasts and bands for days 22–28. Report mean absolute error, band width and the count covered out of seven. Repeat in a separate copy with day 23 changed to 15 checkouts. Mark the artificial holiday clearly.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Submit one time plot with the three periods labeled, a three-row results table and a recommendation for a station manager. Explain why seven calibration days cannot guarantee coverage during a holiday.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Recompute one interval by hand. Did any value from the last week affect its width?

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

Regenerate the month with 20 seeds. Compare the range of coverage counts and explain how wider bands can look successful while being less useful.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
