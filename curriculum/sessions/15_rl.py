from . import session, explain, worked, experiment, problem


SESSIONS = {
    "mdp": session(
        "Decide which facts belong in a state, build a transition table and quantify what an agent loses when two situations look identical.",
        explain(
            "What must the agent remember?",
            "A delivery rover sees a junction and can take a shortcut or return to a charging dock. Two trips can reach the same junction with different battery levels. If the shortcut sometimes strands the rover when charge is low, position alone cannot describe the consequences of that action. The same observed position and command can lead to different distributions depending on earlier events.",
            "In a Markov decision process, a state contains enough information that, given the state and chosen action, the distribution of the next state and reward is independent of the preceding history. Two histories that give the same state should therefore make identical predictions for every legal action. You can test a proposed state description by finding a pair of histories that break this condition.",
            "Build a transition table one state and action at a time. For each outcome specify a probability, a reward and a destination. The probabilities within a row sum to one. Keep outcomes with different destinations separate even when the immediate rewards match. They will offer different choices later. A policy specifies how to choose actions given the available information. Its expected reward depends on both the policy and the environment.",
        ),
        worked(
            "One junction, two battery states",
            "At the junction, a charged rover taking the shortcut reaches the customer with probability 0.8 for reward 8. Otherwise it gets stuck for −2. With low charge the success probability is 0.3. Returning to the dock always pays 2. Treat these outcomes as terminal for this decision.",
            [
                "From the charged state the shortcut earns 0.8 × 8 + 0.2 × (−2) = 6 in expectation. From the low state it earns 0.3 × 8 + 0.7 × (−2) = 1.",
                "The best policy takes the shortcut when charged and returns to the dock when low. The difference between the two shortcut predictions demonstrates why the junction alone is insufficient.",
                "Suppose half the visits are charged. A policy that sees charge earns 0.5 × 6 + 0.5 × 2 = 4 on average. A policy that sees only the junction estimates the shortcut at 0.5 × 6 + 0.5 × 1 = 3.5.",
                "Since 3.5 beats the dock’s 2, the best policy with only the junction always takes the shortcut. It loses 0.5 reward per visit compared with the policy that sees the battery.",
            ],
            "If the robot cannot read the battery, the route it took may still reveal something about its remaining charge. A useful alternative state could include a probability distribution over possible charge levels.",
        ),
        experiment(
            "How valuable is a sensor across different fleets?",
            "In a second fleet, the shortcut pays 6 when charged and −4 when low. The dock still pays 2. Compare a policy that observes charge with the best fixed action when only the proportion of charged visits is known.",
            """for p in [0, 0.25, 0.5, 0.75, 1]:
    shortcut = p * 6 + (1 - p) * -4
    blind = max(shortcut, 2)
    informed = p * 6 + (1 - p) * 2
    print(p, f"{shortcut:.2f}", f"{blind:.2f}",
          f"{informed:.2f}", sep=" | ")""",
            ("Charged", "Shortcut", "Fixed", "With sensor"),
            [(0, "-4.00", "2.00", "2.00"), (0.25, "-1.50", "2.00", "3.00"),
             (0.5, "1.00", "2.00", "4.00"), (0.75, "3.50", "3.50", "5.00"),
             (1, "6.00", "6.00", "6.00")],
            "The sensor helps most when the fixed actions are close in value. If every visit has the same charge level, the agent can already pick the right action. At a charged fraction of 0.5, observing the state earns two additional reward units.",
            "Insert p = 0.6. Check the value of both fixed actions there. Then charge the informed policy a constant sensor cost of 1.5 per visit. Which fleets should use the sensor?",
        ),
        problem(
            "Find a missing state variable",
            "A robot must decide whether to start a two-step delivery. Each step costs 1. Finishing earns 8 and an unfinished delivery earns zero. The task ends after a fixed deadline. A robot at the same pickup point might have either one or two steps left. Waiting earns zero. Is location a sufficient state? Find the best action in each case with no discount.",
            "Keep the immediate cost of starting in both histories. Ask what happens after the first step in each.",
            "With one step left, starting costs 1 and the task ends before completion. Waiting gives zero and wins. With two steps left, starting and finishing yield −1 − 1 + 8 = 6, so starting wins.",
            "The same location and command can lead to different outcomes depending on the remaining time. Include the time left in the state, along with the delivery stage. An external recording cutoff in an ongoing task would require a different treatment.",
        ),
    ),
    "discounted-return": session(
        "Calculate reward-to-go at every time, locate the discount where two plans switch order and interpret a continuing reward stream.",
        explain(
            "A reward has a timestamp",
            "Index the decision at time t and the reward produced by that decision at t + 1. The first term of the return Gₜ is therefore rₜ₊₁ with weight one. The next reward receives weight γ and the next receives γ². If you shift every event one step later, the total is multiplied by γ, provided the new first reward is zero.",
            "The sum after the first reward is itself a discounted return starting one step later. Factor out γ to obtain Gₜ = rₜ₊₁ + γGₜ₊₁. Starting at the end of an episode with a continuation of zero, this recurrence computes every return in one pass. For n rewards it needs n updates. Computing each suffix sum separately would revisit many rewards.",
            "In a continuing task with a constant reward c at every step and 0 ≤ γ < 1, the return is c/(1 − γ). Multiply the series by γ and subtract to see why. A discount of 0.9 gives ten times the single-step reward. With a finite deadline, stop the sum at that deadline. The size of the return also depends on how often the environment takes a step, so compare policies at the same time resolution.",
        ),
        worked(
            "Recover every return from a short trip",
            "A rover receives rewards 2, −4, 0 and 8 in that order. Use γ = 0.5. Compute the return before each action and decide whether the rover would prefer an immediate terminal payment of 1 at the start.",
            [
                "After the fourth reward the episode ends. The last action has return G₃ = 8. The reward gets weight one when viewed from that action.",
                "The preceding action has G₂ = 0 + 0.5 × 8 = 4. The action before it has G₁ = −4 + 0.5 × 4 = −2.",
                "At the start, G₀ = 2 + 0.5 × (−2) = 1. Expand the expression to check it. The weights are 1, 0.5, 0.25 and 0.125, giving 2 − 2 + 0 + 1 = 1.",
                "The two choices tie at the start. With γ = 1 the trip would earn 6 and beat the immediate payment. At γ = 0 the trip earns 2 and also wins. Intermediate discounts can give a different ranking.",
            ],
            "At γ = 0.5 the remaining journey is worth −2 just after the first reward. A second decision made at that point should compare future rewards from there. The initial payment has already been received.",
        ),
        experiment(
            "When does the longer job pay off?",
            "Plan A pays 8 after three actions. Plan B costs 1 immediately and pays 12 after four actions. Every other reward is zero. Compute each return backward. Predict which plan wins just below and just above γ = 0.8.",
            """def total(rewards, gamma):
    value = 0
    for r in reversed(rewards):
        value = r + gamma * value
    return value

for g in [0, 0.5, 0.8, 0.9, 1]:
    a = total([0, 0, 8], g)
    b = total([-1, 0, 0, 12], g)
    print(g, f"{a:.3f}", f"{b:.3f}",
          "A" if a > b else "B", sep=" | ")""",
            ("Discount", "A", "B", "Choice"),
            [(0, "0.000", "-1.000", "A"), (0.5, "2.000", "0.500", "A"),
             (0.8, "5.120", "5.144", "B"), (0.9, "6.480", "7.748", "B"),
             (1, "8.000", "11.000", "B")],
            "The difference B − A is −1 + 12γ³ − 8γ². At 0.8 the margin is just 0.024. Rounding each return to one decimal before comparing would conceal the preference.",
            "Try 0.79 and 0.799. Narrow down the switch by halving the interval. Then move B’s payment one step earlier and find the new point of indifference.",
        ),
        problem(
            "Price a stream of payments",
            "A continuing service earns 2 every minute, starting with the first reward. The alternative earns 15 once and ends. At a discount of 0.9 per minute, which option wins? How many payments must the service guarantee to beat 15 if it may end early?",
            "Subtract the tail beginning after n payments from the infinite series. Find the smallest n for which the remaining amount exceeds 15.",
            "The infinite stream is worth 2/(1 − 0.9) = 20. After n payments its value is 20 × (1 − 0.9ⁿ). To beat 15, require 0.9ⁿ < 0.25.",
            "At 13 payments the stream is worth about 14.92. At 14 payments it is worth about 15.42. The smallest guarantee is 14 consecutive payments beginning immediately. A delay before the first payment would reduce both figures.",
        ),
    ),
    "bellman": session(
        "Take an optimal backup in a stochastic environment, solve a recurring decision exactly and bound the error after finitely many iterations.",
        explain(
            "A value is a prediction about the next decision",
            "The optimal value of a state is the largest expected return available from that state. One way to find it is to make a prediction for every successor. For each action, add the immediate reward to the discounted successor prediction in every possible outcome. Average those totals using the transition probabilities. Take the largest action average. The optimal value must agree with the result of this calculation when the successor predictions are themselves optimal.",
            "This consistency rule is the Bellman optimality equation. Value iteration starts with tentative values and repeats the calculation. In a synchronous iteration every state reads the same old table, then all the new values replace it together. With an initial table of zeros, the first pass accounts for one action’s rewards. Each additional pass considers one more step of consequences.",
            "Suppose two tables differ by at most d anywhere. Each discounted successor term can change by at most γd. Averaging preserves that bound, and taking the maximum over actions cannot make it larger. For a finite process with bounded rewards and γ below one, repeated backups shrink this worst-case discrepancy. This gives a concrete way to decide how much uncertainty remains when you stop.",
        ),
        worked(
            "Solve a decision that can repeat",
            "A machine can cash out for 3 or try a repair. A repair succeeds with probability one half, earns 10 and ends. On failure it earns zero and returns to the same decision. Use γ = 0.8.",
            [
                "The cash-out value is 3. For repair, the success branch contributes 0.5 × 10. The failure branch contributes 0.5 × 0.8V. The backup is the larger of 3 and 5 + 0.4V.",
                "Start with V = 0. The first backup chooses repair and gives 5. Feeding 5 back gives 7, then 7.8. The later values include the opportunity to try again after a failure.",
                "If repair is optimal, its limiting value satisfies V = 5 + 0.4V. Rearranging gives 0.6V = 5, so V = 25/3 ≈ 8.333. This exceeds 3, confirming the assumed choice.",
                "Taking the maximum separately after seeing success or failure would let the agent take 10 on success and cash out on the same step upon failure. It must commit to the repair before the outcome is known.",
            ],
            "In this example the effect of an old value shrinks by a factor of 0.4 because only the failure branch continues. The general bound of 0.8 would also be safe.",
        ),
        experiment(
            "How quickly does the repeated decision settle?",
            "Run five synchronous backups from zero. Measure the change on each pass. Compare successive changes with the probability of failure times the discount.",
            """v = 0
for turn in range(1, 6):
    repair = 0.5 * 10 + 0.5 * 0.8 * v
    new = max(3, repair)
    print(turn, f"{new:.3f}", f"{new-v:.3f}", sep=" | ")
    v = new""",
            ("Pass", "Value", "Increase"),
            [(1, "5.000", "5.000"), (2, "7.000", "2.000"),
             (3, "7.800", "0.800"), (4, "8.120", "0.320"),
             (5, "8.248", "0.128")],
            "After the first pass, every increase is 40% of the preceding one. The remaining gap after pass five is 0.128 × 0.4/(1 − 0.4) ≈ 0.085. Adding that gap to 8.248 recovers the fixed point.",
            "Raise the cash-out reward to 9. Predict the first two values from zero. Then start v at 20 and watch the estimates approach the solution from above.",
        ),
        problem(
            "Decide whether a value table is accurate enough",
            "A planner uses γ = 0.9. The largest absolute difference between its old value table and the result of one complete backup is 0.04. Find an upper bound on the old table’s maximum error. Can the evidence certify an error below 0.1 for the new table?",
            "Let d be the worst error of the old table. The distance from the old table to the optimum is at most the distance to the new table plus the new table’s error.",
            "The new table has maximum error at most 0.9d. The triangle inequality gives d ≤ 0.04 + 0.9d, so d ≤ 0.4. This is an upper bound even though the one-step change is small.",
            "The new table’s error is at most 0.36. That bound cannot certify the requested tolerance. With the same discount, a largest change at most 0.01 would certify a new-table error of at most 0.09.",
        ),
    ),
    "td": session(
        "Update a value from a single experience, distinguish a task ending from a data cutoff and measure the bias introduced by treating both alike.",
        explain(
            "Learn before the episode is over",
            "A policy assigns actions to states, possibly at random. To evaluate that policy, estimate the return you expect when you follow it starting from each state. You can wait for the entire episode and use its observed return. Temporal difference learning uses a shorter wait. One step of TD(0) combines the immediate reward with the current estimate for the successor state.",
            "The difference between this target and the old prediction is the TD error. A positive error raises the prediction when the learning rate α is positive. With α between zero and one, the update is a weighted average of the old estimate and the target. Using another prediction in the target is called bootstrapping. This can propagate a mistaken prediction as well as a good one.",
            "When the task actually ends, no rewards remain. At an external time limit the collector may stop while the underlying process could continue. In that case use the successor value from the last transition. If a simulator automatically starts a new episode, retain the final observation of the old episode for this target. Using the reset observation would attach a prediction from a different trajectory.",
        ),
        worked(
            "Process the same reward under two stopping rules",
            "A robot leaves a state valued at 5, earns 2 and reaches a state valued at 8. Use γ = 0.75 and α = 0.25. A recorder stops at this step. Compare a continuing task with an identical reward on a true terminal step.",
            [
                "If the recorder stops for an external reason, the expected continuation still counts. The target is 2 + 0.75 × 8 = 8. The error is 8 − 5 = 3.",
                "Move a quarter of that distance. The new estimate is 5 + 0.25 × 3 = 5.75. The observed reward and the value of the next state together justify an upward correction.",
                "If the transition ends the task, use a target of 2. The error is 2 − 5 = −3. The new estimate is 5 − 0.75 = 4.25.",
                "The two updates differ by 1.5, exactly α × γ × 8. Treating all recording cutoffs as task endings would discard this contribution on every such visit.",
            ],
            "A task with an intrinsic deadline can have a genuine terminal step at the deadline. Include the time remaining in the state so the agent can distinguish different stages of that task.",
        ),
        experiment(
            "What does a cutoff do to a continuing process?",
            "One state returns to itself and pays 1 every step. A collector records one step at a time. Start both estimates at zero and use γ = 0.9 and α = 0.5. Compare proper bootstrapping with incorrectly dropping it at every cutoff.",
            """continuing = stopped = 0
for visit in range(1, 6):
    target = 1 + 0.9 * continuing
    continuing += 0.5 * (target - continuing)
    stopped += 0.5 * (1 - stopped)
    print(visit, f"{continuing:.3f}", f"{stopped:.3f}",
          sep=" | ")""",
            ("Visit", "Continuing", "Cut off"),
            [(1, "0.500", "0.500"), (2, "0.975", "0.750"),
             (3, "1.426", "0.875"), (4, "1.855", "0.938"),
             (5, "2.262", "0.969")],
            "Both estimates start identically because the initial continuation is zero. The continuing estimate moves toward 1/(1 − 0.9) = 10. The other moves toward 1. A short recording window has changed the quantity being learned.",
            "Use 100 visits and print only the last pair. Then set the discount to zero. Explain why the stopping rule can no longer affect the target.",
        ),
        problem(
            "Debug an automatic reset",
            "A simulator truncates a continuing task after a reward of −1. The value of the last observation is 6. The reset observation is valued at 2. The original state is valued at 4. Use γ = 0.5 and α = 0.4. Compare the correct estimate with one that uses the reset observation and one that treats the step as terminal.",
            "Write the three targets first. The immediate reward is the same in each case. Only the part multiplied by γ changes.",
            "The correct target is −1 + 0.5 × 6 = 2. The update gives 4 + 0.4 × (2 − 4) = 3.2. Using the new episode’s observation gives target zero and estimate 2.4.",
            "Dropping the continuation gives target −1 and estimate 2. The two bugs reduce the estimate by 0.8 and 1.2 respectively. Preserve the final observation and distinguish the two types of episode boundary in the recorded transition.",
        ),
    ),
    "q-learning": session(
        "Trace updates to individual state-action entries, contrast a greedy target with an observed action and propagate a terminal reward backward through experience.",
        explain(
            "Why keep a value for each possible action?",
            "A state value predicts future return from a state. To choose among actions using state values, you need a way to predict the reward and destination of each action. A table of action values Q(s, a) instead estimates the return starting with a particular action. You can choose the largest entry in the row without knowing the transition probabilities.",
            "A Q-learning update uses an observed transition to estimate the value of the action just taken. If the transition continues, add the reward to the discounted maximum over legal actions in the next state. On termination, use the immediate reward. A negative maximum is still a valid prediction when every available continuation is costly. Replacing it with zero silently gives the agent an extra option to quit for free.",
            "The behavior policy collects the experience. It may try a lower-valued action to learn something new. The Q-learning target still assumes the best estimated action at the next choice, which makes the update off-policy. A related method called SARSA uses the value of the action actually selected next. Both approaches change the current entry, and their targets can differ even on the same observed transition.",
        ),
        worked(
            "Update a risky action using two different targets",
            "A rover can cross a bridge or wait. Its current estimates are 1 for crossing and 2 for waiting. It crosses, pays a cost of 1 and reaches a junction. The next row has estimates 6 for the main road and −2 for a detour. The behavior policy samples the detour. Use γ = 0.5 and α = 0.25.",
            [
                "The Q-learning target for crossing is −1 + 0.5 × 6 = 2. The error is 2 − 1 = 1. Crossing moves to 1 + 0.25 × 1 = 1.25.",
                "Waiting stays at 2 because no transition for waiting occurred. The main road and detour entries also stay unchanged until their own updates.",
                "With the sampled next action, the SARSA target would be −1 + 0.5 × (−2) = −2. Its error would be −3, moving the crossing estimate to 1 − 0.75 = 0.25.",
                "The updated estimates differ by one full reward unit. This equals α × γ × (6 − (−2)). If the behavior policy had selected the main road, the two targets would have agreed on this transition.",
            ],
            "Q-learning uses the detour’s outcome when it updates the detour entry. A later change to that row can affect the bridge estimate on a subsequent visit.",
        ),
        experiment(
            "How many visits carry a reward back to the start?",
            "A route always goes from A to B to the finish. The first move earns zero and the last earns 8. Each state has just one action. Update in the order the transitions arrive using a learning rate of one half and a discount of one half.",
            """qa = qb = 0
for trip in range(1, 6):
    qa += 0.5 * (0.5 * qb - qa)
    qb += 0.5 * (8 - qb)
    print(trip, f"{qa:.3f}", f"{qb:.3f}", sep=" | ")""",
            ("Trip", "Q at A", "Q at B"),
            [(1, "0.000", "4.000"), (2, "1.000", "6.000"),
             (3, "2.000", "7.000"), (4, "2.750", "7.500"),
             (5, "3.250", "7.750")],
            "A stays at zero on the first trip because B’s reward has yet to be observed when A updates. After the second trip A has moved halfway toward 0.5 × 4. The limiting values are 4 at A and 8 at B.",
            "Reverse the two update lines to replay each completed trip from the end. Compare the first trip. Then set both learning rates to one and count how quickly the two orders reach the exact answers.",
        ),
        problem(
            "Respect legal actions and negative returns",
            "At a checkpoint the current action value is −1. The step costs 2 and reaches a junction with values [−4, 7, −2]. The middle action is blocked. Use γ = 0.75 and α = 0.5. Find the update and quantify the error from using every stored entry.",
            "Take the maximum over legal actions only. Compare the two targets before applying the learning rate.",
            "The best legal continuation is −2. The target is −2 + 0.75 × (−2) = −3.5. Moving halfway from −1 gives −2.25. There is no free terminal action here.",
            "Using the blocked action gives target −2 + 0.75 × 7 = 3.25 and estimate 1.125. That is an overestimate of 3.375. The legal action mask must apply to the target as well as to the actions the agent can take.",
        ),
    ),
    "exploration": session(
        "Calculate the probability of each choice with tied leaders, estimate the cost of exploration and design an evaluation that includes unsuccessful episodes.",
        explain(
            "The training policy controls which evidence arrives",
            "A rover that always takes the best known turn may never discover a shorter path. An ε-greedy policy reserves a fraction ε of decisions for uniform random choices among all legal actions. On the other decisions it chooses among the highest-valued actions. A random choice can coincide with a greedy one, so the chance of taking a lower-valued action is usually smaller than ε.",
            "With n legal actions and k tied leaders, each leader receives (1 − ε)/k + ε/n when the greedy case breaks ties uniformly. The remaining actions get ε/n each. The chance of leaving the greedy set is ε(n − k)/n. If every action ties, every choice is greedy and the policy is uniform at every ε.",
            "For evaluation, fix the trained values and use the policy you expect to deploy. Report results across independent training runs and fresh evaluation episodes. Keep the initial conditions and episode limits comparable across policies. The mean steps among successful episodes can look excellent when nearly every difficult episode times out, so report success frequency and return across all episodes as well.",
        ),
        worked(
            "Measure exploration with a tie",
            "A junction has four legal actions with estimates 5, 5, 1 and −3. Use ε = 0.2 and uniform tie breaking. Find the chance of a lower-valued action and the average estimated value of the chosen action.",
            [
                "The greedy part assigns 0.8/2 = 0.4 to each leader. The uniform part assigns 0.2/4 = 0.05 to every action. The final probabilities are 0.45, 0.45, 0.05 and 0.05.",
                "The probability of leaving the greedy set is 0.05 + 0.05 = 0.10. Half of the random choices are already among the leaders.",
                "Weight the action values by their probabilities. The average is 0.45 × 5 + 0.45 × 5 + 0.05 × 1 − 0.05 × 3 = 4.4. The greedy policy’s estimated value at this decision is 5.",
                "Under independent visits with fixed values, the probability that the last action remains untried after 20 visits is 0.95²⁰ ≈ 0.358. A short run can miss it even with explicit exploration.",
            ],
            "The difference of 0.6 measures the immediate choice in terms of the current estimates. Exploring a poorly estimated action could still improve future decisions after learning from the outcome.",
        ),
        experiment(
            "What happens to tied actions as exploration grows?",
            "Use estimates 2, 1, 1 and 2. Calculate the probability of the first action, the chance of selecting the third action and the mean chosen value. The first and fourth actions share the lead.",
            """values = [2, 1, 1, 2]
best = max(values)
k = values.count(best)
for eps in [0, 0.2, 0.5, 1]:
    p = [eps / len(values) + ((1-eps)/k if v == best else 0)
         for v in values]
    avg = sum(x * v for x, v in zip(p, values))
    print(eps, f"{p[0]:.3f}", f"{p[2]:.3f}",
          f"{avg:.3f}", sep=" | ")""",
            ("Epsilon", "First", "Third", "Mean value"),
            [(0, "0.500", "0.000", "2.000"), (0.2, "0.450", "0.050", "1.900"),
             (0.5, "0.375", "0.125", "1.750"), (1, "0.250", "0.250", "1.500")],
            "The mean falls linearly with ε because the values are fixed and the policy is a mixture of two distributions. At ε = 1, every action has probability one quarter and the mean is the ordinary average of the four estimates.",
            "Lower the last estimate to 1. Explain why choosing the first action at ε = 0.2 becomes much more likely. Then make all four estimates equal and verify the tie rule.",
        ),
        problem(
            "Compare policies under a deadline",
            "Over 100 comparable trials, policy A succeeds 70 times in an average of 5 steps. Policy B succeeds 90 times in an average of 8 steps. Both spend 20 steps on each timeout. A success earns 20 and every step costs 1. Which policy has the greater mean return? How would the conclusion change if you counted only successes?",
            "Compute total rewards and total steps separately. The average steps among successes needs to be multiplied by the number of successes.",
            "For A, step costs total 70 × 5 + 30 × 20 = 950. Success rewards total 1,400. Its mean return is (1,400 − 950)/100 = 4.5. For B the corresponding values are 920 and 1,800, giving 8.8.",
            "Among successes alone, A averages 15 and B averages 12. That restricted measure favors A because it omits many more costly failures. With the stated objective B wins. Report the success rates and times alongside the all-trial return.",
        ),
    ),
}
