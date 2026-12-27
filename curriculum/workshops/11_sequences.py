from . import workshop


WORKSHOPS = {
    "time-windows": workshop(
        "NumPy", "Count eligible training windows at a fixed forecast horizon",
        (
            "A meter records one value per hour from hour zero through hour eleven. At hour eight you want to fit a model that predicts two hours beyond the last input. A training example is usable only when its target has already arrived.",
            "For a history of length L, a window of L + 2 consecutive positions contains the inputs, an intervening hour and the target. Use sliding_window_view on the timestamps. Keep the first L entries as inputs and the last entry as the target time.",
            "Filter by target time, including hour eight. Count the usable examples and record the most recent input hour among them. Keeping the timestamps next to the values makes the cutoff easy to inspect.",
        ),
        ("History", "Training examples", "Latest input hour"),
        [("3 hours", 5, 6), ("5 hours", 3, 6), ("7 hours", 1, 6)],
        (
            "Which is the longest history that still provides at least three training examples at hour eight?",
            "With five inputs the first eligible target is at hour six. The next two are at seven and eight.",
            "5 hours",
            "The three histories run from zero through four, one through five and two through six. Their targets are six, seven and eight. The seven-hour history has only one eligible example because its first target arrives at eight.",
            "All three choices share the same last input hour, six. You can use later readings for a new forecast at hour eight. Their two-hour-ahead targets are still unavailable for training.",
        ),
        (
            "Suppose target labels arrive one hour late. Keep the forecast horizon fixed. Which tested history still has at least three examples?",
            "At hour eight, the latest available label is for hour seven. The counts become four, two and zero. Only the three-hour history qualifies. The latest input of any eligible example now comes from hour five.",
        ),
        """import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

hours = np.arange(12)
horizon = 2
rows = []
for length in (3, 5, 7):
    windows = sliding_window_view(hours, length + horizon)
    eligible = windows[windows[:, -1] <= 8]
    inputs = eligible[:, :length]
    rows.append((f"{length} hours", len(inputs), inputs[-1, -1]))""",
    ),
    "seasonality": workshop(
        "pandas", "Estimate a seasonal baseline with a changing level",
        (
            "A server reports demand in four time slots per day. Day one gives 8, 10, 14, 12 and day two gives 9, 11, 15, 13. Day three is held out for evaluation. All four forecasts must be available at the end of day two.",
            "Compare a constant forecast from the last reading, a repeat of day two and a repeat adjusted by the mean increase from day one to day two. Reset the pandas index for each day so that subtraction pairs matching time slots.",
            "Measure average absolute error and signed bias, defined here as forecast minus actual. The held-out readings are 10, 12, 16, 14. A small signed bias can mask errors in individual slots.",
        ),
        ("Forecast", "Mean absolute error", "Signed bias"),
        [("Last reading", 2, 0), ("Repeat day", 1, -1), ("Repeat + drift", 0, 0)],
        (
            "Which forecast captures both the four-slot pattern and the day-to-day change?",
            "Every slot gained one unit from the first day to the second. Add this average increment to the second day’s pattern.",
            "Repeat + drift",
            "The drift estimate is (1 + 1 + 1 + 1)/4 = 1. Adding one to each day-two reading gives the four held-out values exactly.",
            "The constant forecast of thirteen also has zero bias. Its signed errors are +3, +1, −3 and −1, so its mean absolute error is two. The plain seasonal forecast misses each slot by one unit in the same direction.",
        ),
        (
            "Change the held-out day to 9, 11, 15, 13. Which model wins if the increase stops?",
            "Repeating day two now gives zero error. The drift correction overpredicts every value by one, while the constant forecast has mean absolute error two. Compare multiple forecast origins before relying on a trend estimated from just two cycles.",
        ),
        """import pandas as pd

series = pd.Series([8, 10, 14, 12, 9, 11, 15, 13, 10, 12, 16, 14])
day1, day2, actual = (series.iloc[i:i+4].reset_index(drop=True) for i in (0, 4, 8))
drift = (day2 - day1).mean()
rows = []
for name, forecast in [
    ("Last reading", day2.iloc[-1]), ("Repeat day", day2),
    ("Repeat + drift", day2 + drift),
]:
    errors = forecast - actual
    rows.append((name, errors.abs().mean(), errors.mean()))""",
    ),
    "frequencies": workshop(
        "SciPy", "Distinguish a denser Fourier grid from a longer recording",
        (
            "A sensor captures sixteen samples of a 3.5 Hz sinusoid at sixteen samples per second. The recording spans one second of sample intervals. A sixteen-point transform evaluates the spectrum at integer frequencies, missing the true peak between bins.",
            "Use scipy.fft.rfft with three transform lengths. A length larger than the input appends zeros before transforming. The frequency grid from rfftfreq has spacing equal to the sample rate divided by the transform length.",
            "Record the grid spacing and the frequency with the largest magnitude. Every run uses the same sixteen measured values. Zero padding gives more samples of the same spectrum.",
        ),
        ("FFT length", "Bin spacing (Hz)", "Peak frequency (Hz)"),
        [("16 points", 1, 3), ("32 points", 0.5, 3.5), ("64 points", 0.25, 3.5)],
        (
            "Which is the shortest transform that places a bin at the true frequency of this signal?",
            "A spacing of 0.5 Hz puts 3.5 Hz at bin seven. A spacing of 1 Hz puts it halfway between two bins.",
            "32 points",
            "A 32-point grid has spacing 16/32 = 0.5 Hz. Its largest magnitude is at 3.5 Hz. Doubling the length again halves the spacing and still reports the same peak here.",
            "This improvement in locating a single peak uses the same one-second recording. To distinguish two nearby tones, the duration and the shape of the analysis window matter. Appending zeros cannot replace new observations.",
        ),
        (
            "Record 32 real samples at the same rate and use a 32-point FFT. How does that compare to padding the original signal to 32 points?",
            "Both grids have spacing 0.5 Hz. The longer recording covers two seconds and seven full cycles. Its spectral peak is narrower for this rectangular observation window. The padded version covers only one second of the underlying signal.",
        ),
        """import numpy as np
from scipy.fft import rfft, rfftfreq

rate = 16
t = np.arange(16) / rate
signal = np.sin(2 * np.pi * 3.5 * t)
rows = []
for size in (16, 32, 64):
    grid = rfftfreq(size, d=1 / rate)
    magnitude = np.abs(rfft(signal, n=size))
    rows.append((f"{size} points", grid[1], grid[magnitude.argmax()]))""",
    ),
    "rolling-origin": workshop(
        "scikit-learn", "Refit a local trend after a change in demand",
        (
            "Demand grows by one unit per hour for six hours. At hour six the level jumps to twelve and the slope doubles. You need a forecast for each of hours eight through eleven, using only observations available before that hour.",
            "At each origin refit a linear regression of demand on the hour number. Use the most recent two, four or eight observations. The short window reacts quickly. A longer window also includes observations from the earlier regime.",
            "For each history length calculate the mean and the largest absolute forecast error across the four origins. Every model predicts the same four hours, so differences reflect the choice of history.",
        ),
        ("Training history", "Mean error", "Largest error"),
        [("2 hours", 0, 0), ("4 hours", 0.625, 1.5), ("8 hours", 0.8661, 1.9286)],
        (
            "Which history minimizes average absolute error if a fit must use at least four observations?",
            "The two-hour fit follows the new slope exactly, but it fails the minimum sample requirement. Compare the other two fits on the same hours.",
            "4 hours",
            "The four-hour history contains old observations at the first two origins. From hour ten onward all four training points follow the same straight line. The four absolute errors are 1, 1.5, 0 and 0, for a mean of 0.625.",
            "With eight observations the old regime affects every forecast in the evaluation period. The mean error stays higher. In a noisy series a two-observation trend can react strongly to a single unusual value.",
        ),
        (
            "Add two units to the observation at hour seven. Refit the two-hour model for hour eight. What does it predict?",
            "The last two values are now twelve and sixteen. Extrapolating the slope of four gives twenty instead of the actual sixteen. The error of four illustrates how short windows amplify a temporary disturbance.",
        ),
        """import numpy as np
from sklearn.linear_model import LinearRegression

demand = np.array([2, 3, 4, 5, 6, 7, 12, 14, 16, 18, 20, 22])
hours = np.arange(len(demand)).reshape(-1, 1)
rows = []
for length in (2, 4, 8):
    errors = []
    for target in range(8, 12):
        history = slice(target - length, target)
        model = LinearRegression().fit(hours[history], demand[history])
        forecast = model.predict(hours[target:target+1])[0]
        errors.append(abs(forecast - demand[target]))
    rows.append((f"{length} hours", np.mean(errors), max(errors)))""",
    ),
    "recurrent-state": workshop(
        "PyTorch", "Measure a pulse’s influence through an unrolled recurrent cell",
        (
            "A scalar recurrent network receives a pulse of 0.5 followed by four zeros. Its initial hidden state is zero. Use a ReLU cell without bias, with an input weight of one and a positive recurrent weight a.",
            "All states in this experiment stay positive. The first state equals the pulse and the next four transitions multiply it by a. The final state is 0.5 × a⁴. Its derivative with respect to the pulse is a⁴.",
            "Run an RNNCell one step at a time. Use autograd to measure the derivative of the final state with respect to the first input. Compare the sensitivity of the final state with its actual magnitude.",
        ),
        ("Recurrent weight", "Final state", "Pulse gradient"),
        [("a = 0.5", 0.0312, 0.0625), ("a = 1", 0.5, 1), ("a = 2", 8, 16)],
        (
            "Which setting preserves the pulse and gives a unit gradient across all four later transitions?",
            "For this positive pulse every ReLU has derivative one. Consider what happens to the product of recurrent weights.",
            "a = 1",
            "Each transition passes its input state through unchanged. The final value is 0.5 and its derivative with respect to the pulse is one. With a = 0.5 the gradient falls to 1/16. With a = 2 it grows to 16.",
            "This single path illustrates why long chains of recurrent updates can produce vanishing or exploding gradients. The result depends on the active region of the nonlinearity as well as the recurrent weight.",
        ),
        (
            "Use a pulse of −0.5 with a = 1. What happens to the final state and its gradient?",
            "The first ReLU clips the negative input to zero. Each later state stays at zero and the derivative of the final output with respect to the pulse is zero. A unit recurrent weight alone cannot preserve a signal outside the active region.",
        ),
        """import torch
from torch import nn

rows = []
for a in (0.5, 1, 2):
    cell = nn.RNNCell(1, 1, bias=False, nonlinearity="relu")
    with torch.no_grad():
        cell.weight_ih.fill_(1)
        cell.weight_hh.fill_(a)
    pulse = torch.tensor([[0.5]], requires_grad=True)
    state = cell(pulse, torch.zeros_like(pulse))
    for _ in range(4):
        state = cell(torch.zeros_like(pulse), state)
    state.sum().backward()
    rows.append((f"a = {a}", state.item(), pulse.grad.item()))""",
    ),
    "gated-memory": workshop(
        "PyTorch", "Isolate the reset gate in a GRU cell",
        (
            "A gated recurrent unit has a reset gate r and an update gate z. In PyTorch’s GRUCell the update gate retains a fraction z of the previous state. The reset gate controls how much of the previous state enters the candidate calculation.",
            "Start the cell at one and supply zero input. Set the update gate to 0.5 and the recurrent weight for the candidate to two. The candidate is tanh(2rh), so the next state is 0.5h + 0.5 tanh(2rh).",
            "The gate rows are ordered reset, update and candidate. Set the reset bias to log(r/(1 − r)) to obtain the chosen gate value after the sigmoid. Use the same cell twice and record both states.",
        ),
        ("Reset gate", "State after one step", "State after two steps"),
        [("r = 0.25", 0.7311, 0.5406), ("r = 0.5", 0.8808, 0.7938), ("r = 0.75", 0.9526, 0.922)],
        (
            "Which is the smallest tested reset value that leaves at least 0.75 of the starting state after two steps?",
            "At r = 0.5 the candidate is tanh(h). Feed the first state back into the same formula to test the second step.",
            "r = 0.5",
            "The first step gives 0.5 + 0.5 tanh(1) ≈ 0.8808. The second gives 0.5 × 0.8808 + 0.5 tanh(0.8808), about 0.7938. The smaller reset value leaves less than 0.75.",
            "The direct retention factor is 0.5 on every run. A larger reset value also lets the candidate carry more of the previous state, so the total memory can exceed the contribution from the direct path.",
        ),
        (
            "Set the candidate’s recurrent weight to zero. What happens to the two states for each reset value?",
            "With no input or candidate bias, the candidate becomes tanh(0) = 0. The first state is 0.5 and the second is 0.25 in every run. The reset gate acts on a path that now carries no information.",
        ),
        """import math
import torch
from torch import nn

rows = []
for reset in (0.25, 0.5, 0.75):
    cell = nn.GRUCell(1, 1)
    with torch.no_grad():
        for parameter in cell.parameters():
            parameter.zero_()
        cell.bias_ih[0] = math.log(reset / (1 - reset))
        cell.weight_hh[2, 0] = 2
        x = torch.zeros(1, 1)
        first = cell(x, torch.ones_like(x))
        second = cell(x, first)
    rows.append((f"r = {reset}", first.item(), second.item()))""",
    ),
}
