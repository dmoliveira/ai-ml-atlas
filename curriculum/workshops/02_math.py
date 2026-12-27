from . import workshop


WORKSHOPS = {
    "dot-product": workshop(
        "NumPy", "Check a dot product before integer arithmetic wraps",
        (
            "A camera stores pixel intensities as unsigned eight-bit integers. You want to measure the similarity of two short patches by taking their dot product. The result is unexpectedly small. The input values fit in eight bits, but their products and sum may need more space.",
            "Use patches [200, 150, 100] and [2, 3, 4]. The mathematical dot product is 400 + 450 + 400. NumPy arrays have a fixed data type. Changing that type before the operation can change the result.",
            "Compare two integer widths with a floating-point calculation. The second measurement is the absolute difference from the hand calculation. The program converts to a Python integer only after computing the dot product, so that conversion cannot undo an earlier overflow.",
        ),
        ("Input type", "Dot product", "Absolute error"),
        [("uint8", 226, 1024), ("uint16", 1250, 0), ("float64", 1250, 0)],
        (
            "Which is the smallest listed input type that gives the correct dot product for these two patches?",
            "An unsigned eight-bit integer holds values from 0 to 255. The result wraps modulo 256.",
            "uint16",
            "The exact answer is 1,250. Dividing by 256 leaves remainder 226, so the eight-bit result is smaller by 1,024. An unsigned 16-bit integer can hold values through 65,535, covering this particular sum.",
            "The floating-point calculation also gives 1,250. A wider type is useful only if the calculation actually uses it. Cast both inputs before taking the dot product, or use an accumulation routine with a sufficiently wide output type.",
        ),
        (
            "Consider two patches with 100 entries each, all 255. What is the maximum dot product? Would the 16-bit choice still work?",
            "The product is 100 × 255² = 6,502,500. A 16-bit accumulator would wrap again. A 32-bit unsigned accumulator can hold this bound. Compute such a bound from the number of coordinates and the permitted values before choosing a storage type.",
        ),
        """import numpy as np

a = np.array([200, 150, 100], dtype=np.uint8)
b = np.array([2, 3, 4], dtype=np.uint8)
reference = sum(int(x)*int(y) for x, y in zip(a, b))
rows = []
for dtype in (np.uint8, np.uint16, np.float64):
    score = int(a.astype(dtype) @ b.astype(dtype))
    rows.append((dtype.__name__, score, abs(reference - score)))""",
    ),
    "matrix-maps": workshop(
        "NumPy", "Recover coordinates from a change of basis",
        (
            "A robot describes motion using two reference directions. Its global displacement is (5, 2). A program tries to recover local coordinates by multiplying by the transpose of the basis matrix. That procedure works for orthonormal bases. What happens when the two directions are tilted toward one another?",
            "Take the basis vectors (1, 0) and (1, 1) as the columns of B. Local coordinates c must satisfy Bc = (5, 2). The second coordinate is two because only the second basis vector has a vertical component. The first coordinate must account for the remaining horizontal distance.",
            "Compare multiplication by the transpose, an explicit inverse and a direct linear solve. Measure the squared residual after reconstructing the global displacement. The second column reports the recovered first coordinate.",
        ),
        ("Method", "Squared residual", "First coordinate"),
        [("Transpose", 74, 5), ("Inverse", 0, 3), ("Solve", 0, 3)],
        (
            "Which method solves the linear system directly without explicitly constructing an inverse?",
            "Check the call that accepts both the basis matrix and the displacement as arguments.",
            "Solve",
            "The transpose gives coordinates (5, 7). The reconstructed displacement is (12, 7), so the squared residual is 7² + 5² = 74. The direct solve gives (3, 2), reconstructing (5, 2) exactly.",
            "The inverse also recovers the coordinates here. Solving the system directly avoids constructing a separate matrix for all possible right-hand sides. The transpose is the inverse only when the columns form an orthonormal basis.",
        ),
        (
            "Replace the second direction by (2, 0). Which methods fail, and why is the requested displacement now impossible?",
            "Both columns are horizontal, so every linear combination has vertical displacement zero. The matrix is singular. A direct solve and the inverse raise a linear algebra error. A least-squares fit can approximate the target with (5, 0), leaving a vertical residual of two.",
        ),
        """import numpy as np

basis = np.array([[1., 1.], [0., 1.]])
motion = np.array([5., 2.])
coordinates = {
    "Transpose": basis.T @ motion,
    "Inverse": np.linalg.inv(basis) @ motion,
    "Solve": np.linalg.solve(basis, motion),
}
rows = []
for name, c in coordinates.items():
    residual = basis @ c - motion
    rows.append((name, residual @ residual, c[0]))""",
    ),
    "conditional-probability": workshop(
        "SciPy", "Update a fault probability after two inspections",
        (
            "The lab receives a box of ten parts. Before inspecting it, the team assigns equal probability to two possible batches. The first has one faulty part and the second has four. An inspector draws two parts without replacement. How much does the result change the probability that this is the second batch?",
            "Use the hypergeometric distribution. Its probability mass function counts ways to draw a given number of faults from a finite box. For k faults, the likelihood of each batch is the chance of seeing that k under its composition.",
            "With equal priors, the posterior probability of the four-fault batch is its likelihood divided by the sum of the two likelihoods. Compare the evidence for zero, one and two observed faults.",
        ),
        ("Observed faults", "Chance of this outcome", "P(four-fault batch)"),
        [("0 faults", 0.5667, 0.2941), ("1 fault", 0.3667, 0.7273), ("2 faults", 0.0667, 1)],
        (
            "Which observation makes the four-fault batch more likely than the one-fault batch while leaving both explanations possible?",
            "A batch with one faulty part cannot produce two faults in two draws without replacement.",
            "1 fault",
            "There are 45 unordered pairs of parts. The one-fault batch has nine pairs containing exactly one fault. The four-fault batch has 4 × 6 = 24. With equal priors, the posterior for the second batch is 24/(9 + 24) = 8/11 ≈ 0.7273.",
            "Two observed faults rule out the first batch entirely. Zero observed faults favors it, because there are 36 all-good pairs in the first batch and 15 in the second.",
        ),
        (
            "Change the prior chance of the four-fault batch from one half to one fifth. Find the new posterior after observing one fault.",
            "The weighted likelihoods are 0.8 × 9/45 and 0.2 × 24/45. The four-fault posterior becomes 4.8/(7.2 + 4.8) = 0.4. The same observation now leaves the one-fault explanation more likely.",
        ),
        """from scipy.stats import hypergeom

rows = []
for k in range(3):
    # M is the population size, n the number of faults, N the sample size.
    low = hypergeom.pmf(k, M=10, n=1, N=2)
    high = hypergeom.pmf(k, M=10, n=4, N=2)
    prior = 0.5
    evidence = (1-prior)*low + prior*high
    posterior = prior*high / evidence
    rows.append((f"{k} fault" + ("" if k == 1 else "s"), evidence, posterior))""",
    ),
    "spread": workshop(
        "NumPy", "Choose the variance denominator for a small sample",
        (
            "A technician observes the temperatures 10, 12, 14 and 16 degrees. One report gives a variance of five and a second gives 6.667. Both use the same four readings and the same mean. Look at the denominator before calling either result an error.",
            "The mean is 13. The squared deviations are 9, 1, 1 and 9, with sum 20. NumPy’s ddof argument subtracts a specified number from the sample size before division. The standard deviation is the square root of the resulting variance.",
            "Compare the population calculation with a sample-based estimate and a third setting used here to expose the effect of the denominator. The task is to estimate the variance of a larger population using four independent draws from it.",
        ),
        ("ddof", "Variance", "Standard deviation"),
        [("0", 5, 2.2361), ("1", 6.6667, 2.582), ("2", 10, 3.1623)],
        (
            "Which setting gives an unbiased estimate of population variance when the population mean is unknown and estimated from these draws?",
            "Once you subtract the sample mean, the deviations must sum to zero. Only three deviations can vary independently.",
            "1",
            "The sample variance divides 20 by 4 − 1, giving 6.667. For independent identically distributed observations with finite variance, the expected sum of squared deviations from the fitted mean is (n − 1) times the population variance.",
            "Dividing by four describes these four values as a complete population. Dividing by two would inflate the estimate here. The unbiasedness statement applies to variance. Taking the square root does not generally preserve it.",
        ),
        (
            "The true population mean is known independently to be 12. Estimate the population variance using that value instead of fitting a mean from the four measurements.",
            "The deviations are −2, 0, 2 and 4. Their squares sum to 24. Divide by four to obtain six. With the true mean known, each squared deviation already has expectation equal to the population variance.",
        ),
        """import numpy as np

values = np.array([10., 12., 14., 16.])
rows = []
for ddof in (0, 1, 2):
    variance = values.var(ddof=ddof)
    deviation = values.std(ddof=ddof)
    rows.append((str(ddof), variance, deviation))""",
    ),
    "derivatives": workshop(
        "SciPy", "Find the missing factor in a gradient",
        (
            "A model predicts ax + b. Its loss on one observation is half the squared residual. A developer computes the derivative for the slope and copies it to the intercept. Use a numerical check to distinguish an incorrect derivative from a harmless change of notation.",
            "Use x = 3, target y = 1 and parameters (a, b) = (1, 2). The prediction is five, so the residual is four. The local derivatives of the prediction are three with respect to a and one with respect to b.",
            "SciPy’s check_grad compares a proposed gradient with a finite-difference approximation. A tiny discrepancy is normal. Compare the norm of the discrepancy with the length of each proposed gradient.",
        ),
        ("Candidate", "Discrepancy norm", "Gradient length"),
        [("Copy slope", 8, 16.9706), ("Chain rule", 0, 12.6491), ("No half factor", 12.6491, 25.2982)],
        (
            "Which gradient matches the stated loss to four decimal places?",
            "Multiply the residual of four by the derivative of the prediction with respect to each parameter.",
            "Chain rule",
            "The correct gradient is (12, 4). Its length is √160 ≈ 12.6491. The copied version uses (12, 12), so its second coordinate is eight units too large.",
            "Dropping the half factor from the loss would double the gradient to (24, 8). That is the derivative of a different objective. A finite-difference check is useful because it compares the proposed gradient with the actual loss function being optimized.",
        ),
        (
            "Set x to one and repeat the check. Why might the copied derivative now pass?",
            "Both prediction derivatives become one, so the two correct loss derivatives are equal. A test at this single input cannot detect the copying error. Repeat the check on examples with different nonzero inputs and with nonzero residuals.",
        ),
        """import numpy as np
from scipy.optimize import check_grad

x, y = 3., 1.
point = np.array([1., 2.])

def residual(p):
    return p[0]*x + p[1] - y

def loss(p):
    return residual(p)**2 / 2

def gradient(p):
    return residual(p) * np.array([x, 1.])

candidates = {
    "Copy slope": lambda p: residual(p) * np.array([x, x]),
    "Chain rule": gradient,
    "No half factor": lambda p: 2 * gradient(p),
}
rows = []
for name, candidate in candidates.items():
    error = check_grad(loss, candidate, point)
    rows.append((name, error, np.linalg.norm(candidate(point))))""",
    ),
    "gradient-descent": workshop(
        "NumPy", "Scale the update to the curvature",
        (
            "A quadratic loss has a narrow direction and a wide one. With the same learning rate on both axes, one coordinate barely moves. You can change the scale of the update separately for each direction using information about the curvature.",
            "Use L(x, y) = (x² + 16y²)/2, so its gradient is (x, 16y). Start at (1, 1). Compare ordinary gradient descent with a diagonal update that divides each gradient component by its curvature before taking a step.",
            "Run four steps for each rule. Start with a learning rate of 0.1 for plain descent and the normalized update. Then increase the normalized rate to 0.5. Measure the final loss and the magnitude of the remaining x coordinate.",
        ),
        ("Update", "Loss after 4 steps", "Absolute x"),
        [("Plain", 0.3496, 0.6561), ("Normalize", 3.659, 0.6561), ("Larger step", 0.0332, 0.0625)],
        (
            "Which update leaves the smallest magnitude of x after four steps?",
            "The two runs at rate 0.1 multiply x by 0.9 at every step. The third uses a step of one half along both directions.",
            "Larger step",
            "The first two rules leave x = 0.9⁴ = 0.6561. The larger step multiplies both coordinates by one half each time, giving x = y = 0.5⁴ = 0.0625. The final loss is 17 × 0.0625²/2 ≈ 0.0332.",
            "At rate 0.1, normalizing by the curvature makes y decay more slowly than the plain update. The advantage is that the same rate can now be increased for both coordinates. For the plain rule, a rate of 0.5 would multiply y by −7 at each step.",
        ),
        (
            "Set the curvature-normalized learning rate to one. What happens after the first step? Would this always work for a neural network?",
            "The normalized gradient is exactly (x, y), so the update reaches (0, 0) in one step. This works because the curvature is diagonal and constant. In a network the curvature changes with the parameters, and a diagonal approximation can miss interactions between coordinates.",
        ),
        """import numpy as np

curvature = np.array([1., 16.])
settings = [
    ("Plain", 0.1, np.ones(2)),
    ("Normalize", 0.1, curvature),
    ("Larger step", 0.5, curvature),
]
rows = []
for label, rate, divisor in settings:
    point = np.ones(2)
    for _ in range(4):
        grad = curvature * point
        point -= rate * grad / divisor
    loss = (point @ (curvature * point)) / 2
    rows.append((label, loss, abs(point[0])))""",
    ),
}
