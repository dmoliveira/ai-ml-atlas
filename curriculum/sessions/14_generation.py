from . import session, explain, worked, experiment, problem


SESSIONS = {
    "temperature": session(
        "Predict how the next-token odds change with temperature, compute the uncertainty in bits and check whether a sampler preserves the original ranking.",
        explain(
            "A difference in scores sets the odds",
            "Imagine a model deciding which word follows “The signal turned”. It assigns a real number called a logit to every possible continuation. If the scores for green and red differ by two, the odds of green relative to red at temperature one are exp(2). The other words affect each probability through the normalizing sum. They cancel out of this ratio.",
            "At temperature T, the ratio for any pair i and j becomes exp((zᵢ − zⱼ) / T). Doubling T halves the difference inside the exponential, so it takes the square root of the original odds. This gives you a way to choose a temperature from a desired pairwise preference. You can also subtract the largest logit before exponentiating. This keeps the largest exponent at zero and leaves every ratio intact.",
            "Entropy measures the uncertainty of a draw. For each possible outcome, take the surprise in bits, −log₂ of its probability, and average it with the probabilities as weights. A certain outcome has zero entropy. Three equally likely outcomes have log₂(3) ≈ 1.585 bits. The value describes the distribution at this position, so a whole sentence can still be surprising even when the first word is predictable.",
        ),
        worked(
            "Change the odds without retraining the model",
            "For one prefix, green, red and blue have logits ln(4), ln(2) and 0. Suppose these are the only legal tokens. Compare the chance of blue and the most likely output at two temperatures.",
            [
                "At T = 1, exponentiation gives weights 4, 2 and 1. Their sum is 7. Green has probability 4/7 and blue has probability 1/7, about 14.3%.",
                "At T = 0.5, the scores double. This squares each weight, giving 16, 4 and 1. The new sum is 21. Blue now has probability 1/21, about 4.8%.",
                "Green becomes four times as likely as red, up from twice as likely. Its chance goes from 4/7 to 16/21. Red remains second and blue remains third.",
                "Under independent draws from the same prefix, 210 trials give expected blue counts of 30 and 10 respectively. Actual counts fluctuate. If each trial extends the preceding trial’s text, the prefix changes and these predictions no longer apply.",
            ],
            "Choosing the largest score deterministically would always return green here. Sampling at a low positive temperature still gives the other two words a chance.",
        ),
        experiment(
            "How close does the distribution get to uniform?",
            "Use the unnormalized weights at T = 1. Raising each weight to 1/T applies temperature before normalization. Predict the green-to-red odds at T = 2 and compare the entropy with the three-token maximum.",
            """from math import log2

base = [4, 2, 1]
for t in [0.5, 1, 2, 4]:
    w = [v ** (1 / t) for v in base]
    p = [v / sum(w) for v in w]
    bits = -sum(x * log2(x) for x in p)
    print(t, f"{p[0]:.3f}", f"{p[0]/p[1]:.3f}",
          f"{bits:.3f}", sep=" | ")""",
            ("T", "P(green)", "Odds", "Bits"),
            [(0.5, "0.762", "4.000", "0.964"), (1, "0.571", "2.000", "1.379"),
             (2, "0.453", "1.414", "1.529"), (4, "0.392", "1.189", "1.571")],
            "At T = 2 the odds are √2 to one. At T = 4 the entropy is only about 0.014 bits below the maximum, yet green still has the largest probability. Rounded probabilities can conceal differences that remain in the sampler.",
            "Set base to [4, 4, 1]. Which column stays constant? Add T = 0.1 and explain the limiting entropy in terms of the two equal leaders.",
        ),
        problem(
            "Choose a temperature from a target preference",
            "Two possible replies have odds of 16 to one at temperature one. A third reply has the same score as the second. Choose a temperature that makes the first reply twice as likely as either alternative. What is the chance of selecting the first reply?",
            "Write the desired odds and the initial odds as powers of two. Only normalize after finding the new ratio.",
            "The logit difference is ln(16) = 4 ln(2). To reduce it to ln(2), divide by four. The required temperature is 4. Both lower-scoring replies have the same score, so their weights stay equal.",
            "The three weights are proportional to 2, 1 and 1. The first reply has probability 2/4 = 0.5. The probability 2/3 would arise with only one alternative. Pairwise odds alone do not determine a token’s share of the entire vocabulary.",
        ),
    ),
    "nucleus": session(
        "Build a top-p sampler that keeps the threshold-crossing token, calculate the conditional probabilities and trace how temperature changes the candidate set.",
        explain(
            "A probability budget adapts to each prefix",
            "At an unfinished phrase like “a glass of”, several continuations may be plausible. After a distinctive surname there might be one dominant continuation. A fixed count of candidates treats both positions alike. Nucleus sampling chooses a fresh set at each position by asking how much probability mass the leading tokens account for.",
            "Sort tokens by descending probability, remembering their original IDs. Accumulate mass until you reach at least p. A tie at the boundary needs a reproducible ordering rule. The resulting mass M can exceed p because you keep whole tokens. The distribution inside the nucleus is the original distribution conditioned on membership. Each retained probability becomes its original value divided by M, and excluded tokens get zero.",
            "Conditioning preserves the odds between any two retained tokens. It can still remove all paths that start with a rare word. For example, an answer that needs an unusual proper name may never appear under a tight cutoff. Compare how frequently the correct next tokens fall outside the set on held-out prefixes. That diagnostic makes the cost of a small nucleus visible.",
        ),
        worked(
            "Follow the original IDs through a cutoff",
            "A decoder stores probabilities in vocabulary order. IDs 0, 1, 2 and 3 have probabilities 0.10, 0.45, 0.25 and 0.20. Use p = 0.71 and then compare with keeping exactly two candidates.",
            [
                "The sorted ID order is 1, 2, 3, 0. Their cumulative masses are 0.45, 0.70, 0.90 and 1.00. The first two fall short by 0.01.",
                "Include ID 3. The selected set has mass 0.90. ID 0 loses its entire 0.10 share. Every retained probability is multiplied by 1/0.90.",
                "Return to vocabulary order. The sampling probabilities are 0, 0.50, about 0.278 and about 0.222. The odds of ID 1 against ID 2 are still 0.45/0.25 = 1.8.",
                "With exactly two candidates the mass would be 0.70. ID 1 would receive 0.45/0.70 ≈ 0.643 and ID 2 would receive about 0.357. No draw could produce ID 3.",
            ],
            "The threshold asks for a minimum retained mass. Dividing by 0.71 would produce probabilities summing to about 1.27. Always normalize by the mass you actually kept.",
        ),
        experiment(
            "What happens when temperature comes first?",
            "Start with ranked weights 8, 4, 2 and 2. Apply temperature and keep at least 75% of the mass. At T = 1, the first two weights account for exactly three quarters. Predict whether the set grows at T = 2.",
            """base = [8, 4, 2, 2]
for t in [0.25, 0.5, 1, 2]:
    w = [x ** (1 / t) for x in base]
    k = 1
    while sum(w[:k]) < 0.75 * sum(w):
        k += 1
    retained = sum(w[:k])
    print(t, k, f"{retained / sum(w):.3f}",
          f"{w[0] / retained:.3f}", sep=" | ")""",
            ("T", "Kept", "Mass", "Top share"),
            [(0.25, 1, "0.934", "1.000"), (0.5, 2, "0.909", "0.800"),
             (1, 2, "0.750", "0.667"), (2, 3, "0.815", "0.453")],
            "At T = 2, the first two weights cover only about 63% of the original mass at that temperature. The third token enters the set. If you selected the first two at T = 1 and then applied temperature to just those two, the third token could never enter.",
            "Try 0.76 in place of 0.75. At which temperature does a tiny increase change the set? Then use equal weights and relate the number kept to the vocabulary size.",
        ),
        problem(
            "Resolve a tie that changes a generated answer",
            "Three tokens in vocabulary order have probabilities 0.30, 0.40 and 0.30. Use p = 0.60 and prefer the lower ID on ties. A test expects ID 2 to remain possible. Can the implementation meet that expectation under the stated rule? Compare with a policy that keeps all tokens tied at the cutoff.",
            "Trace the sorted order before you renormalize. The two tied tokens have different identifiers.",
            "The order is 1, 0, 2. The first two reach mass 0.70, so the specified rule excludes ID 2. The probabilities in original order are 3/7, 4/7 and zero. The test would fail even if the sampler were implemented correctly.",
            "Keeping all ties would include all three tokens, so the distribution would be unchanged and ID 2 would have probability 0.30. Either policy can be specified explicitly. A reproducible evaluation needs the tie rule as well as the threshold.",
        ),
    ),
    "latent-variables": session(
        "Follow a variational autoencoder from an observed example to a random latent code, then calculate how the reconstruction and prior terms affect learning.",
        explain(
            "How to differentiate through a random code",
            "Suppose a decoder turns two numbers into a handwritten digit. During training, an encoder sees a particular image x and estimates a distribution of plausible codes z. This approximation to the posterior is written q(z given x). At generation time no input digit is available. You can draw a fresh code from a chosen prior, often a standard normal in each dimension, and ask the decoder for an image.",
            "A diagonal Gaussian encoder outputs a mean μ and a log variance ℓ for each coordinate. Exponentiating ℓ gives a positive variance. Its square root is the standard deviation σ. Draw ε from a standard normal and form z = μ + σε. Holding that draw fixed, the derivative of z with respect to μ is 1. The derivative with respect to ℓ is σε/2. These derivatives let a reconstruction error send a gradient back to the encoder.",
            "The training loss adds an expected reconstruction cost to a penalty for moving q away from the prior. With a standard normal prior the one-dimensional penalty is KL = ½(μ² + σ² − 1 − ln(σ²)). Independent coordinates contribute a sum of these terms. This penalty is zero for μ = 0 and σ = 1. Making every code nearly deterministic tends to increase it, even when the decoder reconstructs the training data well.",
        ),
        worked(
            "Account for both terms of a latent loss",
            "Use a one-dimensional encoder with μ = 1 and ℓ = ln(4). The observed target is 3. The decoder predicts z directly and uses a unit-variance Gaussian observation model. Ignore its constant log-density term.",
            [
                "The variance is 4 and the standard deviation is 2. With ε = 0.5 the latent sample is 1 + 2 × 0.5 = 2. The squared residual is (3 − 2)² = 1.",
                "The reconstruction cost for this draw is half the squared residual, or 0.5. The KL cost is ½(1 + 4 − 1 − ln(4)) ≈ 1.307. The sampled total is about 1.807.",
                "With ε = −0.5, z becomes zero. The reconstruction cost rises to 9/2 = 4.5. The KL cost stays fixed because the distribution parameters are unchanged.",
                "Across all draws, the expected squared residual is the squared difference between 3 and the mean, plus the variance. That gives 4 + 4 = 8. The expected total cost is 4 + 1.307 ≈ 5.307.",
            ],
            "The first draw made this encoder look unusually good. Averaging reconstruction costs across independent draws estimates the expectation. The analytic KL term already accounts for the entire distribution.",
        ),
        experiment(
            "What does a narrower distribution cost?",
            "Hold the mean at one and reuse the same noise draw. Compare the sampled code and the penalty for four choices of spread. Predict where the penalty is smallest.",
            """from math import exp, log

mu, noise = 1, -1.5
for sd in [0.25, 0.5, 1, 2]:
    logvar = log(sd ** 2)
    z = mu + exp(logvar / 2) * noise
    kl = (mu**2 + exp(logvar) - 1 - logvar) / 2
    print(sd, f"{z:.3f}", f"{kl:.3f}", sep=" | ")""",
            ("Spread", "Code", "KL"),
            [(0.25, "0.625", "1.418"), (0.5, "0.250", "0.818"),
             (1, "-0.500", "0.500"), (2, "-2.000", "1.307")],
            "The code moves left because the fixed draw is negative. The KL penalty falls and then rises. At unit spread there is still a cost of 0.5 because the mean is one unit from the prior mean.",
            "Change noise to 1.5. Which column should stay identical? Then set the mean to zero and explain the new minimum.",
        ),
        problem(
            "Compare two encoders fairly",
            "A decoder predicts z for a target of 2. Encoder A has mean 2 and variance 1. Encoder B has mean 1 and variance 1. With the same observation model as above, which encoder has the smaller expected total cost? What happens if the KL term gets a weight of 0.25?",
            "For unit variance the KL penalty simplifies to half the squared mean. Include variance in the expected reconstruction cost.",
            "A has expected reconstruction cost ½(0² + 1) = 0.5 and KL cost 2. B has expected reconstruction cost ½(1² + 1) = 1 and KL cost 0.5. The totals are 2.5 and 1.5, so B wins at unit weight.",
            "With weight 0.25, A costs 0.5 + 0.25 × 2 = 1. B costs 1 + 0.25 × 0.5 = 1.125. A now wins. The change in preference comes from how much the objective rewards agreement with the prior.",
        ),
    ),
    "adversarial": session(
        "Interpret a discriminator’s score, distinguish missing modes from imbalanced frequencies and quantify the evidence needed to detect a rare outcome.",
        explain(
            "Two players learn from different signals",
            "Imagine a generator that turns random vectors into icons. A discriminator receives a mixture of human-drawn icons and generated ones. Its score D(x) estimates the chance that an icon came from the real set. For a balanced mixture, the discriminator learns by rewarding high scores on real items and low scores on generated items. The generator changes its own parameters to make generated items receive higher scores.",
            "For a fixed generator, suppose the discriminator has enough capacity and finds the best possible prediction. In a discrete category x with real probability r and generated probability g, the fraction of real examples among observations of x is r/(r + g). This is the optimal score under the usual log loss for equal class proportions. Where the two distributions agree, that score is one half. A weak discriminator can also output one half everywhere, even on very different distributions.",
            "A mode is a region of high probability. In a labeled toy problem you can use categories as a proxy for modes. Coverage counts the categories observed. Validity counts the fraction of outputs that pass an independent check. To assess balance, compare the frequency of every category with its target. A missing rare mode may be invisible in a small sample, so record the number of draws and the expected rarity.",
        ),
        worked(
            "Find what the discriminator can distinguish",
            "The reference contains equal shares of circles, squares and triangles. A generator produces circles half the time and squares half the time. The discriminator sees only these labels, with equal numbers of real and generated items.",
            [
                "For circles, the optimal score is (1/3) / (1/3 + 1/2) = 2/5. Squares have the same score. A classifier using a threshold of one half would call both categories generated.",
                "For triangles, the generated probability is zero. Every triangle the discriminator sees is real, so the optimal score is one. This category exposes a missing part of the generated distribution.",
                "On a balanced set of 60 real and 60 generated examples with exactly those proportions, all 60 generated items are classified correctly. Only the 20 real triangles are recognized. Accuracy is 80/120 ≈ 66.7%.",
                "Every generated shape is valid, yet the generator covers only two out of three categories. A discriminator that could see line quality might find additional differences within those categories.",
            ],
            "The ideal score on triangles is high, but the generator never proposes one in this example. Inspecting only the discriminator’s scores on generated items can hide the absent category.",
        ),
        experiment(
            "Which generators pass a coverage check?",
            "Treat A, B, C and D as equally likely reference modes. X represents an invalid sample. Measure validity, coverage and total variation, defined as half the sum of the absolute frequency differences across all five labels.",
            """for draws in ["AAAABBBB", "AAAABBCD", "AAAAABCD",
              "ABCDABCD", "ABCDABXX"]:
    counts = [draws.count(x) for x in "ABCD"]
    valid = sum(counts) / len(draws)
    coverage = sum(n > 0 for n in counts) / 4
    gaps = [abs(n / len(draws) - 0.25) for n in counts]
    tv = (sum(gaps) + 1 - valid) / 2
    print(draws, valid, coverage, tv, sep=" | ")""",
            ("Samples", "Valid", "Coverage", "Distance"),
            [("AAAABBBB", 1.0, 0.5, 0.5), ("AAAABBCD", 1.0, 1.0, 0.25),
             ("AAAAABCD", 1.0, 1.0, 0.375), ("ABCDABCD", 1.0, 1.0, 0.0),
             ("ABCDABXX", 0.75, 1.0, 0.25)],
            "Four batches have full coverage. One contains invalid samples and another puts five of its eight draws in A. Even the same distance of 0.25 can come from different failures. The label counts tell you where to look.",
            "Add a batch containing only X. Then replace half the X values with A. Explain which metrics improve and which reference modes still have no representation.",
        ),
        problem(
            "Could a rare mode be missing by chance?",
            "An icon shape occurs in 2% of the reference distribution. You inspect 50 independent outputs and see none. How often would this happen with a generator that matched the reference? How many independent outputs give at least a 95% chance of seeing the shape at least once under that assumption?",
            "Compute the probability of missing the shape on every draw. Use logarithms to solve for the first integer sample size that meets the requirement.",
            "A single draw misses with probability 0.98. Fifty independent misses have probability 0.98⁵⁰ ≈ 0.364. A sample this small could easily have zero examples of that shape even with a well-matched generator.",
            "Require 0.98ⁿ ≤ 0.05. Taking logarithms gives n ≥ ln(0.05)/ln(0.98) ≈ 148.28, so 149 draws suffice. This calculation concerns one specified shape. Checking many modes or drawing correlated samples requires a different analysis.",
        ),
    ),
    "forward-noise": session(
        "Derive the cumulative noise level from a sequence of small transitions, then compute how much information about the clean input survives.",
        explain(
            "From repeated perturbations to one draw",
            "A forward diffusion process starts with clean data x₀. At step t choose a noise variance βₜ between zero and one and set αₜ = 1 − βₜ. Multiply the previous observation by √αₜ and add independent standard Gaussian noise scaled by √βₜ. This transition needs only the previous observation. A schedule specifies the sequence of β values.",
            "For two steps, the signal multiplier is √(α₁α₂). The first noise term gets scaled again, so its variance contribution is α₂(1 − α₁). The second adds 1 − α₂. Independence lets the variances add, giving 1 − α₁α₂. A sum of independent Gaussian terms is Gaussian, so we can use one fresh draw to obtain the same distribution at step two.",
            "Repeating the calculation gives cumulative retention ᾱₜ = α₁ × … × αₜ. For a fixed x₀, the conditional mean is √ᾱₜ x₀ and the conditional variance is 1 − ᾱₜ per coordinate. This shortcut is useful for training because you can choose a random time and generate the corresponding observation directly. To simulate a complete forward path with the right dependence between times, use the transitions.",
        ),
        worked(
            "Track two independent noise contributions",
            "Start with a clean scalar of 4. The first step retains 0.81 of the variance and the second retains 0.64. Find the conditional distribution after two steps and produce one sample using noise draws of 1 and −1.",
            [
                "The first multiplier is 0.9 and the second is 0.8. Together they give 0.72. The conditional mean after two steps is 0.72 × 4 = 2.88.",
                "The first noise term has variance 0.19 before the second step. After that step its contribution is 0.64 × 0.19 = 0.1216. The new term contributes 0.36.",
                "The conditional variance is 0.4816. Check it with the shortcut. The cumulative retention is 0.81 × 0.64 = 0.5184, and 1 − 0.5184 gives the same result.",
                "For the specified draws, x₁ = 0.9 × 4 + √0.19 ≈ 4.036. Then x₂ = 0.8 × x₁ − 0.6 ≈ 2.629. The combined noise is about −0.251, or about −0.362 standard deviations.",
            ],
            "The shortcut matches the distribution. Reusing either individual draw as the combined noise would generally give a different sample. Here the two contributions partially cancel.",
        ),
        experiment(
            "When does noise dominate the signal?",
            "Assume the clean data has unit variance. Keep 80% of the variance at each step. Compute cumulative retention, the noise amplitude and the signal-to-noise ratio for selected times. Predict the first step at which that ratio drops below one.",
            """from math import sqrt

for t in [0, 1, 2, 5, 10]:
    a = 0.8 ** t
    noise = sqrt(1 - a)
    ratio = a / (1 - a) if t else float("inf")
    print(t, f"{a:.3f}", f"{noise:.3f}",
          f"{ratio:.3f}", sep=" | ")""",
            ("Step", "Retained", "Noise scale", "Ratio"),
            [(0, "1.000", "0.000", "inf"), (1, "0.800", "0.447", "4.000"),
             (2, "0.640", "0.600", "1.778"), (5, "0.328", "0.820", "0.487"),
             (10, "0.107", "0.945", "0.120")],
            "At step zero the noise variance is zero, so the ratio is infinite. At step three the retention is 0.512. It first falls below one half at step four, when the noise variance exceeds the remaining signal variance.",
            "Replace the list with range(11) and raise the retention per step to 0.9. Locate the new crossover. Compare the noise amplitude there with the square root of one half.",
        ),
        problem(
            "Design the missing step of a schedule",
            "A three-step schedule starts with retention factors 0.9 and 0.8. It must end with cumulative retention 0.36. Choose the last step’s retention and noise variance. For a fixed clean value of −2, find the final conditional mean and standard deviation.",
            "Divide the desired cumulative product by the product of the earlier factors. Distinguish the last transition’s variance from the variance accumulated across all three.",
            "The first two steps retain 0.72. The third must retain 0.36/0.72 = 0.5, so its fresh noise variance is 0.5. Scaling the earlier noise variance by 0.5 gives 0.14. Together these contribute 0.64.",
            "The mean is √0.36 × (−2) = −1.2. The conditional standard deviation is √0.64 = 0.8. Using only the final noise term would give a smaller spread of about 0.707.",
        ),
    ),
    "reverse-noise": session(
        "Connect a noise prediction to a clean estimate and a single reverse step, then quantify how prediction errors grow at high noise levels.",
        explain(
            "A noisy observation can have several plausible origins",
            "During training we know which clean example and noise draw produced a corrupted input. The network sees the corrupted input and a time label and predicts the noise. We can supply a different random time for each training example. A squared error objective rewards predictions close to the injected noise. At a particular observation and time, the prediction that minimizes expected squared error is the conditional mean of the possible noise values.",
            "For positive cumulative retention a, rearrange the forward equation to estimate the clean input. If the predicted noise exceeds the true noise by δ, the clean estimate differs from the true value by −√((1 − a)/a) × δ. The minus sign matters. Overestimating the contribution of the noise leaves too little signal. The amplification becomes large as the cumulative retention approaches zero.",
            "A sampler can start with Gaussian noise and use predictions at decreasing times. In a common diffusion model, each prediction helps set the mean of the next, slightly cleaner observation. A schedule also controls the variance of that transition. The predicted clean example can guide each step, but one such estimate generally lacks the diversity of samples drawn from the full conditional distribution.",
        ),
        worked(
            "Compare a clean estimate with a reverse transition",
            "A two-step process has α₁ = 0.8 and α₂ = 0.8, giving cumulative retention 0.64. Observe x₂ = 0.5. A model predicts noise of −0.5. Compute a clean estimate and the mean of the usual Gaussian reverse transition from step two to step one.",
            [
                "The clean estimate is (0.5 − 0.6 × (−0.5)) / 0.8 = 1. This estimates the signal at step zero.",
                "For the noise-prediction parameterization, the reverse mean at step t is (xₜ − βₜ ε̂ / √(1 − ᾱₜ)) / √αₜ. Here β₂ is 0.2 and the cumulative noise amplitude is 0.6.",
                "Substitution gives (0.5 + 0.2 × 0.5 / 0.6) / √0.8 ≈ 0.745. This is a mean for step one, where some noise is still present.",
                "With the posterior variance schedule, the variance is β₂(1 − ᾱ₁)/(1 − ᾱ₂) = 0.2 × 0.2 / 0.36 ≈ 0.111. A fresh standard normal draw of −1 gives a step-one sample of roughly 0.745 − 0.333 = 0.412.",
            ],
            "The values 1, 0.745 and 0.412 answer three different questions. The last value is fed to the model at step one. The next noise prediction can change the final estimate.",
        ),
        experiment(
            "How much error survives inversion?",
            "Fix the true clean value at 1 and the true noise at 0.5. Overestimate the noise by 0.1 at each level. Use the forward equation and its inverse to measure the resulting absolute error.",
            """from math import sqrt

clean, noise, delta = 1, 0.5, 0.1
for a in [0.9, 0.5, 0.1, 0.01]:
    signal, scale = sqrt(a), sqrt(1 - a)
    observed = signal * clean + scale * noise
    estimate = (observed - scale * (noise + delta)) / signal
    print(a, f"{scale / signal:.3f}",
          f"{abs(estimate - clean):.3f}", sep=" | ")""",
            ("Retention", "Multiplier", "Error"),
            [(0.9, "0.333", "0.033"), (0.5, "1.000", "0.100"),
             (0.1, "3.000", "0.300"), (0.01, "9.950", "0.995")],
            "At retention 0.01 the clean estimate is close to zero even though the true value is one. The small absolute noise error is almost ten times as large after dividing by the remaining signal amplitude.",
            "Print the signed error and set delta to −0.1. Then change the true clean value by a factor of ten. Which quantities depend on the clean value?",
        ),
        problem(
            "Set an error budget for a noisy observation",
            "An application needs an absolute clean-estimate error of at most 0.2. Suppose the noise prediction error is bounded in magnitude by 0.1. What is the smallest cumulative retention that guarantees the requirement? Check a retention of 0.16.",
            "Bound the amplification by two and square both sides. The square root and both sides of the inequality are nonnegative.",
            "Require √((1 − a)/a) ≤ 2, so 1 − a ≤ 4a. The condition is a ≥ 0.2. At the boundary the maximum error is exactly 0.2.",
            "At 0.16 the amplification is √(0.84/0.16) ≈ 2.291. The maximum error is about 0.229. Some predictions could still meet the requirement, but the stated noise bound cannot guarantee it at this time.",
        ),
    ),
}
