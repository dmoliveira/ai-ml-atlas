from math import log, sqrt

from . import checkpoint, investigation, trace


STUDIES = {
    "mdp": investigation(
        "Choose a route using the value of the next state",
        (
            "A delivery robot can unload at its current station or move toward a larger delivery. Moving pays a small reward now and leads to one of two locations. The local reward favors unloading, but the next location affects what the robot can earn.",
            "A Markov decision process specifies a distribution of next states and rewards for each state–action pair. Once the current state and action are known, the transition rule needs no extra history. A policy supplies the action to take in each state.",
            "Use discount 0.8. At the junction choose either unload or move. Unloading ends the episode. After a move, the next action is fixed and ends the trip. Its reward is the value shown for the next state.",
        ),
        ("Action", "Next state", "Probability", "Immediate reward", "Next value"),
        [("Unload", "Terminal", 1, 4, 0), ("Move", "Dock", 0.75, 1, 8),
         ("Move", "Blocked", 0.25, -2, 0)],
        [
            checkpoint(
                "Calculate the immediate reward of moving",
                "The robot receives one unit when moving reaches the dock. A blocked passage costs two units. Compute the expectation over both outcomes without the later reward.",
                "What is the expected immediate reward for moving?",
                0.25,
                "Weight one by 0.75 and −2 by 0.25.",
                "The expected reward is 0.75 × 1 + 0.25 × (−2) = 0.25. Unloading immediately gives four, so a rule that considers only the next reward chooses unload.",
                "The two move outcomes share one action. The agent selects that action before learning which outcome occurs. It cannot pick the dock branch directly.",
            ),
            checkpoint(
                "Include the next state’s value",
                "At the dock the following action yields eight. At the blocked state it yields zero. Discount those values once because they arrive one step after the immediate rewards.",
                "What is the expected discounted return for moving?",
                5.05,
                "The dock branch is worth 1 + 0.8 × 8. The blocked branch is worth −2.",
                "The branch returns are 7.4 and −2. Their weighted average is 0.75 × 7.4 − 0.25 × 2 = 5.05. Moving now has a larger expected return than unloading.",
                "Another way to compute the same value is 0.25 + 0.8 × 6, where six is the expected next-state value. Both methods use the same transition probabilities.",
            ),
            checkpoint(
                "Find the success rate that changes the choice",
                "Let p be the probability of reaching the dock. The blockage probability is 1 − p. Keep the two branch returns fixed and compare their weighted average with the guaranteed return of four.",
                "At what dock probability do the two actions tie?",
                6 / 9.4,
                "Set 7.4p − 2(1 − p) equal to four.",
                "The equation becomes 9.4p − 2 = 4. The tie occurs at p = 6/9.4 ≈ 0.638. Moving wins above this probability, while unloading wins below it.",
                "The transition model determines the decision. Estimate the success rate under the operating conditions in which the robot will be used. A change in the route can alter the best action without changing the rewards.",
            ),
        ],
        (
            "Check the state description",
            "Moving reaches the dock with probability 0.9 during the day and 0.4 at night. The robot knows the time of day. Which action should it take in each case?",
            "Daytime moving has expected return 9.4 × 0.9 − 2 = 6.46. At night the same expression gives 1.76. Unloading stays at four.",
            "Choose move during the day and unload at night. Include the time category in the state so the transition probabilities can depend on this observation. A single average probability would conceal the policy difference.",
        ),
        """gamma = 0.8
move = [(0.75, 1, 8), (0.25, -2, 0)]
unload = 4
immediate = sum(p*r for p, r, _ in move)
returns = [r + gamma*v for _, r, v in move]
expected = sum(p*g for (p, _, _), g in zip(move, returns))
success, blocked = returns
tie = (unload - blocked) / (success - blocked)
answers = immediate, expected, tie""",
        trace(
            "3.6",
            "With success reward five the expected value is 4 + 0.2r for slip reward r. It ties the guaranteed three at r = −5. At −6 the expectation is 2.8, so the guaranteed action wins. A valuable future state reached after success could raise the total return again.",
            (1, "The two outcomes pair a probability with an immediate reward. The action succeeds with probability 0.8 and slips with probability 0.2."),
            (2, "The assertion checks that the probabilities sum to one within a small tolerance. These two outcomes exhaust the action’s possible results."),
            (3, "The weighted rewards are four and −0.4. Their sum is 3.6, the expectation over repeated decisions under the stated transition rule."),
        ),
    ),
    "discounted-return": investigation(
        "Compare two routes with the same mean return",
        (
            "A rover can deliver a package by taking a steady route or a risky shortcut. The shortcut’s reward arrives one step later. The dispatcher wants to know both the expected discounted return and the chance of falling short.",
            "Discount each trajectory before averaging over outcomes. The first reward has multiplier one, the next has multiplier γ and the third has multiplier γ². This gives a random return whenever the outcome is uncertain.",
            "Use γ = 0.5. Each route ends after two transitions. The steady route always pays two immediately and four on the second step. The shortcut pays zero immediately and has the two possible final rewards shown below.",
        ),
        ("Route", "Probability", "First reward", "Second reward"),
        [("Steady", 1, 2, 4), ("Shortcut success", 0.5, 0, 16),
         ("Shortcut failure", 0.5, 0, 0)],
        [
            checkpoint(
                "Compute the successful shortcut return",
                "The shortcut’s payoff comes entirely on the second transition. Apply a single factor of the discount to that reward. The unsuccessful trajectory has return zero.",
                "What is the discounted return of a successful shortcut?",
                8,
                "The first reward is zero. Add 0.5 times 16.",
                "The return is 0 + 0.5 × 16 = 8. The steady route gives 2 + 0.5 × 4 = 4.",
                "For the shortcut the expected return is 0.5 × 8 + 0.5 × 0 = 4. Both policies tie under the expected discounted return objective.",
            ),
            checkpoint(
                "Compute the variability of the shortcut",
                "The shortcut returns either zero or eight. Subtract the mean return of four from each outcome and average the squared deviations with their probabilities.",
                "What is the variance of the shortcut’s discounted return?",
                16,
                "Both outcomes are four units from the mean.",
                "The variance is 0.5 × (8 − 4)² + 0.5 × (0 − 4)² = 16. The steady return has variance zero.",
                "The shortcut has a 50% chance of returning less than three. The steady route always exceeds three. A constraint on shortfall probability can distinguish policies with equal means.",
            ),
            checkpoint(
                "Change the discount and compare the means",
                "Now use γ = 0.75 for both routes. The steady route’s first reward still counts in full. The shortcut’s expected second reward remains eight before discounting.",
                "By how many units does the shortcut’s expected return exceed the steady return at γ = 0.75?",
                1,
                "Compare 0.75 × 8 with 2 + 0.75 × 4.",
                "The expected shortcut return is six. The steady return is five, so the advantage is one. The shortcut is now preferred by an agent maximizing the expected discounted sum.",
                "Changing γ changes how strongly later payoffs count. It does not change the probability of failure, which remains one half. A risk-sensitive policy may still choose the steady route.",
            ),
        ],
        (
            "Derive the discount at which the preference changes",
            "Write both expected returns as functions of γ. Which action maximizes expected return when γ is zero? What about γ = 1?",
            "The steady value is 2 + 4γ and the shortcut value is 8γ. Their difference is 4γ − 2. The tie occurs at γ = 0.5.",
            "At zero the steady route wins two to zero. At one the shortcut wins eight to six. The relevant decision depends on the objective. A fixed delivery deadline and a penalty for failure could require a different reward design.",
        ),
        """steady = [2, 4]
shortcuts = [(0.5, [0, 16]), (0.5, [0, 0])]

def discounted(rewards, gamma):
    return sum(gamma**i * r for i, r in enumerate(rewards))

def expected(gamma):
    return sum(p*discounted(r, gamma) for p, r in shortcuts)

gamma = 0.5
mean = expected(gamma)
variance = sum(p*(discounted(r, gamma)-mean)**2 for p, r in shortcuts)
advantage = expected(0.75) - discounted(steady, 0.75)
answers = discounted(shortcuts[0][1], gamma), variance, advantage""",
        trace(
            "0 -1\n0.5 1.0\n0.9 6.2\n1 8",
            "The return is −1 − γ + 10γ². Equating it with two gives 10γ² − γ − 3 = 0, whose positive root is 0.6. The route wins above 0.6. The first reward has exponent zero because it arrives on the next transition.",
            (2, "The three rewards are listed in the order they arrive. The loop evaluates four ways of discounting the same trip."),
            (5, "The backward recurrence starts with no future value. At γ = 0.5 it first computes ten, then four, then one. Each earlier reward is added to the discounted remainder."),
            (6, "The printed values are the returns from the start of the trip. With γ = 1 all three rewards count in full. With γ = 0 only the first remains."),
        ),
    ),
    "bellman": investigation(
        "Solve a repeated decision with a chance of failure",
        (
            "A repair robot can accept a guaranteed payment or try a repair. A successful repair ends the job with a larger payment. A failed repair costs one unit and returns the robot to the same decision. How much is the opportunity to try again worth?",
            "The Bellman optimality equation compares the immediate reward plus the discounted value of the next state for every available action. A return to the current state creates an equation involving its own unknown value.",
            "Use γ = 0.8 and terminal value zero. Start value iteration at V₀ = 0. For the exact solution, solve the equation for the retry action and check that it really beats the alternative.",
        ),
        ("Action", "Outcome probability", "Reward", "Next state"),
        [("Accept", 1, 4, "Terminal"), ("Repair succeeds", 0.5, 10, "Terminal"),
         ("Repair fails", 0.5, -1, "Same state")],
        [
            checkpoint(
                "Apply the Bellman operator once",
                "The accept action has value four. The repair action has expected immediate reward 0.5 × 10 − 0.5 × 1. The discounted continuation term is present only after failure.",
                "What is the new value V₁ starting from zero?",
                4.5,
                "The first continuation estimate is zero. Take the larger of four and the expected repair reward.",
                "The first repair value is 4.5, so V₁ = 4.5. There is already an immediate advantage over accepting.",
                "The first backup uses the old value on the right-hand side. The next backup can use the improved estimate of the state reached after failure.",
            ),
            checkpoint(
                "Propagate the possibility of retrying",
                "The repair value at the next iteration is 4.5 + 0.5 × 0.8 × V₁. The factor of 0.5 reflects the chance of returning to the decision.",
                "What is V₂ after the second backup?",
                6.3,
                "Add 0.4 times 4.5 to the immediate expected reward of 4.5.",
                "The value is 4.5 + 1.8 = 6.3. The repair action still wins over four. The state’s value now includes a discounted opportunity following one possible failed attempt.",
                "The increase from 4.5 to 6.3 is smaller than the first increase. Once the repair action stays optimal, each increase is 0.4 times the previous one.",
            ),
            checkpoint(
                "Solve the fixed-point equation",
                "Assume repair is optimal. The value must equal 4.5 + 0.4V. Move the continuation term to the left and check the resulting value against accepting.",
                "What is the optimal value of this state?",
                7.5,
                "Divide 4.5 by 1 − 0.4.",
                "The equation is 0.6V = 4.5, so V = 7.5. This exceeds four, confirming the assumed optimal action. Substituting into the original equation gives max(4, 7.5) = 7.5.",
                "The fixed point includes the value of any number of future retries. Each additional retry contributes less because it requires another failure and another discount factor.",
            ),
        ],
        (
            "Make the guaranteed payment more attractive",
            "Raise the guaranteed payment to eight. Would it still be worth attempting the repair if the robot could accept the payment after a failure?",
            "Test the candidate value of eight. The repair action then pays 4.5 + 0.4 × 8 = 7.7 in expectation. Accepting gives eight immediately.",
            "The Bellman equation is satisfied at eight by accepting. A policy that tries once and then accepts after a failure would earn 7.7. The possibility of a better fallback raises the repair value but leaves it below the guaranteed choice.",
        ),
        """gamma, success, payment = 0.8, 0.5, 4
reward = success*10 + (1-success)*(-1)
continuation = (1-success)*gamma

def backup(value):
    return max(payment, reward + continuation*value)

v1 = backup(0)
v2 = backup(v1)
fixed = max(payment, reward / (1-continuation))
assert abs(backup(fixed) - fixed) < 1e-9
answers = v1, v2, fixed""",
        trace(
            "{'A': 2.0, 'B': 5.0, 'end': 0}\n{'A': 3.5, 'B': 5.0, 'end': 0}\n{'A': 3.5, 'B': 5.0, 'end': 0}",
            "Insert C with a zero-reward move to B. Replace the move from A to B with a move from A to C that still costs one. B becomes five on the first sweep, C becomes 4.5 on the second and A becomes −1 + 0.9 × 4.5 = 3.05 on the third.",
            (2, "The options in A are a terminal reward of two or a cost of one to move to B. The value table starts at zero for every state."),
            (4, "The comprehension computes all new state values using the old table. The first sweep gives A a value of two and B a value of five."),
            (6, "The update publishes both new values together. On the second sweep, A can use the previous value of B, making its move worth 3.5. The third sweep changes nothing."),
        ),
    ),
    "td": investigation(
        "Send a delayed reward back to an earlier state",
        (
            "An agent reaches a charging station only at the end of a short trip. The first two transitions give no reward. A one-step temporal-difference update changes the value at the last state immediately, leaving the earlier estimates unchanged on the first trip.",
            "An eligibility trace records recent state visits. For each transition, multiply the previous traces by γλ, add one to the trace of the current state and update each value by α times the TD error times its trace.",
            "Start with zero values and zero traces. Use α = 0.5, γ = 0.8 and λ = 0.5. Each state occurs once. The last step terminates, so there is no value to bootstrap from at the end.",
        ),
        ("Step", "Current state", "Next state", "Reward"),
        [(1, "A", "B", 0), (2, "B", "C", 0), (3, "C", "Terminal", 10)],
        [
            checkpoint(
                "Compute the final prediction error",
                "The first two rewards and all initial values are zero. Their one-step TD errors are therefore zero. The last transition has a reward of ten and leaves the episode.",
                "What is the final TD error?",
                10,
                "Use reward plus zero continuation value minus the current estimate at C.",
                "The error is 10 + 0 − 0 = 10. This is the only nonzero error on the first trip.",
                "With ordinary one-step TD, C would receive an update of 0.5 × 10 = 5. The trace method can use the same error to update states visited earlier.",
            ),
            checkpoint(
                "Track the eligibility of the first state",
                "A receives a trace of one on the first transition. The trace decays by γλ on each later transition. The last error is applied after the trace for C has been added.",
                "What is A’s eligibility when the last error is applied?",
                0.16,
                "The decay factor is 0.8 × 0.5 = 0.4. A’s trace decays twice.",
                "The trace for A is 1 × 0.4² = 0.16. The trace for B is 0.4. The trace for C is one because it was just visited.",
                "The trace records how recently the state was visited. The discount and trace parameter together determine how far back the error can affect the estimates.",
            ),
            checkpoint(
                "Update the value of the first state",
                "Multiply the final error by the learning rate and the state’s trace. Add that increment to the old value. The old values are all zero on this first trip.",
                "What is the new value estimate for A?",
                0.8,
                "Multiply 0.5 × 10 × 0.16.",
                "The new value is 0.8. B receives 0.5 × 10 × 0.4 = 2, and C receives five. All three estimates move on the same trip.",
                "The full return from A is 0.8² × 10 = 6.4. With these parameters the first update uses a smaller amount because the trace also decays with λ and the learning rate is below one.",
            ),
        ],
        (
            "Compare two extreme trace settings",
            "Repeat the first trip with λ = 0 and λ = 1. How does the first state’s update change? Keep the discount and learning rate fixed.",
            "With λ = 0, the trace for A is zero when the final reward arrives. A stays at zero. With λ = 1, its trace is 0.8² = 0.64 and its value becomes 3.2.",
            "The second result equals half of the full return from A. This equality follows here from zero initialization and the single terminal reward. Reset traces at the start of the next independent episode.",
        ),
        """states = ["A", "B", "C"]
rewards = [0, 0, 10]
alpha, gamma, lam = 0.5, 0.8, 0.5
values = dict.fromkeys(states, 0.0)
traces = values.copy()
for i, state in enumerate(states):
    future = values[states[i+1]] if i+1 < len(states) else 0
    delta = rewards[i] + gamma*future - values[state]
    for key in traces:
        traces[key] *= gamma*lam
    traces[state] += 1
    for key in values:
        values[key] += alpha*delta*traces[key]

answers = delta, traces["A"], values["A"]""",
        trace(
            "False delta 0.0 new value 4.0\nTrue delta -3.0 new value 3.4",
            "For the terminal transition the target is one. Step sizes zero, 0.5 and one produce values four, 2.5 and one. The largest step size replaces the estimate with this sample target. A different transition from the same state could yield another reward or next state.",
            (2, "The current estimate is four and the possible next-state estimate is six. Both loop iterations start with the same original value."),
            (3, "The continuing target uses 1 + 0.5 × 6 = 4. The terminal target uses just the immediate reward of one."),
            (5, "The continuing error is zero. The terminal error is −3, so the printed update subtracts 0.6. The loop prints the candidate update without assigning it back to v."),
        ),
    ),
    "q-learning": investigation(
        "Separate action selection from value estimation",
        (
            "A robot has two noisy estimates of the value of each next action. A single Q-learning table selects the largest estimate and uses the same number to evaluate it. An overestimated action can therefore appear attractive twice.",
            "Double Q-learning maintains two tables. When updating the first table, select the next action using that table and evaluate the selected action using the second. This separates selection from evaluation.",
            "The observed transition gives reward one and is nonterminal. Use γ = 0.8, learning rate 0.5 and old estimate two for the current state–action pair in the first table. The table below gives estimates only for the next state.",
        ),
        ("Next action", "First table", "Second table"),
        [("Left", 6, 2), ("Right", 4, 5)],
        [
            checkpoint(
                "Compute the ordinary Q-learning target",
                "The first table prefers left, with value six. A single-table update uses that maximum in the target. The immediate reward counts in full.",
                "What is the ordinary Q-learning target using the first table alone?",
                5.8,
                "Use 1 + 0.8 × 6.",
                "The target is 5.8. With an old value of two and step size 0.5, the resulting estimate would be 2 + 0.5 × (5.8 − 2) = 3.9.",
                "The target represents a possible future return. It is based on the current estimates of the next actions, which may be inaccurate.",
            ),
            checkpoint(
                "Evaluate the chosen action with another table",
                "Keep the selected action from the first table. Use its value in the second table. The second table’s own preferred action is right, but the selection has already been made.",
                "What is the Double Q-learning target for updating the first table?",
                2.6,
                "The second table assigns left a value of two. Use 1 + 0.8 × 2.",
                "The target is 2.6. Taking the maximum of the second table would give five and would change the selected action. The update requires the value of left from that table.",
                "Different estimates of the same action can disagree. The smaller target here is a result of the specific numbers. The two-table target can also exceed a single-table target on another transition.",
            ),
            checkpoint(
                "Apply the update to the selected table",
                "The old current estimate is two. Move it halfway toward 2.6. This update changes the current state–action entry in the first table.",
                "What is the updated estimate for the current state–action pair?",
                2.3,
                "Add 0.5 × (2.6 − 2) to two.",
                "The updated estimate is 2.3. The ordinary update would have produced 3.9. Neither calculation changes the estimates for the next state on this transition.",
                "When implementing the update, keep the current state, current action and chosen next action distinct. A test using different values in the two tables can expose an accidental second maximum.",
            ),
        ],
        (
            "Reverse the roles of the tables",
            "On another update choose the second table for action selection. What action does it select? Which target will it use to update its current entry?",
            "The second table selects right because five exceeds two. The first table evaluates right at four. The target is 1 + 0.8 × 4 = 4.2.",
            "Only the corresponding current entry in the second table receives this update. If the two tables were always identical, selection and evaluation would coincide and the ordinary maximum would reappear.",
        ),
        """first, second = [6, 4], [2, 5]
reward, gamma, alpha, old = 1, 0.8, 0.5, 2
chosen = max(range(len(first)), key=first.__getitem__)
ordinary = reward + gamma * first[chosen]
double = reward + gamma * second[chosen]
updated = old + alpha * (double-old)
answers = ordinary, double, updated""",
        trace(
            "[[3.5, 0.0], [3.0, 5.0, 1.0]]",
            "If the behavior policy selects the worst next action, its value is one. The sampled-action target becomes 1 + 0.8 × 1 = 1.8. The updated value becomes 1.9. The original maximum-based update gives 3.5 even when the behavior policy explores that action.",
            (2, "The first row contains the values of two current actions. The second row contains three next-state actions. The transition used current action zero and paid one."),
            (3, "The largest legal next-state value is five. The target is therefore 1 + 0.8 × 5 = 5."),
            (5, "The update moves the current entry halfway from two to five. Printing the whole table shows that the other entries stay fixed."),
        ),
    ),
    "exploration": investigation(
        "Choose a test action from an uncertainty bonus",
        (
            "A controller is trying three settings. One has the highest observed average reward. Another has been tried only once. A policy that always chooses the largest average may overlook a better setting after an unlucky first observation.",
            "Use an upper confidence bound style score equal to the empirical mean plus √(2 ln(t)/n), where t is the total number of observations and n is the number for this setting. The bonus is larger for less-tested settings.",
            "All rewards are between zero and one. The controller has tried each action at least once. Recompute the bonus after every trial and select the largest score. These scores are decision indices and can exceed one.",
        ),
        ("Action", "Trials", "Mean reward"),
        [("A", 12, 0.75), ("B", 3, "2/3"), ("C", 1, 0)],
        [
            checkpoint(
                "Compare the least-tested action with the leader",
                "There are 16 trials in total. C has observed mean zero and one trial. Use the natural logarithm in the exploration bonus.",
                "What is the current exploration score of C?",
                sqrt(2 * log(16)),
                "Compute √(2 ln(16)/1) and add zero.",
                "The score is about 2.355. A scores 0.75 + √(2 ln(16)/12) ≈ 1.430. B scores 2/3 + √(2 ln(16)/3) ≈ 2.026.",
                "The controller selects C despite its low observed mean. The large bonus reflects how little evidence it has for that setting. It is an incentive to gather information.",
            ),
            checkpoint(
                "Update the chosen action after a success",
                "The second trial of C pays one. Add this result to C’s previous total reward of zero. Its observation count becomes two and the overall trial count becomes 17.",
                "What is the updated mean reward for C?",
                0.5,
                "Divide the new reward total of one by two observations.",
                "The mean rises to 0.5. A and B retain their previous averages. All three bonuses must use the new overall count of 17.",
                "A success improves C’s mean while the extra observation reduces its own bonus. The two changes affect the next decision in opposite directions.",
            ),
            checkpoint(
                "Recompute the score after the observation",
                "At the next decision C has two observations and a mean of 0.5. Its bonus is √(2 ln(17)/2). Compare the new value with the recomputed scores for the other actions.",
                "What is the new score of C?",
                0.5 + sqrt(log(17)),
                "Simplify the bonus to √ln(17).",
                "The score is 0.5 + √ln(17) ≈ 2.183. The new scores for A and B are about 1.437 and 2.041. C is selected again.",
                "The bonus can dominate the mean early in the experiment. For a fixed total count, increasing an action’s own count shrinks its bonus. This rule allocates trials according to the evidence already collected.",
            ),
        ],
        (
            "Compare with random exploration",
            "An alternative policy uses ε = 0.2 and selects a uniformly random action on exploration steps. Before the new observation, what is its probability of choosing C?",
            "The greedy choice is A. C can be selected only through exploration, with probability 0.2 × 1/3 = 1/15 ≈ 0.067. The upper-confidence rule selects C deterministically for the same observations.",
            "The random rule gives B and C equal exploration probability. The bonus rule distinguishes them using the number of trials and the observed means. Compare total reward over many independent runs with the same trial budget.",
        ),
        """from math import log, sqrt

trials = [12, 3, 1]
totals = [9, 2, 0]

def scores():
    t = sum(trials)
    return [reward/n + sqrt(2*log(t)/n) for reward, n in zip(totals, trials)]

before = scores()
action = max(range(len(trials)), key=before.__getitem__)
trials[action] += 1
totals[action] += 1
after = scores()
answers = before[2], totals[2]/trials[2], after[2]""",
        trace(
            "Empirical: 0.8506\nTheory: 0.8500000000000001",
            "If exploration samples uniformly from the three non-greedy actions, the greedy probability is exactly 0.8. Each other action gets probability 0.2/3. Compare the counts over several seeds. The empirical proportions will vary around these values.",
            (3, "There are four actions numbered zero through three. Action two is greedy. The seed fixes the sequence of random choices."),
            (5, "Each trial explores with probability 0.2. The exploratory draw can still choose action two because it samples from all four actions."),
            (7, "The empirical fraction is 8,506 out of 10,000. The theoretical probability is 0.8 + 0.2/4 = 0.85. The extra decimal digits come from floating-point representation."),
        ),
    ),
}
