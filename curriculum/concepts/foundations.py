"""Years begin with a definition students can test against a concrete mistake."""
from . import topic

DATA = {
    "first-model": topic(
        "Baseline model", "supervised learning mean forecast prediction benchmark",
        "A baseline model is a simple prediction rule that gives you a score to beat. Start with the average of earlier bike rentals.",
        "A station forecaster uses the mean of all 30 days to predict day 30. The analyst says one extra day barely changes the mean.",
        "Fit on days 1–29, then score day 30.", "Keep all 30 days but round the prediction.",
        "At closing time on day 29 the last count is unknown. If the first 29 counts average 8 and the last count is 38, the leaked mean is 9. That single peek reduces the reported error from 30 bikes to 29.",
        "honest-splits"),
    "python-loops": topic(
        "Python functions and loops", "iteration list comprehensions return None missing",
        "A Python loop visits observations in sequence. A function gives one transformation a name so you can reuse it and test its edge cases.",
        "A power logger skips every value that fails if reading. Its daily average rises after a new meter begins reporting zeroes.",
        "Skip only readings equal to None by identity.", "Sort the observations before filtering.",
        "Zero is a valid number and is false in a Boolean condition. On [0, 4, None] the available readings average 2. The expression reading is not None keeps the zero, whereas a truth test leaves only 4.",
        "missing-data"),
    "rows-and-labels": topic(
        "Features and labels", "target predictors rows columns shape X y supervised learning",
        "Features are the inputs available when you make a prediction. A label is the outcome you use to train or evaluate the model.",
        "A training table contains 200 devices and 12 readings for each. A teammate reshapes it into one long column and keeps 200 device labels.",
        "Keep one row per device and align labels by ID.", "Repeat each label 12 times and shuffle the rows.",
        "A device-level prediction needs 200 examples with 12 features each. Repeating labels changes the question to single-reading prediction. It can also put readings from the same device on both sides of a random split.",
        "network-shapes"),
    "missing-data": topic(
        "Missing data and imputation", "NaN null median outlier robust statistics",
        "Imputation replaces a missing observation with an estimate. A training-set median can fill gaps while preserving genuine zero readings.",
        "A sensor sends 0, 2, 4 and one missing value. A script replaces the missing value with zero before estimating the median of available readings.",
        "Compute the median of 0, 2 and 4 first.", "Drop all zeroes, then take the median.",
        "The three measured values have median 2. Filling early creates [0, 0, 2, 4] with median 1. Dropping the measured zero instead gives 3. Either change invents information about a reading.",
        "pipeline"),
    "histograms": topic(
        "Histogram bins", "distribution density frequency intervals plotting",
        "A histogram groups numerical observations into intervals. For unequal bin widths, density makes each bar’s area represent probability.",
        "Ten events fall in [0, 1) and ten in [1, 3). A density plot gives both bars the same height because the counts match.",
        "Use heights 0.5 and 0.25.", "Use heights 0.5 and 0.5.",
        "Each interval contains half the probability. Divide that fraction by the bin width. The two areas are 0.5 × 1 and 0.25 × 2. Equal heights would give the wider interval twice as much area.",
        "distribution-shift"),
    "baseline-error": topic(
        "Mean absolute error", "MAE signed error bias forecast evaluation",
        "Mean absolute error (MAE) averages the sizes of prediction errors in the original units. Errors on opposite sides both count.",
        "A forecast misses by +6 on Monday and −6 on Tuesday. Its owner reports a typical miss of zero.",
        "Report MAE alongside the signed mean.", "Add more decimal places to the signed mean.",
        "The signed errors cancel, so they reveal no overall direction of bias here. The absolute errors are both 6. Reporting both summaries distinguishes a model that is exact from one that alternates between large misses.",
        "loss-functions"),
}

MATH = {
    "dot-product": topic(
        "Dot product", "inner product vector similarity weighted sum orthogonal",
        "A dot product multiplies matching vector components and adds the products. It measures alignment and also depends on vector lengths.",
        "A retrieval system calls [10, 10] more aligned with [1, 0] than [1, 0] itself because the first dot product is larger.",
        "Compare unit vectors when only direction matters.", "Square the raw dot products to compare angles.",
        "The raw scores are 10 and 1. After dividing by both lengths the scores are about 0.707 and 1. The long vector wins on scale and loses on direction. Which ranking you want depends on the task.",
        "cosine"),
    "matrix-maps": topic(
        "Matrix multiplication", "linear map transpose shape matrix product",
        "Matrix multiplication composes linear transformations. The inner dimensions must match, and the outer dimensions set the result’s shape.",
        "A layer maps three inputs to two outputs. Its 2 × 3 weight matrix is multiplied on the right of a 10 × 3 batch of row vectors.",
        "Multiply the batch by the transposed weights.", "Reshape the batch to 3 × 10 and multiply it by the weights on the right.",
        "The product (10 × 3)(3 × 2) gives one two-component output per example. A transpose changes which index denotes the feature. Reshaping in memory can mix entries from different examples.",
        "multihead"),
    "conditional-probability": topic(
        "Bayes’ rule", "base rate posterior likelihood prior conditional probability bayes theorem",
        "Bayes’ rule updates a prior probability with evidence. An alert’s reliability depends on the base rate as well as the detector’s accuracy.",
        "A monitor catches 90% of faults and flags 1% of working devices. The team expects 90% of alerts to indicate a fault when only 1% of devices fail.",
        "Count true and false alerts among 10,000 devices.", "Use the detection rate directly as alert precision.",
        "Of 100 faulty devices, 90 trigger. Of 9,900 working devices, 99 trigger. Only 90 of 189 alerts indicate faults, about 47.6%. Conditioning on an alert changes the denominator.",
        "confusion"),
    "spread": topic(
        "Standardization", "variance standard deviation z score normalization constant column",
        "Standardization subtracts a feature’s training mean and divides by its training standard deviation. A constant feature needs special handling.",
        "A feature is exactly 7 in every training row. The team computes (x − 7) ÷ 0 and treats the resulting undefined values as evidence of outliers.",
        "Flag the feature as constant and center it using a scale of one.", "Recompute the scale from the test batch.",
        "No variation was observed in training. A scale of one maps the constant training column to zero. A different value at deployment merits a data check. Re-estimating the scale there would change the fitted transformation.",
        "scaling"),
    "derivatives": topic(
        "Gradient", "calculus partial derivatives slope finite differences chain rule",
        "A gradient lists the partial derivatives of a scalar function. Its dot product with a small step predicts the first-order change in that function.",
        "For f(x, y) = x² + 3y a student changes both coordinates by h and calls the resulting difference quotient the partial derivative with respect to x.",
        "Hold y fixed while perturbing x.", "Divide the two-coordinate change by 2h.",
        "At (2, 1), the gradient is (4, 3). A step (h, h) changes the function by 7h + h². Dividing by h estimates change along (1, 1). The x derivative alone is 4.",
        "backprop"),
    "gradient-descent": topic(
        "Gradient descent", "learning rate optimization convergence step size stability",
        "Gradient descent updates parameters by subtracting a scaled gradient. The learning rate controls whether a step shrinks or amplifies an error.",
        "For f(x) = x² and a learning rate of 1, an optimizer jumps from 3 to −3. Its author calls this progress because the sign changed.",
        "Check the objective at both points and reduce the step.", "Keep the step because the signed average is zero.",
        "The update multiplies x by 1 − 2η. At η = 1 the factor is −1 and the loss stays at 9. At η = 0.25 the factor is 0.5 and one step reduces the loss to 2.25.",
        "momentum"),
}

EVALUATION = {
    "honest-splits": topic(
        "Train, validation and test sets", "holdout generalization leakage data split",
        "Training fits a model, validation selects among choices and a held-out test estimates how the chosen procedure performs on unseen cases.",
        "After each of 50 training runs the team checks test accuracy, picks the best run and publishes that score as an independent estimate.",
        "Select on validation and evaluate on a fresh holdout.", "Average the best five test scores.",
        "The test labels influenced the selection even though they never entered the gradient calculation. Splitting again after seeing every outcome cannot erase that feedback. Use fresh data or evaluate the entire selection procedure in an outer split.",
        "cross-validation"),
    "pipeline": topic(
        "Preprocessing pipeline", "fit transform scikit-learn sklearn data leakage",
        "A preprocessing pipeline learns each transformation on training rows, then applies those fitted rules to validation, test and production inputs.",
        "Training values are 0 and 2. A held-out reading is 100. An analyst centers all three readings at 34 before separating training and test.",
        "Center all rows using the training mean of 1.", "Center the test row using its own mean of 100.",
        "Training values should become −1 and 1. The held-out value becomes 99. Refitting on one test row would make every such reading zero, concealing exactly the unusual value the system needs to detect.",
        "data-contracts"),
    "confusion": topic(
        "Precision and recall", "confusion matrix true positive false positive sensitivity classification",
        "Precision asks what fraction of positive predictions are correct. Recall asks what fraction of actual positives the classifier finds.",
        "A classifier flags 20 events, 15 correctly. It misses 5 real events. A student says precision always equals recall because both equal 75% here.",
        "Add ten false alarms and recompute both fractions.", "Add ten true negatives and expect recall to increase.",
        "With ten more false positives, precision becomes 15/30 or 50%. Recall stays at 15/20. The original equality came from the counts of false positives and false negatives being the same.",
        "macro-micro"),
    "thresholds": topic(
        "Classification threshold", "decision boundary expected cost false negative probability cutoff",
        "A classification threshold converts scores into decisions. For calibrated probabilities, compare the expected costs of the two possible actions.",
        "Missing a fault costs 9 units and a false alert costs 1. A calibrated model reports 0.2. The operator keeps a 0.5 threshold simply because there are two classes.",
        "Raise an alert at this score.", "Wait until the probability exceeds one half.",
        "With correct decisions free, alerting costs 0.8 × 1 in expectation. Waiting costs 0.2 × 9 = 1.8. Equal expected costs occur at 0.1. A capacity limit or uncalibrated score would require a different analysis.",
        "calibration"),
    "cross-validation": topic(
        "Cross-validation", "k fold grouped validation nested model selection uncertainty",
        "Cross-validation rotates the held-out portion of a dataset. Grouped folds keep related observations together when the goal is to generalize to new groups.",
        "A study predicts failure on unseen machines. Each machine supplies 100 vibration windows, assigned randomly to ten folds.",
        "Assign all windows from a machine to one fold.", "Use more random folds to reduce overlap.",
        "A model can identify a familiar machine from its background vibrations. Holding out windows then measures performance on a known unit. For the stated goal, withhold entire machines and check how many independent machines remain.",
        "time-windows"),
    "calibration": topic(
        "Probability calibration", "reliability diagram brier score predicted confidence probabilities",
        "A model is calibrated when events predicted at a given probability occur about that often. A reliability diagram compares predictions with observed rates.",
        "A model ranks every positive above every negative. It assigns 0.6 to all 50 positives and 0.4 to all 50 negatives. The team calls its probabilities perfect.",
        "Check observed event rates at each score.", "Conclude calibration from the perfect ranking.",
        "The 0.6 group has an observed rate of 1 and the 0.4 group has a rate of 0. Ranking only needs the ordering. Evaluate calibration on held-out examples and quantify uncertainty before drawing a population conclusion.",
        "logistic"),
}

SEARCH = {
    "state-space": topic(
        "State space", "graph planning state representation search actions",
        "A state space describes possible configurations and moves. A search state needs enough information to determine legal next actions and their costs.",
        "A robot can visit a cell before or after picking up a key. A planner marks just the cell as visited, then reports that a locked exit is unreachable.",
        "Include key possession in the state.", "Always explore north before east.",
        "The same coordinates allow different moves depending on the key. With one key, each cell may need two distinct states. A change in traversal order can hide this bug on one map while leaving it on another.",
        "mdp"),
    "breadth-first": topic(
        "Breadth-first search", "BFS FIFO queue shortest path unweighted graph",
        "Breadth-first search (BFS) explores a graph one edge layer at a time. It finds a path with the fewest edges when a goal is reachable in a finite graph.",
        "A direct road has toll 7. A two-road detour costs 2 per road. A planner uses BFS to claim the cheapest route costs 7.",
        "Track accumulated toll in a priority queue.", "Keep the FIFO queue and reverse the neighbor order.",
        "The direct road is one hop, so BFS is right about hop count. The detour costs 4. When edge costs differ and are nonnegative, expanding by total cost supports the toll objective.",
        "uniform-cost"),
    "uniform-cost": topic(
        "Uniform-cost search", "UCS Dijkstra priority queue nonnegative graph weights",
        "Uniform-cost search expands the cheapest known path first. With nonnegative edge costs, a goal is settled when its best entry leaves the queue.",
        "The start links to the goal for 9 and to an intermediate node for 2. That node links to the goal for 1. The search stops as soon as the goal enters the queue.",
        "Wait for the cheapest valid goal entry to be removed.", "Return the first goal entry after sorting the outgoing edges.",
        "The queue must first expand the path of cost 2. It discovers a goal path of cost 3, which supersedes 9. Enqueuing a goal only proves that a path exists.",
        "a-star"),
    "a-star": topic(
        "A* search", "A star astar admissible heuristic pathfinding consistency",
        "A* search prioritizes the cost so far plus an estimate of remaining cost. An admissible heuristic never exceeds the true minimum remaining cost.",
        "On a grid, horizontal, vertical and diagonal moves each cost 1. The planner claims Manhattan distance always underestimates the remaining cost.",
        "Use the larger coordinate gap as a lower bound.", "Add both coordinate gaps as before.",
        "From (0, 0) to (2, 2) two diagonal moves cost 2. Manhattan distance gives 4. Each move can shrink either coordinate gap by at most 1, so the maximum gap is a valid lower bound under these rules.",
        "state-space"),
    "constraints": topic(
        "Constraint propagation", "CSP consistency domain pruning backtracking",
        "Constraint propagation removes choices that cannot satisfy local rules. Nonempty domains can still conceal an impossible global assignment.",
        "Three tasks must use pairwise different time slots. Each has a morning or afternoon option. Every pair has a valid assignment, so a scheduler marks the week feasible.",
        "Check whether all three tasks fit simultaneously.", "Accept after testing every pair separately.",
        "Only two slots exist for three mutually conflicting tasks. A pair can always take opposite slots, so pairwise checks alone may leave all domains intact. A global all-different check or search exposes the conflict.",
        "state-space"),
    "minimax": topic(
        "Minimax", "game tree adversarial search opponent zero sum max min",
        "Minimax evaluates a move by its worst reply in a two-player zero-sum game, then picks the move with the highest guaranteed payoff.",
        "Move A lets an opponent choose a payoff of 1 or 11 for us. Move B offers 4 or 5. A player picks A because it has the higher average.",
        "Pick B if the opponent minimizes our payoff.", "Pick A because the largest leaf is 11.",
        "A minimizing opponent leaves 1 after A and 4 after B. The guarantee is therefore 4. Averaging would make sense under a specified probability distribution for replies, a different model of the opponent.",
        "bellman"),
}
