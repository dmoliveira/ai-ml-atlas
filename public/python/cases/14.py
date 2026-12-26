# What a guidance slider does to a denoising step
# A diffusion demo labels a slider “guidance”. At twice the default scale the estimated clean value lies beyond both model estimates. Is that an arithmetic bug?
# Estimated clean value
# Make conditioned equal to empty. Before running, explain what remains of the scale term. What if the two numbers differ only slightly?

from math import sqrt

x_t = 1.0
alpha_bar = 0.64
empty = 0.5
conditioned = -0.5

def estimate(scale):
    noise = empty + scale * (conditioned - empty)
    return (x_t - sqrt(1 - alpha_bar) * noise) / sqrt(alpha_bar)

rows = [(f"Scale {s}", estimate(s)) for s in (0, 0.5, 1, 2)]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
