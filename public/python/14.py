"""A two-dimensional denoising diffusion experiment on CPU."""

# %% Sample an annulus and define a short noise schedule
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn

torch.manual_seed(7)
torch.set_num_threads(1)
def ring(n):
    angle = torch.rand(n) * 2 * torch.pi
    radius = 1.4 + .045 * torch.randn(n)
    return radius[:, None] * torch.stack([angle.cos(), angle.sin()], 1)

steps = 64
beta = torch.linspace(.001, .14, steps)
alpha = 1-beta
abar = alpha.cumprod(0)
train, held = ring(6000), ring(1024)
def corrupt(x, t, noise):
    retained = abar[t, None]
    return retained.sqrt()*x + (1-retained).sqrt()*noise

# %% Predict injected noise, conditioning on the integer timestep
time_embed = nn.Embedding(steps, 12)
network = nn.Sequential(nn.Linear(14, 96), nn.SiLU(), nn.Linear(96, 96),
                        nn.SiLU(), nn.Linear(96, 2))
optimizer = torch.optim.Adam([*network.parameters(), *time_embed.parameters()], lr=.003)
def predict(x, t):
    return network(torch.cat([x, time_embed(t)], 1))

for iteration in range(1600):
    batch = train[torch.randint(len(train), (256,))]
    t = torch.randint(steps, (len(batch),))
    noise = torch.randn_like(batch)
    output = predict(corrupt(batch, t, noise), t)
    loss = nn.functional.mse_loss(output, noise)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if iteration % 400 == 0:
        print(iteration, "noise MSE", round(loss.item(), 4))

# %% Sample using the DDPM reverse mean and posterior variance
@torch.inference_mode()
def sample(x):
    for i in reversed(range(steps)):
        t = torch.full((len(x),), i, dtype=torch.long)
        mean = (x - beta[i]/(1-abar[i]).sqrt()*predict(x,t))/alpha[i].sqrt()
        if i:
            variance = beta[i]*(1-abar[i-1])/(1-abar[i])
            x = mean + variance.sqrt()*torch.randn_like(x)
        else:
            x = mean
    return x

with torch.inference_mode():
    t = torch.randint(steps, (len(held),))
    noise = torch.randn_like(held)
    err = nn.functional.mse_loss(predict(corrupt(held,t,noise),t), noise)
    print("Held-out noise MSE", round(err.item(), 4), "zero baseline", round(noise.square().mean().item(), 4))
    gaussian = torch.randn_like(held)
    generated = sample(gaussian)
assert generated.isfinite().all()

# %% Inspect radius fidelity, angular coverage and intermediate corruption
fig, axes = plt.subplots(2, 3, figsize=(9, 6), layout="constrained")
def panel(ax, x, title):
    ax.scatter(*x.numpy().T, s=3, alpha=.55, color="#217b94")
    ax.set(title=title, xlim=(-3.5,3.5), ylim=(-3.5,3.5), aspect="equal", xticks=[], yticks=[])

for ax, i in zip(axes[0], [1, 16, 63]):
    panel(ax, corrupt(held, torch.full((len(held),), i), noise), f"Forward step {i+1}")
for ax, (name, x) in zip(axes[1], [("Real", held), ("Gaussian", gaussian), ("Generated", generated)]):
    radii = torch.linalg.vector_norm(x, dim=1)
    hist = np.histogram(torch.atan2(x[:, 1], x[:, 0]).numpy(), bins=24, range=(-np.pi, np.pi))[0]
    print(name, "radius MAE", round((radii-1.4).abs().mean().item(), 4),
          "occupied sectors", int((hist>0).sum()), "of 24", "minimum count", hist.min())
    panel(ax, x, name)
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/14.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
