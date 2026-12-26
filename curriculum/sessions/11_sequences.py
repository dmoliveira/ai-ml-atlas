from . import session, explain, worked, experiment, problem


SESSIONS = {
    "time-windows": session(
        "Build a supervised dataset from a sequence, timestamp each feature and label, and identify windows that would leak future information.",
        explain(
            "Make the forecast origin explicit",
            "Suppose a shop records demand once per hour. At time t you have a history through t and need an estimate for t + h. A window of width w uses readings from t − w + 1 through t, inclusive. The target is h steps after the last input. Write these indices down before constructing a table.",
            "A sequence of N observations indexed from zero has first possible origin w − 1 and last possible origin N − 1 − h. Counting both endpoints yields N − w − h + 1 windows when that value is positive. If you predict a whole future block, the last target still needs to fit before the end of the sequence.",
            "Two neighboring windows share w − 1 inputs. A random row split can let a model train on observations from the future of a validation decision. Order examples by the time at which predictions are made. Check the availability of every training label and every feature, including any published revisions.",
        ),
        worked(
            "Separate history, origin and target",
            "Take the nine counts [4, 7, 8, 2, 5, 9, 6, 3, 1]. Use a width of three and a horizon of two. All observations arrive immediately.",
            [
                "The first history is [4, 7, 8], ending at index 2. The target is at index 4, so it is 5. The intervening value 2 is neither an input nor the target for this row.",
                "The next history is [7, 8, 2]. Its origin is 3 and the target at 5 is 9. The two examples share readings 7 and 8.",
                "The final origin is 6. Its history is [5, 9, 6] and the target at 8 is 1. There are 9 − 3 − 2 + 1 = 5 valid examples.",
                "At origin 5, a training label must have index at most 5. Only the examples with origins 2 and 3 qualify. The example with origin 4 has an input history you can see, but its target at 6 is still unknown.",
            ],
            "A shared historical reading across two windows can be legitimate. The crucial question is whether each value was available when the prediction was issued. A split should reproduce the real timing of the task.",
        ),
        experiment(
            "How many examples survive a time cutoff?",
            "For nine readings, vary window width and horizon. Count all windows and those whose targets are already available at index five.",
            """N = 9
for width, horizon in [(3, 1), (3, 2), (3, 4), (5, 2)]:
    origins = range(width-1, N-horizon)
    usable = sum(t + horizon <= 5 for t in origins)
    print(width, horizon, len(origins), usable, sep=" | ")""",
            ("Width", "Horizon", "Windows", "Usable"),
            [(3, 1, 6, 3), (3, 2, 5, 2), (3, 4, 3, 0), (5, 2, 3, 0)],
            "Longer windows postpone the first prediction and longer horizons postpone the first label. The last two configurations have historical examples in the full file, yet none of their labels has arrived at the chosen cutoff.",
            "Change the availability rule to t + horizon + 1 <= 5. Interpret the extra unit as a reporting delay. Then move the cutoff to eight and identify which examples remain unavailable.",
        ),
        problem(
            "Audit a window built from delayed readings",
            "A forecast is issued at hour 10 for hour 13. A meter reports each reading one hour late. The model uses the latest four completed readings. List their timestamps. If the same delay applies to the target, when can you score the forecast and what is the latest training origin available at hour 10?",
            "An observation stamped t arrives at t + 1. A training row issued at u needs the target stamped u + 3.",
            "The latest usable reading is stamped 9. The input timestamps are 6, 7, 8 and 9. The label at 13 arrives at 14, so the assessment must wait until then.",
            "For training, u + 3 + 1 must be at most 10. The latest usable origin is 6. A data file sorted by target time alone would make the label at 10 look ready, even though it arrives at 11.",
        ),
    ),
    "seasonality": session(
        "Build a seasonal baseline at a fixed forecast origin and distinguish its errors from those of a forecast updated after each new observation.",
        explain(
            "A repeated pattern gives a serious baseline",
            "A seasonal pattern recurs at a known interval, such as the same hour every day or the same weekday every week. For a one-step prediction at time t, a seasonal naïve rule copies the observation at t − s. The last-value rule copies t − 1. Both are available without fitting a large model.",
            "At a fixed origin, only the completed history is known. For a forecast longer than a season, repeat the last complete season. A rolling forecast can replace those old values as new observations arrive. The two procedures use different information, so label the evaluation protocol before comparing their scores.",
            "A trend can make a seasonal copy systematically low or high. One candidate correction estimates the difference between two completed seasons and adds it to the next copy. This assumes the change continues. Test that assumption across several origins, including holidays and interruptions.",
        ),
        worked(
            "Forecast two seasons from one origin",
            "The last two completed cycles are [2, 6, 4] and [3, 7, 5]. The next six values turn out to be [4, 8, 6, 5, 9, 7]. The period is three.",
            [
                "At the fixed origin, repeat [3, 7, 5] twice. The first three errors are all one. The next three are all two. MAE is (3 × 1 + 3 × 2)/6 = 1.5.",
                "With a rolling one-step forecast, the first three predictions are unchanged. The last three now copy [4, 8, 6] as those observations become available. Every error equals one, so MAE is 1.",
                "Estimate a drift of one per season from the two historical cycles. At the fixed origin predict [4, 8, 6] and then [5, 9, 7]. This happens to be exact.",
                "If the rise stopped after the first cycle, the last three drift forecasts would each be one too high. The perfect score depended on the trend continuing.",
            ],
            "For a real six-step forecast, the rolling score answers a different question. Compare all models with the same origin, horizon and schedule for incorporating new labels.",
        ),
        experiment(
            "What if the trend changes direction?",
            "Use the two original historical cycles. Evaluate a seasonal copy and a drift-corrected copy under three possible futures.",
            """last = [3, 7, 5]
plain = last * 2
adjusted = [x+t for t in [1, 2] for x in last]
for trend in [-1, 0, 1]:
    actual = [x+t*trend for t in [1, 2] for x in last]
    def mae(pred):
        return sum(abs(x-y) for x, y in zip(actual, pred)) / 6
    print(trend, f"{mae(plain):.1f}", f"{mae(adjusted):.1f}",
          sep=" | ")""",
            ("Rise per cycle", "Copy MAE", "Drift MAE"),
            [(-1, "1.5", "3.0"), (0, "0.0", "1.5"), (1, "1.5", "0.0")],
            "The correction wins when the historical rise continues. It doubles the error when the trend reverses. These are controlled futures with the same within-cycle pattern. A real holiday can also change that pattern.",
            "Test a trend of 0.5 and locate the tie. Change only the first value in the next cycle to simulate a holiday and compare the errors by horizon.",
        ),
        problem(
            "Detect a look-ahead error in a seasonal forecast",
            "At the end of a day, the last complete three-hour cycle was [10, 4, 7]. A colleague forecasts six hours as [10, 4, 7, 12, 5, 9]. The first three actual readings are [12, 5, 9]. Explain the problem and compute the fixed-origin MAE if the next cycle repeats [12, 5, 9].",
            "Check which values were known at the initial origin. A seasonal copy repeats the most recent complete cycle.",
            "The final three forecasts use actual values that arrived after the origin. They would be legitimate for a rolling one-step evaluation. The fixed-origin rule predicts [10, 4, 7, 10, 4, 7].",
            "Each cycle has misses 2, 1 and 2. The six errors total 10, giving MAE 10/6 ≈ 1.67. The rolling procedure would have MAE 5/6 ≈ 0.83 because it learns the new pattern before the second cycle.",
        ),
    ),
    "frequencies": session(
        "Locate a frequency in a discrete spectrum, explain aliasing from sampled values and distinguish sampling rate from observation duration.",
        explain(
            "A sequence of samples can hide the original speed",
            "A cosine at frequency f cycles per second has value cos(2πft) at time t. Sampling at rate fₛ records the values at t = j/fₛ. Adding an integer multiple of fₛ to f adds a whole number of cycles at each sample. The sampled values stay the same. Cosine also has the same value at opposite angles.",
            "For a signal known to be band-limited below half the sampling rate, that half-rate is the Nyquist boundary. Components above it can fold into the observed range. An analog low-pass filter before sampling can suppress frequencies that would otherwise appear at the wrong frequency.",
            "The discrete Fourier transform compares N samples with waves having k whole cycles in the observation window. Adjacent bins are separated by fₛ/N = 1/T where T = N/fₛ. A longer window gives closer bins. A tone between bins generally spreads energy across them, so the strongest bin is only an estimate of its frequency.",
        ),
        worked(
            "A 7 Hz signal looks like a 3 Hz signal",
            "Collect 20 samples at 10 per second. Compare cosines at 7 Hz and 3 Hz with the same starting phase of zero.",
            [
                "At sample j the first angle is 2π × 7j/10. Subtract 2πj to get −2π × 3j/10. Cosine is even, so this is the same sampled value as the 3 Hz cosine.",
                "The observation window is 20/10 = 2 seconds. Bin spacing is 0.5 Hz. The apparent 3 Hz tone occupies bin 6 in a one-sided spectrum.",
                "The two sequences are identical, so collecting more samples at the same rate cannot distinguish these two candidates. A longer window does improve resolution between other nearby frequencies.",
                "At 20 samples per second the 7 Hz signal lies below the 10 Hz boundary. With 40 samples the window still lasts two seconds. The bin spacing stays 0.5 Hz and the tone appears at bin 14.",
            ],
            "The alias calculation here uses a zero-phase cosine. Other phases can require a sign change in the phase when the frequency reflects. Record the sampling times as well as the sample values.",
        ),
        experiment(
            "Recover a peak by comparing sine and cosine waves",
            "Generate a 7 Hz cosine. Measure the strongest nonzero Fourier bin at several rates over a two-second window. Predict which apparent frequencies will appear.",
            """from math import cos, sin, pi
for rate in [8, 10, 12, 16, 20]:
    n = 2 * rate
    signal = [cos(2*pi*7*j/rate) for j in range(n)]
    def power(k):
        angles = [2*pi*k*j/n for j in range(n)]
        real = sum(x*cos(a) for x, a in zip(signal, angles))
        imag = sum(x*sin(a) for x, a in zip(signal, angles))
        return real**2 + imag**2
    peak = max(range(1, n//2+1), key=power)
    print(rate, peak, f"{peak*rate/n:g}", sep=" | ")""",
            ("Samples/s", "Peak bin", "Apparent Hz"),
            [(8, 2, 1), (10, 6, 3), (12, 10, 5), (16, 14, 7), (20, 14, 7)],
            "At rates 8, 10 and 12, the apparent frequencies are the differences between the rate and seven. At 16 and 20 the original tone is visible. The code uses a direct sum to make each comparison explicit. The ratio between neighboring bin frequencies is not fixed, but the spacing stays at 0.5 Hz.",
            "Replace seven with 7.25 and inspect the powers of nearby bins. Increase the window from two to four seconds. Which settings now capture an integer number of cycles?",
        ),
        problem(
            "Choose a sampling plan",
            "You want to distinguish tones at 18 Hz and 18.5 Hz with bins no farther apart than 0.25 Hz. A device can sample at 40 or 80 Hz. Assume no higher-frequency components. Find the minimum duration and sample count at each rate. Can extra sampling speed alone improve bin spacing at the same duration?",
            "Use T = N/fₛ and bin spacing 1/T. Check that both tones fall below half the chosen rate.",
            "Both rates place 18.5 Hz below the Nyquist boundary. A spacing of 0.25 Hz requires at least four seconds. This means 160 samples at 40 Hz or 320 samples at 80 Hz.",
            "At either rate the two tones occupy bins 72 and 74 over a four-second window. Doubling the rate and the number of samples together keeps the spacing fixed. Resolving real tones also depends on noise, relative amplitudes and windowing.",
        ),
    ),
    "rolling-origin": session(
        "Design a time-ordered backtest with delayed labels, compare growing and rolling histories and report error by forecast horizon.",
        explain(
            "Replay the decision, including the information delay",
            "A rolling-origin evaluation chooses several historical decision times. At each origin, fit using only examples whose labels have arrived, construct inputs as they existed then and issue a forecast. Save the prediction before revealing the outcome. Move the origin forward and repeat the same procedure.",
            "An expanding window keeps every eligible training example. A sliding window uses only the latest eligible examples. Expanding windows offer more data. A sliding window can adapt faster after a change in demand. These policies have different effects even when the prediction algorithm is identical.",
            "Report the horizon and retraining frequency. If a team issues forecasts for the next four hours from one origin, it cannot use the first hour’s actual value to predict the fourth. Backtests with repeated forecast origins can share target observations, so their errors are often dependent.",
        ),
        worked(
            "Simulate a change in the underlying demand",
            "Hourly values at indices 0 through 6 are [2, 2, 2, 8, 8, 8, 8]. At each origin, predict the next hour with the mean of all available values or the mean of the last two. Assume immediate observations.",
            [
                "At origin 2 both models see only twos. Both predict 2 for hour 3. The first high reading produces a miss of six for each.",
                "At origin 3 the expanding mean is (2 + 2 + 2 + 8)/4 = 3.5. The sliding mean is (2 + 8)/2 = 5. The next target is 8. The errors are 4.5 and 3.",
                "At origin 4 the expanding mean is 22/5 = 4.4 and the sliding mean is 8. The next errors are 3.6 and zero.",
                "At origin 5 the expanding mean is 30/6 = 5 and the sliding mean stays at 8. Over all four decisions, the MAEs are 17.1/4 = 4.275 and 9/4 = 2.25.",
            ],
            "A short history adapts quickly to the sustained rise. If the first eight were an isolated spike, that same responsiveness could hurt the next prediction. Test both regimes before choosing a window.",
        ),
        experiment(
            "When does a shorter history help?",
            "Use the same three initial readings. Compare four one-step forecasts for a sustained change, an isolated peak and alternating demand.",
            """for name, future in [("Shift", [8, 8, 8, 8]),
                     ("Spike", [8, 2, 2, 2]),
                     ("Alternating", [8, 2, 8, 2])]:
    series = [2, 2, 2] + future
    errors = [[], []]
    for i in range(3, 7):
        history = series[:i]
        for j, data in enumerate([history, history[-2:]]):
            errors[j].append(abs(series[i] - sum(data)/len(data)))
    print(name, *(f"{sum(e)/len(e):.3f}" for e in errors),
          sep=" | ")""",
            ("Pattern", "Expanding", "Last two"),
            [("Shift", "4.275", "2.250"), ("Spike", "2.425", "3.000"),
             ("Alternating", "3.575", "3.750")],
            "The shorter history responds to the new level quickly. After a single spike it keeps forecasting too high for two decisions. A long history dilutes the spike. The small difference on the alternating sequence is a reason to investigate a period-two seasonal baseline.",
            "Replace history[-2:] with history[-1:] and compare. Add a rule that copies the value two hours earlier. Evaluate it at the same four origins and report which scenario benefits most.",
        ),
        problem(
            "Handle overlapping targets",
            "At times 4, 5 and 6 a model issues forecasts for horizons one and two. The label for each target arrives one time step after the event. List all target times, identify repeated targets and find which of these predictions can be scored by time 7.",
            "At origin t and horizon h, the event occurs at t + h and its label arrives at t + h + 1.",
            "The target pairs are (5, 6), (6, 7) and (7, 8). Targets 6 and 7 each occur twice with different horizons. The three pairs become available at (6, 7), (7, 8) and (8, 9).",
            "At time 7 the forecasts for target 5 and both forecasts for target 6 can be scored. Three predictions remain pending. Report the horizon-specific counts and wait for the remaining labels before comparing full-period scores. Treat the two errors on target 6 as related observations.",
        ),
    ),
    "recurrent-state": session(
        "Unroll a recurrent update and measure how strongly an earlier input can affect a later prediction.",
        explain(
            "Reuse a rule across time",
            "A recurrent model carries a state from one time step to the next. A scalar example is hₜ = ahₜ₋₁ + xₜ. The previous state summarizes the past, and the input adds new information. The same parameter a is reused at every step, regardless of sequence length.",
            "Substitute the previous update repeatedly. After three steps, h₃ = a³h₀ + a²x₁ + ax₂ + x₃. Each extra step multiplies the contribution of an existing input by a. For |a| below one the influence fades. A negative a reverses the sign at every step.",
            "The derivative of hₜ with respect to an input k steps earlier is aᵏ. Backpropagation through time also multiplies local derivatives along a path. In nonlinear networks those factors vary with the state. Small products can make long dependencies hard to learn, while large ones can cause unstable updates.",
        ),
        worked(
            "Trace the same pulse through three memories",
            "Start at zero. The first input is 8 and the next three are zero. Compare a = 0.5, a = −0.5 and a = 1.2.",
            [
                "All three states start at 8 after the first input. With a = 0.5, the following states are 4, 2 and 1. The final value retains one eighth of the initial pulse.",
                "With a = −0.5, the states are −4, 2 and −1 after that first input. The magnitude decays at the same rate, but the sign alternates.",
                "With a = 1.2, the states become 9.6, 11.52 and 13.824. A zero input does not stop this growth.",
                "If the final prediction is the state itself, the three derivatives with respect to x₁ are 0.125, −0.125 and 1.728. Multiplying each by the original pulse recovers the three final states.",
            ],
            "A state can also carry information across sequence boundaries by mistake. Reset it when independent sequences begin, or document the reason for passing it forward.",
        ),
        experiment(
            "How much of the first reading remains?",
            "Inject one unit at step one and nothing afterward. Inspect its contribution after five and twenty further updates.",
            """for a in [0.5, 0.9, 1.0, 1.1]:
    state = 1
    for step in range(20):
        state *= a
        if step == 4:
            early = state
    print(a, f"{early:.5f}", f"{state:.5f}", sep=" | ")""",
            ("Memory", "After 5", "After 20"),
            [(0.5, "0.03125", "0.00000"), (0.9, "0.59049", "0.12158"),
             (1.0, "1.00000", "1.00000"), (1.1, "1.61051", "6.72750")],
            "The first final value is about 0.000000954. It rounds to zero in the table. A small change from 0.9 to 1.1 flips decay into growth. At one, an isolated pulse stays constant. Repeated inputs would accumulate rather than decay.",
            "Print the final state in scientific notation. Replace the zero input by one at every step and test a = 0.5. Predict the long-run state by solving h = 0.5h + 1.",
        ),
        problem(
            "Recover a forgotten input",
            "A recurrence has a = 0.5, h₀ = 2 and inputs [3, −2, 4]. Find the final state. How much would you need to increase the first input to raise the final state by one? Compare this with changing only the last input.",
            "The first input is multiplied by a twice before the third state. The final input enters directly.",
            "The states are 0.5 × 2 + 3 = 4, then 0.5 × 4 − 2 = 0, then 0.5 × 0 + 4 = 4. The final state is four.",
            "A change Δ in the first input contributes 0.25Δ to the final state, so increasing it by four raises the result by one. The last input requires an increase of just one. The same model gives the most recent observation four times the sensitivity of the earliest one in this sequence.",
        ),
    ),
    "gated-memory": session(
        "Unroll a gated state update, compute each candidate’s effective weight and explain why a gate can shorten or extend memory.",
        explain(
            "Let the input decide how much to keep",
            "A fixed recurrence applies the same memory coefficient at every step. A gated model can use a different retention fraction zₜ depending on the current input and previous state. In this lesson, zₜ near one preserves the old value and zₜ near zero selects the new candidate. Check the convention when reading another implementation.",
            "When the old state and candidate are fixed, the update is a convex combination. Its result lies between the two. Over several steps, the weight of the initial state is the product of all retention gates. The weight of candidate j is its insertion fraction 1 − zⱼ times the product of the later retention gates.",
            "The calculation describes a fixed sequence of gates and candidates. In a trained recurrent network they can depend on the old state. The full gradient then includes paths through the gate and candidate computations. The direct retention path helps explain how a model can preserve information, but it is only one part of the derivative.",
        ),
        worked(
            "Account for three competing pieces of information",
            "Start with h₀ = 10. The first candidate is 2 with retention 0.75. The second candidate is 6 with retention 0.5.",
            [
                "At the first step, h₁ = 0.75 × 10 + 0.25 × 2 = 8. The second step gives h₂ = 0.5 × 8 + 0.5 × 6 = 7.",
                "Expand h₁ inside h₂. The initial state receives weight 0.5 × 0.75 = 0.375. Candidate one gets 0.5 × 0.25 = 0.125. Candidate two gets 0.5.",
                "The weights sum to one. The contributions are 3.75, 0.25 and 3, which add to 7. The first candidate’s initial weight was halved by the second retention gate.",
                "Set the last gate to zero. The final state becomes 6 and both earlier contributions vanish. Set it to one and the final state stays at 8 regardless of the second candidate.",
            ],
            "A gate operating near a boundary can protect an old state or replace it decisively. A small change in a gate at a critical time can have a large effect on what survives.",
        ),
        experiment(
            "Compare retention schedules with the same total memory",
            "The first three schedules retain one quarter of the initial state. Change when that retention occurs and compare the contribution of each candidate.",
            """for z1, z2 in [(0.5, 0.5), (0.25, 1), (1, 0.25), (0, 0.5)]:
    old = z1*z2
    first = (1-z1)*z2
    second = 1-z2
    h = old*10 + first*2 + second*6
    print(f"{z1:g},{z2:g}", f"{old:g}", f"{first:g}",
          f"{second:g}", f"{h:g}", sep=" | ")""",
            ("Gates", "Old", "First", "Second", "State"),
            [("0.5,0.5", 0.25, 0.25, 0.5, 6), ("0.25,1", 0.25, 0.75, 0, 4),
             ("1,0.25", 0.25, 0, 0.75, 7), ("0,0.5", 0, 0.5, 0.5, 4)],
            "The first three rows all retain 0.25 of the old state. Their final states differ because they allocate the remaining weight differently. The second schedule freezes the first update, while the third postpones the entire change.",
            "Replace the two candidates by the same value. Which schedules now agree? Then compute the effective weights of a third candidate with a retention gate of 0.8.",
        ),
        problem(
            "Design a gate to reach a target state",
            "The previous state is 8 and the candidate is 2. Find the gate that yields state 5. Can any valid gate yield 10? If the state is then updated with candidate 9 and retention 0.75, compute the final state and the effective weight of the initial 8.",
            "Solve 8z + 2(1 − z) = 5. A retention fraction must stay between zero and one.",
            "The first state is 2 + 6z. Setting it to five gives z = 0.5. A value of 10 would require z = 8/6, outside the allowed interval. A convex combination stays between 2 and 8.",
            "The second state is 0.75 × 5 + 0.25 × 9 = 6. The initial state has effective weight 0.5 × 0.75 = 0.375. The first candidate has weight 0.375 and the last has weight 0.25. Their contributions add to 3 + 0.75 + 2.25 = 6.",
        ),
    ),
}
