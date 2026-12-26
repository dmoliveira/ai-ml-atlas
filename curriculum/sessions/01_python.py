from . import session, explain, worked, experiment, problem


SESSIONS = {
    "first-model": session(
        "Fit a constant forecast, judge it on a later day and explain why the best constant depends on how you count mistakes.",
        explain(
            "What can you know when you make the prediction?",
            "Imagine you manage a bike station. At 8 a.m. you must decide how many bikes to make available. The count at closing time is the label you will eventually observe. Write down the prediction before you see the label. That order is what makes the comparison meaningful.",
            "A model has a rule and one or more quantities it can learn, called parameters. Here the rule says to predict the same count every morning. The parameter is that count. Fitting means choosing its value from completed days. Predicting means using the fitted value for a new day. The history can change tomorrow’s prediction only after you fit again.",
            "To choose a parameter, first specify a loss. If a mistake of four bikes should count four times as much as a mistake of two, use squared error. If it should count only twice as much, use absolute error. These choices lead to different forecasts even when you give the models identical data.",
        ),
        worked(
            "Why does the mean minimize squared error?",
            "Start with three completed days with 4, 5 and 15 checkouts. Compare a constant of 8 with a constant of 5. The observations are deliberately uneven.",
            [
                "The mean is (4 + 5 + 15) ÷ 3 = 8. The errors, actual minus forecast, are −4, −3 and 7. They add to zero. Their squares add to 16 + 9 + 49 = 74.",
                "Move the forecast up by one. The errors become −5, −4 and 6. The squared total is 25 + 16 + 36 = 77. Moving down by one gives the same total.",
                "For any shift d, squaring a new error e − d gives e² − 2de + d². Add this expression over the three observations. The middle terms cancel because the old errors add to zero. That leaves 74 + 3d², which cannot be smaller than 74.",
                "Compare absolute errors instead. Forecast 8 costs 4 + 3 + 7 = 14 bikes. Forecast 5 costs 1 + 0 + 10 = 11. For three numbers the middle one minimizes absolute error. Moving away from it increases the distance to at least two values while reducing the distance to at most one.",
            ],
            "This proof concerns the training days. To judge tomorrow’s accuracy, reserve days that played no part in choosing the constant. A change in the campus timetable could make the old average a poor guide.",
        ),
        experiment(
            "When does a recent reading beat the average?",
            "Each morning, predict from the days that have finished. Compare the mean of all available days with yesterday’s count. Which rule will respond faster when demand rises?",
            """counts = [4, 5, 15, 14, 16, 8]
for day in range(3, len(counts)):
    history = counts[:day]
    average = sum(history) / len(history)
    last = history[-1]
    actual = counts[day]
    print(day + 1, actual, f"{abs(actual - average):.1f}",
          abs(actual - last), sep=" | ")""",
            ("Day", "Actual", "Mean error", "Last-day error"),
            [(4, 14, "6.0", 1), (5, 16, "6.5", 2), (6, 8, "2.8", 8)],
            "Both error columns are absolute misses in bikes. The first forecast uses 4, 5 and 15, the second uses four days, and so on. Yesterday’s count has a smaller average miss over these three predictions. Its worst miss occurs when demand drops. The code rounds each error for display, so average the original errors when reporting a score.",
            "Replace the last count with 22. Predict the two errors before running. Then change only the first count to 40. Which forecast for day six still uses that observation?",
        ),
        problem(
            "The cost of leaving a student without a bike",
            "A station has two possible forecasts, 8 and 11 bikes. The next three days bring 7, 9 and 14 checkouts. Each unused bike costs one point. Each unserved checkout costs three. Find both total costs and recommend a forecast. Would the recommendation change if every miss cost one point?",
            "Make two columns for unused bikes and unserved checkouts. For each day only one column can be positive.",
            "With 8 bikes, the unused counts are 1, 0 and 0. Shortages are 0, 1 and 6. The total is 1 + 3 × 7 = 22. With 11 bikes, the unused counts are 4, 2 and 0. Shortages are 0, 0 and 3. The total is 6 + 3 × 3 = 15. The larger supply costs seven fewer points.",
            "At equal cost the totals become 8 and 9. The smaller supply now wins. A forecast selected to minimize errors in bikes can fail to minimize the operator’s cost. Check the real constraint as well. With nine docks available, eleven bikes cannot all be staged at this station.",
        ),
    ),
    "python-loops": session(
        "Write a conversion that preserves the time of every reading, then test its behavior on zero, missing and empty inputs.",
        explain(
            "What does a list position represent?",
            "A logger writes a power reading every minute. The third element is a measurement at a particular time, even when the logger sent None. Dropping that element shifts every subsequent reading into the wrong minute if you still use the original timestamps. Decide what a position means before choosing a loop.",
            "A useful contract for a conversion function is one output per input, in the same order. Check for None before dividing. The expression value is None asks whether the object is the missing marker. A truth test such as if value also rejects 0 and 0.0. A powered-off machine can genuinely draw zero watts.",
            "Inside a function, append changes the list you call it on. Return hands a value to the caller and ends the function. If return sits inside the loop body, the first pass ends the whole conversion. A test with one input can miss this bug. A test with several distinct readings reveals it immediately.",
        ),
        worked(
            "Trace a function one iteration at a time",
            "Convert the four readings [500, None, 0, 1250] from watts to kilowatts. Start a new empty list for each call. Use the missing marker for any gap.",
            [
                "At index 0, divide 500 by 1,000 and append 0.5. The new list contains one item.",
                "At index 1, the value is None. Append None without arithmetic. The list is now [0.5, None].",
                "At index 2, zero passes the test for a real reading. Append 0.0. The list has as many slots as readings processed so far.",
                "At index 3, append 1.25. After the loop return [0.5, None, 0.0, 1.25]. The original list is still in watts.",
            ],
            "The condition that stays true after every pass is called a loop invariant. Here it says the result contains the correctly converted prefix of the input. It holds when both lists are empty. Each pass extends that prefix by one, so it also holds at the end.",
        ),
        experiment(
            "One missing minute, three different averages",
            "A meter reads 1000, 0, missing and 2000 watts. Compare the mean of measured readings with two shortcuts. Predict which shortcut produces the largest average.",
            """readings = [1000, 0, None, 2000]
observed = [v for v in readings if v is not None]
nonzero = [v for v in readings if v]
filled = [0 if v is None else v for v in readings]

for name, values in [("Observed", observed),
                     ("Truthy", nonzero), ("Filled", filled)]:
    mean_kw = sum(values) / len(values) / 1000
    print(name, len(values), f"{mean_kw:.2f}", sep=" | ")""",
            ("Rule", "Count", "Mean (kW)"),
            [("Observed", 3, "1.00"), ("Truthy", 2, "1.50"), ("Filled", 4, "0.75")],
            "A list comprehension reads like a loop that appends a value for each item passing a condition. The first two rules divide the same total by different counts. Filling with zero changes the question to an estimate over all four minutes. It silently assumes the missing minute had no demand. The observed mean describes only the measured minutes.",
            "Replace None with 1000. Which averages become equal? Try [None, None] next. Add a guard that reports an unavailable mean when the denominator is zero.",
        ),
        problem(
            "Recover the right timestamp",
            "A logger supplies times [8, 9, 10, 11] and readings [1000, None, 0, 2500]. A program drops the gap and pairs its output with times using zip. Which times receive incorrect values? Describe two ways to keep the associations correct and a test that catches the mistake.",
            "Zip stops at the shorter list. Compare the original index of each measurement with the index after filtering.",
            "The compressed readings are [1.0, 0.0, 2.5] kW. The first pair is correct. The zero at 10 is now assigned to 9, and 2.5 at 11 is assigned to 10. The logger appears to have no reading at 11.",
            "Either keep all four converted slots, including None at 9, or pair the original times and readings first and filter whole pairs. Check that the observed pairs are exactly (8, 1.0), (10, 0.0) and (11, 2.5). A length check alone misses a program that shifts the values and then pads the end.",
        ),
    ),
    "rows-and-labels": session(
        "Define a prediction time and a row key, build an input matrix and verify that each target still belongs to its original row.",
        explain(
            "A data table needs a question",
            "Suppose the campus wants to forecast evening checkouts at 8 a.m. Each row represents one station on one date. A row key such as (station, date) identifies the observation. Temperature and a morning rain forecast can be features. The actual evening count is a label for training and a value to measure later.",
            "A feature has two times. One describes the event, the other tells you when the value became available. An 8 a.m. measurement that reaches the server at 8:20 cannot guide the 8 a.m. decision. A forecast issued at 7:30 for an event at 6 p.m. can. Use the version that existed at decision time.",
            "For n observations with p features, X has n rows of p values and y has n entries. A model trained with the order [temperature, rain] needs that order every time. Keep a named schema and the row keys beside the numbers. Two arrays can have compatible dimensions while pairing every input with the wrong answer.",
        ),
        worked(
            "How a sort can break a training set",
            "Three mornings arrive out of order. The records are (Wednesday, 19, 1, 16), (Monday, 22, 0, 21) and (Tuesday, 16, 2, 12). The numeric fields are temperature, rain and checkouts.",
            [
                "With the given order, X is [[19, 1], [22, 0], [16, 2]] and y is [16, 21, 12]. The first feature vector and first label both describe Wednesday.",
                "Sort only X by temperature. The first row is now [16, 2]. A learner reading y in its old order sees 16 checkouts for that row. The true value for Tuesday was 12.",
                "Sort the original records as units. The order becomes Tuesday, Wednesday, Monday. Extract X and y together. The new y is [12, 16, 21]. Both arrays still have three observations.",
                "Check the first and last keys against the raw records. For a stronger test, reconstruct every pair using the key and compare the complete mapping with the original table.",
            ],
            "Order matters for a second reason in forecasting. Sorting by temperature can group similar days together, but a chronological test split must still put earlier dates in training. Keep the date even if the predictor does not use it.",
        ),
        experiment(
            "What can a shape check detect?",
            "The next program keeps the same three values and the same number of rows. Predict how many labels stay correctly paired after only the features are sorted.",
            """records = [("Wed", 19, 1, 16), ("Mon", 22, 0, 21),
           ("Tue", 16, 2, 12)]
labels = {r[0]: r[-1] for r in records}
ordered = sorted(records, key=lambda row: row[1])
for features, original in zip(ordered, records):
    day = features[0]
    print(day, original[-1], labels[day], sep=" | ")""",
            ("Day", "By position", "By key"),
            [("Tue", 16, 12), ("Wed", 21, 16), ("Mon", 12, 21)],
            "Every pair is wrong in the position column. The dictionary preserves the correct target for each unique day. A lookup works only if every day key identifies a single record. For a second station, use a station and date pair. A dictionary silently overwrites an earlier value when a key repeats.",
            "Change Wednesday’s temperature to 24 and run again. How many positions match now? Add a duplicate day and compare len(labels) with len(records). Explain why the lookup becomes ambiguous.",
        ),
        problem(
            "Rebuild a forecast at decision time",
            "At 08:00 a station receives a temperature of 18 measured at 07:45, a rain forecast of 3 issued at 07:30, and a revised rain forecast of 6 issued at 08:10. The final rain total is 5 and the evening count is 17. Build the single training row for the morning decision. Which records belong in an audit log?",
            "Use the time a value reached the decision maker. Keep the target outside the feature matrix.",
            "The input is [[18, 3]] with shape (1, 2). The label vector is [17] once the evening count arrives. Preserve the date, station, issuance and receipt times, forecast revision and final observations in the audit log. The later rainfall values can support a separate weather evaluation.",
            "A historical join that selects the latest forecast for each date would use 6. Even without the target column, the row leaks a later observation. Select the latest version available by 08:00 for that station. If none was available, mark the feature missing and apply the same policy used in production.",
        ),
    ),
    "missing-data": session(
        "Separate a missing measurement from a real zero, estimate a fill value and test how sensitive a decision is to the missing entries.",
        explain(
            "Start with the mechanism that produces gaps",
            "A temperature sensor goes silent on two days. It might have disconnected at random, failed after the humidity rose or stopped working at temperatures above its rated limit. The three stories give different reasons to trust the observed readings. Start by checking timestamps, device IDs and error logs.",
            "If the chance of a gap is independent of the data, the observed sample can still represent the population, although you have fewer examples. If a recorded variable such as humidity explains the gaps, compare readings within similar humidity ranges. If the missing temperature itself caused the failure, that value is harder to reconstruct. A single table rarely identifies which story is true.",
            "Imputation gives a model a usable number. Keep a missingness flag so that the model can distinguish a filled value from an observed one. Fit the rule on the training portion and reuse it on later rows. Check what happens if the sensor is replaced. A flag that used to predict faults may become useless when the logging process changes.",
        ),
        worked(
            "Can one extreme value change a decision?",
            "Five valid readings are 2, 4, 5, 8 and 81. A sixth is missing. A simple system flags a station when its estimated mean exceeds 18. Compare two ways to fill the gap.",
            [
                "The sum of measured values is 100, so the training mean is 20. Sorted order puts 5 in the middle. That is the median.",
                "Mean imputation gives (100 + 20) ÷ 6 = 20. Median imputation gives (100 + 5) ÷ 6 = 17.5. The two policies trigger different decisions.",
                "Suppose 81 was a transmission error and the true reading was 11. The measured total falls to 30. The mean becomes 6 and the median stays at 5. Either imputation rule now gives a mean below the threshold.",
                "Before excluding 81, check the units and raw log. It may describe a genuine peak. A useful audit reports the decision both with the reading as received and with the independently verified correction.",
            ],
            "A median resists the size of a single extreme reading. It can still move when multiple missing values come from a particular regime. A robust fill rule cannot tell you whether the hidden days were unusual.",
        ),
        experiment(
            "What if the sensor fails on busy days?",
            "The complete sequence is available for this simulation. Hide either large or small counts, fill the gaps with the observed median and compare the estimated mean with the true mean of 10.",
            """from statistics import median
counts = [2, 4, 6, 14, 16, 18]
for label, hidden in [("High", [4, 5]), ("Low", [0, 1]),
                      ("Both ends", [0, 5])]:
    seen = [v for i, v in enumerate(counts) if i not in hidden]
    fill = median(seen)
    estimate = (sum(seen) + len(hidden) * fill) / len(counts)
    print(label, f"{fill:g}", f"{estimate:.2f}", sep=" | ")""",
            ("Hidden counts", "Median", "Estimated mean"),
            [("High", 5, "6.00"), ("Low", 15, "14.00"), ("Both ends", 10, "10.00")],
            "The same two gaps out of six can move the estimate down by four, up by four or leave it unchanged. The last row recovers the mean because the hidden values balance. It still replaces two distinct measurements with identical values, reducing the apparent spread.",
            "Hide the middle pair instead. Does the mean change? Compare the range before and after filling. Then try leaving only one observed value and describe the information you lose.",
        ),
        problem(
            "Make a decision with incomplete counts",
            "Four hourly counts are 6, missing, 12 and missing. A backup sensor bounds each missing value between 3 and 15. A supervisor wants to send help if the hourly mean exceeds 9. Find the lowest and highest possible means. Does median imputation settle the question?",
            "Add the two measured counts first. Choose both missing counts at their lower bounds, then both at their upper bounds.",
            "The total lies between 18 + 6 = 24 and 18 + 30 = 48. The mean lies between 6 and 12. The threshold is inside the interval. Filling both gaps with 9 gives a mean of 9, which would leave the team in place under a strict greater-than rule.",
            "The evidence permits both decisions. Ask for the missing total or a tighter upper bound. For example, if the two missing counts sum to at most 18, the mean cannot exceed 9. This conclusion uses a bound that can be checked against the backup log.",
        ),
    ),
    "histograms": session(
        "Read counts, fractions and densities from a histogram and show how a bin boundary can change the story a plot tells.",
        explain(
            "Decide what the bar represents",
            "A histogram divides a number line into intervals. Start with a question about the data. For a service time, you might care about how many jobs finish within a second, whether there are two typical runtimes or how often a long delay occurs. A choice of edges appropriate for one question can conceal the answer to another.",
            "With equal widths you can compare bar heights as counts. For samples of different sizes, use the fraction in each interval. With unequal widths, a density histogram gives each bar an area equal to its fraction. Its height is the fraction divided by the width. Density has units of inverse time when the measurements are times.",
            "The heights of a density histogram can exceed one. A bin of width 0.2 containing half the sample has height 2.5 per unit. The area is still 0.5. Check the units on both axes before interpreting a tall bar as a large probability.",
        ),
        worked(
            "Find the busiest interval and the densest one",
            "Nine response times in seconds are 0.2, 0.5, 0.8, 1.2, 1.9, 2.5, 3.2, 4.2 and 5.5. Use edges 0, 1, 3 and 6 with the left edge included.",
            [
                "The three intervals contain 3, 3 and 3 observations. Each accounts for one third of the sample. A count chart has three equally tall bars.",
                "The widths are 1, 2 and 3 seconds. The density heights are 1/3, 1/6 and 1/9 per second. The first interval packs the same fraction into the shortest time.",
                "Multiply height by width to recover the fraction in each interval. The total area is 1/3 + 1/3 + 1/3 = 1.",
                "To count jobs under 2 seconds, the bar from 1 to 3 is too coarse. Read the original observations. Five of nine finish before 2 seconds. Splitting the middle interval at 2 would show this directly.",
            ],
            "A histogram summarizes counts. It discards positions within each interval. A service target at a precise boundary is a good reason to include that boundary as an edge.",
        ),
        experiment(
            "Shift the edges while keeping the data fixed",
            "Six observations sit close to 5. Compare two sets of equally wide bins, one with an edge at 5 and one centered there. Predict where an apparent gap might appear.",
            """times = [4.8, 4.9, 4.9, 5.0, 5.1, 5.2]
for start in [4, 4.5]:
    for j in range(2):
        lo = start + j
        count = sum(lo <= x < lo + 1 for x in times)
        print(f"{lo:g}–{lo+1:g}", count,
              f"{count/len(times):.2f}", sep=" | ")""",
            ("Interval", "Count", "Fraction"),
            [("4–5", 3, "0.50"), ("5–6", 3, "0.50"),
             ("4.5–5.5", 6, "1.00"), ("5.5–6.5", 0, "0.00")],
            "The first two rows divide a single cluster in half. The last two place it entirely inside one interval. Nothing changed about the sample. Read the count at the boundary carefully. The observation 5.0 belongs to [5, 6) in the first scheme.",
            "Append a reading of 6.0. Add the counts in each scheme. Extend the loop to cover all observations and verify that each group of bins accounts for the full sample.",
        ),
        problem(
            "Check a reliability claim from a plot",
            "A report shows 20 requests in [0, 1), 50 in [1, 3) and 30 in [3, 6) seconds. A teammate says 70% finished in under 2 seconds. Give the tightest bounds on the fraction under 2 seconds. Compute the three density heights.",
            "An entire bin can fall on one side of the target or straddle it. For density, divide each fraction by the width.",
            "All 20 requests in the first bin finished in under 2 seconds. Anywhere from zero to all 50 of the middle bin could also qualify. The last 30 cannot. The bounds are 20% and 70%. The claim gives the upper bound. The plot alone cannot establish that the upper bound was reached.",
            "The density heights are 0.20, 0.25 and 0.10 per second. Their areas sum to 0.20 + 0.50 + 0.30 = 1. To estimate the exact observed fraction, ask for a cumulative count at 2 seconds, with requests taking exactly 2 excluded.",
        ),
    ),
    "baseline-error": session(
        "Compare forecasts on paired observations, quantify the improvement in original units and test whether one unusual day drives the result.",
        explain(
            "Give the new model a fair opponent",
            "A baseline is a prediction rule you could actually use. For tomorrow’s bike demand, yesterday’s count is cheap and easy to reproduce. Last week’s count for the same weekday is a stronger comparison when the campus follows a weekly schedule. Both must use only history available before the decision.",
            "Choose the evaluation period and loss before inspecting the results. Pair each prediction with the same actual value, including days that were difficult for both models. If the new model cannot predict a particular day, record the failure. Quietly removing that day can improve the reported average without improving service.",
            "For each day, subtract the candidate’s absolute error from the baseline’s absolute error. A positive difference favors the candidate. The mean of these paired differences equals the difference in the two MAEs when the days have equal weights. Keeping the differences also lets you see which days drive the result.",
        ),
        worked(
            "Is the improvement consistent across the week?",
            "Four actual counts are 10, 12, 11 and 25. The baseline predicts 10 on every day. The candidate predicts 12, 12, 14 and 20.",
            [
                "The baseline misses by 0, 2, 1 and 15. The sum is 18, so its MAE is 4.5 bikes. The candidate misses by 2, 0, 3 and 5. Its MAE is 10 ÷ 4 = 2.5.",
                "The paired improvements are −2, 2, −2 and 10. Their mean is 2. The candidate wins on two days and loses on two. A count of wins would miss the size of the last improvement.",
                "Divide the improvement by the baseline MAE to get a relative reduction of 2 ÷ 4.5 ≈ 44.4%. A perfect baseline has zero error, so this percentage would be undefined.",
                "Remove the last day for a sensitivity check. The remaining MAEs are 1 and 5/3. The ranking reverses. Keep the original score and report the sensitivity alongside it.",
            ],
            "The fourth day may be a genuine event that matters to the station. Look at a longer test period with similar events before concluding that either model will be consistently better.",
        ),
        experiment(
            "Compare typical and expensive misses",
            "The candidates share the same four actual counts. Compute MAE and a cost that makes a shortage twice as expensive as a surplus. Predict which rule improves most on a busy day.",
            """actual = [10, 12, 11, 25]
for name, forecast in [("Constant", [10] * 4),
                       ("Candidate", [12, 12, 14, 20]),
                       ("High stock", [15] * 4)]:
    errors = [y - p for y, p in zip(actual, forecast)]
    mae = sum(abs(e) for e in errors) / len(errors)
    cost = sum(2*e if e > 0 else -e for e in errors)
    print(name, f"{mae:.2f}", cost, sep=" | ")""",
            ("Rule", "MAE (bikes)", "Total cost"),
            [("Constant", "4.50", 36), ("Candidate", "2.50", 15), ("High stock", "5.50", 32)],
            "The candidate wins on both criteria. The two constant forecasts swap places. Stocking 15 creates more absolute error than stocking 10 but cuts the total cost from 36 to 32. The cost column sums points across four days, whereas MAE averages bike counts.",
            "Change the shortage multiplier from 2 to 1. Then try 5. Trace the two constant forecasts by hand and find the smallest whole-number multiplier at which 15 costs less than 10.",
        ),
        problem(
            "A model that skips the hardest day",
            "A baseline has absolute errors of 2, 3, 1 and 10. A new model reports 1, 2 and 1 on the first three days. On day four it fails to return a prediction. Compare both on the common days, then evaluate a system that uses the baseline whenever the new model fails.",
            "Compare identical days first. The fallback system inherits the baseline’s error whenever the candidate fails.",
            "On the common days the baseline MAE is 6 ÷ 3 = 2 and the candidate MAE is 4 ÷ 3 ≈ 1.33. That comparison covers only 75% of the days. The full baseline MAE is 16 ÷ 4 = 4.",
            "With a fallback the system has errors 1, 2, 1 and 10. Its MAE is 14 ÷ 4 = 3.5, a reduction of 0.5 bikes or 12.5%. Report the fallback rate, the failure conditions and the full-period result. The uncovered day is exactly the one with the largest error.",
        ),
    ),
}
