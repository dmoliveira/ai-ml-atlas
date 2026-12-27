from . import workshop


WORKSHOPS = {
    "mdp": workshop(
        "NumPy", "Compare two-step outcomes with a transition matrix",
        (
            "A rover can be active, at the goal or stopped by a fault. Once it reaches either terminal state it stays there. Starting active, it has two attempts to reach the goal. Compare three drive modes, each used for both attempts.",
            "In careful mode an active rover stays active with probability 0.5 and reaches the goal with probability 0.5. In balanced mode the probabilities of staying active, reaching the goal and stopping are 0.2, 0.7 and 0.1. In fast mode they are 0, 0.75 and 0.25.",
            "Store each transition matrix with current states in rows and next states in columns. Multiply the starting row vector by the matrix twice. The result gives the probabilities of the three states after two attempts.",
        ),
        ("Drive mode", "Goal probability", "Fault probability"),
        [("Careful", 0.75, 0), ("Balanced", 0.84, 0.12), ("Fast", 0.75, 0.25)],
        (
            "Which mode reaches the goal with probability at least 0.8 while keeping the probability of a fault below 0.15?",
            "A second attempt is available only when the rover is still active. For balanced mode that occurs with probability 0.2.",
            "Balanced",
            "The goal probability is 0.7 + 0.2 × 0.7 = 0.84. The fault probability is 0.1 + 0.2 × 0.1 = 0.12. The remaining 0.04 is the chance of still being active.",
            "Fast mode has the highest first-attempt success probability. It always enters a terminal state immediately, so it has no chance to improve on the second attempt. Careful mode gives the rover another try without risking a fault.",
        ),
        (
            "Allow a third attempt. Which mode now has the highest goal probability?",
            "The careful rover misses all three attempts with probability 0.5³ = 0.125, giving success probability 0.875. Balanced mode adds 0.04 × 0.7 to its earlier success probability, reaching 0.868. Fast mode stays at 0.75. A longer deadline changes the preferred action.",
        ),
        """import numpy as np

start = np.array([1, 0, 0])
rows = []
for mode, active in [
    ("Careful", [0.5, 0.5, 0]), ("Balanced", [0.2, 0.7, 0.1]),
    ("Fast", [0, 0.75, 0.25]),
]:
    transition = np.array([active, [0, 1, 0], [0, 0, 1]])
    assert np.allclose(transition.sum(axis=1), 1)
    final = start @ np.linalg.matrix_power(transition, 2)
    rows.append((mode, final[1], final[2]))""",
    ),
    "discounted-return": workshop(
        "SciPy", "Compute all returns with one backward filter",
        (
            "A robot receives rewards −2, 1, 4 and 8 on four consecutive transitions. A learner needs a return for every state visited. Computing the entire remaining sum separately at every time would repeat work.",
            "Start from the final reward and apply Gₜ = rₜ₊₁ + γGₜ₊₁. A first-order filter with numerator [1] and denominator [1, −γ] performs this recurrence on the reversed rewards. Its initial state is zero, matching a terminal future value of zero.",
            "Reverse the output to recover chronological order. Compare the initial return with the return just before the reward of four. Index two in the resulting array corresponds to that third transition.",
        ),
        ("Discount", "Initial return", "Return at index 2"),
        [("γ = 0.5", 0.5, 8), ("γ = 0.75", 4.375, 10), ("γ = 1", 11, 12)],
        (
            "Which is the smallest tested discount that makes this route better than a guaranteed immediate reward of four?",
            "The return at index two is 4 + 8γ. Use it to recover the two earlier returns.",
            "γ = 0.75",
            "The final two returns are eight and ten. The previous one is 1 + 0.75 × 10 = 8.5. The initial return is −2 + 0.75 × 8.5 = 4.375, just above four.",
            "At γ = 0.5 the later payoff carries too little weight to offset the initial cost. At γ = 1 all four rewards enter without discount. The recurrence gives every time step’s return in one pass.",
        ),
        (
            "Append a new terminal reward of four and use γ = 0.75. By how much does the initial return increase?",
            "The additional reward is four transitions farther away than the first. It contributes 4 × 0.75⁴ = 1.265625. The new initial return is 5.640625. Each earlier return gains a different discounted share of the extra reward.",
        ),
        """import numpy as np
from scipy.signal import lfilter

rewards = np.array([-2, 1, 4, 8], dtype=float)
rows = []
for gamma in (0.5, 0.75, 1):
    backward = lfilter([1], [1, -gamma], rewards[::-1])
    returns = backward[::-1]
    rows.append((f"γ = {gamma}", returns[0], returns[2]))""",
    ),
    "bellman": workshop(
        "NumPy", "Find when a longer planning horizon changes the first action",
        (
            "A machine has two working states, idle and ready. In either state you may stop for an immediate payoff of two or three respectively. Alternatively, you can move from idle to ready for zero reward or from ready back to idle for reward two.",
            "Use discount 0.8 and a terminal state with value zero. With zero steps left all values are zero. Each Bellman update computes the best state values with one additional step available.",
            "The transition array has a row for each state and action, with next-state probabilities along its last dimension. Multiplying by the old value vector gives expected continuation values for every action. Add immediate rewards and take the maximum over actions.",
        ),
        ("Planning horizon", "Idle value", "Ready value"),
        [("One step", 2, 3), ("Two steps", 2.4, 3.6), ("Three steps", 2.88, 3.92)],
        (
            "What is the shortest horizon for which continuing is strictly better than stopping in both working states?",
            "Stopping is always worth two in idle and three in ready. Use those as the benchmarks for each row.",
            "Two steps",
            "With one step left, stopping gives two in idle and three in ready. With two steps, moving from idle gives 0.8 × 3 = 2.4. Moving from ready gives 2 + 0.8 × 2 = 3.6. Both decisions change.",
            "A third step gives the planner more opportunities to collect rewards. The calculation uses the previous horizon’s value for every state. Updating one state in place before calculating the others would change this interpretation.",
        ),
        (
            "Reduce the discount to 0.5. If the agent starts idle with three steps left, should it stop immediately?",
            "With two steps left, ready is worth max(3, 2 + 0.5 × 2) = 3. With three steps left, the idle continuation is worth 0.5 × 3 = 1.5. Stopping for two is better. Discounting can change the action even with the same horizon.",
        ),
        """import numpy as np

reward = np.array([[2, 0], [3, 2], [0, 0]])
next_state = np.array([[2, 1], [2, 0], [2, 2]])
transition = np.eye(3)[next_state]
value = np.zeros(3)
rows = []
for name in ("One step", "Two steps", "Three steps"):
    action_values = reward + 0.8 * (transition @ value)
    value = action_values.max(axis=1)
    rows.append((name, value[0], value[1]))""",
    ),
    "td": workshop(
        "NumPy", "Adapt a temporal-difference estimate after a reward change",
        (
            "Four visits to a state produce rewards 4, 4, 0 and 0. Every visit leads to a successor whose value estimate stays fixed at two. The discount is 0.5, so the targets are 5, 5, 1 and 1.",
            "Start the state value at zero. The temporal-difference error is target minus current estimate. Add a fraction α of that difference after every visit. Keep the same experience sequence for all three learning rates.",
            "Record the estimate just before the change and after the two lower rewards. This comparison isolates adaptation speed. It does not estimate how the successor’s value would change if you also trained it.",
        ),
        ("Learning rate", "After visit 2", "After visit 4"),
        [("α = 0.25", 2.1875, 1.668), ("α = 0.5", 3.75, 1.6875), ("α = 1", 5, 1)],
        (
            "Which is the smallest learning rate that gets within 1.5 of the old target after two visits and within one of the new target after four?",
            "The first estimate must reach at least 3.5. The final estimate must lie between zero and two.",
            "α = 0.5",
            "The first two updates give 2.5 and 3.75. After the change the next two estimates are 2.375 and 1.6875. The errors at the two checkpoints are 1.25 and 0.6875, both within the allowed limits.",
            "The smallest learning rate reaches only 2.1875 before the change. The full update reaches each new target immediately, but it would also follow every fluctuation in a noisy reward stream.",
        ),
        (
            "Repeat the experiment with the successor treated as terminal. What are the two checkpoints at α = 0.5?",
            "With no continuation term, the targets are 4, 4, 0 and 0. The estimates become 2, 3, 1.5 and 0.75. The two checkpoints are three and 0.75. This is appropriate only if each transition truly ends the task.",
        ),
        """import numpy as np

rewards = np.array([4, 4, 0, 0])
targets = rewards + 0.5 * 2
rows = []
for rate in (0.25, 0.5, 1):
    value = 0.0
    history = []
    for target in targets:
        value += rate * (target - value)
        history.append(value)
    rows.append((f"α = {rate}", history[1], history[3]))""",
    ),
    "q-learning": workshop(
        "NumPy", "Handle repeated state–action pairs in a replay batch",
        (
            "Three recorded transitions use the same state and action. Their rewards are 2, 8 and 0. Each reaches a state whose largest action value is four. With discount 0.5 the Q-learning targets are 4, 10 and 2.",
            "The starting action value is zero and the learning rate is 0.5. An alternative action at the same state already has value three. Compare applying the updates in order, taking one step toward the mean target and assigning a vector of updates to a repeated index.",
            "Advanced indexing reads a copy of the selected values. Repeated assignment to a single location can lose earlier updates. Compare the resulting value with the advantage of the updated action over the unchanged alternative.",
        ),
        ("Update rule", "Updated Q", "Advantage over alternative"),
        [("Sequential", 4, 1), ("Mean target", 2.6667, -0.3333), ("Repeated assignment", 1, -2)],
        (
            "Which rule reproduces three online updates in the observed order and makes the updated action greedy?",
            "The next step uses the previous result. Work through the targets 4, 10 and 2, taking half the remaining difference each time.",
            "Sequential",
            "The value moves from zero to two, then to six, then to four. It finishes one unit above the alternative. One step toward the mean of the targets gives instead 0.5 × (16/3) ≈ 2.6667.",
            "In the repeated assignment here all three right-hand sides use the initial zero. The observed final write gives one. NumPy does not guarantee a write order for repeated indices. Choose an explicit rule for combining duplicate entries in a batch.",
        ),
        (
            "Reverse the transitions and repeat the sequential update. Do the mean-target and sequential results change in the same way?",
            "The sequential values become one, 5.5 and 4.75. Later observations receive more weight. The mean target remains 16/3, so the single-step result stays at 8/3 regardless of order.",
        ),
        """import numpy as np

rewards = np.array([2, 8, 0])
targets = rewards + 0.5 * np.max([1, 4])
indices = np.zeros(len(targets), dtype=int)
rows = []
for name in ("Sequential", "Mean target", "Repeated assignment"):
    q = np.array([0.0, 3.0])
    if name == "Sequential":
        for target in targets:
            q[0] += 0.5 * (target - q[0])
    elif name == "Mean target":
        q[0] += 0.5 * (targets.mean() - q[0])
    else:
        q[indices] += 0.5 * (targets - q[indices])
    rows.append((name, q[0], q[0] - q[1]))""",
    ),
    "exploration": workshop(
        "SciPy", "Set an exploration rate for a rarely tested action",
        (
            "A controller visits the same state forty times. It has four available actions and one unique greedy choice. A particular alternative has never been tested. You want a good chance of trying it without too many departures from the current policy.",
            "On each independent visit, choose uniformly among all four actions with probability ε. Otherwise take the greedy choice. The target alternative has probability ε/4. The probability of choosing any nongreedy action is 3ε/4.",
            "Use a binomial distribution to calculate the chance of trying the target alternative at least once. Its survival function at zero gives the probability of a count greater than zero. Report the expected total number of nongreedy actions separately.",
        ),
        ("Exploration rate", "Chance of a trial", "Expected nongreedy moves"),
        [("ε = 0.05", 0.3954, 1.5), ("ε = 0.1", 0.6368, 3), ("ε = 0.2", 0.8715, 6)],
        (
            "Which rate gives at least a 55% chance of trying the target action while keeping expected nongreedy moves at four or fewer?",
            "The chance of never trying the target in forty visits is (1 − ε/4)⁴⁰. Subtract that from one.",
            "ε = 0.1",
            "Each visit has a 0.025 chance of selecting the target. Across forty visits the chance of at least one trial is 1 − 0.975⁴⁰ ≈ 0.6368. The expected number of nongreedy choices is 40 × 0.075 = 3.",
            "Doubling the rate increases the chance of a trial but takes the expected number of nongreedy moves to six. An expectation describes an average across repeated runs. Individual runs can exceed the budget.",
        ),
        (
            "Keep ε = 0.1 but allow only twenty visits. Will the chance of a trial still reach 55%?",
            "The chance becomes 1 − 0.975²⁰ ≈ 0.3973. It falls below the target. This calculation assumes the same greedy action and independent choices at each visit. If the policy changes after learning, reassess these probabilities.",
        ),
        """from scipy.stats import binom

visits = 40
rows = []
for epsilon in (0.05, 0.1, 0.2):
    trial = binom.sf(0, visits, epsilon / 4)
    expected = binom.mean(visits, 3 * epsilon / 4)
    rows.append((f"ε = {epsilon}", trial, expected))""",
    ),
}
