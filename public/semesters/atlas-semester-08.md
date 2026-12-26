# Semester 8 · A release decision in simulation

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=8)

Should a learned rover policy keep operating if its actuators start slipping?

## Starting material

- [Project 15 · Teach a rover to reach a goal](https://dmoliveira.github.io/ai-ml-atlas/projects/rover-q-learning/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/15.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/15.ipynb))
- [Project 16 · Write a release audit](https://dmoliveira.github.io/ai-ml-atlas/projects/model-release-audit/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/16.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/16.ipynb))

## Week 13 · Plan before looking at test outcomes

Train project 15’s policy with three seeds. Freeze the action tables. Before running evaluation, write a release contract with minimum success, maximum pit rate and a fallback. Treat a timeout as its own outcome. Use a shortest safe path controller as the baseline.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Evaluate each policy on 100 episodes at each slip probability of 0, 0.05 and 0.15. On a slip, replace the intended move with a uniformly drawn alternative. Reuse random draws by episode and step across policies. Keep the 60-step cutoff and disable learning. Record success, pits, timeouts, episode length and total reward.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Produce a release memo with outcome counts, uncertainty intervals, a failed trajectory if one occurs, a go or hold decision for each setting and a rollback trigger. Limit the decision to the simulation and the tested conditions.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Replay a selected episode using only the report. Do all endpoints, including timeouts, sum to 100? Can you verify that evaluation left the action table unchanged?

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

Move one wall after deployment. Compare a frozen policy, a controlled retraining run and the fallback using the same new environment and a fresh set of evaluation draws.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
