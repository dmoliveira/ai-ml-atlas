from curriculum import L

title = "Generative models"
summary = "Explore sampling, latent variables and denoising on small datasets."
libraries = ["PyTorch", "NumPy", "Matplotlib"]
requires = [8, 9, 12]
reading = [
    ["Holtzman et al. · Nucleus sampling", "https://arxiv.org/abs/1904.09751"],
    ["Kingma & Welling · Auto-Encoding Variational Bayes", "https://arxiv.org/abs/1312.6114"],
    ["Goodfellow et al. · Generative Adversarial Nets", "https://arxiv.org/abs/1406.2661"],
    ["Ho et al. · Denoising Diffusion Probabilistic Models", "https://arxiv.org/abs/2006.11239"],
]
project = "Denoise a ring of points"
brief = "Train a tiny time-conditioned noise predictor and iteratively sample a two-dimensional ring. Compare its coverage with the original samples and a Gaussian baseline."
milestones = [
    "Plot clean points and three forward noise levels. Confirm that late observations lose the ring structure.",
    "Train a noise predictor on random timesteps, measure held-out noise error and sample a reverse trajectory.",
    "Measure radius error and angular coverage for generated and baseline points. Inspect the effect of reducing training steps."
]
lessons = [
    L("temperature", "Turn scores into samples",
      "A generator can choose the highest scoring token or sample from a probability distribution. Temperature rescales the logits before softmax. Lower temperatures concentrate probability on the largest scores. Higher temperatures spread it more evenly.",
      "Positive temperature preserves the order of logits, so the most likely token does not change. Sampling can still pick another token. Greedy decoding is a separate decision rule. Avoid dividing by zero and define a tie policy when several scores share the maximum.",
      "pᵢ = exp(zᵢ / T) / Σⱼ exp(zⱼ / T), T > 0",
      "For two logits ln(3) and 0, temperature one yields probabilities 0.75 and 0.25. At temperature 0.5, the odds become nine to one, yielding 0.9 and 0.1.",
      """from math import exp, log
from random import Random
rng, z = Random(4), [log(3), 0]
for t in [0.5, 1, 2]:
    mass = [exp((v-max(z))/t) for v in z]
    draws = rng.choices("AB", weights=mass, k=1000)
    print(t, round(mass[0]/sum(mass),3), draws.count("A")/1000)""",
      "Reduce the draw count to 20 and compare frequencies across seeds. Explain why a single sampled sentence says little about the distribution.",
      ("For unique finite logits, what happens as positive temperature becomes very large?", "Probabilities approach a uniform distribution", "The top token becomes certain", "Token rank reverses", "Scaled logit differences approach zero. The exponentials become nearly equal."),
      [(f"Two tokens have odds {r}:1 at T = 1. At T = 0.5, what is the first-to-second odds ratio?", r*r, f"Halving the temperature doubles the log odds. Exponentiating squares {r}.") for r in (2,3,4,5)]),

    L("nucleus", "Trim the sampling tail",
      "A fixed top k keeps the same number of options at every step. Nucleus sampling instead keeps the smallest ranked prefix reaching a chosen probability mass. A confident model can keep just one option while an uncertain model keeps many.",
      "Sort from highest to lowest, keep the token that crosses the threshold, then divide retained probabilities by the retained mass. Truncation changes the model distribution. Record temperature, truncation order and seed when comparing decoders.",
      "m = first index whose cumulative probability reaches p",
      "For [0.55, 0.25, 0.15, 0.05] and p = 0.75, the first token alone is insufficient. The first two reach 0.80. After normalization their probabilities become 0.6875 and 0.3125.",
      """probs = [0.55, 0.25, 0.15, 0.05]
p, kept = 0.75, []
for x in sorted(probs, reverse=True):
    kept.append(x)
    if sum(kept) >= p:
        break
print([round(v/sum(kept), 4) for v in kept])""",
      "Set p to 0.5 and then 0.98. Compare the support sizes with top two. Try a nearly uniform distribution and discuss tied scores.",
      ("Why include the token crossing the threshold?", "Excluding it can leave less than the requested mass", "It always has the highest probability", "It changes the vocabulary size permanently", "The preceding prefix is still below the target. Renormalization happens after selecting a sufficient prefix."),
      [(f"Sorted probabilities are [0.5, 0.25, 0.15, 0.10]. How many tokens does top-p retain for p = {p}?", n, "Compare the threshold to cumulative masses 0.50, 0.75, 0.90 and 1.00. Include the crossing token.") for p,n in ((.4,1),(.7,2),(.85,3),(.95,4))]),

    L("latent-variables", "Sample a latent variable",
      "An autoencoder learns to compress an example and reconstruct it. A variational autoencoder instead represents an example with a distribution over latent codes. This lets us sample codes and encourages the decoder to work throughout a structured latent space.",
      "For a diagonal Gaussian, the encoder predicts a mean and log variance. Reparameterization moves randomness into a separate standard normal draw, leaving a differentiable path to those parameters. The training objective balances reconstruction against a divergence from the prior.",
      "z = μ + exp(0.5 × log variance) × ε, where ε follows a standard normal",
      "With mean 2, variance 9 and noise −0.5, the standard deviation is 3. The latent sample is 2 + 3 × (−0.5) = 0.5. Using variance as the multiplier would produce the wrong spread.",
      """from math import exp, log
from random import Random
from statistics import mean, pvariance
rng = Random(9)
mu, logvar = 2, log(9)
z = [mu + exp(logvar/2)*rng.gauss(0,1) for _ in range(5000)]
print(round(mean(z),2), round(pvariance(z),2))""",
      "Set log variance to zero. Predict the sample variance before you run. Then fix the noise draws and perturb the mean.",
      ("Why put the randomness in ε?", "To differentiate through the mean and scale for fixed noise", "To remove every source of noise", "To guarantee perfect reconstruction", "Sampling ε independently isolates the random draw. The transformed sample remains a differentiable function of encoder outputs."),
      [(f"With μ = {mu}, standard deviation {sd} and ε = {e}, what is the latent sample?", mu+sd*e, f"Multiply {sd} by {e} and add {mu}.") for mu,sd,e in ((1,2,-1),(3,4,.5),(0,3,1),(2,1,-.5))]),

    L("adversarial", "Detect a generator that repeats itself",
      "A generative adversarial network pairs a generator with a discriminator. The generator turns random inputs into samples. The discriminator learns to distinguish those samples from real observations. Training each network changes the learning problem faced by the other.",
      "Good-looking individual outputs can hide mode collapse, where many inputs lead to nearly identical examples. Track both quality and coverage. A discriminator near random accuracy may indicate success, poor optimization or a weak discriminator. Inspect independent evidence.",
      "mode coverage = represented reference modes / known reference modes",
      "A toy dataset has four equally common shapes. A generator produces 100 convincing circles and nothing else. Its samples may look valid, but its observed coverage is only one of four, or 25%.",
      """from collections import Counter
modes = set("ABCD")
for draws in ["AAAAAAAA", "AAAABBCC", "ABCDABCD"]:
    observed = set(draws) & modes
    print(Counter(draws), "coverage", len(observed)/len(modes))""",
      "Construct two samples with equal coverage and very different frequencies. Define a second metric using differences from the target frequencies.",
      ("Which observation directly suggests collapse on a diverse dataset?", "Many distinct seeds yield the same few outputs", "The model uses random noise", "The batch size is even", "The generator may map broad regions of latent space to one output mode. Compare against the diversity expected from the data."),
      [(f"A reference distribution has {m} known modes. The generated set covers {n} of them. What is percentage coverage?", 100*n/m, f"Take 100 times {n}/{m}. This measures presence, not frequency balance.") for n,m in ((2,8),(3,5),(9,10),(4,4))]),

    L("forward-noise", "Add diffusion noise",
      "A diffusion model learns from examples at many noise levels. The forward process gradually weakens the original signal and adds Gaussian noise. A useful shortcut can sample a chosen noise level directly from a clean example.",
      "The cumulative signal factor is the product of the per-step retention factors. Square roots scale amplitudes. If signal and noise are independent with unit variance, the variances of the scaled components add to one. This preserves variance while information about the example fades.",
      "xₜ = √ᾱₜ x₀ + √(1 − ᾱₜ) ε",
      "For cumulative retention 0.64, the signal multiplier is 0.8 and noise multiplier 0.6. A clean value 2 and noise −1 give 1.6 − 0.6 = 1.",
      """from math import sqrt
clean, noise = 2, -1
for a in [1, 0.81, 0.64, 0.25, 0]:
    noisy = sqrt(a)*clean + sqrt(1-a)*noise
    print(a, round(noisy, 3))""",
      "Replace the fixed noise with independent Gaussian draws. Estimate the conditional mean at each noise level for a fixed clean value.",
      ("Why take square roots of the variance fractions?", "Multiplying by a factor scales variance by its square", "To force every observation positive", "To make noise deterministic", "A coefficient of 0.6 contributes 0.36 times the variance. The coefficients govern amplitude, while their squares govern variance."),
      [(f"Cumulative signal retention is {a}. What is the noise variance contribution if ε has variance 1?", round(1-a,4), f"The noise amplitude is √(1 − {a}). Its square is {1-a:.2f}.") for a in (.64,.25,.81,.99)]),

    L("reverse-noise", "Estimate a clean sample",
      "Train a network to estimate noise from a corrupted observation and its timestep. With a noise estimate, rearrange the forward equation to estimate a clean signal. A full sampler uses a schedule of reverse transitions, often with additional randomness.",
      "The true injected noise supplies a supervised training target. At generation time it is unknown. A mean squared objective learns a conditional mean predictor, so reconstruction of a particular original is uncertain. Dividing by a tiny signal multiplier amplifies prediction errors.",
      "estimated x₀ = (xₜ − √(1 − ᾱₜ) ε̂) / √ᾱₜ",
      "When xₜ = 1 and ᾱₜ = 0.64, predicting noise −1 gives (1 + 0.6)/0.8 = 2. A prediction of zero gives 1.25. This single estimate is only part of a sampling procedure.",
      """from math import sqrt
for a in [0.64, 0.25, 0.01]:
    xt = sqrt(a)*2 + sqrt(1-a)*(-1)
    estimate = (xt - sqrt(1-a)*(-0.9))/sqrt(a)
    print(a, "estimate", round(estimate, 3), "error", round(estimate-2, 3))""",
      "Keep the same noise prediction error and reduce the signal fraction. Plot absolute reconstruction error. Explain why a zero signal fraction is excluded.",
      ("What does the noise predictor receive in this simple model?", "The corrupted sample and its noise level", "The hidden clean answer during generation", "Only the training loss value", "A timestep identifies the intended corruption level. The clean sample and true noise are training information."),
      [(f"The signal multiplier is 0.8 and noise multiplier 0.6. With observed value {v} and predicted noise {e}, what is the clean estimate?", round((v-.6*e)/.8,5), f"Subtract 0.6 × ({e}) from {v}, then divide by 0.8.") for v,e in ((1,-1),(2,2),(.6,1),(-1,1))])
]
