"""Train a convolutional network and measure sensitivity to one pixel of translation."""

# Data: E. Alpaydin and C. Kaynak (1998), Optical Recognition of Handwritten Digits.
# https://doi.org/10.24432/C50P49 (CC BY 4.0), via scikit-learn.
# %% Use the bundled scikit-learn digits to avoid network downloads
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
import torch
from torch import nn

torch.manual_seed(9)
torch.set_num_threads(1)
digits = load_digits()
X = torch.tensor(digits.images[:, None, :, :], dtype=torch.float32) / 16.
y = torch.tensor(digits.target, dtype=torch.long)
tr, te = train_test_split(np.arange(len(y)), test_size=.25, stratify=digits.target, random_state=9)
print("NCHW", tuple(X.shape), "range", (X.min().item(), X.max().item()))
assert X.shape[1:] == (1, 8, 8) and 0 <= X.min() <= X.max() <= 1

# %% Train under identical batch ordering and epoch budgets
def fit(model):
    opt = torch.optim.Adam(model.parameters(), lr=.008)
    batches = torch.Generator().manual_seed(33)
    for epoch in range(16):
        for idx in torch.randperm(len(tr), generator=batches).split(64):
            batch = tr[idx.numpy()]
            opt.zero_grad()
            loss = nn.functional.cross_entropy(model(X[batch]), y[batch])
            loss.backward()
            opt.step()
    return model.eval()

linear = fit(nn.Sequential(nn.Flatten(), nn.Linear(64, 10)))
cnn = fit(nn.Sequential(nn.Conv2d(1, 12, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                        nn.Conv2d(12, 24, 3, padding=1), nn.ReLU(), nn.Flatten(),
                        nn.Linear(24*4*4, 10)))

# %% Stress test a one-pixel shift with zero fill, never wrapping around
original = X[te]
shifted = torch.zeros_like(original)
shifted[:, :, :, 1:] = original[:, :, :, :-1]
with torch.inference_mode():
    for name, model in [("Linear", linear), ("CNN", cnn)]:
        print(name, "parameters", sum(p.numel() for p in model.parameters()))
        for label, inputs in [("plain", original), ("shifted", shifted)]:
            guess = model(inputs).argmax(1)
            correct = (guess == y[te]).float()
            recall = [correct[y[te] == d].mean().item() for d in range(10)]
            print(label, round(correct.mean().item(), 3), "recall per digit", np.round(recall, 2))

# %% Inspect paired examples for the final shifted CNN prediction
mistakes = (guess != y[te]).nonzero().flatten().tolist()
indices = (mistakes + list(range(6)))[:6]
fig, axes = plt.subplots(2, 6, figsize=(9, 3.5), layout="constrained")
for col, i in enumerate(indices):
    for row, (batch, title) in enumerate([(original, f"True {y[te][i].item()}"),
                                          (shifted, f"Pred {guess[i].item()}")]):
        ax = axes[row, col]
        ax.imshow(batch[i, 0], vmin=0, vmax=1, cmap="magma")
        ax.set(xticks=[], yticks=[], title=title)
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/10.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
