# Semester 7 · Evidence before an answer

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=7)

Can a retrieval system tell when a plausible-looking passage fails to answer the question?

## Starting material

- [Project 13 · Build a searchable course index](https://dmoliveira.github.io/ai-ml-atlas/projects/faiss-search-index/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/13.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/13.ipynb))
- [Project 14 · Denoise a ring of points](https://dmoliveira.github.io/ai-ml-atlas/projects/diffusion-denoising/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/14.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/14.ipynb))

## Week 13 · Plan before looking at test outcomes

Make 24 original questions from the course. Give 16 a supporting excerpt and leave eight unanswerable from your collection. For each answerable question include a near miss that shares keywords but contradicts or omits an essential condition. Label passage IDs before indexing. Reserve half of each group for development and half for testing.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Reuse the normalized TF-IDF and exact FAISS index in project 13. Compare the top result with the first three. Choose an abstention threshold on development data, including a rule for an all-zero query vector. Freeze it. For a simple answerer, return the best passage’s first sentence with its ID or abstain.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Report evidence hits at 1 and 3 on answerable queries, correct abstentions on unanswerable ones and supported answers among non-abstentions. Show raw counts. Distinguish a retrieval miss from a misleading answer built from a retrieved passage.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Read a cited excerpt without seeing the system output. Does the excerpt actually justify the answer? Check that a paraphrase of the test question was absent from development.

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

Replace the extractive answerer with a local generator and keep retrieval fixed. Have two readers independently score support for each factual claim, including disagreements.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
