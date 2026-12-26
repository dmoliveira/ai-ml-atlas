from curriculum import L

title = "Reinforcement learning"
summary = "Plan in a grid world and learn a policy from rewards and transitions."
libraries = ["Python", "NumPy", "Matplotlib"]
requires = [2, 4, 9]
reading = [
    ["Spinning Up · Key concepts in RL", "https://spinningup.openai.com/en/latest/spinningup/rl_intro.html"],
    ["Watkins & Dayan · Q-learning", "https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf"],
    ["Gymnasium · Handling time limits", "https://gymnasium.farama.org/tutorials/gymnasium_basics/handling_time_limits/"],
]
project = "Teach a rover to reach a goal"
brief = "Train a tabular Q-learning agent in a small grid with a blocked cell and a costly terminal pit. Compare its greedy policy with random actions across seeds."
milestones = [
    "Write a transition table for three edge cases. Explain the difference between a terminal state and an episode stopped for evaluation.",
    "Plot return during training and evaluate without exploration. Report success and steps for a random baseline too.",
    "Move the pit after training and test again without updating. Compare adaptation strategies and report variation across seeds."
]
lessons = [
    L("mdp", "Define a decision process",
      "A reinforcement learning agent takes an action, receives a reward and observes the next state. The action can change which examples come next. A Markov decision process describes the possible states, allowed actions, transition probabilities, rewards and a discount factor.",
      "A Markov state summarizes all past information relevant to predicting the next transition and reward given an action. A single camera frame may hide velocity. Including recent positions can help. A policy maps the current state to an action or a distribution over actions.",
      "expected immediate reward = Σ probability(outcome) × reward(outcome)",
      "Moving right succeeds with probability 0.8 and earns 5. Otherwise the rover slips and earns −2. The expected immediate reward is 0.8 × 5 − 0.2 × 2 = 3.6.",
      """outcomes = [(0.8, 5), (0.2, -2)]
assert abs(sum(p for p,r in outcomes)-1) < 1e-9
print(sum(p*r for p,r in outcomes))""",
      "Compare this action with a guaranteed reward of 3. Change the slip penalty until the guaranteed action wins. State why future states could reverse the choice.",
      ("Why include velocity when planning how a cart should brake?", "Equal positions can lead to different next states", "A policy must always contain a neural network", "More variables guarantee better learning", "A positional observation alone may be insufficient to predict motion. Include relevant dynamics in the state."),
      [(f"Action A pays {r} with probability 0.75 and zero otherwise. What is its expected immediate reward?", .75*r, f"Multiply {r} by 0.75. The other outcome contributes zero.") for r in (4,6,8,12)]),

    L("discounted-return", "Value a delayed reward",
      "An action may earn nothing now and make a later reward possible. Discounted return adds rewards across time while weighting later outcomes by successive powers of a discount factor. A smaller factor favors immediate outcomes.",
      "The first reward after the action is undiscounted. A discount below one also bounds an infinite return when rewards are bounded. In a finite task, using one can make sense. Time costs and terminal rewards should encode the behavior you actually intend.",
      "Gₜ = rₜ₊₁ + γrₜ₊₂ + γ²rₜ₊₃ + …",
      "For rewards [−1, −1, 10] and γ = 0.5, the return is −1 − 0.5 + 2.5 = 1. At γ = 1 the total is 8. A guaranteed immediate reward of 2 beats the first but not the second.",
      """rewards = [-1, -1, 10]
for gamma in [0, 0.5, 0.9, 1]:
    total = 0
    for r in reversed(rewards):
        total = r + gamma*total
    print(gamma, round(total, 3))""",
      "Find the approximate discount where this delayed route first beats an immediate terminal reward of two. Explain the first exponent in the series.",
      ("With γ = 0, what does return include?", "Only the next reward", "Every future reward equally", "No reward at all", "Only terms beyond the first receive a factor of gamma. The immediate reward remains."),
      [(f"Rewards arrive as [{a}, zero, {b}]. With γ = 0.5, what is return?", a+.25*b, f"The final reward arrives two steps after the first. Add {a} and one quarter of {b}.") for a,b in ((1,8),(-2,4),(0,16),(5,-8))]),

    L("bellman", "Back up values with Bellman’s equation",
      "Dynamic programming turns a long decision problem into shorter ones. For each action add the immediate reward to the discounted value of the next state, then choose the best action. Value iteration repeats this backup until the estimates settle.",
      "With stochastic transitions, average outcomes for each action before maximizing. This example uses deterministic transitions and synchronous updates. True terminal states have zero continuation value. For finite discounted processes with bounded rewards, repeated optimal backups converge.",
      "V_new(s) = maxₐ E[r + γ V_old(s′) | s, a]",
      "At state A, stopping pays 2. Walking to B pays −1 and B is valued at 5. With discount 0.9, walking has value −1 + 4.5 = 3.5. Pick it over stopping.",
      """actions = {'A': [(2,'end'), (-1,'B')], 'B': [(5,'end')]}
V = {'A': 0, 'B': 0, 'end': 0}
for _ in range(3):
    nxt = {s: max(r+0.9*V[t] for r,t in opts) for s,opts in actions.items()}
    V.update(nxt)
    print(V)""",
      "Add a third state between A and B. Count how many synchronous updates are needed for B’s terminal reward to affect A.",
      ("Why maximize after taking each action’s expected value?", "The agent chooses an action before seeing its random outcome", "The agent can choose the random result", "Terminal values are always positive", "Choosing after the outcome would assume information the decision maker does not have."),
      [(f"Stopping pays {a}. Moving pays {r} now and leads to value {v}. With γ = 0.5, what is the optimal backed-up value?", max(a,r+.5*v), f"Compare {a} for stopping with {r} + 0.5 × {v} = {r+.5*v:g}.") for a,r,v in ((3,0,8),(5,1,4),(0,-1,6),(1,-1,2))]),

    L("td", "Learn from a single transition",
      "Temporal difference learning updates a prediction after observing one transition. Instead of waiting to see the entire return, it uses the current estimate of what follows. The difference between that target and the old value is a learning signal.",
      "Bootstrapping reduces the wait and may lower variance, but early estimates can be biased. For a true terminal state, omit the continuation. When a continuing task is stopped only by an external time limit, the underlying value may still be nonzero.",
      "δ = r + γV(s′) − V(s)     •     V(s) ← V(s) + αδ",
      "Current value 4, next value 6, reward 1 and γ = 0.5 give target 4 and error 0. If the transition were terminal the target would be 1. At α = 0.2, the updated value would then be 3.4.",
      """v, next_v, reward = 4., 6., 1.
for terminal in [False, True]:
    target = reward + (0 if terminal else 0.5*next_v)
    delta = target - v
    print(terminal, "delta", delta, "new value", v+0.2*delta)""",
      "Try step sizes zero, one and a value between them. Describe which update trusts the target most and why the observed transition might be noisy.",
      ("What makes this update bootstrap?", "It uses another value estimate in its target", "It samples with replacement from a dataset", "It always waits for the final return", "Here the term refers to using an estimate to update an estimate, distinct from resampling rows for a forest."),
      [(f"Current value {v}, reward {r}, next value {n}, γ = 0.5. What is the nonterminal TD error?", r+.5*n-v, f"The target is {r+.5*n:g}. Subtract the old estimate of {v}.") for v,r,n in ((3,1,6),(4,0,2),(1,2,8),(6,3,6))]),

    L("q-learning", "Update an action value",
      "An action value estimates return after choosing a particular action in a state. Q learning targets the best estimated next action even if the behavior policy explores a different one. This difference makes it an off-policy method.",
      "The update only changes the selected state and action entry. Repeated visits are essential. Convergence guarantees for ideal tabular settings assume conditions including sufficient exploration and appropriate step sizes. They do not automatically transfer to neural function approximation.",
      "Q(s,a) ← Q(s,a) + α [r + γ maxᵦ Q(s′,b) − Q(s,a)]",
      "An entry starts at 2. The next row contains [3, 5, 1]. With reward 1 and γ = 0.8 the target is 5. A learning rate of 0.5 moves halfway from 2 to 5, giving 3.5.",
      """Q = [[2., 0.], [3., 5., 1.]]
action, reward = 0, 1
target = reward + 0.8*max(Q[1])
Q[0][action] += 0.5*(target-Q[0][action])
print(Q)""",
      "Replace the maximum with the value of a sampled action to make a SARSA-style target. Compare the updates when the policy explores the worst action.",
      ("Which next action does a standard nonterminal Q-learning target use?", "One with maximal estimated Q", "Always the action actually sampled next", "A uniformly chosen action regardless of Q", "The target is greedy even when data comes from an exploratory behavior policy."),
      [(f"Old Q = {old}. The complete target is {goal} and α = 0.25. What is the updated Q?", old+.25*(goal-old), f"Move one quarter of the way from {old} toward {goal}.") for old,goal in ((2,6),(0,10),(4,0),(-2,4))]),

    L("exploration", "Explore, then evaluate a policy",
      "A greedy policy can get stuck repeating the first action that looked good. Epsilon greedy sometimes picks a uniformly random action to gather evidence. That random draw may select the current best action too.",
      "Separate the training behavior from the evaluation policy. If deployment will be greedy, evaluate with exploration switched off. Report return, failure rate and variation over independent seeds. Long episodes can obscure poor outcomes if timeouts are silently discarded.",
      "P(unique greedy action) = 1 − ε + ε / number of actions",
      "With four legal actions and ε = 0.2, deliberate exploitation chooses the best with probability 0.8. Random selection adds 0.05. The combined probability is 0.85.",
      """from random import Random
rng = Random(12)
best, eps, n = 2, 0.2, 4
choices = [rng.randrange(n) if rng.random() < eps else best
           for _ in range(10000)]
print("Empirical:", choices.count(best)/len(choices))
print("Theory:", 1-eps+eps/n)""",
      "Modify exploration to choose only non-greedy actions. Derive the new probability and compare counts over several seeds.",
      ("Why report evaluation across multiple training seeds?", "Different exploration histories can lead to different policies", "It guarantees convergence", "It removes the need for a baseline", "One successful trajectory can be lucky. Repeated training exposes sensitivity to initial conditions and sampled experience."),
      [(f"With ε = 0.2 and {n} actions including one uniquely greedy action, what is the probability of selecting it?", .8+.2/n, f"Add the exploitation probability 0.8 to the exploration contribution 0.2/{n}.") for n in (2,4,5,10)])
]
