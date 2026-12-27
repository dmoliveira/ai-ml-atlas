from . import workshop


WORKSHOPS = {
    "temperature": workshop(
        "PyTorch", "Choose a sampling temperature using probability and entropy",
        (
            "A generator assigns three possible tokens logits ln(4), ln(2) and zero. At temperature one their probabilities are proportional to 4, 2 and 1. The leading token is the most likely candidate, but the generator may sample any of the three.",
            "Divide the logits by temperature before constructing a Categorical distribution. Its probs property gives the normalized probabilities. Its entropy method reports uncertainty in natural-log units, called nats.",
            "Compare the probability of the leading token with the uncertainty of the entire distribution. A uniform distribution over these three tokens has entropy ln(3) ≈ 1.0986. A distribution concentrated on a single choice has entropy zero.",
        ),
        ("Temperature", "Leading probability", "Entropy (nats)"),
        [("T = 0.5", 0.7619, 0.668), ("T = 1", 0.5714, 0.9557), ("T = 2", 0.4531, 1.0597)],
        (
            "Which temperature keeps the leading choice above 0.5 while giving at least 0.9 nats of entropy?",
            "At temperature 0.5 the unnormalized weights become 16, 4 and 1. At temperature two they become 2, √2 and 1.",
            "T = 1",
            "The leading probability is 4/7 ≈ 0.5714. The three contributions to entropy are −p ln(p) for p = 4/7, 2/7 and 1/7. Their sum is about 0.9557, which exceeds 0.9.",
            "At temperature 0.5 the first choice has probability 16/21. Entropy falls to 0.668, below the target. At temperature two the distribution is closer to uniform, and the first choice has probability below one half.",
        ),
        (
            "Add ten to every logit before applying the temperature. What changes?",
            "Neither the probabilities nor the entropy change in exact arithmetic. Each exponential picks up a common factor exp(10/T), which cancels when the weights are normalized. A stable implementation works with relative logits to limit overflow.",
        ),
        """import torch
from torch.distributions import Categorical

logits = torch.tensor([4.0, 2.0, 1.0]).log()
rows = []
for temperature in (0.5, 1, 2):
    dist = Categorical(logits=logits / temperature)
    rows.append((f"T = {temperature}", dist.probs[0].item(), dist.entropy().item()))""",
    ),
    "nucleus": workshop(
        "PyTorch", "Build a top-p sampler that preserves token IDs",
        (
            "Four token IDs have probabilities 0.05, 0.55, 0.25 and 0.15 in vocabulary order. A nucleus sampler keeps the smallest prefix of the probability ranking whose cumulative mass reaches p.",
            "Sort the probabilities while keeping the original token IDs. Use cumsum and searchsorted to locate the first position whose cumulative mass reaches the cutoff. Include that position. Scatter the retained values back to their original IDs and divide by their total.",
            "Measure the number of tokens with positive probability and the resulting share of token ID one. The leading token can become more probable even though its original logit stays fixed.",
        ),
        ("Mass target", "Tokens retained", "Probability of ID 1"),
        [("p = 0.5", 1, 1), ("p = 0.75", 2, 0.6875), ("p = 0.9", 3, 0.5789)],
        (
            "Which target allows at least two possible tokens while keeping the leading token above 0.65?",
            "The first two ranked tokens carry mass 0.55 + 0.25 = 0.80. Divide 0.55 by the retained mass.",
            "p = 0.75",
            "The retained IDs are one and two. Their normalized probabilities are 0.55/0.8 = 0.6875 and 0.25/0.8 = 0.3125. The first token remains the clear favorite.",
            "At p = 0.5 the favorite alone already meets the target. At p = 0.9 the third-ranked token raises the mass to 0.95. The leading probability drops to about 0.5789, below the requirement.",
        ),
        (
            "Choose p = 0.8, exactly the mass of the first two tokens. Should the third token enter the nucleus?",
            "The first two already reach the cutoff. Use the first index with cumulative mass greater than or equal to p. A strict greater-than comparison would incorrectly include a third token at equality. When testing boundary values, inspect the precision of the stored probabilities.",
        ),
        """import torch

probs = torch.tensor([0.05, 0.55, 0.25, 0.15], dtype=torch.float64)
ranked, ids = torch.sort(probs, descending=True)
mass = ranked.cumsum(dim=0)
rows = []
for p in (0.5, 0.75, 0.9):
    count = int(torch.searchsorted(mass, p)) + 1
    dist = torch.zeros_like(probs)
    dist[ids[:count]] = ranked[:count] / mass[count - 1]
    rows.append((f"p = {p}", count, dist[1].item()))""",
    ),
    "latent-variables": workshop(
        "PyTorch", "Compare reconstruction and a Gaussian prior penalty",
        (
            "A one-dimensional encoder has mean one and standard deviation σ. Its decoder simply returns the sampled latent value. The target is two. Use the same two standardized noise values, −1 and +1, for every setting.",
            "The samples are 1 − σ and 1 + σ. Their mean squared reconstruction error is 1 + σ². This pair reproduces the expected squared error under standard normal noise because its mean is zero and its mean square is one.",
            "Use the KL divergence from the encoder distribution to a standard normal prior. For a Gaussian of mean μ and standard deviation σ the penalty is (μ² + σ² − 1 − ln(σ²))/2. The training objective here is reconstruction error plus three times this penalty.",
        ),
        ("Standard deviation", "Reconstruction MSE", "KL divergence"),
        [("σ = 0.5", 1.25, 0.8181), ("σ = 1", 2, 0.5), ("σ = 2", 5, 1.3069)],
        (
            "Which tested spread minimizes this weighted objective?",
            "Multiply the second measurement by three before adding it to the first. The narrowest distribution gives the smallest reconstruction error.",
            "σ = 1",
            "At σ = 1 the objective is 2 + 3 × 0.5 = 3.5. Narrowing to 0.5 improves reconstruction but increases the penalty. The objective rises to about 3.7044. Widening to two yields about 8.9206.",
            "The prior favors unit variance, but the mean of one still incurs a penalty of 0.5. Even the best spread in this comparison leaves a mismatch between the encoder and prior.",
        ),
        (
            "Reduce the penalty multiplier to one. Which of the three settings now has the smallest objective?",
            "The objectives become approximately 2.0681, 2.5 and 6.3069 in increasing order of σ. The narrowest setting wins among these candidates. The choice of multiplier determines how much reconstruction error you will accept for better agreement with the prior.",
        ),
        """import torch
from torch.distributions import Normal, kl_divergence

noise = torch.tensor([-1.0, 1.0])
prior = Normal(0.0, 1.0)
rows = []
for sigma in (0.5, 1, 2):
    encoder = Normal(1.0, float(sigma))
    latent = encoder.mean + encoder.stddev * noise
    mse = (latent - 2).square().mean()
    penalty = kl_divergence(encoder, prior)
    rows.append((f"σ = {sigma}", mse.item(), penalty.item()))""",
    ),
    "adversarial": workshop(
        "PyTorch", "Inspect two generator gradients when a discriminator is confident",
        (
            "A discriminator assigns probability p that a generated sample is real. Its scalar logit is z, with p = sigmoid(z). A generator wants to increase z. Compare two objectives by differentiating each with respect to this logit.",
            "The minimax generator minimizes log(1 − p). The non-saturating generator minimizes −log(p). Compute them using binary_cross_entropy_with_logits, which combines the sigmoid and logarithm in one stable operation.",
            "The two derivatives are −p and p − 1. Inspect their magnitudes for three discriminator outputs. These are local gradients at the logit. The full generator update also depends on how the generated sample affects the discriminator.",
        ),
        ("Real probability", "Minimax magnitude", "Non-saturating magnitude"),
        [("p = 0.01", 0.01, 0.99), ("p = 0.1", 0.1, 0.9), ("p = 0.5", 0.5, 0.5)],
        (
            "At which discriminator output does the non-saturating loss provide the largest relative increase in gradient magnitude?",
            "Divide 1 − p by p. The two losses produce the same magnitude when p is one half.",
            "p = 0.01",
            "The minimax gradient has magnitude 0.01 and the alternative has magnitude 0.99. Their ratio is 99. The discriminator is highly confident that this generated sample is fake.",
            "Both gradients are negative, so descent pushes the logit upward. The non-saturating objective gives a stronger local signal precisely when the minimax signal is small. This calculation alone cannot establish how diverse the generated samples will be.",
        ),
        (
            "Give the discriminator probability 0.9 that the sample is real. Which objective has the larger local gradient now?",
            "The minimax magnitude rises to 0.9 and the non-saturating magnitude falls to 0.1. The sample already looks convincing to this discriminator. The alternative places relatively more emphasis on samples the discriminator rejects.",
        ),
        """import torch
from torch.nn.functional import binary_cross_entropy_with_logits as bce

rows = []
for p in (0.01, 0.1, 0.5):
    logit = torch.tensor(p).logit().requires_grad_()
    minimax = -bce(logit, torch.zeros_like(logit))
    alternative = bce(logit, torch.ones_like(logit))
    left, = torch.autograd.grad(minimax, logit)
    right, = torch.autograd.grad(alternative, logit)
    rows.append((f"p = {p}", abs(left.item()), abs(right.item())))""",
    ),
    "forward-noise": workshop(
        "PyTorch", "Measure signal retention with a balanced noise sample",
        (
            "Take four clean values of −1, −1, 1 and 1. Pair them with noise values −1, 1, −1 and 1. This small design has zero mean, unit mean square and zero cross-product between clean values and noise.",
            "Use the forward diffusion rule xₜ = √ᾱ x₀ + √(1 − ᾱ) ε. Sweep the retained signal fraction ᾱ. The paired values deliberately balance the cross term so that the two contributions can be checked exactly.",
            "Compute the mean product of the noisy and clean signals and the mean squared change from the clean sample. Here the mean product is also their correlation because both signals have zero mean and unit variance.",
        ),
        ("Signal fraction", "Correlation", "Mean squared change"),
        [("ᾱ = 0.09", 0.3, 1.4), ("ᾱ = 0.36", 0.6, 0.8), ("ᾱ = 0.81", 0.9, 0.2)],
        (
            "Which setting introduces the largest change while keeping correlation at least 0.5?",
            "The clean and noise vectors are orthogonal. The correlation equals the square root of the signal fraction.",
            "ᾱ = 0.36",
            "The clean contribution is 0.6x₀ and the noise contribution is 0.8ε. The squared change averages (0.6 − 1)² + 0.8² = 0.8. The correlation is 0.6.",
            "A signal fraction of 0.09 introduces more change but drops correlation below the threshold. At 0.81 the correlation is higher and the change is smaller. These balanced values check the algebra without relying on a particular random seed.",
        ),
        (
            "Use the clean vector itself as the noise vector at ᾱ = 0.36. How does the mean squared change differ?",
            "The noisy vector becomes (0.6 + 0.8)x₀ = 1.4x₀. The mean squared change is now 0.4² = 0.16. The two sources are perfectly correlated. This breaks the independence assumption used when designing a diffusion process.",
        ),
        """import math
import torch

clean = torch.tensor([-1.0, -1.0, 1.0, 1.0])
noise = torch.tensor([-1.0, 1.0, -1.0, 1.0])
rows = []
for alpha in (0.09, 0.36, 0.81):
    noisy = math.sqrt(alpha) * clean + math.sqrt(1 - alpha) * noise
    correlation = (noisy * clean).mean()
    change = (noisy - clean).square().mean()
    rows.append((f"ᾱ = {alpha}", correlation.item(), change.item()))""",
    ),
    "reverse-noise": workshop(
        "PyTorch", "Fit a noise predictor and check the reconstructed signal",
        (
            "Train a scalar noise predictor on four balanced pairs of clean values and noise. The input is the noisy observation xₜ. The target is the injected noise ε. Use a linear predictor b xₜ with no intercept.",
            "Fit b by least squares at three noise levels. Then subtract the predicted noise contribution and divide by the signal multiplier √ᾱ to recover an estimate of the clean input. Measure both mean squared errors on these same four examples.",
            "A small error in the noise estimate can become a large error in the recovered signal. The reconstruction multiplies the noise error by √((1 − ᾱ)/ᾱ). Squaring this multiplier gives the ratio of the two errors.",
        ),
        ("Signal fraction", "Noise MSE", "Clean estimate MSE"),
        [("ᾱ = 0.25", 0.25, 0.75), ("ᾱ = 0.5", 0.5, 0.5), ("ᾱ = 0.75", 0.75, 0.25)],
        (
            "Which setting gives the most accurate prediction of the noise but the least accurate estimate of the clean signal?",
            "At ᾱ = 0.25 the squared amplification factor is 0.75/0.25 = 3.",
            "ᾱ = 0.25",
            "At this level the observation contains a strong noise component. The fitted predictor can estimate noise with mean squared error 0.25. Multiplying that error by three gives clean reconstruction error 0.75.",
            "At ᾱ = 0.75 the roles reverse. The clean component is easier to recover. Report errors by noise level and specify whether the metric describes the training target or the resulting reconstruction.",
        ),
        (
            "Use the true injected noise in place of the fitted estimate. What happens to reconstruction error?",
            "Subtracting the true noise leaves exactly √ᾱ x₀, so the reconstructed signal equals the original up to rounding. This is a useful check on a training simulation. At generation time the original noise associated with a particular clean example is unavailable.",
        ),
        """import math
import torch

clean = torch.tensor([-1.0, -1.0, 1.0, 1.0])
noise = torch.tensor([-1.0, 1.0, -1.0, 1.0])
rows = []
for alpha in (0.25, 0.5, 0.75):
    signal, scale = math.sqrt(alpha), math.sqrt(1 - alpha)
    noisy = signal * clean + scale * noise
    slope = torch.linalg.lstsq(noisy[:, None], noise).solution[0]
    estimate = slope * noisy
    recovered = (noisy - scale * estimate) / signal
    noise_mse = (estimate - noise).square().mean()
    clean_mse = (recovered - clean).square().mean()
    rows.append((f"ᾱ = {alpha}", noise_mse.item(), clean_mse.item()))""",
    ),
}
