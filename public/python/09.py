"""Train linear and nonlinear XOR classifiers, then inspect their probability maps."""

# %% Draw jittered binary inputs
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
torch.manual_seed(7)
corners = torch.tensor([[-1., -1.], [-1., 1.], [1., -1.], [1., 1.]])
ids = torch.randint(4, (800,))
X = corners[ids] + 0.30 * torch.randn(800, 2)
y = ((ids == 1) | (ids == 2)).float().unsqueeze(1)
tr, te = slice(0, 600), slice(600, None)

# %% Optimize logits, then convert to probabilities only for inspection
def train(width, seed):
    torch.manual_seed(seed)
    model = (nn.Sequential(nn.Linear(2, width), nn.Tanh(), nn.Linear(width, 1))
             if width else nn.Linear(2, 1))
    opt = torch.optim.Adam(model.parameters(), lr=.04)
    criterion = nn.BCEWithLogitsLoss()
    for step in range(130):
        opt.zero_grad()
        loss = criterion(model(X[tr]), y[tr])
        loss.backward()
        if step == 0:
            grad = next(model.parameters()).grad
            assert grad is not None and grad.abs().sum() > 0
        opt.step()
    model.eval()
    with torch.inference_mode():
        acc = ((model(X[te]) > 0) == y[te]).float().mean().item()
        print("Width", width, "seed", seed, "accuracy", round(acc, 3),
              "corner probabilities", torch.sigmoid(model(corners)).ravel().numpy().round(2))
    return model

linear = train(0, 0)
models = [train(8, seed) for seed in [1, 2, 3]]

# %% Look beyond the training clouds
u, v = np.meshgrid(np.linspace(-3, 3, 150), np.linspace(-3, 3, 150))
points = torch.tensor(np.c_[u.ravel(), v.ravel()], dtype=torch.float32)
fig, axes = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
for ax, model, title in zip(axes, [linear, models[0]], ["Linear", "8 hidden units"]):
    with torch.inference_mode():
        p = torch.sigmoid(model(points)).numpy().reshape(u.shape)
    ax.contourf(u, v, p, np.linspace(0, 1, 11), cmap="coolwarm", alpha=.65)
    ax.scatter(*X[te].numpy().T, c=y[te].ravel().numpy(), s=12, cmap="coolwarm", edgecolors="white", lw=.5)
    ax.set(title=title, xlabel="Input 1", ylabel="Input 2", aspect="equal")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/09.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
