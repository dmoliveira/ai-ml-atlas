"""Compare rolling one-step forecasts on a synthetic compute cluster."""

# %% Create a demand signal and measure its dominant training frequency
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import periodogram
from sklearn.linear_model import Ridge
import torch
from torch import nn

torch.set_num_threads(1)
torch.manual_seed(31)
t = np.arange(24 * 50)
cut = 24 * 40
y = 30 + .008*t + 9*np.sin(2*np.pi*t/24) + np.random.default_rng(31).normal(0, 1, len(t))
freq, density = periodogram(y[:cut], fs=1, detrend="linear")
print("Hours per dominant cycle", 1/freq[np.argmax(density)])
mu, sd = y[:cut].mean(), y[:cut].std()
z = (y-mu)/sd

# %% Each window predicts the immediately following hour
width = 24
idx = np.arange(width, len(y))
windows = np.array([z[i-width:i] for i in idx])
tr, te = idx < cut, idx >= cut
assert windows[te][0, -1] == z[cut-1] and idx[te][0] == cut
lag = Ridge(alpha=1).fit(windows[tr], z[idx[tr]])

# %% Train a small recurrent model with fixed settings
class Forecast(nn.Module):
    def __init__(self):
        super().__init__()
        self.gru = nn.GRU(1, 16, batch_first=True)
        self.head = nn.Linear(16, 1)

    def forward(self, x):
        _, h = self.gru(x.unsqueeze(-1))
        return self.head(h[-1]).squeeze(1)

x = torch.tensor(windows, dtype=torch.float32)
target = torch.tensor(z[idx], dtype=torch.float32)
net = Forecast()
opt = torch.optim.Adam(net.parameters(), lr=0.01)
for epoch in range(14):
    for batch in torch.randperm(int(tr.sum())).split(128):
        opt.zero_grad()
        loss = nn.functional.mse_loss(net(x[batch]), target[batch])
        loss.backward()
        opt.step()

# %% Simulate a rolling origin with earlier true observations available
net.eval()
with torch.inference_mode():
    predictions = pd.DataFrame({
        "Seasonal": y[idx[te]-24],
        "Ridge": lag.predict(windows[te])*sd+mu,
        "GRU": net(x[torch.from_numpy(te)]).numpy()*sd+mu,
    }, index=idx[te])
actual = pd.Series(y[idx[te]], index=idx[te], name="Actual")
errors = predictions.sub(actual, axis=0).abs()
print("One-hour MAE", errors.mean().round(3).to_dict())
fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), layout="constrained")
pd.concat([actual, predictions], axis=1).iloc[:72].plot(ax=axes[0], ylabel="Load")
errors.rolling(24).mean().plot(ax=axes[1], ylabel="24 h rolling MAE", xlabel="Hour")
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/11.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
