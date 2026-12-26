"""Q-learning in a deterministic grid with separate behavior and evaluation policies."""

# %% Define a small environment
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

size = 5
start, goal, pit = (0, 0), (4, 4), (3, 3)
walls = {(1, 1), (2, 1), (1, 3)}
moves = [(0, 1), (1, 0), (0, -1), (-1, 0)]

def step(state, action):
    dx, dy = moves[action]
    nxt = (state[0]+dx, state[1]+dy)
    if nxt in walls or min(nxt) < 0 or max(nxt) >= size:
        nxt = state
    reward = 10 if nxt == goal else -10 if nxt == pit else -0.1
    return nxt, reward, nxt in (goal, pit)

assert step(start, 3)[0] == start
assert step((1, 0), 0)[0] == (1, 0)
assert step((3, 2), 0) == (pit, -10, True)

# %% Run one episode
# On a true terminal step the target contains no future value.
# A 60-step cutoff truncates the rollout without changing the underlying dynamics.
def episode(Q, rng, epsilon, learn):
    pos, total, path = start, 0., [start]
    for tick in range(60):
        action = rng.integers(4) if rng.random() < epsilon else Q[pos].argmax()
        nxt, reward, done = step(pos, action)
        if learn:
            target = reward + (0 if done else .95*Q[nxt].max())
            Q[pos][action] += .25*(target-Q[pos][action])
        path.append(nxt)
        total += reward
        pos = nxt
        if done:
            break
    return total, int(pos == goal), len(path)-1, path

# %% Compare against a random policy including failed episodes
fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
for seed in [7, 17, 27]:
    Q = np.zeros((size, size, 4))
    rng = np.random.default_rng(seed)
    history = [episode(Q, rng, max(.06, .9*.99**i), True)[0] for i in range(500)]
    axes[0].plot(np.arange(20, 501), np.convolve(history, np.ones(20)/20, mode="valid"), label=str(seed))
    for name, epsilon in [("Random", 1.), ("Greedy", 0.)]:
        reports = [episode(Q, rng, epsilon, False)[:3] for _ in range(100)]
        print(seed, name, "return, success, steps", np.mean(reports, axis=0).round(3))
route = episode(Q, rng, 0, False)[3]
axes[0].set(xlabel="Episode", ylabel="20-episode mean reward", title="Learning across seeds")
axes[0].legend(title="Seed")
ax = axes[1]
ax.scatter(*zip(*walls), marker="s", s=900, color="#52647d")
ax.scatter(*pit, marker="X", s=200, color="red")
ax.plot(*zip(*route), "o-", color="#188077")
ax.scatter(*goal, marker="*", color="orange", s=300)
ax.set(aspect="equal", title="Last greedy route", xticks=range(size), yticks=range(size),
       xlim=(-.5, 4.5), ylim=(-.5, 4.5))
ax.grid(alpha=.25)
Path("runs").mkdir(exist_ok=True)
fig.savefig("runs/15.png", dpi=120)
if plt.get_backend().lower() != "agg":
    plt.show()
