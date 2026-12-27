from math import log

from . import checkpoint, investigation, trace


STUDIES = {
    "temperature": investigation(
        "Predict how often two samples will agree",
        (
            "A text generator suggests one of three next tokens. A developer changes the temperature to encourage variety. The top token still wins under greedy decoding, yet repeated samples look different. Quantify that difference without drawing a single sample.",
            "At temperature T, exponentiate each logit divided by T and normalize the resulting masses. If two draws use the same context and independent randomness, the probability that both select token i is pᵢ².",
            "Use the logits below and compare temperatures one and two. Draw both tokens from the same distribution. This measures diversity across independent completions of one prefix.",
        ),
        ("Token", "Logit", "Mass at T = 1"),
        [("A", "ln 4", 4), ("B", "ln 2", 2), ("C", 0, 1)],
        [
            checkpoint(
                "Normalize the original distribution",
                "At T = 1 the total mass is seven. The probability of any token is its mass divided by this sum. Greedy decoding would always choose A.",
                "What is the probability of drawing A at temperature one?",
                4 / 7,
                "Divide A’s mass of four by the total mass.",
                "The distribution is (4/7, 2/7, 1/7). The top token has probability 4/7 ≈ 0.571. A sample can still return either of the other tokens.",
                "Any positive temperature preserves the ordering of logits. The distinction between sampling and choosing the largest logit matters when measuring the effect of temperature.",
            ),
            checkpoint(
                "Compute the agreement rate",
                "Two independent draws can agree on A, on B or on C. These events are mutually exclusive. Sum their probabilities to obtain the total agreement probability.",
                "What is the probability of agreement at temperature one?",
                21 / 49,
                "Add (4/7)², (2/7)² and (1/7)².",
                "The agreement probability is (16 + 4 + 1)/49 = 21/49 = 3/7 ≈ 0.429. The probability of distinct tokens is 4/7.",
                "A concentrated distribution makes collisions more likely. With three equally likely tokens the agreement probability would be one third.",
            ),
            checkpoint(
                "Recompute agreement at a higher temperature",
                "Dividing the logits by two takes the square root of each original mass. The new masses are two, √2 and one. Normalize them before calculating agreement.",
                "What is the probability of agreement at temperature two?",
                7 / (3 + 2**0.5)**2,
                "The squared masses sum to seven. The square of their sum is (3 + √2)².",
                "The probability is 7/(3 + √2)² ≈ 0.359. The two samples are more likely to differ than at temperature one.",
                "A remains the most probable token, but its probability falls to about 0.453. Higher temperature distributes more mass to the alternatives and changes the behavior of sampling.",
            ),
        ],
        (
            "Distinguish repeated samples from successive tokens",
            "Would the same agreement formula predict how often two consecutive tokens in a generated sentence are identical?",
            "The next distribution generally depends on the first sampled token. The probability of a repeated token is the sum over i of the first-token probability times the conditional probability of i given that i was just generated.",
            "The squared-probability formula applies only when the second distribution is the same for every first outcome. To measure repetition in generated sequences, include the changing context in the experiment.",
        ),
        """from math import exp, log

logits = [log(4), log(2), 0]

def probabilities(temperature):
    mass = [exp((z-max(logits))/temperature) for z in logits]
    return [v / sum(mass) for v in mass]

def agreement(p):
    return sum(v*v for v in p)

original = probabilities(1)
answers = original[0], agreement(original), agreement(probabilities(2))""",
        trace(
            "0.5 0.9 0.889\n1 0.75 0.749\n2 0.634 0.652",
            "Change both occurrences of 1,000 to 20 and try several seeds. At temperature one the theoretical probability remains 0.75. With 20 draws the sample fraction moves in increments of 0.05. A single sampled continuation gives only one outcome from the distribution.",
            (3, "The fixed seed makes the sampling experiment reproducible. The logit difference is ln(3), which gives odds of three to one at temperature one."),
            (5, "The maximum is subtracted before exponentiation. At temperature 0.5 the odds become nine to one. At temperature two they become √3 to one."),
            (7, "The generator draws 1,000 independent choices from the weighted pair. The printed columns compare the exact probability with the observed frequency for each temperature."),
        ),
    ),
    "nucleus": investigation(
        "Measure the effect of cutting off a probability tail",
        (
            "A generator uses nucleus sampling to discard unlikely next tokens. A student reports the probability of the most likely token before truncation. The sampler actually uses a different distribution because it renormalizes the retained mass.",
            "Sort the candidates by probability and take the shortest prefix whose cumulative mass reaches the threshold p. Preserve each candidate’s identity. Divide its original probability by the total retained mass.",
            "Use a threshold of 0.8. The table is already sorted. For this exercise a policy check flags token C, so you also want to know whether truncation keeps it.",
        ),
        ("Token", "Original probability"),
        [("A", 0.48), ("B", 0.28), ("C", 0.14), ("D", 0.06), ("E", 0.04)],
        [
            checkpoint(
                "Keep the token that crosses the threshold",
                "The cumulative mass after A and B is 0.76. The next token is C. The procedure checks the threshold after adding a candidate.",
                "How much original probability mass is retained?",
                0.9,
                "Add the first three probabilities. Stop as soon as the sum reaches or exceeds 0.8.",
                "The retained mass is 0.48 + 0.28 + 0.14 = 0.90. C remains in the sample space. The last two tokens together account for the discarded 0.10.",
                "The threshold specifies a minimum cumulative mass. A discrete token can take the retained mass noticeably above that minimum.",
            ),
            checkpoint(
                "Recompute the probability of an individual token",
                "All retained probabilities are divided by the same mass. This preserves the relative odds among retained tokens. Excluded tokens have probability zero.",
                "What is the new sampling probability of C?",
                0.14 / 0.9,
                "Divide C’s original probability by 0.90.",
                "The probability is 0.14/0.9 = 7/45 ≈ 0.156. It increased from 0.14. A now has probability about 0.533 and B about 0.311.",
                "The ratio of A’s probability to C’s probability remains 48/14. Truncation removes alternatives, changing the absolute probability of each survivor without changing their odds relative to one another.",
            ),
            checkpoint(
                "Quantify the distribution shift",
                "Total variation distance is half the sum of absolute probability changes over the full vocabulary. Here every retained probability rises and every removed probability falls to zero.",
                "What is the total variation distance from the original distribution?",
                0.1,
                "The survivors collectively gain the same mass that the discarded tokens lose.",
                "The surviving tokens gain 0.10 in total. The removed tokens lose 0.10. Half the sum of absolute changes is 0.20/2 = 0.10.",
                "For this kind of truncation the total variation distance equals the discarded mass. The change is bounded above by 1 − p because the retained mass is at least p.",
            ),
        ],
        (
            "Combine a top-two cutoff with nucleus sampling",
            "Apply top-two first, renormalize, then apply a nucleus threshold of 0.8. How many tokens remain? Is the original 0.8 mass guarantee still valid?",
            "The top two account for 0.76 of the original mass. After normalization their probabilities are about 0.632 and 0.368. Both are needed to reach 0.8 on this restricted distribution.",
            "Two tokens remain, carrying just 0.76 of the original mass. A threshold applies to the distribution supplied to that step. When combining filters, document their order and the normalization between them.",
        ),
        """probs = [0.48, 0.28, 0.14, 0.06, 0.04]
threshold = 0.8
order = sorted(range(len(probs)), key=probs.__getitem__, reverse=True)
kept = []
for i in order:
    kept.append(i)
    if sum(probs[j] for j in kept) >= threshold:
        break

mass = sum(probs[j] for j in kept)
new = [p/mass if i in kept else 0 for i, p in enumerate(probs)]
distance = sum(abs(a-b) for a, b in zip(probs, new)) / 2
answers = mass, new[2], distance""",
        trace(
            "[0.6875, 0.3125]",
            "At p = 0.5 only the first token remains. At p = 0.98 all four remain because three carry only 0.95. Top two always keeps two here. With four equal probabilities the cutoff 0.75 retains three, and a tie rule decides which identity is excluded.",
            (2, "The input probabilities sum to one. The empty list will hold the prefix selected by the threshold of 0.75."),
            (6, "The first probability is 0.55. Adding 0.25 brings the cumulative mass to 0.80, so the loop stops after two values."),
            (7, "Dividing by 0.80 yields 0.6875 and 0.3125. This example prints only the probabilities. A sampler also needs the associated token IDs."),
        ),
    ),
    "latent-variables": investigation(
        "Check a gradient through a sampled latent variable",
        (
            "A variational encoder predicts a mean and a log variance. A decoder receives a sample from that distribution. To train the encoder, you need a derivative through the sample. Moving the random draw into a separate noise variable makes the calculation explicit.",
            "Write z = μ + exp(ℓ/2)ε, with ℓ the log variance and ε drawn from a standard normal distribution. Hold ε fixed while differentiating a single sampled loss. Average such estimates over draws to estimate an expected gradient.",
            "The decoder predicts z directly. Use reconstruction loss (z − 4)²/2. The encoder outputs μ = 1 and ℓ = ln(4). The table lists two possible draws. Start with draw A.",
        ),
        ("Draw", "Noise ε", "Target"),
        [("A", 0.5, 4), ("B", -0.5, 4)],
        [
            checkpoint(
                "Recover the scale and latent sample",
                "The variance is exp(ℓ) = 4. The standard deviation is its square root, two. Use that scale to transform the fixed noise value in draw A.",
                "What is the sampled latent value for draw A?",
                2,
                "Add the mean of one to two times the noise value of 0.5.",
                "The latent value is 1 + 2 × 0.5 = 2. Its reconstruction error is −2 and its reconstruction loss is two.",
                "The noise variable supplies the randomness. Once it is fixed, the sample is a differentiable function of the encoder’s two outputs.",
            ),
            checkpoint(
                "Differentiate the reconstruction loss",
                "The derivative of the loss with respect to z is z − 4. The derivative of z with respect to ℓ is exp(ℓ/2)ε/2. Multiply them to obtain the gradient for the log variance.",
                "What reconstruction gradient does draw A give for ℓ?",
                -1,
                "The local derivative of the sample is 2 × 0.5/2 = 0.5.",
                "The gradient is (−2) × 0.5 = −1. The mean gradient is −2 because the derivative of z with respect to μ is one.",
                "For this draw, increasing the log variance moves the sample toward the target. A different noise draw can make the same parameter change move the sample away from the target.",
            ),
            checkpoint(
                "Add the regularization term",
                "For a Gaussian encoder distribution and standard normal prior, the KL penalty is (μ² + exp(ℓ) − 1 − ℓ)/2. Its derivative with respect to ℓ is (exp(ℓ) − 1)/2. Give the penalty weight one.",
                "What is the total gradient with respect to ℓ for draw A?",
                0.5,
                "The penalty contributes (4 − 1)/2 = 1.5. Add the reconstruction gradient.",
                "The total is −1 + 1.5 = 0.5. Gradient descent would reduce the log variance on this draw. The KL penalty favors a variance closer to one.",
                "The two losses pull in opposite directions. Their gradients must be combined before the optimizer updates the encoder. The penalty can be computed exactly even when reconstruction uses sampling.",
            ),
        ],
        (
            "Pair two opposite noise draws",
            "Compute the reconstruction gradient for draw B. Average the two sampled reconstruction gradients and compare it with the exact expectation.",
            "Draw B gives z = 0 and a local derivative of −0.5, yielding (−4) × (−0.5) = 2. The two-draw mean is (−1 + 2)/2 = 0.5.",
            "The exact expected reconstruction loss is ((μ − 4)² + exp(ℓ))/2. Its log-variance derivative is exp(ℓ)/2 = 2. The two fixed draws have mean zero but their average squared noise is just 0.25. Opposite signs cancel the linear noise term without guaranteeing the correct second moment.",
        ),
        """from math import exp, log

mu, log_variance, target = 1, log(4), 4
noise = 0.5
scale = exp(log_variance / 2)
sample = mu + scale * noise
reconstruction = (sample - target) * scale * noise / 2
penalty = (exp(log_variance) - 1) / 2
answers = sample, reconstruction, reconstruction + penalty""",
        trace(
            "1.99 8.88",
            "Set logvar to zero. The scale becomes one and the population variance is one. With the same noise draws, increasing mu by three adds three to every sample. The sample mean rises by three and the sample variance stays fixed.",
            (4, "The program imports an exponential, a logarithm, a random generator and two sample summaries. The fixed seed determines the sequence of Gaussian draws."),
            (6, "The standard deviation is exp(ln(9)/2) = 3. Multiplying standard normal draws by three and adding two targets a mean of two and variance of nine."),
            (7, "The program computes the mean and population-style variance of the 5,000 simulated values. The results are close to their target values because the sample is large, with some variation from the finite draw count."),
        ),
    ),
    "adversarial": investigation(
        "Use a discriminator to diagnose missing modes",
        (
            "A generator produces two types of pattern. The discriminator sees an equal mix of real and generated examples, but it can observe only the type. You want to know what a perfect discriminator would predict for each type.",
            "For a fixed generator and equal real and generated priors, the optimal discriminator reports the fraction of examples of each type that are real. Bayes’ rule gives D(x) = p_real(x)/(p_real(x) + p_gen(x)) wherever the denominator is positive.",
            "The real dataset contains one quarter type A and three quarters type B. The generator reverses these proportions. Both types are present, so a coverage check alone reports success.",
        ),
        ("Type", "Real probability", "Generated probability"),
        [("A", 0.25, 0.75), ("B", 0.75, 0.25)],
        [
            checkpoint(
                "Find the optimal discriminator on A",
                "Imagine 100 real and 100 generated examples. The expected counts of type A are 25 real and 75 generated. The discriminator’s target is the conditional probability of real given A.",
                "What is D(A) under equal class priors?",
                0.25,
                "Divide the real A count by the total A count.",
                "The result is 25/(25 + 75) = 0.25. For type B the corresponding probability is 75/(75 + 25) = 0.75.",
                "Type A is overrepresented in the generator. Type B is underrepresented. The discriminator’s probabilities reveal a frequency mismatch even though both types appear in both datasets.",
            ),
            checkpoint(
                "Calculate the classification accuracy",
                "Use a threshold of 0.5. The discriminator predicts generated for A and real for B. Weight real and generated examples equally in the accuracy calculation.",
                "What fraction of all examples does this rule classify correctly?",
                0.75,
                "It classifies three quarters of the real examples and three quarters of the generated examples correctly.",
                "The rule gets 75 real B examples and 75 generated A examples right out of 200 total. The expected accuracy is 150/200 = 0.75.",
                "If the generator matched the real proportions, the optimal discriminator would give 0.5 for each type. Its expected accuracy under balanced priors would then be 0.5.",
            ),
            checkpoint(
                "Compute the generator’s loss for a fixed discriminator",
                "The non-saturating generator loss for one outcome is −ln D(x). Average this loss under the generator’s current probabilities, while holding the discriminator fixed.",
                "What is the expected generator loss in nats?",
                -0.75 * log(0.25) - 0.25 * log(0.75),
                "Weight −ln(0.25) by 0.75 and −ln(0.75) by 0.25.",
                "The expected loss is about 0.75 × 1.386 + 0.25 × 0.288 = 1.112 nats. A has the larger individual loss and also appears more frequently.",
                "Moving some mass from A to B reduces this fixed-discriminator loss. The discriminator will then adapt to the changed generator. A single best response need not reproduce the real distribution.",
            ),
        ],
        (
            "Test the extreme best response",
            "If the generator could choose any distribution while the discriminator stayed fixed, what would minimize its loss? Recompute the optimal discriminator after this change.",
            "The fixed loss is lowest if the generator produces B every time. Its loss would be −ln(0.75) ≈ 0.288. This would eliminate A entirely.",
            "With the new generator, D(A) becomes one and D(B) becomes 0.75/(0.75 + 1) = 3/7. The discriminator can exploit the missing type. This example shows why the generator’s objective changes during alternating training.",
        ),
        """from math import log

real, generated = [0.25, 0.75], [0.75, 0.25]
d = [r/(r+g) for r, g in zip(real, generated)]
accuracy = sum((r if p >= 0.5 else g) / 2
               for r, g, p in zip(real, generated, d))
loss = -sum(g*log(p) for g, p in zip(generated, d))
answers = d[0], accuracy, loss""",
        trace(
            "Counter({'A': 8}) coverage 0.25\nCounter({'A': 4, 'B': 2, 'C': 2}) coverage 0.75\nCounter({'A': 2, 'B': 2, 'C': 2, 'D': 2}) coverage 1.0",
            "Compare ABCDABCD and AAAAABCD. Both cover all four modes. Against a uniform target, half the sum of absolute frequency differences is zero for the first sample and 3/8 for the second. This metric detects overrepresentation of A.",
            (2, "The reference set contains four allowed modes. Counter will preserve the number of occurrences of each mode in a sample."),
            (4, "The loop takes three strings of eight draws. Intersection with the reference set counts distinct recognized modes and ignores repetition."),
            (5, "The first sample contains only A, giving coverage one quarter. The last contains every mode, giving coverage one. The frequency counts display information that coverage alone discards."),
        ),
    ),
    "forward-noise": investigation(
        "Distinguish a noisy snapshot from a noise trajectory",
        (
            "A diffusion model adds Gaussian noise in two steps. A simulator produces the correct distribution at each time separately, but the two successive readings appear unrelated. Compare the joint behavior with the marginal behavior.",
            "At each step use xₜ = √α xₜ₋₁ + √(1 − α) εₜ with independent standard normal draws. For a fixed clean value, each next mean is the preceding mean times √α. Its variance is α times the previous variance plus 1 − α.",
            "Start at x₀ = 2 with no uncertainty. Use α = 0.5 at both steps. The table lists the per-step retained fractions and their cumulative products. The question is how much of the first noise draw survives into the second step.",
        ),
        ("Step", "Per-step α", "Cumulative signal fraction"),
        [(1, 0.5, 0.5), (2, 0.5, 0.25)],
        [
            checkpoint(
                "Compute the second-step mean",
                "The first step’s mean is √0.5 times two. The second step multiplies this mean by √0.5 again. The new noise has mean zero.",
                "What is the expected value of x₂ given the clean value two?",
                1,
                "The two signal multipliers have product √0.5 × √0.5 = 0.5.",
                "The expected value is 0.5 × 2 = 1. The cumulative signal fraction is 0.25. Its square root is the multiplier on the original signal.",
                "The variance at step one is 0.5. At step two it becomes 0.5 × 0.5 + 0.5 = 0.75. A direct sample of x₂ can use mean one and standard deviation √0.75.",
            ),
            checkpoint(
                "Trace the first noise draw",
                "The noise coefficient at step one is √0.5. At step two that contribution is multiplied by the signal multiplier √0.5. Its squared coefficient gives its share of the variance.",
                "How much of the second-step variance comes from the first noise draw?",
                0.25,
                "Multiply the two coefficients and square the result. The original noise has variance one.",
                "The first noise enters x₂ with coefficient 0.5. Its variance contribution is 0.25. The fresh noise contributes 0.5, making the total 0.75.",
                "The two contributions add because the noises are independent. The earlier noise also appears in x₁, creating a dependence between successive states.",
            ),
            checkpoint(
                "Find the covariance of the two states",
                "With the clean value fixed, x₁ − E[x₁] = √0.5 ε₁. The centered second state is 0.5 ε₁ + √0.5 ε₂. Multiply these expressions and take the expectation.",
                "What is the covariance between x₁ and x₂?",
                0.5 * 0.5**0.5,
                "Only ε₁² has nonzero expectation in the product. Its expectation is one.",
                "The covariance is √0.5 × 0.5 ≈ 0.354. The cross term has zero expectation because the two noise draws are independent and centered.",
                "A simulator that draws x₁ and x₂ directly using independent noises gives covariance zero. It can reproduce both marginal histograms while failing to reproduce the dependence of a single forward trajectory.",
            ),
        ],
        (
            "Choose the right sampling procedure",
            "When training a denoiser on a randomly selected time step, do you need to simulate all earlier states? What changes when you want a pair of consecutive states from one trajectory?",
            "For one time step, draw directly from its conditional distribution given the clean value. The cumulative signal fraction supplies both the mean multiplier and the noise variance.",
            "For a consecutive pair, sample the earlier state first and apply the one-step transition to obtain the later one. This preserves the shared noise contribution. Check both the marginal variances and their covariance in a simulation.",
        ),
        """from math import sqrt

clean = 2
alpha1, alpha2 = 0.5, 0.5
mean2 = sqrt(alpha1 * alpha2) * clean
noise1 = sqrt(1-alpha1)
carried = sqrt(alpha2) * noise1
fresh = sqrt(1-alpha2)
variance2 = carried**2 + fresh**2
covariance = noise1 * carried
answers = mean2, carried**2, covariance""",
        trace(
            "1 2.0\n0.81 1.364\n0.64 1.0\n0.25 0.134\n0 -1.0",
            "For independent standard normal noise, the five conditional means are 2, 1.8, 1.6, 1 and 0. Draw many values at each level and compare their mean with these targets. The fixed value −1 represents one particular noise realization.",
            (2, "The clean scalar is two and the chosen noise value is −1. Using the same noise in every row makes the coefficient changes easy to inspect."),
            (4, "The scalar a is the cumulative signal fraction. At 0.64 its square root is 0.8 and the noise multiplier is 0.6. The observation is 1.6 − 0.6 = 1."),
            (5, "At a = 1 only the clean input remains. At a = 0 only the chosen noise remains. Rounding to three decimals changes the display alone."),
        ),
    ),
    "reverse-noise": investigation(
        "Compute one reverse diffusion step with known clean data",
        (
            "A two-step diffusion example gives you both the original value and the final noisy observation. For this exercise you know the clean value exactly. What distribution should the intermediate value have after conditioning on both endpoints?",
            "A reverse transition can be derived by conditioning two jointly Gaussian states. With x₀ fixed, the intermediate state has a Gaussian prior. The later noisy observation supplies another Gaussian factor. Their product gives the conditional distribution of the intermediate state.",
            "Use the two transitions below. Each multiplies its input by 1/√2 and adds independent Gaussian noise of variance 0.5. The clean value is x₀ = 2 and the observed endpoint is x₂ = 2. The intermediate x₁ is unknown.",
        ),
        ("Transition", "Input multiplier", "Noise variance"),
        [("x₀ to x₁", "1/√2", 0.5), ("x₁ to x₂", "1/√2", 0.5)],
        [
            checkpoint(
                "Predict the later observation from the clean value",
                "Before conditioning on the endpoint, x₁ has mean √2 and variance 0.5. The next transition scales that variance by 0.5 and adds independent noise of variance 0.5.",
                "What is the variance of x₂ given x₀?",
                0.75,
                "Use 0.5 × 0.5 + 0.5.",
                "The variance is 0.75. The mean of x₂ is √2/√2 = 1. The realized observation of two is one unit above that mean.",
                "The covariance between x₁ and x₂ is (1/√2) × 0.5 because the fresh second noise is independent of x₁. These are the quantities needed for Gaussian conditioning.",
            ),
            checkpoint(
                "Update the conditional mean",
                "For jointly Gaussian variables, the posterior mean of x₁ is its prior mean plus a correction. Multiply the observed excess of x₂ over its mean by Cov(x₁, x₂)/Var(x₂).",
                "What is the conditional mean of x₁ given both endpoints?",
                2**0.5 + (0.5 / 2**0.5) / 0.75,
                "Add (0.5/√2)/0.75 times the excess of one to the prior mean of √2.",
                "The gain is √2/3. The conditional mean is √2 + √2/3 = 4√2/3 ≈ 1.886. Observing a high endpoint raises the estimate of the intermediate state.",
                "The update attributes part of the surprise to x₁ and part to the fresh noise in the last transition. Simply dividing the noisy endpoint by the signal multiplier would assume that the last noise was zero.",
            ),
            checkpoint(
                "Compute the remaining uncertainty",
                "For this Gaussian pair, the conditional variance of x₁ is its prior variance minus the squared covariance divided by the variance of x₂. Conditioning on the endpoint reduces uncertainty.",
                "What is the conditional variance of x₁?",
                1 / 3,
                "The squared covariance is (0.5/√2)² = 0.125. Subtract 0.125/0.75 from 0.5.",
                "The variance is 0.5 − 1/6 = 1/3 ≈ 0.333. The conditional standard deviation is therefore about 0.577.",
                "A stochastic reverse step from this conditional distribution adds a standard normal draw times √(1/3) to the mean. Returning the mean alone gives a point estimate with no sampling variability.",
            ),
        ],
        (
            "Replace the unknown clean value by an estimate",
            "At generation time, a network estimates x₀ as one instead of two. Keep x₂ = 2 and both transition parameters fixed. How does that change the intermediate mean under the same formula?",
            "The prior mean of x₁ becomes 1/√2. The prior mean of x₂ becomes 0.5, so the observed excess is now 1.5. The gain remains √2/3.",
            "The new mean is 1/√2 + 1.5 × √2/3 = √2 ≈ 1.414. The plug-in estimate shifts the reverse mean by about −0.471. This calculation treats the estimate as fixed and does not account for uncertainty in the network’s prediction.",
        ),
        """from math import sqrt

clean, observed = 2, 2
multiplier = 1/sqrt(2)
noise_variance = 0.5
mean1 = multiplier * clean
mean2 = multiplier * mean1
var1 = noise_variance
var2 = multiplier**2 * var1 + noise_variance
covariance = multiplier * var1
gain = covariance / var2
posterior_mean = mean1 + gain*(observed - mean2)
posterior_var = var1 - gain*covariance
answers = var2, posterior_mean, posterior_var""",
        trace(
            "0.64 estimate 1.925 error -0.075\n0.25 estimate 1.827 error -0.173\n0.01 estimate 1.005 error -0.995",
            "The noise estimate exceeds the true noise by 0.1. The reconstruction error is −0.1√((1 − a)/a). Its magnitude grows as a approaches zero. At zero the clean signal has vanished and the division is undefined.",
            (2, "The loop tests three cumulative signal fractions. Smaller fractions leave less information about the clean value in the observation."),
            (3, "The program constructs a noisy value from clean input two and true noise −1. At a = 0.64 the noisy value is one."),
            (5, "The inverse uses estimated noise −0.9. At a = 0.64 it recovers (1 + 0.54)/0.8 = 1.925. The reported error compares this estimate with the original clean input."),
        ),
    ),
}
