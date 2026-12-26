from curriculum import L

title = "Time series & sequences"
summary = "Build forecasts that respect time and trace what a recurrent state remembers."
libraries = ["pandas", "SciPy", "scikit-learn", "PyTorch"]
requires = [3, 5, 9]
reading = [
    ["Forecasting · Time series cross-validation", "https://otexts.com/fpp3/tscv.html"],
    ["PyTorch · Recurrent layers", "https://docs.pytorch.org/docs/stable/generated/torch.nn.GRU.html"],
    ["SciPy · Periodogram", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html"],
]
project = "Forecast an hourly load curve"
brief = "A campus compute cluster has daily cycles and a rising workload. Compare yesterday’s reading, a regularized lag model and a small recurrent model without seeing future values."
milestones = [
    "Inspect the training periodogram and identify a daily cycle. Check that each window ends before its target.",
    "Compare a seasonal baseline, ridge and a GRU on the same later hours. Define whether true earlier test readings are available.",
    "Inject a level shift. Plot rolling error before and after and explain when a retraining trigger should fire."
]
lessons = [
    L("time-windows", "Cut windows without looking ahead",
      "A sensor stream becomes a supervised dataset when you pair a window of history with a future target. First say exactly when a prediction is made. A future value can enter a feature through an innocent looking shift or centered average.",
      "Use a window ending at time t and a target at t plus the forecast horizon. Overlapping windows share observations, so random splits can leak future regimes. Respect any delay between an event and when its measured value becomes available.",
      "number of windows = N − window length − horizon + 1",
      "For 8 readings, a window of 3 and horizon 2, the first inputs are indices 0, 1, 2 and the target is index 4. The final target is index 7. Four valid examples fit.",
      """series = [10, 12, 14, 13, 17, 16, 19, 18]
width, horizon = 3, 2
for end in range(width-1, len(series)-horizon):
    print(series[end-width+1:end+1], "predicts", series[end+horizon])""",
      "Use horizon one and draw a timeline. Now assume a one-hour sensor delay. Decide which latest value is really observable.",
      ("Which feature leaks into a forecast of tomorrow from today?", "A centered mean that includes tomorrow", "Yesterday’s final reading", "Tomorrow’s known day of week", "Calendar facts can be known in advance. A centered window that uses the future target contains information unavailable at decision time."),
      [(f"Use {n} observations, history length {w} and horizon {h}. How many complete stride-one examples fit?", n-w-h+1, f"The earliest target has index {w+h-1}. Count from there to index {n-1}, inclusive.") for n,w,h in ((12,4,1),(20,5,3),(24,12,2),(9,3,4))]),

    L("seasonality", "Beat a seasonal baseline",
      "Yesterday at this hour can be an excellent forecast of demand. A seasonal naive rule copies the most recent observation from the matching point of a cycle. It forces complex models to demonstrate value beyond simply recognizing the calendar.",
      "Compare against both persistence and seasonal persistence on identical timestamps. A weekly pattern may coexist with daily cycles. Holidays, missing observations and changes in clock time can break positional indexing. Verify that one row really represents one fixed interval.",
      "one-step seasonal forecast for time t = yₜ₋ₛ",
      "For a period of 3 and values [4, 8, 2, 5, 9, 3], forecasts for the last three are [4, 8, 2]. Each misses by one. Copying the immediately previous value misses by 3, 4 and 6.",
      """x, period = [4, 8, 2, 5, 9, 3], 3
for lag in [1, period]:
    errors = [abs(x[t]-x[t-lag]) for t in range(period,len(x))]
    print(lag, errors, "MAE", sum(errors)/len(errors))""",
      "Add a sudden level change to the final cycle. Find a shift large enough that persistence becomes competitive and explain the tradeoff.",
      ("What should be fixed when comparing the two lag rules?", "Forecast origin, horizon and scored timestamps", "The number of source-code lines", "The values they predict", "A longer lag loses some initial targets. Compare only the common forecast period to avoid changing its difficulty."),
      [(f"A signal repeats every {s} samples. For a one-step seasonal forecast at index {t}, which earlier index do you copy?", t-s, f"Move one complete period back from {t}.") for t,s in ((37,24),(15,7),(50,12),(31,5))]),

    L("frequencies", "See cycles in the spectrum",
      "A waveform can be described by how strongly it aligns with sine and cosine waves of different frequencies. The discrete Fourier transform collects those alignments. Large magnitudes often reveal repeating patterns that are hard to spot in a noisy trace.",
      "For equally spaced samples the bin spacing is the sampling rate divided by the sample count. Real signals have mirrored negative frequencies. Frequencies beyond half the sampling rate can alias. A finite window can smear a frequency across bins.",
      "frequency of bin k = k × sample rate / N",
      "With 32 samples at 16 samples per second, bins are 0.5 hertz apart. Bin 6 corresponds to 3 hertz. A signal with exactly six cycles in the observation window lands on that bin.",
      """from math import sin, pi
from cmath import exp
N, rate = 32, 16
x = [sin(2*pi*3*t/rate) for t in range(N)]
def magnitude(k):
    return abs(sum(v*exp(-2j*pi*k*t/N) for t,v in enumerate(x)))
peak = max(range(N//2+1), key=magnitude)
print(peak, "frequency", peak*rate/N)""",
      "Try a 3.25 hertz tone and inspect neighboring bins. Then try 13 hertz and explain why its sampled magnitude peak can resemble 3 hertz.",
      ("With fixed sample rate, what halves the spacing between bins using additional real observations?", "Double the observation duration", "Double every amplitude", "Reverse the sample order", "Twice as many samples at the same rate halve the bin spacing. Padding with zeros alone does not add observations."),
      [(f"A transform uses {n} samples at {r} Hz. What frequency in Hz does bin {k} represent?", k*r/n, f"Multiply bin {k} by the spacing {r/n:g} Hz.") for n,r,k in ((64,32,5),(100,50,12),(128,64,8),(40,80,7))]),

    L("rolling-origin", "Walk a test forward",
      "A realistic forecast evaluation repeats the exact decision made in operation. Fit on the past, forecast the next period and move the origin forward. Keeping the time order exposes drift that a shuffled experiment can hide.",
      "An expanding window keeps all available history. A sliding window drops older examples to adapt faster. For longer horizons, purge training labels whose observation times exceed the current origin. Distinguish rolling one-step forecasts from a single forecast of an entire future block.",
      "at each origin, latest training label time ≤ decision time",
      "From six observations and three initial training values, the forecast targets have indices 3, 4 and 5. After scoring index 3, its actual value may be used for the next fit if it has arrived.",
      """from statistics import mean
y = [4, 6, 8, 12, 14, 16]
for t in range(3, len(y)):
    print(t, "actual", y[t], "expanding", mean(y[:t]),
          "recent", mean(y[t-3:t]))""",
      "Compare mean absolute errors. Add a sharp level shift, then a reversal. Which window length would you select using only the earlier origins?",
      ("What makes a rolling one-step test easier than one fixed multi-step forecast?", "It may use newly observed values as time advances", "It can read the current answer first", "It ignores the forecast horizon", "Information arriving between decisions is legitimate for rolling operation. It would be future information for a single earlier batch forecast."),
      [(f"Starting with {w} training points in a series of {n}, how many one-step forecasts are scored when advancing one at a time?", n-w, f"The first {w} points supply context. Each of the remaining {n-w} becomes a target once.") for n,w in ((30,10),(12,5),(100,75),(21,8))]),

    L("recurrent-state", "Carry a hidden state",
      "A recurrent model processes one observation at a time while carrying a state. The same transition function is reused at every step. The state is a compressed summary of the history, so its behavior depends on what it is trained to retain.",
      "A simple scalar recurrence already illustrates fading memory. Repeated multiplication by a number smaller than one attenuates old contributions. In a nonlinear recurrent network the corresponding derivatives include activation slopes, which can make long-range learning difficult.",
      "hₜ = a hₜ₋₁ + xₜ",
      "For a = 0.5, state initially zero and inputs [8, 0, 0], the states are 8, 4 and 2. A unit change to the first input affects the final state by 0.25.",
      """def states(seq, a):
    h = 0
    for x in seq:
        h = a*h + x
        yield h

for a in [0.5, 1, 1.5]:
    print(a, list(states([8,0,0,0,0], a)))""",
      "Run the same sequence backward and compare final states. Explain why processing a stream twice without resetting state can change results.",
      ("With a = 0, what does the state store?", "Only the current input", "The complete sum of past inputs", "A fixed average of all future inputs", "The previous state is multiplied by zero. No earlier signal survives this recurrence."),
      [(f"A state is {x}. Two zero inputs follow with recurrence h ← 0.5h + xₜ. What is the final state?", x/4, f"Two halvings multiply the original state by one quarter.") for x in (4,8,18,32)]),

    L("gated-memory", "Gate information flow",
      "A gated recurrent unit learns how much old state to carry forward and how much new candidate information to use. It can keep a signal through uninformative steps and update quickly when context changes.",
      "We use the PyTorch convention in which a large update gate retains the old state. A separate reset gate affects how a candidate uses history. During training, gradients flow through the unrolled sequence. Truncation limits memory cost but shortens direct credit assignment.",
      "hₜ = zₜ hₜ₋₁ + (1 − zₜ) candidateₜ",
      "Let the old state be 0.8 and the candidate −0.4. With z = 0.75 the result is 0.6 − 0.1 = 0.5. With z = 0 it would immediately become −0.4.",
      """old, candidate = 0.8, -0.4
for z in [0, 0.25, 0.75, 1]:
    print(z, round(z*old + (1-z)*candidate, 3))""",
      "Use a sequence of three candidate values and one gate close to one. Compare with a different convention in which the gate weights the candidate.",
      ("In the stated convention, which z most strongly retains the old value?", "0.99", "0.5", "0.01", "The old state’s coefficient is z. Always check the convention when moving between derivations and libraries."),
      [(f"The old scalar is {a}, the candidate is {b} and z = 0.75. What is the updated state?", .75*a+.25*b, f"Take three quarters of {a} and one quarter of {b}.") for a,b in ((.8,0),(.4,.8),(-.8,.4),(0,1))])
]
