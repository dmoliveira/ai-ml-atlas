# Semester 3 · Three classifiers, two sets of units

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=3)

Can a change of measurement units alter a classifier’s ranking or the reliability of its probabilities?

## Starting material

- [Project 05 · Estimate a server’s power draw](https://dmoliveira.github.io/ai-ml-atlas/projects/server-power-regression/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/05.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/05.ipynb))
- [Project 06 · Classify interlocking moons](https://dmoliveira.github.io/ai-ml-atlas/projects/classifying-moons/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/06.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/06.ipynb))

## Week 13 · Plan before looking at test outcomes

Reuse the moons and the 350 / 150 / 150 row split in project 06. Compare logistic regression, nearest neighbors and an RBF support vector classifier. Enable probability estimation for the support vector model with a fixed seed. Select settings on validation only. Define two slices by the training median of the first coordinate.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Repeat after multiplying the second feature by 100. For both unit systems, compare raw inputs with a standardizer fitted on training rows. Use the same split and search budget throughout. For each slice report counts, Brier score and ROC AUC. Mark AUC undefined if only one class is present.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Deliver a table with the 12 model and preprocessing combinations, a reliability plot with bin counts and one example where rank and probability quality tell different stories. Report a lack of disagreement if the scores agree.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Check that the two unit systems refer to the same test row IDs. Can you reproduce one Brier score directly from the exported probabilities and labels?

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

Lock one family and its setting. Test a train-only calibration procedure and measure whether any improvement survives five new dataset seeds.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
