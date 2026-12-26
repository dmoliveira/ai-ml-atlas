# Semester 2 · A rover that can change its mind

[Open this investigation on AI/ML Atlas](https://dmoliveira.github.io/ai-ml-atlas/guide/?semester=2)

When travel times change during a delivery, is replanning worth the extra search?

## Starting material

- [Project 03 · Audit a fault detector](https://dmoliveira.github.io/ai-ml-atlas/projects/data-leakage-fault-detection/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/03.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/03.ipynb))
- [Project 04 · Route a delivery rover](https://dmoliveira.github.io/ai-ml-atlas/projects/astar-route-planning/) ([Python](https://dmoliveira.github.io/ai-ml-atlas/python/04.py), [notebook](https://dmoliveira.github.io/ai-ml-atlas/notebooks/04.ipynb))

## Week 13 · Plan before looking at test outcomes

Reuse the directed grid in project 04. Find the minimum-cost route before any delays. Generate 30 reproducible scenarios. In each, select one edge uniformly from the part of the original route after move three. Increase its cost by a random integer from 1 through 8. Hide this information until the rover completes move three.

- [ ] Save the starting code and a record of the exact versions.
- [ ] Record your prediction, comparison metric and decision rule below.
- [ ] Freeze the data split or scenarios, seeds and budget.

**I predict …**

**The evidence that would change my mind is …**

**My commands, environment and split are …**

## Week 14 · Run the comparison

Replay each scenario twice. In one run the rover keeps its original route. In the other it runs cost-aware search from the current cell after the update. Charge both policies for the same first three moves. Record realized cost and extra expansions. Check one changed route against NetworkX.

Keep one row per condition. Add rows and columns to match the requested comparison.

| Run | Seed or scenario | Setting | Metric and units | Value | Sample count |
| --- | --- | --- | --- | --- | --- |
| Baseline | | | | | |
| Change | | | | | |

## Evidence and interpretation

Show a map of one changed route, a plot of paired cost differences and the share of scenarios where replanning helped. Count ties and discuss the bias in placing delays on the original route.

- [ ] Attach a labeled figure and a short text description that conveys the same finding.
- [ ] Describe one error, unexpected observation or inconclusive result.
- [ ] State the limits of the evidence and the next test you would run.

**My decision, with the supporting numbers, is …**

## Peer review

Can you reproduce the same delayed edge from the reported seed? Check that the planner cannot see the delay at the start.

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

Repeat with delays drawn from all edges. Find the largest acceptable price per extra node expansion before the average net benefit disappears.

[Share a replication or a question](https://github.com/dmoliveira/ai-ml-atlas/discussions/categories/show-and-tell)
