from curriculum import L

title = "Python & data"
summary = "Write your first predictor and turn raw sensor readings into evidence."
libraries = ["Python", "NumPy", "pandas", "Matplotlib"]
requires = []
reading = [
    ["Python control flow", "https://docs.python.org/3/tutorial/controlflow.html"],
    ["NumPy for beginners", "https://numpy.org/doc/stable/user/absolute_beginners.html"],
    ["pandas introductory tutorials", "https://pandas.pydata.org/docs/getting_started/intro_tutorials/"],
    ["Matplotlib quick start", "https://matplotlib.org/stable/users/explain/quick_start.html"],
]
project = "Forecast a bike station"
brief = "A campus bike station needs a forecast before the morning rush. Build a report that survives a faulty sensor and compare two simple rules on later days."
milestones = [
    "Graph checkouts by day. Count missing temperatures and explain why a zero reading cannot mean missing.",
    "Compare a constant forecast with a weekday rule. Fit both on the first three weeks and report errors in bikes on week four.",
    "Add a holiday in week four. Plot signed errors and describe when you would override the forecast."
]
lessons = [
    L("first-model", "Your first prediction",
      "How many bikes will students borrow tomorrow? You can write a fixed rule, or let past checkouts determine the number. A machine learning model learns something from examples. Even a single number estimated from data can serve as a model.",
      "Artificial intelligence also includes planners that follow rules. A supervised learner uses examples with known answers, called labels. Here we estimate one constant from past labels and test it on a later day. The result gives a baseline that a more complex idea has to beat.",
      "prediction = sum of training values ÷ number of values",
      "For 6, 8 and 10 checkouts, the sum is 24. Dividing by three gives 8. If tomorrow brings 11, the forecast misses by 3 bikes. Including 11 in the average would give the predictor a peek at the answer.",
      """history = [6, 8, 10]
forecast = sum(history) / len(history)
actual = 11
print("Prediction:", forecast)
print("Absolute error:", abs(actual - forecast))""",
      "Add 12 to the history. Before running, predict which way the error will move. Then change only the actual value and check whether the forecast changes.",
      ("Which change lets tomorrow’s answer leak into training?", "Appending tomorrow’s count before fitting", "Printing the error after predicting", "Keeping yesterday’s count", "The forecast must be available before tomorrow’s answer is observed. Measuring the error afterward is the point of a test."),
      [(f"Training counts are {x}, {x+2} and {x+7}. What constant does their mean predict?", x+3, f"The three values sum to {3*x+9}. Divide that total by 3 to get {x+3}.") for x in (3, 8, 12, 25)]),

    L("python-loops", "Lists, loops and functions",
      "A sensor exports a list of readings. Instead of editing each reading by hand, put a conversion in a function and call it inside a loop. The function names the operation. The loop repeats it for each observation.",
      "Python uses indentation to group statements. A return ends a function and sends back a value. A loop can skip a missing reading, but decide whether dropping that row also breaks the alignment with timestamps or labels.",
      "kilowatts = watts ÷ 1,000",
      "The readings [500, None, 2500] contain two numbers. The conversion yields [0.5, 2.5] kilowatts. Using if watts would also skip 0, a real measurement. Test explicitly for None.",
      """def kilowatts(watts):
    return watts / 1000

readings = [500, None, 2500, 0]
clean = []
for value in readings:
    if value is not None:
        clean.append(kilowatts(value))
print(clean)""",
      "Keep one output per input by appending None in an else branch. Check that the last zero survives.",
      ("What does return do here?", "Gives the computed value back to the caller", "Prints a value to the screen", "Changes the input list in place", "The caller receives a number. The append call stores it and the separate print statement displays the list."),
      [(f"Convert {w} watts to kilowatts. What number should the function return?", w/1000, f"Divide {w} by 1,000. Units matter even when a number looks plausible.") for w in (3200, 450, 7800, 125)]),

    L("rows-and-labels", "Features, labels and shapes",
      "A table becomes a learning problem when you name what one row means, what is known at prediction time and what you want to predict. A feature is an input. The label is the outcome you will learn to predict.",
      "Each row here represents one station on one morning. Keep the same column order at training and prediction. A model trained on temperature followed by rainfall will still accept two numbers in reverse order, often with disastrous results.",
      "X has shape (observations, features) • y has one target per row",
      "Two rows with three fields each give six cells. If the last column is checkouts, X contains four input cells and y contains two labels. Python counts column positions from zero. The slice row[:-1] drops the last item.",
      """rows = [[18, 2, 14], [22, 0, 20]]
X = [row[:-1] for row in rows]
y = [row[-1] for row in rows]
print("Shape:", len(X), len(X[0]))
print("Targets:", y)
assert len(X) == len(y)""",
      "Add a wind column before the label in each row. Check how the shape changes and verify the targets by hand.",
      ("Which input is available for a forecast made at 8 am?", "A forecast of afternoon rain issued at 7 am", "Total rain measured at midnight", "The day’s final return count", "The forecast can be used even if it turns out to be wrong. The two measured daily totals become known too late."),
      [(f"A table has {n} rows and {p+1} columns, including one target. How many input cells are in X?", n*p, f"Remove the target column. The remaining {p} features each contain {n} values, or {n*p} inputs.") for n,p in ((5,3),(12,2),(6,8),(10,7))]),

    L("missing-data", "Missing values and outliers",
      "A blank is a clue about how data arrived. A counter could lose power during its busiest hour. Replacing the gap with zero would tell the model something very specific and possibly false about demand.",
      "Imputation fills gaps using a rule. A median resists isolated extreme values because it depends on order. Estimate it with training observations only. Record which entries were filled and investigate whether the chance of a missing reading depends on the outcome.",
      "median = middle sorted value, or mean of the two middle values",
      "For [4, 7, 8, 90], the two middle entries are 7 and 8. Their midpoint is 7.5. The mean is 27.25. The gap between the two statistics is a reason to inspect 90 before removing anything.",
      """from statistics import median
train = [4, 7, None, 8, 90]
fill = median(v for v in train if v is not None)
test = [None, 0, 12]
print([fill if v is None else v for v in test])
print("Filled:", [v is None for v in test])""",
      "Change the extreme training value to 900, then to 6. Explain when the median moves. Handle a training set in which every entry is missing.",
      ("The station loses power only on very hot days. What should you investigate?", "Whether the missing days have different demand", "Whether None is the same as zero", "Whether sorting the rows fixes the sensor", "If demand also depends on heat, the observed days may be systematically different. Imputation alone cannot recover that missing information."),
      [(f"Ignore the blank in [{x+4}, blank, {x}, {x+2}, 99]. What median fills it?", x+3, f"Sort the four numbers. Average the middle pair, {x+2} and {x+4}.") for x in (2, 9, 16, 28)]),

    L("histograms", "Read a distribution",
      "Averages hide structure. Two stations can have the same mean demand while one is steady and the other alternates between empty and crowded. A histogram counts observations inside intervals so you can see where values concentrate.",
      "Make the boundary convention explicit. We include the left edge and exclude the right. Very wide bins can hide groups. Very narrow bins can make random gaps look meaningful. Compare the plot with the raw observations and a second bin width.",
      "relative frequency = bin count ÷ total count",
      "For [0, 2, 4, 5, 9, 10], the range from 5 inclusive to 10 exclusive contains 5 and 9. That is two of six, about one third. The reading 10 belongs to the next bin.",
      """values = [0, 2, 4, 5, 9, 10]
width = 5
for lo in range(0, max(values)+1, width):
    count = sum(lo <= v < lo + width for v in values)
    print(lo, "to", lo+width, "*" * count)""",
      "Try widths of 2 and 10. Count the stars to verify that each observation is counted exactly once. Then add a negative value and fix the starting edge.",
      ("Which plot would best expose a second peak?", "A histogram with several sensible bin widths", "A single bar showing the mean", "A table containing only the maximum", "A second peak is about local concentration. Check how stable that shape is as you change the bins."),
      [(f"How many values in [{x-1}, {x}, {x+1}, {x+2}, {x+3}, {x+5}] fall in [{x}, {x+w})?", w, f"Include {x}, stop before {x+w}. The lower edge belongs to this bin and the upper edge does not.") for x,w in ((3,3),(6,2),(10,4),(21,1))]),

    L("baseline-error", "Compare two baselines",
      "A good baseline sets a clear challenge for a proposed improvement. Compare the same target on the same days with the same metric. A difference in the test set can overwhelm the difference between algorithms.",
      "Mean absolute error, or MAE, is the average size of a miss in the original units. Absolute values prevent overestimates and underestimates from cancelling. Inspect signed errors too. A station manager may care more about running out of bikes than leaving some unused.",
      "MAE = mean of |observed − predicted|",
      "For actual counts [4, 8, 12], a constant 8 misses by 4, 0 and 4. A second rule predicting [5, 7, 10] misses by 1, 1 and 2. Its MAE is 4/3 bikes, half the first rule’s 8/3.",
      """def mae(actual, predicted):
    assert len(actual) == len(predicted) > 0
    return sum(abs(a-b) for a, b in zip(actual, predicted)) / len(actual)

actual = [4, 8, 12]
for guess in [[8, 8, 8], [5, 7, 10]]:
    print(round(mae(actual, guess), 2))""",
      "Charge twice as much for an underestimate as for an overestimate. Change the last forecast and find a case in which the preferred rule changes.",
      ("Why take absolute values before the average?", "Opposite errors would otherwise cancel", "To turn counts into probabilities", "To remove unusual examples", "An overestimate of four and an underestimate of four have zero signed mean even though both predictions missed."),
      [(f"Signed errors are −{x}, 0 and +{2*x}. What is the MAE?", x, f"The absolute errors sum to {3*x}. Divide by the three predictions.") for x in (2, 5, 7, 9)])
]
