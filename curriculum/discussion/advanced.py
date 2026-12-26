from . import problem

QUESTIONS = {
    13: problem(
        "Build a FAISS retrieval pipeline, choose a similarity metric and evaluate ranking quality before using retrieved text to support a generated answer.",
        "ranking",
        "Can the better first result make a worse evidence set?",
        "A question needs both documents P and Q to justify a claim. Only those two are relevant. System A returns P, X, Y, Q. System B returns X, P, Q, Y. Compute reciprocal rank of the first relevant hit and recall at three. Which ranking would you pass to a generator that reads three documents?",
        "A has reciprocal rank 1 and recall 1/2. B has reciprocal rank 1/2 and recall 1. Only B includes both pieces of evidence in the first three. The first-hit metric rewards A for helping a reader quickly find one source, but the generator needs coverage of both.",
        "The generator now reads only two documents. Can either ranking support the whole claim? Propose a check beyond counting relevant documents.",
        "Each top two includes P but omits Q. A stays at recall 1/2 and B drops from 1 to 1/2. Neither ranking can supply the full justification. Ask a reviewer to map each part of the generated claim to a specific passage. Retrieval scores alone cannot show that an answer uses the evidence correctly.",
    ),
    14: problem(
        "Compare token sampling strategies and generative models. Trace how signal and noise combine in diffusion and test a denoiser on synthetic samples.",
        "forward-noise",
        "Does half the amplitude mean half the variance?",
        "Mix two independent, zero-mean, unit-variance variables as z = √a x + √(1 − a) ε. Your partner sets a = 0.25 and says that signal and noise now have equal weight because √a is 0.5. Quantify the two contributions.",
        "Squaring the scale factors gives signal variance 0.25 and noise variance 0.75. Independence makes the covariance term zero, so the total variance is 1. Signal amplitude is half its original scale, but the signal-to-noise variance ratio is 1/3. Equal contributions here require a = 0.5.",
        "Keep the same formula but change the original signal variance to 4 while noise variance stays 1. Which a gives equal contributions?",
        "Solve 4a = 1 − a to get a = 0.2. Each contribution is 0.8 and the total variance is now 1.6. The same noise schedule has a different meaning after a change of data scale. Inspect preprocessing before interpreting a diffusion time step.",
    ),
    15: problem(
        "Model a decision process and compare value iteration with Q-learning. Trace how exploration, discounting and episode boundaries affect a target.",
        "td",
        "Does a time limit end the task?",
        "A rover earns reward 2 on the final logged step. The discount is 0.9 and the next state has estimated value 5. Compare the one-step learning target when the rover has reached its destination with the target when a logger stops recording a continuing trip.",
        "Reaching a terminal destination leaves no future reward in this task, so the target is 2. The logging limit alone leaves a continuing process. With the actual next state available, the target is 2 + 0.9 × 5 = 6.5. The two records have the same reward and different meanings.",
        "Take current value 4 and learning rate 0.2. What update would each record cause? What if the trip really has a fixed deadline?",
        "The terminal update gives 4 + 0.2 × (2 − 4) = 3.6. The continuing update gives 4 + 0.2 × (6.5 − 4) = 4.5. For a task with a real deadline, include remaining time in the state when it affects the decision and treat the actual deadline as terminal.",
    ),
    16: problem(
        "Design an ML release review using reproducible runs, data contracts, subgroup metrics and a rollback rule. Separate evidence of drift from evidence of harm.",
        "slice-audit",
        "Did a software release cause the recall drop?",
        "A detector catches 90% of faults on device A and 60% on device B, both before and after a release. Before, 80 of 100 faults came from A. After, only 30 of 100 came from A. The dashboard shows a sharp decline. Reconstruct the two overall recalls.",
        "Before the release the detector catches 72 + 12 = 84 faults. Afterward it catches 27 + 42 = 69. The drop is 15 percentage points. Holding the device mix fixed at 80% A yields 84% recall in both periods. A change in composition explains the aggregate arithmetic.",
        "A release rule requires recall of at least 75% on each device. Does the explanation justify approval? What evidence should the team seek next?",
        "B has recall of 60% in each period, so both versions miss the criterion. The changed mix increases the impact on users. Compare both versions on the same recent labeled examples, report uncertainty by device and examine false alarms. These aggregate observations cannot isolate a causal effect of the release.",
    ),
}
