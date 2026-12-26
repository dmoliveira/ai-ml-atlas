"""Worked diagnostic cases in retrieval, generation, decisions and deployment."""
from . import topic

RETRIEVAL = {
    "tf-idf": topic(
        "TF-IDF", "term frequency inverse document frequency lexical sparse retrieval vocabulary",
        "TF-IDF balances how often a term appears in a document against how common it is across the collection. It provides a sparse baseline for search.",
        "An index uses a fixed word vocabulary. A query contains only unseen words and returns the first document because every dot product equals zero.",
        "Detect the empty query vector and offer a fallback.", "Describe the first document as a confident match.",
        "With no shared features, the vector contains no evidence for distinguishing documents. A stable tie order can still return the same answer every time. Track these queries separately and try a character-based representation.",
        "tokenization"),
    "cosine": topic(
        "Cosine similarity", "normalized dot product L2 norm vector angle embedding",
        "Cosine similarity is the dot product of two nonzero vectors divided by their lengths. It compares directions while ignoring overall scale.",
        "A retrieval service divides every vector by its norm. Empty documents become invalid numbers, so the service silently assigns them a perfect similarity of 1.",
        "Handle zero vectors separately and flag missing evidence.", "Add a small constant to every coordinate to force a direction.",
        "A zero vector has no direction. An arbitrary substitute can make two empty documents look identical or align them with real content. Decide how to exclude, repair or explicitly score missing data before normalization.",
        "missing-data"),
    "flat-index": topic(
        "Exact FAISS search", "flat index IndexFlatIP IndexFlatL2 squared Euclidean distance nearest neighbors",
        "A flat FAISS index compares a query with every stored vector. IndexFlatL2 returns squared distances, while IndexFlatIP ranks by inner product.",
        "The nearest vector is reported at distance 9 by IndexFlatL2. A filter for Euclidean distance at most 4 rejects it.",
        "Compare the returned number with 16.", "Compare the returned number directly with 4.",
        "The ordinary distance is √9 = 3. Squaring nonnegative distances preserves order, so a ranking test alone will miss this bug. A radius cutoff must be expressed in the same units as the returned scores.",
        "thresholds"),
    "approximate-search": topic(
        "Approximate nearest neighbors", "ANN FAISS IVF nprobe search recall latency index",
        "Approximate nearest neighbor search trades some exact matches for lower search cost. Compare its top results with an exact index using the same vectors.",
        "An IVF index matches every vector ID in the exact top five. A developer reports 100% relevance for the user’s question.",
        "Score document relevance against separate judgments.", "Use more probes to confirm that every document is relevant.",
        "Full overlap says the approximate search reproduced the exact ranking set. Both methods can retrieve five irrelevant documents when the representation misses the query’s intent. Test representation quality and index fidelity separately.",
        "ranking"),
    "ranking": topic(
        "Reciprocal rank", "MRR precision at k information retrieval relevance evaluation",
        "Reciprocal rank is one divided by the position of the first relevant result. Mean reciprocal rank (MRR) averages that score across queries.",
        "For three queries the first relevant result appears at rank 1, rank 2 and outside the top five. A report gives MRR@5 of 0.75.",
        "Include a zero for the query with no hit in the top five.", "Average only the successful queries.",
        "The three scores are 1, 0.5 and 0. Their mean is 0.5. Dropping misses turns this into a success-conditioned statistic and can make a system look better when it fails more often.",
        "approximate-search"),
    "rag": topic(
        "Retrieval-augmented generation", "RAG grounding citations context retrieval augmented generation",
        "Retrieval-augmented generation (RAG) supplies selected evidence to a generator. Evaluate the retrieved passages and the claims in the answer separately.",
        "A manual lists a device’s nominal speed as 40. A generated answer cites that page as proof that the speed never exceeds 40.",
        "Flag the unsupported upper bound and retrieve a limit specification.", "Accept the claim because the cited page contains the number 40.",
        "A nominal value describes a reference operating point. A maximum is a different property. Split the answer into testable claims, match each one to evidence and leave the limit unknown if no source states it.",
        "calibration"),
}

GENERATION = {
    "temperature": topic(
        "Sampling temperature", "logits softmax decoding diversity entropy",
        "Sampling temperature divides logits before softmax. Lower positive temperatures sharpen the distribution while keeping the ordering of unequal logits.",
        "A decoder divides every probability by two, renormalizes and labels the result temperature 2.",
        "Divide logits by two before normalizing.", "Divide the normalized probabilities by four instead.",
        "The common multiplier cancels when probabilities are renormalized. For probabilities 0.8 and 0.2, the original odds are 4. Halving the logits yields odds √4 = 2, hence probabilities two thirds and one third.",
        "logistic"),
    "nucleus": topic(
        "Nucleus sampling", "top p top-p probability mass truncation decoding",
        "Nucleus sampling retains the smallest high-probability prefix whose cumulative mass reaches a target p, then samples from its normalized weights.",
        "A decoder sorts probabilities 0.50, 0.30, 0.15 and 0.05. At p = 0.85 it drops the token that crosses the threshold and keeps only two.",
        "Include the third token, then renormalize.", "Keep only the two tokens below the cumulative cutoff.",
        "The first two cover 0.80, short of the target. Three cover 0.95, the smallest sufficient prefix. The leading token’s conditional probability becomes 0.50/0.95, or about 0.526.",
        "temperature"),
    "latent-variables": topic(
        "Latent variable", "VAE reparameterization Gaussian sampling mean log variance",
        "A latent variable represents unobserved variation. A Gaussian latent sample can be written as a mean plus standard deviation times standard noise.",
        "An encoder predicts log variance ln(4). A sampler multiplies standard normal noise by 4 and expects the resulting variance to be 4.",
        "Multiply the noise by exp(0.5 × ln(4)).", "Multiply the noise by exp(ln(4)).",
        "Exponentiating the log variance returns variance 4. The standard deviation is 2. Scaling unit noise by 4 gives variance 16. Keeping the factor of one half prevents this error.",
        "spread"),
    "adversarial": topic(
        "Mode collapse", "GAN generative adversarial networks diversity mode coverage",
        "Mode collapse occurs when a generator concentrates on too few patterns. Plausible individual examples can hide poor coverage of a diverse dataset.",
        "A generator produces 97 examples of A and one each of B, C and D. Its target is uniform over the four classes. A report claims perfect diversity because every class appears.",
        "Compare generated proportions with target proportions.", "Count only whether each class appears at least once.",
        "Coverage is 4/4. The expected share of A is 25%, while the observed share is 97%. A frequency comparison catches the imbalance. Within-class duplicates would require a separate diversity measure.",
        "histograms"),
    "forward-noise": topic(
        "Forward diffusion", "Gaussian noise schedule cumulative alpha DDPM signal variance",
        "Forward diffusion mixes clean data with Gaussian noise at a chosen noise level. Square roots convert variance fractions into amplitude multipliers.",
        "A simulator uses 0.8x + 0.2ε to retain 80% of the original variance. The signal and noise are independent and both have variance 1.",
        "Use √0.8 and √0.2 as multipliers.", "Normalize the multipliers to sum to 1 again.",
        "The original expression gives total variance 0.8² + 0.2² = 0.68. Square-root multipliers give 0.8 + 0.2 = 1. Independence removes the covariance term in both calculations.",
        "spread"),
    "reverse-noise": topic(
        "Diffusion denoising", "reverse diffusion noise prediction epsilon reconstruction",
        "A diffusion model can estimate noise and use it to recover a clean-sample estimate. Small remaining signal makes that inversion sensitive to errors.",
        "Cumulative signal retention is 0.01. A researcher assumes a noise prediction error of 0.1 produces at most 0.1 error in the clean estimate.",
        "Scale the error by √(0.99/0.01).", "Scale the error by 0.01.",
        "Rearranging the forward process multiplies noise error by the ratio of noise amplitude to signal amplitude. Here the magnitude is about 0.995. A single late-noise reconstruction can be unstable even for small prediction errors.",
        "forward-noise"),
}

DECISIONS = {
    "mdp": topic(
        "Markov decision process", "MDP state transition action reward Markov property",
        "A Markov decision process (MDP) models how an action in the current state affects the next state and reward. The state must retain relevant history.",
        "Two rovers occupy the same cell. Only one has enough charge to climb a slope. A simulator uses position alone to predict what happens after a climb command.",
        "Include remaining charge in the state.", "Assign a single success outcome to every visit to that cell.",
        "The next transition depends on the battery state, which reflects earlier actions. Keeping charge restores the missing information for this example. A practical simulator may also need terrain, time or other variables.",
        "state-space"),
    "discounted-return": topic(
        "Discounted return", "gamma reward discount factor future horizon",
        "Discounted return adds future rewards with a factor of gamma for each step of delay. The first reward after the current action has weight one.",
        "Rewards from the next three transitions are 4, 0 and 8. With gamma = 0.5, a report gives a return of 3 by discounting the first reward once.",
        "Start the sum at exponent zero.", "Apply the first discount to all three rewards.",
        "The return is 4 + 0.5 × 0 + 0.25 × 8 = 6. Multiplying the entire result by gamma gives 3, which would be the discounted contribution from one decision earlier.",
        "bellman"),
    "bellman": topic(
        "Bellman optimality equation", "value iteration policy evaluation expectation stochastic transition",
        "A Bellman optimality backup compares actions using expected immediate reward plus discounted future value. Average uncertain outcomes before choosing an action.",
        "A safe move pays 4. A risky move pays 10 with probability 0.2 and otherwise 0. All outcomes end the episode. A planner picks the risky move because 10 is largest.",
        "Compare expected payoffs 4 and 2.", "Select the largest payoff among all possible outcomes.",
        "The agent chooses a move and cannot choose its random outcome. Taking the maximum over outcomes grants the agent control it lacks. Under the expected-return objective the safe move wins.",
        "minimax"),
    "td": topic(
        "Temporal-difference learning", "TD error bootstrapping truncation termination TD(0)",
        "Temporal-difference learning updates a value estimate from a sampled reward and an estimate of future value. A genuine terminal state ends the return.",
        "An evaluation harness stops collecting after 100 steps in a continuing task. A learner treats the cutoff as reaching the goal and discards the next value.",
        "Bootstrap from the final observed state at this external cutoff.", "Set the future value to zero after every recording cutoff.",
        "With reward 1, gamma 0.9 and next value 5, the continuing target is 5.5. It would be 1 at a true terminal transition. If the time limit is part of the task, model the remaining time explicitly.",
        "mdp"),
    "q-learning": topic(
        "Q-learning", "off policy action value TD target greedy SARSA",
        "Q-learning updates the value of a state-action pair toward a target using the best estimated next action, even when exploration chooses another action.",
        "The next state offers action values 2 and 7. Exploration picks the first. With reward 1 and gamma 0.5, a student uses 2 as the nonterminal Q-learning target.",
        "Use 1 + 0.5 × 7 = 4.5.", "Use 1 + 0.5 × 2 = 2.",
        "Q-learning bootstraps from the maximum next value. Using the value of the action actually selected forms a sampled on-policy SARSA target instead. Either algorithm can be appropriate, but the report must identify which ran.",
        "exploration"),
    "exploration": topic(
        "Epsilon-greedy exploration", "exploit policy evaluation random action exploration rate",
        "An epsilon-greedy policy usually takes a greedy action and otherwise samples randomly. The random branch may select the greedy action too.",
        "An agent with four actions, a unique best action and epsilon 0.2 explores uniformly among all actions. A report says it takes the best action exactly 80% of the time in expectation.",
        "Include the chance of drawing the best action during exploration.", "Exclude every exploratory step when counting actual choices.",
        "The greedy branch contributes 0.8. The random branch contributes another 0.2/4 = 0.05. Total probability of the best action is 0.85. A policy that samples only other actions would give a different result.",
        "conditional-probability"),
}

SYSTEMS = {
    "reproduction": topic(
        "Reproducible experiments", "reproducibility random seed versioning splits determinism",
        "A reproducible experiment records data, splits, code, environment and settings. A seed is useful only together with the process that consumed it.",
        "Two teams reuse seed 42 with the same shuffled split routine. One sorts records by timestamp and the other by device ID. They assume they evaluated the same examples.",
        "Record stable row IDs for each split and verify them.", "Match the number of rows and compare only the seed.",
        "The same sampled position can identify different observations after reordering. Preserve the input snapshot, the split manifest and the evaluation code. Even matched splits do not guarantee identical floating-point results across hardware.",
        "honest-splits"),
    "data-contracts": topic(
        "Data contract", "schema validation units feature checks missing values training serving skew",
        "A data contract specifies the meaning and allowed form of model inputs. Check names, units, ranges, missing values and timing at system boundaries.",
        "An upstream service changes latency from seconds to milliseconds. Every value remains a positive float, so a type check accepts the new batch.",
        "Validate the declared unit and convert at the boundary.", "Cast the values to a higher-precision float.",
        "A previous input of 0.2 becomes 200 for the same delay. Both are valid numbers. A unit declaration and a known reference event can catch this change before a downstream scaler turns it into an extreme score.",
        "scaling"),
    "slice-audit": topic(
        "Slice evaluation", "subgroups recall uncertainty performance audit confidence intervals",
        "Slice evaluation reports model performance for meaningful subgroups. Counts and uncertainty help distinguish a stable result from a small-sample fluctuation.",
        "A report lists recall of 90% on two devices. One result comes from 9 of 10 positives and the other from 900 of 1,000. The report calls both estimates equally precise.",
        "Show denominators and uncertainty for each slice.", "Pool the observations and publish only the combined percentage.",
        "One additional miss among the original positives changes the first estimate by 10 percentage points and the second by 0.1. Repeated readings from the same unit can further reduce independent information.",
        "cross-validation"),
    "causal": topic(
        "Causal effect", "intervention confounding selection bias counterfactual randomized experiment",
        "A causal effect compares outcomes under different interventions. Groups that chose different actions can differ in other ways that also affect the outcome.",
        "Jobs assigned extra servers finish more slowly. The team concludes that adding servers makes jobs slower, even though the scheduler sends the biggest jobs to that pool.",
        "Compare randomly assigned resource levels within comparable workloads.", "Treat the difference between the existing pool averages as the effect.",
        "Job size influences allocation and duration. Even if extra servers shorten every large job, large jobs may still take longer than small ones. A controlled comparison needs comparable jobs and attention to shared resource contention.",
        "permutation"),
    "distribution-shift": topic(
        "Distribution shift", "data drift covariate shift concept drift monitoring",
        "Distribution shift is a change in the data-generating process. Input monitoring can reveal new patterns before labels arrive but cannot measure accuracy alone.",
        "The mix of weekend and weekday requests changes. A dashboard shows drift and automatically reports that accuracy fell by 10 percentage points.",
        "Request labeled outcomes and evaluate errors by day type.", "Convert the size of the input change directly into an accuracy loss.",
        "If both day types have identical accuracy, a change in their proportions alone leaves aggregate accuracy unchanged. Different error rates can make the same mix shift help or hurt. Verify actual labels and check the data pipeline.",
        "slice-audit"),
    "release": topic(
        "Model release criteria", "deployment gate rollback latency tail p95 monitoring machine learning operations MLOps",
        "Model release criteria define the quality, reliability and operating limits a candidate must satisfy. Establish thresholds and a rollback plan before testing.",
        "A candidate improves average accuracy but exceeds the agreed 100 ms latency limit at the 95th percentile. The reviewer quotes a 40 ms mean and approves it.",
        "Hold the release and investigate the slow requests.", "Use the mean as a substitute because it is below the limit.",
        "With 94 requests at 30 ms and six at 200 ms, the mean is 40.2 ms while the nearest-rank p95 is 200 ms. The contract protects the tail. Recheck the same percentile on representative traffic after any optimization.",
        "thresholds"),
}
