from . import workshop


WORKSHOPS = {
    "first-model": workshop(
        "pandas", "Predict a weekend from comparable days",
        (
            "You have six completed mornings at a bike station. Weekdays had 7, 9 and 11 rentals. Weekend mornings had 16, 14 and 18. A single average hides this pattern. Can you improve the forecast using a fact already known when the station opens?",
            "Fit three rules on those six mornings. The first averages all six, the second averages within each day type, and the third reuses the last count. Test them on four later mornings with counts 8, 12, 15 and 17. The first two are weekdays. The last two are weekends.",
            "The pandas call groupby collects rows with the same day type. The mean of each group becomes a small lookup table. The map call looks up the appropriate mean for each new morning. The test counts enter the calculation only after the forecasts exist.",
        ),
        ("Rule", "Mean absolute error", "Mean signed error"),
        [("Overall mean", 3, 0.5), ("By day type", 1.5, 0.5), ("Last count", 5, -5)],
        (
            "Which forecast has the smallest mean absolute error while keeping the magnitude of its mean signed error at or below one bike?",
            "Subtract each forecast from the corresponding count. For the day-type rule, use nine for weekdays and 16 for weekends.",
            "By day type",
            "The overall mean is 12.5. Its signed errors are −4.5, −0.5, 2.5 and 4.5. They average 0.5, but their absolute values average three. The last-count rule always predicts 18 and misses by five bikes on average.",
            "The group means are nine and 16. The four errors are −1, 3, −1 and 1. Their mean is 0.5 and their mean absolute value is 1.5. The day-type rule meets the bias requirement and halves the absolute error of the overall mean.",
        ),
        (
            "Add a holiday as a new day type in the test data. What happens if the training table has never seen this category?",
            "The lookup produces a missing prediction because there is no holiday mean. Use the training average of 12.5 as an explicit fallback and count how often it is used. A missing forecast must still count in the evaluation or the rule can appear better by skipping difficult days.",
        ),
        """import pandas as pd

train = pd.DataFrame({
    "day": ["weekday"]*3 + ["weekend"]*3,
    "rentals": [7, 9, 11, 16, 14, 18],
})
future = pd.Series(["weekday", "weekday", "weekend", "weekend"])
means = train.groupby("day")["rentals"].mean()
forecasts = {
    "Overall mean": train["rentals"].mean(),
    "By day type": future.map(means),
    "Last count": train["rentals"].iloc[-1],
}

actual = pd.Series([8, 12, 15, 17])
rows = []
for name, prediction in forecasts.items():
    error = actual - prediction
    rows.append((name, error.abs().mean(), error.mean()))""",
    ),
    "python-loops": workshop(
        "pandas", "Decide how much evidence a rolling average needs",
        (
            "A power meter records one value per minute. The first six readings in watts are 0, missing, missing, 600, 900 and 1,200. The machine genuinely drew zero in the first minute. Your report needs a three-minute average without moving any reading to a different time.",
            "A rolling window visits the last three positions at each minute. The min_periods argument sets how many of those positions must contain measurements before pandas returns an average. Divide by 1,000 to work in kilowatts.",
            "Evaluate only the four windows that span three clock minutes. A result can still be missing when a full window contains too few measurements. Compare how many results survive and their mean among the reported windows.",
        ),
        ("Minimum readings", "Windows reported", "Mean kW"),
        [("1 reading", 4, 0.5625), ("2 readings", 2, 0.825), ("3 readings", 1, 0.9)],
        (
            "The report requires at least two measurements per window. Which setting reports the most windows while meeting that requirement?",
            "Count the nonmissing values in each consecutive triple. The first triple contains only the real zero.",
            "2 readings",
            "The four windows contain one, one, two and three observations. At minimum two, only the final two windows qualify. Their means are (0.6 + 0.9)/2 = 0.75 and (0.6 + 0.9 + 1.2)/3 = 0.9 kW.",
            "Averaging those two reported values gives 0.825 kW. Requiring three measurements leaves only the last result. The increasing average reflects which windows remain in the report. The underlying measurements stayed fixed.",
        ),
        (
            "Change the first reading from zero to missing. How does the first setting change? Explain why replacing every missing value with zero gives a different estimate.",
            "The first window now has no observations. With a minimum of one, the three remaining windows give 0.6, 0.75 and 0.9, averaging 0.75 kW. Filling gaps with zero would treat unmeasured minutes as evidence that the machine was off.",
        ),
        """import pandas as pd

kw = pd.Series([0, None, None, 600, 900, 1200]) / 1000
rows = []
for minimum in (1, 2, 3):
    rolling = kw.rolling(window=3, min_periods=minimum).mean()
    full_windows = rolling.iloc[2:]
    label = f"{minimum} reading" + ("s" if minimum > 1 else "")
    rows.append((label, full_windows.count(), full_windows.mean()))""",
    ),
    "rows-and-labels": workshop(
        "pandas", "Restore the connection between features and labels",
        (
            "A sensor export contains three stations in order A, B, C. An outcome file arrives in order C, A, B. Both files contain exactly three rows. A comparison that pairs the rows by their position passes a length check but assigns the wrong outcome to every station.",
            "The model predicts 5, 9 and 13 rentals in station order A, B, C. Actual counts in the outcome file are 12, 6 and 10. Compare plain array subtraction, subtraction of indexed Series, and subtraction after independently sorting both files by their numeric values.",
            "In pandas a Series has an index as well as values. When two indexed Series are subtracted, the labels determine the pairing. Converting to NumPy arrays removes those labels. Count correctly paired station IDs separately from the mean absolute error.",
        ),
        ("Pairing", "Correct station pairs", "Mean absolute error"),
        [("Row order", 0, 4.3333), ("Station ID", 3, 1), ("Sorted values", 3, 1)],
        (
            "Which method preserves the correct station pairings even if two stations trade places in the ranking of actual counts?",
            "A valid pairing uses a stable key. Sorting by an outcome can accidentally give a plausible error.",
            "Station ID",
            "The station-wise errors are 6 − 5 = 1, 10 − 9 = 1 and 12 − 13 = −1. Their absolute mean is one. Raw row order compares 12 with 5, 6 with 9 and 10 with 13. Its error is (7 + 3 + 3)/3 ≈ 4.333.",
            "Sorting the values happens to place both files in A, B, C order. That agreement comes from the numbers in this sample. The station key stays meaningful when the outcome ranking changes.",
        ),
        (
            "Replace the actual counts for A and C with 12 and 6 respectively. Compare the keyed error with the independently sorted error.",
            "The sorted error stays at one because the multiset of counts is unchanged. The keyed absolute errors are 7, 1 and 7, averaging five. Independent sorting has hidden two large misses by allowing the measurements to change stations.",
        ),
        """import pandas as pd

pred = pd.Series([5, 9, 13], index=["A", "B", "C"])
actual = pd.Series([12, 6, 10], index=["C", "A", "B"])
assert pred.index.is_unique and actual.index.is_unique
assert set(pred.index) == set(actual.index)

def compare(label, left, right):
    matches = sum(a == b for a, b in zip(left.index, right.index))
    error = abs(left.to_numpy() - right.to_numpy()).mean()
    return label, matches, error

rows = [
    compare("Row order", pred, actual),
    compare("Station ID", pred, actual.reindex(pred.index)),
    compare("Sorted values", pred.sort_values(), actual.sort_values()),
]""",
    ),
    "missing-data": workshop(
        "pandas", "Test an imputation rule against hidden readings",
        (
            "You have a complete five-minute record of 2, 4, 6, 8 and 10 units. Hide the second and third readings to simulate a sensor outage. Because the original values are known, you can measure the imputation error exactly.",
            "Forward fill uses the last observed value. A global mean uses all three remaining measurements. Linear interpolation connects the observations on either side of the gap. The latter two rules use information from after the missing minutes.",
            "Separate the accuracy of a retrospective repair from the information available in a live measurement. Evaluate only the two hidden positions. Scoring the three untouched entries would dilute every error.",
        ),
        ("Method", "Mean absolute error", "Mean signed error"),
        [("Forward fill", 3, 3), ("Global mean", 1.6667, -1.6667), ("Interpolation", 0, 0)],
        (
            "Which method can supply an estimate at minute two using only the observations available by that minute?",
            "At minute two the first measurement is the only earlier reading. The later observations have not arrived.",
            "Forward fill",
            "Forward fill uses two for both gaps. Its actual-minus-estimate errors are two and four. The mean absolute error is three. It is the only listed method that can run at the time of the gap.",
            "The global mean of 2, 8 and 10 is 20/3. It overestimates both hidden values. Interpolation inserts four and six exactly because this particular record rises by two each minute. That result is useful for a retrospective repair with both endpoints available.",
        ),
        (
            "Hide the last two observations instead. Can ordinary interpolation still recover the original values?",
            "The last available value is six. Without a later endpoint there is no line segment to interpolate across. Using interpolate(limit_area='inside') leaves those two positions missing. An extrapolation rule would need a separate assumption about the trend.",
        ),
        """import pandas as pd

truth = pd.Series([2, 4, 6, 8, 10])
missing = truth.index.isin([1, 2])
observed = truth.mask(missing)
estimates = {
    "Forward fill": observed.ffill(),
    "Global mean": observed.fillna(observed.mean()),
    "Interpolation": observed.interpolate(limit_area="inside"),
}
rows = []
for name, estimate in estimates.items():
    errors = truth[missing] - estimate[missing]
    rows.append((name, errors.abs().mean(), errors.mean()))""",
    ),
    "histograms": workshop(
        "Matplotlib", "Expose a gap between two operating modes",
        (
            "A laboratory records 12 cycle times in seconds. The values are 1, 1, 2, 2, 3, 3, 7, 7, 8, 8, 9 and 9. A colleague sees two equally tall bars and concludes that the measurements fill the entire interval from zero to ten.",
            "Keep the plotted range fixed at zero through ten and vary the bin count. Matplotlib’s hist method returns the counts and the bin edges as well as the plotted bars. Use those counts to identify intervals with no measurements.",
            "A five-bin histogram uses two-second intervals. Its middle interval is [4, 6). For this exercise, the report should display an empty interval without splitting the group of three distinct short times into three different bars.",
        ),
        ("Bin count", "Empty bins", "Largest count"),
        [("2 bins", 0, 6), ("5 bins", 1, 4), ("10 bins", 4, 2)],
        (
            "Which is the coarsest histogram that displays an empty interior bin?",
            "With two bins the boundary is at five. Each bin contains six observations.",
            "5 bins",
            "Five bins give counts 2, 4, 0, 2 and 4. The zero count corresponds to [4, 6). At ten bins, the intervals beginning at 0, 4, 5 and 6 are empty. The largest count falls to two.",
            "The gap is a property of the observations. Its visibility depends on the bin edges. The two-bin chart hides it even though all 12 measurements are still represented.",
        ),
        (
            "Run the five-bin plot again with edges [0, 3, 4, 7, 8, 10]. Which bar would appear tallest if you plotted density instead of counts?",
            "The [3, 4) and [7, 8) bins each contain two observations in one second. Their density is 2/12 per second. The final bin contains four observations in two seconds, giving the same density. The first bin contains four in three seconds, giving a lower density. Counts alone would place the first and last bins in a tie for tallest.",
        ),
        """import matplotlib.pyplot as plt

times = [1, 1, 2, 2, 3, 3, 7, 7, 8, 8, 9, 9]
fig, axes = plt.subplots(3, 1, figsize=(6, 5), layout="constrained")
rows = []
for ax, bins in zip(axes, (2, 5, 10)):
    counts, edges, _ = ax.hist(times, bins=bins, range=(0, 10), edgecolor="white")
    ax.set(ylabel=f"{bins} bins", ylim=(0, 6))
    rows.append((f"{bins} bins", (counts == 0).sum(), counts.max()))
axes[-1].set_xlabel("Cycle time (seconds)")
plt.show()
plt.close(fig)""",
    ),
    "baseline-error": workshop(
        "NumPy", "Choose a forecast when the worst miss matters",
        (
            "A warehouse predicted 6, 6, 10 and 13 deliveries. The corresponding actual counts were 6, 7, 11 and 18. An engineer proposes adding a constant offset to every forecast because the model tends to underpredict.",
            "Compare the unchanged forecast with offsets of one and three. Adding a scalar to a NumPy array applies the same shift to every entry. Subtract the adjusted forecast from the actual counts and take the absolute value before computing the two summaries.",
            "The manager has an operational limit of three deliveries on any single miss. The mean absolute error describes typical performance across the four days. The maximum absolute error tests the limit directly.",
        ),
        ("Adjustment", "Mean absolute error", "Largest miss"),
        [("No offset", 1.75, 5), ("Add 1", 1.25, 4), ("Add 3", 2.25, 3)],
        (
            "Which of these offsets satisfies the manager’s limit on every day?",
            "A low average can coexist with one error that exceeds the limit. Check the fourth day.",
            "Add 3",
            "The original signed errors are 0, 1, 1 and 5. Adding one changes them to −1, 0, 0 and 4. That gives the smallest mean absolute error among the three options, but the final miss still exceeds the limit.",
            "Adding three produces −3, −2, −2 and 2. Every magnitude is at most three. The mean absolute error rises to 2.25. The preferred rule depends on which error the warehouse can tolerate.",
        ),
        (
            "Try an offset of two. Does it improve on the listed choices under the same limit? How would you report the result fairly?",
            "The errors become −2, −1, −1 and 3. The maximum is three and the mean absolute error is 1.75, improving on the offset of three. Treat these four days as a tuning set once you use them to choose the offset. Test the chosen rule on untouched later days.",
        ),
        """import numpy as np

forecast = np.array([6, 6, 10, 13])
actual = np.array([6, 7, 11, 18])
rows = []
for name, offset in [("No offset", 0), ("Add 1", 1), ("Add 3", 3)]:
    absolute_error = np.abs(actual - (forecast + offset))
    rows.append((name, absolute_error.mean(), absolute_error.max()))""",
    ),
}
