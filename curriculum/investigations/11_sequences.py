from . import checkpoint, investigation, trace


STUDIES = {
    "time-windows": investigation(
        "Build windows from measurements that arrive late",
        (
            "A model predicts the next two hours of water demand. The database stores both the time a reading was measured and the time it reached the forecasting system. An offline notebook builds windows from measurement time alone and appears to outperform the live service.",
            "A valid window at an origin uses only observations available by that origin. For a contiguous history, the latest usable reading can be earlier than the latest arrival. A missing measurement in the middle of a window breaks the sequence.",
            "Use three consecutive hourly readings for history. Predict the values at origin + 1 and origin + 2 together. The first four origins to consider are hours three through six. Treat an arrival exactly at the origin as available.",
        ),
        ("Measurement hour", "Demand", "Arrival hour"),
        [(1, 10, 1), (2, 12, 2), (3, 11, 5), (4, 16, 4),
         (5, 15, 5), (6, 18, 6), (7, 19, 8), (8, 20, 8)],
        [
            checkpoint(
                "Find the first usable history",
                "At origin three, the reading from hour three is still missing. At origin four, the system has readings from hours one, two and four. The input must contain consecutive measurements.",
                "At what origin can the model first use a complete three-hour history?",
                5,
                "The reading for hour three arrives at five. At that time, hours three, four and five are all available.",
                "The first eligible origin is five. Its input is [11, 16, 15] for hours three through five. The system would predict hours six and seven from that history.",
                "The three readings visible at hour four do not form a contiguous window. Treating them as consecutive would conceal the gap and change the time represented by one step.",
            ),
            checkpoint(
                "Construct a supervised row with two targets",
                "A training row needs both future labels as well as the history that was available at its origin. For origin five, the target for hour six arrives at six. The second target is the demand at hour seven.",
                "At what hour does the full target vector for origin five first become available?",
                8,
                "Use the later of the arrival times of the two target readings.",
                "The target vector is [18, 19]. Its arrival times are six and eight. The complete row is available at hour eight.",
                "Training at hour seven could use the first target if the task allowed partial labels. A two-output model that expects complete target vectors must wait for the second one.",
            ),
            checkpoint(
                "Count eligible rows at a training cutoff",
                "At the end of hour eight, consider origins three, four, five and six. A window must have been available at its own origin. Both target values must now be observable.",
                "How many complete training rows satisfy both conditions?",
                2,
                "Origins three and four failed the history test. Check the history and target arrivals for origin six.",
                "Origins five and six qualify. Origin six has history [16, 15, 18] and targets [19, 20]. Both targets arrive by eight, so there are two rows.",
                "The late reading at hour three eventually appears in the database, but it cannot repair the history of an earlier decision. Replaying the historical availability rule avoids using information that the live model lacked.",
            ),
        ],
        (
            "Keep the forecast running during a delay",
            "At origin four, how could the service produce a forecast if missing observations are common? Specify what information a training row would need.",
            "Keep the three slots for hours two, three and four. Fill the missing slot using a rule available at that time, such as carrying forward the reading of 12 from hour two. Record an indicator that hour three was missing.",
            "Apply exactly the same rule when reconstructing training examples. The later value of 11 may be used for later decisions, but substituting it into the already issued forecast would change the task.",
        ),
        """demand = [10, 12, 11, 16, 15, 18, 19, 20]
arrival = [1, 2, 5, 4, 5, 6, 8, 8]
width, horizon, cutoff = 3, 2, 8
ready = {}
for origin in range(width, len(demand)-horizon+1):
    history = arrival[origin-width:origin]
    if max(history) <= origin:
        ready[origin] = max(arrival[origin:origin+horizon])

answers = min(ready), ready[5], sum(r <= cutoff for r in ready.values())""",
        trace(
            "[10, 12, 14] predicts 17\n[12, 14, 13] predicts 16\n[14, 13, 17] predicts 19\n[13, 17, 16] predicts 18",
            "Set horizon to one. The first window now predicts 13 at index three, and there are five windows. If readings arrive one hour late, a decision at index three can see only through index two. To predict index four from that decision, use the first three readings and account for the two-index gap to the target.",
            (2, "The list has eight values. Width three sets the number of inputs. Horizon two measures the distance from the last input index to the target index."),
            (3, "The first end index is two. The last end index is five, leaving indices six and seven available as future targets."),
            (4, "The slice includes the end index because its upper bound is end + 1. The first target is at index four. The final window uses indices three through five and predicts index seven."),
        ),
    ),
    "seasonality": investigation(
        "Separate a repeating pattern from a changing level",
        (
            "A workshop uses more electricity on production shifts than on setup shifts. Each cycle contains three shifts in a fixed order. The whole level rises as the workshop grows. Forecasting from the last cycle alone would repeat its shape but lag behind its level.",
            "An additive model writes each observation as a baseline plus a seasonal effect. Estimate the baseline for each complete cycle by its mean. Subtract that mean to isolate the effect of each shift and average corresponding effects across cycles.",
            "Use only the first two cycles to fit the model. For the third cycle, extrapolate the change in cycle means by one step and reuse the estimated seasonal effects. The third cycle is held out for checking.",
        ),
        ("Cycle", "Setup", "Production", "Cleanup"),
        [("Training 1", 8, 14, 8), ("Training 2", 11, 17, 11),
         ("Test 3", 15, 19, 14)],
        [
            checkpoint(
                "Estimate the seasonal contribution",
                "The two training cycle means are ten and 13. Production is the second shift in both cycles. Subtract each cycle’s mean from that cycle’s production value.",
                "What is the average additive effect of the production shift?",
                4,
                "The two differences are 14 − 10 and 17 − 13.",
                "Both differences are four, so the estimated seasonal effect is +4. Setup and cleanup each have an effect of −2.",
                "The three effects sum to zero. This convention assigns the overall level to the cycle mean and describes the seasonal pattern as deviations from that level.",
            ),
            checkpoint(
                "Forecast the next cycle before observing it",
                "The baseline rose by three between the two training cycles. Extend that change once to obtain the next baseline. Then add the seasonal effect appropriate to each shift.",
                "What is the production forecast for cycle three?",
                20,
                "The next baseline is 13 + 3. Add the production effect from the first step.",
                "The predicted baseline is 16. The production forecast is 16 + 4 = 20. The full forecast is [14, 20, 14].",
                "The seasonal naive baseline would repeat [11, 17, 11]. Both forecasts have the same shape. Their levels differ by three throughout the cycle.",
            ),
            checkpoint(
                "Compare the held-out forecast errors",
                "The actual cycle was [15, 19, 14]. Compute mean absolute error for the trend-adjusted forecast and for the seasonal naive baseline. Subtract the adjusted error from the baseline error.",
                "By how many units did trend adjustment reduce the mean absolute error?",
                7 / 3,
                "The baseline absolute errors are four, two and three. The adjusted absolute errors are one, one and zero.",
                "The baseline MAE is 9/3 = 3. The adjusted MAE is 2/3. The reduction is 3 − 2/3 = 7/3 ≈ 2.333.",
                "The observed improvement comes from one held-out cycle. Two training cycles also give only one estimate of the change in level. A larger backtest can reveal how well this assumption holds during slowdowns.",
            ),
        ],
        (
            "When should the seasonal effect scale with the level?",
            "Suppose the second training cycle had been [16, 28, 16]. Would the same additive effects describe both cycles? Compare deviations with ratios.",
            "The second mean would be 20. Production would be eight units above the mean, twice the first cycle’s deviation. The production-to-mean ratio would be 28/20 = 1.4, equal to 14/10 in the first cycle.",
            "The setup and cleanup ratios would both be 0.8 in both cycles. A multiplicative seasonal model would reproduce that pattern exactly. Check whether fluctuations grow with the level before choosing a representation.",
        ),
        """from statistics import mean

a, b, actual = [8, 14, 8], [11, 17, 11], [15, 19, 14]
season = [mean([x-mean(a), y-mean(b)]) for x, y in zip(a, b)]
level = mean(b) + (mean(b) - mean(a))
forecast = [level + effect for effect in season]

def mae(pred):
    return mean(abs(y-p) for y, p in zip(actual, pred))

answers = season[1], forecast[1], mae(b) - mae(forecast)""",
        trace(
            "1 [3, 4, 6] MAE 4.333333333333333\n3 [1, 1, 1] MAE 1.0",
            "Add six to the last cycle, making it [11, 15, 9]. The lag-one errors become 9, 4 and 6, with mean 19/3 ≈ 6.333. The seasonal error is seven every time. After the shift, persistence adapts to the new level on the next step.",
            (2, "The series contains two cycles of length three. The program compares the most recent observation with the observation at the same seasonal position."),
            (3, "Both rules are scored at the same three times. For lag one the first comparison is 5 against 2. For lag three it is 5 against 4."),
            (4, "The program averages each rule’s three absolute errors. The seasonal rule misses by one on every step, while the persistence rule misses by varying amounts."),
        ),
    ),
    "frequencies": investigation(
        "Recover the amplitude behind a Fourier peak",
        (
            "A vibration sensor produces eight equally spaced samples in one second. A spectrum shows a peak of 12. The technician reports a vibration amplitude of 12 units. Check how the transform length and the negative-frequency partner affect that interpretation.",
            "For an unnormalized discrete Fourier transform, bin zero is the sum of all samples. A real cosine at a nonzero bin below Nyquist contributes equal magnitudes at a positive-frequency bin and its negative-frequency partner.",
            "The sampling rate is eight samples per second. The readings below contain a constant offset and a cosine with a whole number of cycles in the record. Use the unnormalized transform and express the sinusoid’s amplitude in the original units.",
        ),
        ("Sample index", "Value"),
        [(0, 8), (1, 5), (2, 2), (3, 5), (4, 8), (5, 5), (6, 2), (7, 5)],
        [
            checkpoint(
                "Remove the constant component",
                "The zero-frequency coefficient is the sum of the measurements. Divide by the number of samples to recover the mean level.",
                "What is the constant offset of the signal?",
                5,
                "Each four-sample block sums to 20.",
                "The sum is 40 and the mean is 40/8 = 5. Subtracting the offset leaves [3, 0, −3, 0, 3, 0, −3, 0].",
                "Removing the mean clears bin zero. For this complete record the other Fourier bins are unchanged because the constant component has no projection onto them.",
            ),
            checkpoint(
                "Locate the repeating frequency",
                "The centered pattern repeats every four samples. At eight samples per second, each repetition takes half a second. The full record spans one second.",
                "What is the frequency of the cosine in hertz?",
                2,
                "Divide the sample rate by the number of samples per cycle.",
                "The frequency is 8/4 = 2 Hz. The bin spacing is 8/8 = 1 Hz, so the positive-frequency peak belongs to bin two.",
                "Bin six represents the negative-frequency partner at −2 Hz. For a real sequence these two coefficients are complex conjugates. Their magnitudes agree.",
            ),
            checkpoint(
                "Normalize a one-sided amplitude spectrum",
                "The magnitude of bin two is 12. Divide by the sample count and combine the two equal contributions from bins two and six to recover the amplitude of the real cosine.",
                "What is the sinusoidal amplitude in the original units?",
                3,
                "Use 2 × 12/8. The factor of two accounts for the omitted partner.",
                "The amplitude is three. The signal ranges from 5 − 3 = 2 to 5 + 3 = 8, which agrees with the observed extrema.",
                "The unnormalized peak grows with the record length. The one-sided amplitude rule requires a bin-centered sinusoid and an appropriate normalization. A window or a frequency between bins changes the interpretation of the peak.",
            ),
        ],
        (
            "Check the special bin at Nyquist",
            "Replace the centered samples by [3, −3, 3, −3, 3, −3, 3, −3]. Which bin contains the signal, and how should its magnitude be normalized?",
            "The pattern repeats every two samples, giving 4 Hz. This is the Nyquist frequency at bin four. Its negative-frequency partner is the same bin in the eight-point transform.",
            "The magnitude is 24. Divide by eight to get amplitude three. Doubling would count the same coefficient twice. Bin zero also uses a single contribution.",
        ),
        """from cmath import exp
from math import pi
from statistics import mean

signal = [8, 5, 2, 5, 8, 5, 2, 5]
rate = 8
n = len(signal)
offset = mean(signal)
centered = [x - offset for x in signal]

def magnitude(k):
    return abs(sum(x*exp(-2j*pi*k*i/n) for i, x in enumerate(centered)))

peak = max(range(1, n//2+1), key=magnitude)
factor = 1 if 2*peak == n else 2
answers = offset, peak*rate/n, factor*magnitude(peak)/n""",
        trace(
            "6 frequency 3.0",
            "At 3.25 Hz the record contains 6.5 cycles, so the energy spreads into neighboring bins, especially six and seven. At 13 Hz the samples equal those of a negative 3 Hz sine because 13 = 16 − 3. The magnitudes match a positive 3 Hz tone.",
            (3, "The record has 32 samples at 16 samples per second. Its duration is two seconds, which makes adjacent frequency bins 0.5 Hz apart."),
            (4, "The sine expression samples a 3 Hz tone six full cycles over the record. The sample index divided by the rate gives time in seconds."),
            (6, "Each complex exponential rotates the sample by the phase for bin k. At the matching frequency the terms reinforce each other in the sum."),
            (8, "For a real input the search uses bins from zero through Nyquist. The maximum occurs at bin six. Multiplying by 16/32 converts it to 3 Hz."),
        ),
    ),
    "rolling-origin": investigation(
        "Compare a two-step forecast with its updated version",
        (
            "A warehouse orders supplies two days in advance. A dashboard reports impressive two-day forecast accuracy, but it quietly replaces the second prediction after the next day’s demand arrives. Reconstruct what the manager actually knew when placing each order.",
            "At a rolling origin, freeze the known history and issue the entire forecast. Advancing the origin permits a new prediction. It cannot change the issued forecast for an earlier decision.",
            "Use a persistence rule that repeats the latest known demand at every horizon. Evaluate origins two, three and four using the observed values below. Compare the genuine two-step errors with errors from a one-step update.",
        ),
        ("Day", "Demand"),
        [(1, 9), (2, 10), (3, 13), (4, 17), (5, 18), (6, 20)],
        [
            checkpoint(
                "Freeze the forecast at an origin",
                "At the end of day two, the manager has observed demands nine and ten. The rule issues predictions for days three and four using that information alone.",
                "What is the absolute two-day error of the forecast issued on day two?",
                7,
                "The two-day target is demand on day four. Compare it with the last value known on day two.",
                "The forecast is ten for both future days. Day four demand is 17, so the absolute two-day error is seven.",
                "The one-day error for the same origin is three. A forecast evaluation should identify both the origin and the horizon so that these two errors remain distinguishable.",
            ),
            checkpoint(
                "Compute the rolling two-day score",
                "Advance the origin by one day twice. At origin three the two-day target is day five. At origin four it is day six. Keep each forecast fixed after its issue time.",
                "What is the mean absolute error at horizon two over all three origins?",
                5,
                "The absolute errors are 17 − 10, 18 − 13 and 20 − 17.",
                "The errors are seven, five and three. The mean is (7 + 5 + 3)/3 = 5.",
                "The three target days are distinct. The evaluation compares different forecasts made at different origins, each with the same two-day lead time.",
            ),
            checkpoint(
                "Quantify the advantage of updating too late",
                "The dashboard replaces each two-day forecast with the actual demand one day before its target. It still evaluates against days four, five and six. Compare the resulting score with the genuine two-day score.",
                "By how many units does this substitution reduce the reported MAE?",
                8 / 3,
                "The updated errors are 17 − 13, 18 − 17 and 20 − 18.",
                "The updated mean is (4 + 1 + 2)/3 = 7/3. The reported error falls by 5 − 7/3 = 8/3 ≈ 2.667 units.",
                "These updated predictions are valid one-day forecasts. Their lower error cannot establish performance for an order that must be placed two days ahead. Store each prediction with its original issue time.",
            ),
        ],
        (
            "Try a trend rule without future information",
            "At each origin use the last daily change to extrapolate two days ahead. Find the three forecasts and compare their error with persistence.",
            "At origin two the last change is one, giving 10 + 2 × 1 = 12. At origin three the change is three, giving 19. At origin four the change is four, giving 25.",
            "The errors against 17, 18 and 20 are five, one and five. The MAE is 11/3 ≈ 3.667, below five. Evaluate this rule on additional origins before choosing it for future orders.",
        ),
        """from statistics import mean

demand = [9, 10, 13, 17, 18, 20]
origins = range(1, len(demand)-2)
fixed = [abs(demand[i+2] - demand[i]) for i in origins]
updated = [abs(demand[i+2] - demand[i+1]) for i in origins]
answers = fixed[0], mean(fixed), mean(fixed) - mean(updated)""",
        trace(
            "3 actual 12 expanding 6 recent 6\n4 actual 14 expanding 7.5 recent 8.666666666666666\n5 actual 16 expanding 8.8 recent 11.333333333333334",
            "The expanding errors are 6, 6.5 and 7.2, with mean about 6.567. The recent errors are 6, 5.333 and 4.667, with mean about 5.333. The earlier origins favor the recent window. Append a sudden fall to four and the expanding forecast of ten misses by six, while the recent forecast of 14 misses by ten.",
            (2, "The series contains six values with zero-based indices. The averaging function takes the mean of a sequence."),
            (3, "The first target is at index three, so there are three previous observations for the short window. Each iteration advances the forecast origin by one step."),
            (5, "The expanding slice includes every value before the target. The recent slice includes only the last three. Both end before index t, leaving the actual value at t for evaluation."),
        ),
    ),
    "recurrent-state": investigation(
        "Trace a gradient backward through time",
        (
            "A recurrent model predicts the last value in a short sequence. Its state combines the previous state with the current input. The forward computation is easy to follow. The training problem is to determine how the final error should change a parameter reused at every step.",
            "Use h₀ = 0 and hₜ = a hₜ₋₁ + xₜ. The final loss is (h₃ − y)²/2. Each step has local derivatives a with respect to its previous state and hₜ₋₁ with respect to the shared parameter a.",
            "Set a = 0.5 and y = 3. Compute the forward states, then propagate the final loss derivative back through the three uses of a. The same parameter appears at each step.",
        ),
        ("Step", "Input"),
        [(1, 2), (2, 1), (3, 0)],
        [
            checkpoint(
                "Compute the terminal state",
                "The initial state is zero. The first input creates a state of two. The second step combines half of that state with an input of one.",
                "What is the final state h₃?",
                1,
                "The second state is two. Multiply it by 0.5 and add the last input.",
                "The states are 2, 2 and 1. The final error is 1 − 3 = −2, so the loss is two and the derivative with respect to h₃ is −2.",
                "The final input is zero. The nonzero output comes entirely from earlier inputs. The recurrent state carries that history forward.",
            ),
            checkpoint(
                "Follow the loss back to the first state",
                "The derivative of each state with respect to the previous state is 0.5. There are two transitions from h₁ to h₃. The final loss derivative must pass through both.",
                "What is the derivative of the final loss with respect to h₁?",
                -0.5,
                "Start with −2 at h₃. Multiply by 0.5 twice.",
                "At h₂ the derivative is −1. At h₁ it is −0.5. The contribution to the gradient of the earliest input x₁ is also −0.5 because x₁ enters its state with coefficient one.",
                "Every additional step multiplies the signal by another 0.5. In longer sequences this decay can make early inputs hard to learn from when supervision arrives only at the end.",
            ),
            checkpoint(
                "Accumulate the parameter gradient",
                "For each step, multiply the derivative arriving at that state by the preceding state value. Add the three contributions because the same a is used throughout the sequence.",
                "What is the derivative of the final loss with respect to a?",
                -6,
                "The three contributions are (−0.5) × 0, (−1) × 2 and (−2) × 2.",
                "The contributions are zero, −2 and −4. Their sum is −6. A small positive change in a increases h₃ toward its target and lowers the loss locally.",
                "Expanding the recurrence gives h₃ = 2a² + a. Its derivative is 4a + 1 = 3 at a = 0.5. Multiplying by the final error of −2 confirms the gradient.",
            ),
        ],
        (
            "Cut the backward path after the second state",
            "Suppose a training loop detaches h₂ before the last transition. Which quantities change? Compute the resulting gradient for a.",
            "The forward value of h₂ remains two, so the output and loss are unchanged. Detaching h₂ blocks the derivative from flowing back through the first two steps.",
            "The last use of a still contributes −2 × 2 = −4. This truncated gradient omits the earlier contribution of −2. A shorter backward graph saves memory but can change which dependencies the model learns.",
        ),
        """inputs = [2, 1, 0]
a, target = 0.5, 3
states = [0]
for x in inputs:
    states.append(a*states[-1] + x)

gradient = states[-1] - target
da = 0
for t in range(len(inputs), 0, -1):
    da += gradient * states[t-1]
    if t == 1:
        first_gradient = gradient
    gradient *= a

answers = states[-1], first_gradient, da""",
        trace(
            "0.5 [8.0, 4.0, 2.0, 1.0, 0.5]\n1 [8, 8, 8, 8, 8]\n1.5 [8.0, 12.0, 18.0, 27.0, 40.5]",
            "Reverse the inputs to [0, 0, 0, 0, 8]. Every setting now ends at eight because the pulse arrives last. If the next sequence starts with the previous final state, its first step includes a times that state. Reset between unrelated sequences to avoid carrying information across them.",
            (2, "Each call creates a fresh generator with state zero. No previous sequence contributes to its first value."),
            (5, "The loop updates the state and yields the result at each time. The first pulse produces eight. The following zeros leave only the multiplicative memory term."),
            (8, "Converting each generator to a list exhausts all five steps. The multipliers cause decay, constant retention and growth respectively."),
        ),
    ),
    "gated-memory": investigation(
        "Learn which observations a gate should retain",
        (
            "A robot estimates its position from noisy readings. A gated state can keep its previous estimate or move toward a new candidate. You want to know how a small change to one gate affects the final error.",
            "Use hₜ = zₜhₜ₋₁ + (1 − zₜ)cₜ, with z between zero and one. A large z retains the old state. For this calculation the candidates and the other gates are fixed, so the local derivative with respect to zₜ is hₜ₋₁ − cₜ.",
            "The initial estimate is two and the final target is five. Use the two steps in the table. Treat the gate values as direct inputs and the final loss as half the squared error.",
        ),
        ("Step", "Candidate c", "Retention gate z"),
        [(1, 6, 0.25), (2, 1, 0.75)],
        [
            checkpoint(
                "Compute the first updated estimate",
                "The first gate retains a quarter of the old estimate and admits three quarters of the new candidate. The estimate should lie between two and six.",
                "What is the state after step one?",
                5,
                "Combine 0.25 × 2 and 0.75 × 6.",
                "The state is 0.5 + 4.5 = 5. At this point it matches the final target, although the model has another update to perform.",
                "A retention gate of zero would use the candidate alone. A gate of one would preserve the old estimate exactly. Intermediate values interpolate between the two.",
            ),
            checkpoint(
                "Measure how much of the first update survives",
                "The second gate retains 0.75 of the previous estimate and admits 0.25 of the new candidate. Compute the second state using the first result.",
                "What is the final state after step two?",
                4,
                "The second candidate is one. Combine 0.75 × 5 and 0.25 × 1.",
                "The final estimate is 3.75 + 0.25 = 4. Expanding both steps gives weights 0.1875 on the initial state, 0.5625 on the first candidate and 0.25 on the second.",
                "Those weights sum to one. The earlier candidate still has the largest influence because the second gate retained most of the state produced at step one.",
            ),
            checkpoint(
                "Differentiate the loss with respect to the first gate",
                "The final error is 4 − 5 = −1. The derivative from the second state to the first is 0.75. The first state changes by h₀ − c₁ = 2 − 6 when its retention gate increases by one.",
                "What is the derivative of the final loss with respect to the first gate z₁?",
                3,
                "Multiply the final error, the second retention gate and the first old-minus-candidate difference.",
                "The derivative is (−1) × 0.75 × (−4) = 3. Reducing z₁ would admit more of candidate six, increasing the final estimate toward five.",
                "The derivative with respect to z₂ is (−1) × (5 − 1) = −4. Increasing that gate would retain more of the first state. The two gates can improve the same prediction through opposite changes.",
            ),
        ],
        (
            "Train a gate through its sigmoid",
            "A neural network produces a raw score s₁ with z₁ = sigmoid(s₁). At z₁ = 0.25, what is the derivative of the final loss with respect to s₁?",
            "The sigmoid derivative at this output is z₁(1 − z₁) = 0.25 × 0.75 = 0.1875. Multiply the gradient of three by this local derivative.",
            "The raw score gradient is 0.5625. A gate near zero or one has a small sigmoid derivative. Even a large gradient with respect to the gate value may cause only a small change to the score that produced it.",
        ),
        """initial, target = 2, 5
steps = [(6, 0.25), (1, 0.75)]
states = [initial]
for candidate, gate in steps:
    states.append(gate*states[-1] + (1-gate)*candidate)

upstream = states[-1] - target
gradients = []
for i in reversed(range(len(steps))):
    candidate, gate = steps[i]
    gradients.append(upstream * (states[i] - candidate))
    upstream *= gate

answers = states[1], states[2], gradients[-1]""",
        trace(
            "0 -0.4\n0.25 -0.1\n0.75 0.5\n1 0.8",
            "Start at 0.8, use candidates −0.4, 0.2 and 0.6 and gates 0.25, 0.99 and 0.25. The states are −0.1, −0.097 and 0.42575. If the same gates instead weight the candidate, the states are 0.5, 0.203 and 0.30225. Check the convention before interpreting a gate near one.",
            (1, "The program fixes one old state and one candidate. Each run of the loop compares an alternative retention setting for the same input pair."),
            (2, "The loop includes both endpoints and two intermediate cases. It does not feed the previous output back as the next old state."),
            (3, "At z = 0.75 the old state contributes 0.6 and the candidate contributes −0.1. Their sum is 0.5. At z = 1 the entire old value survives."),
        ),
    ),
}
