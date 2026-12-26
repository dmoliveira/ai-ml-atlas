"""Two-week investigations for each pair of chapters. No new data dependencies."""


def study(title, question, prepare, experiment, evidence, peer, extend):
    return dict(title=title, question=question, prepare=prepare, experiment=experiment,
                evidence=evidence, peer=peer, extend=extend)


CAPSTONES = [
    study(
        "A forecast that admits uncertainty",
        "How much does a weekday calendar help a bike station plan for the morning rush, "
        "and how often does the true count fall outside your forecast band?",
        "Use the 28 days in project 01. Fit three rules on days 1–14 only. Try a single mean, "
        "a single median and separate weekday and weekend means. Predict the next seven days. "
        "For each rule, use the largest absolute error on days 15–21 as its band half-width. "
        "Write down which rule you expect to win before looking at the last week.",
        "Keep the rules and bands fixed. Plot forecasts and bands for days 22–28. Report mean "
        "absolute error, band width and the count covered out of seven. Repeat in a separate "
        "copy with day 23 changed to 15 checkouts. Mark the artificial holiday clearly.",
        "Submit one time plot with the three periods labeled, a three-row results table and "
        "a recommendation for a station manager. Explain why seven calibration days cannot "
        "guarantee coverage during a holiday.",
        "Recompute one interval by hand. Did any value from the last week affect its width?",
        "Regenerate the month with 20 seeds. Compare the range of coverage counts and explain "
        "how wider bands can look successful while being less useful."
    ),
    study(
        "A rover that can change its mind",
        "When travel times change during a delivery, is replanning worth the extra search?",
        "Reuse the directed grid in project 04. Find the minimum-cost route before any delays. "
        "Generate 30 reproducible scenarios. In each, select one edge uniformly from the part "
        "of the original route after move three. Increase its cost by a random integer from "
        "1 through 8. Hide this information until the rover completes move three.",
        "Replay each scenario twice. In one run the rover keeps its original route. In the "
        "other it runs cost-aware search from the current cell after the update. Charge both "
        "policies for the same first three moves. Record realized cost and extra expansions. "
        "Check one changed route against NetworkX.",
        "Show a map of one changed route, a plot of paired cost differences and the share of "
        "scenarios where replanning helped. Count ties and discuss the bias in placing delays "
        "on the original route.",
        "Can you reproduce the same delayed edge from the reported seed? Check that the planner "
        "cannot see the delay at the start.",
        "Repeat with delays drawn from all edges. Find the largest acceptable price per extra "
        "node expansion before the average net benefit disappears."
    ),
    study(
        "Three classifiers, two sets of units",
        "Can a change of measurement units alter a classifier’s ranking or the reliability of its probabilities?",
        "Reuse the moons and the 350 / 150 / 150 row split in project 06. Compare logistic "
        "regression, nearest neighbors and an RBF support vector classifier. Enable probability "
        "estimation for the support vector model with a fixed seed. Select settings on validation "
        "only. Define two slices by the training median of the first coordinate.",
        "Repeat after multiplying the second feature by 100. For both unit systems, compare raw "
        "inputs with a standardizer fitted on training rows. Use the same split and search budget "
        "throughout. For each slice report counts, Brier score and ROC AUC. Mark AUC undefined "
        "if only one class is present.",
        "Deliver a table with the 12 model and preprocessing combinations, a reliability plot "
        "with bin counts and one example where rank and probability quality tell different stories. "
        "Report a lack of disagreement if the scores agree.",
        "Check that the two unit systems refer to the same test row IDs. Can you reproduce one "
        "Brier score directly from the exported probabilities and labels?",
        "Lock one family and its setting. Test a train-only calibration procedure and measure "
        "whether any improvement survives five new dataset seeds."
    ),
    study(
        "Is compression worth its cost?",
        "Can a lower-dimensional sensor representation speed up a boosted model without losing predictive signal?",
        "Keep the features, target and row split from project 07. Create a 32-channel array by "
        "multiplying the four inputs by a fixed 4 × 32 Gaussian matrix drawn with seed 23. "
        "Add independent Gaussian noise with standard deviation 0.05. Record the matrix and "
        "use the same expanded rows for every method.",
        "Fit XGBoost gbtree to the four original inputs, all 32 channels and PCA projections "
        "with 2, 4 and 8 components. Fit PCA on training rows only. Reuse the depth grid, seed, "
        "thread count and validation budget across methods. Measure test MAE and 30 warmed "
        "prediction times at one fixed batch size. Include the transform in each timed call.",
        "Plot median latency against MAE and show timing variation. Mark configurations for which "
        "no alternative is better on both axes. Record hardware, versions and the batch size.",
        "Time a single batch from raw channels to predictions. Did the original comparison "
        "accidentally exclude PCA work or include model fitting?",
        "Inject a useful signal with low variance. Test whether retaining most of the variance "
        "still preserves the information needed to predict the target."
    ),
    study(
        "A model card for shifted digits",
        "Can a single training change make a digit reader more robust to a shifted camera?",
        "Start with the digit images and stratified indices in project 10. Split off validation "
        "rows within training. Define a one-pixel horizontal translation with zero padding and "
        "check it on a hand-drawn array. Pick an acceptable clean-accuracy loss before training.",
        "Compare the same convolutional model with and without random horizontal translations "
        "of training images. Match initialization, minibatch order and update count for each of "
        "three paired seeds. Evaluate the frozen models on clean and shifted copies of the same "
        "test images. Report clean and shifted accuracy plus per-digit recall with counts.",
        "Write a one-page model card with intended use, dataset credit, exclusions, paired "
        "accuracy changes, three failure examples and the decision under your predeclared limit.",
        "Trace one translated input. Did a pixel from one edge wrap around to the opposite side? "
        "Verify that no transformed copy of a test item entered training.",
        "Hold the training recipe fixed. Evaluate a vertical shift and explain whether the "
        "original robustness claim transfers to this unseen change."
    ),
    study(
        "The price of longer context",
        "Does a longer history pay for its memory cost in a recurrent or attention-based forecaster?",
        "Use project 11’s hourly series for both models. Compare histories of 12, 24 and 48 hours "
        "on identical target timestamps starting at hour 48. Reserve days 36–40 for validation "
        "and 41–50 for the final test. Refit normalization on the first 35 days. Include the "
        "24-hour seasonal copy as a reference.",
        "Compare the GRU with a single self-attention block using a learned scalar input projection, "
        "position embeddings and a prediction head on the last history token. Only past readings "
        "may enter the window. Match examples, optimizer steps and seeds across the six runs. "
        "Record parameter counts, elapsed time and peak process memory in a fresh process per run.",
        "Plot one-step test MAE against context length. Supply a table of measured resources, the "
        "memory measurement method and an error trace covering one day. Explain which past observations "
        "were available at each forecast time.",
        "Check the first and last target indices in every run. Would any window include the target "
        "or normalize with a statistic computed in the future?",
        "Add a shuffled-position control and compare it with the original model. Repeat with a fixed "
        "wall-clock budget and examine whether your recommendation changes."
    ),
    study(
        "Evidence before an answer",
        "Can a retrieval system tell when a plausible-looking passage fails to answer the question?",
        "Make 24 original questions from the course. Give 16 a supporting excerpt and leave eight "
        "unanswerable from your collection. For each answerable question include a near miss that "
        "shares keywords but contradicts or omits an essential condition. Label passage IDs before "
        "indexing. Reserve half of each group for development and half for testing.",
        "Reuse the normalized TF-IDF and exact FAISS index in project 13. Compare the top result "
        "with the first three. Choose an abstention threshold on development data, including a "
        "rule for an all-zero query vector. Freeze it. For a simple answerer, return the best "
        "passage’s first sentence with its ID or abstain.",
        "Report evidence hits at 1 and 3 on answerable queries, correct abstentions on unanswerable "
        "ones and supported answers among non-abstentions. Show raw counts. Distinguish a retrieval "
        "miss from a misleading answer built from a retrieved passage.",
        "Read a cited excerpt without seeing the system output. Does the excerpt actually justify "
        "the answer? Check that a paraphrase of the test question was absent from development.",
        "Replace the extractive answerer with a local generator and keep retrieval fixed. Have two "
        "readers independently score support for each factual claim, including disagreements."
    ),
    study(
        "A release decision in simulation",
        "Should a learned rover policy keep operating if its actuators start slipping?",
        "Train project 15’s policy with three seeds. Freeze the action tables. Before running "
        "evaluation, write a release contract with minimum success, maximum pit rate and a fallback. "
        "Treat a timeout as its own outcome. Use a shortest safe path controller as the baseline.",
        "Evaluate each policy on 100 episodes at each slip probability of 0, 0.05 and 0.15. On a "
        "slip, replace the intended move with a uniformly drawn alternative. Reuse random draws "
        "by episode and step across policies. Keep the 60-step cutoff and disable learning. "
        "Record success, pits, timeouts, episode length and total reward.",
        "Produce a release memo with outcome counts, uncertainty intervals, a failed trajectory "
        "if one occurs, a go or hold decision for each setting and a rollback trigger. Limit the "
        "decision to the simulation and the tested conditions.",
        "Replay a selected episode using only the report. Do all endpoints, including timeouts, "
        "sum to 100? Can you verify that evaluation left the action table unchanged?",
        "Move one wall after deployment. Compare a frozen policy, a controlled retraining run and "
        "the fallback using the same new environment and a fresh set of evaluation draws."
    ),
]
