from . import checkpoint, investigation, trace


STUDIES = {
    "first-model": investigation(
        "How many people wanted a bike?",
        (
            "At the end of Monday, the station reports eight rentals. A student who arrived after the last bike was taken appears nowhere in the rental log. If the station puts out eight bikes again, the same thing can happen tomorrow. A forecast trained on these logs can reinforce the shortage.",
            "Start by naming the quantity you want to predict. A rental is a completed transaction. Demand includes requests you could have served with more bikes. For this exercise, assume each student asks once, nobody returns a bike during the morning and an attendant records all requests that go unfilled.",
            "The station records four mornings. Each row describes the same time interval. The number of bikes available varies because the truck has other stops. You’ll use the extra column to estimate demand, then decide what it would have cost to put out a fixed number of bikes each morning.",
        ),
        ("Day", "Bikes ready", "Rentals", "Turned away"),
        [("Mon", 8, 8, 4), ("Tue", 10, 8, 0), ("Wed", 8, 8, 1), ("Thu", 10, 10, 3)],
        [
            checkpoint(
                "Reconstruct the missing requests",
                "A label is the value a model learns to predict. Here we want one label per morning. The attendant’s count gives us a way to recover the requests the rental system missed.",
                "If you predict the mean number of requests over these four mornings, what number do you get?",
                10.5,
                "On Monday there were eight successful requests and four unsuccessful ones. Add both before averaging.",
                "Monday’s demand was 8 + 4 = 12. The next three mornings had 8, 9 and 13 requests. The sum is 42, so the constant prediction is 42 ÷ 4 = 10.5 requests.",
                "A prediction can be fractional even though each request is an integer. It describes an average over many mornings. A stocking decision will eventually need a whole number.",
            ),
            checkpoint(
                "Measure the error in the training label",
                "Imagine training a second model from the rental log alone. A system that can only serve eight students cannot record a ninth rental that morning. We call this a censored observation because the capacity limit hides part of the quantity we care about.",
                "By how many bikes does the rental-based forecast underestimate the request-based forecast?",
                2,
                "Compute the mean of the rental column. You can also average the number turned away.",
                "The rental total is 34, giving 8.5 per morning. The demand forecast is 10.5, so the shortfall is 2. The unserved counts add to 8, which confirms the same result by a second route.",
                "A model could predict the number of completed rentals accurately while still sending too few bikes. Ask whether the label reflects an action the station already took.",
            ),
            checkpoint(
                "Turn a forecast into a stocking decision",
                "The truck can deliver nine or eleven bikes. Each unused bike costs one point. Each unserved request costs three points. Compare the two options on the same four mornings. Treat demand as fixed for this calculation.",
                "How many points would the station save by sending eleven bikes instead of nine across the four mornings?",
                8,
                "For each day count either leftover bikes or missed requests. Multiply missed requests by three before adding.",
                "With nine bikes the costs are 9, 1, 0 and 12. The total is 22. With eleven bikes the costs are 3, 3, 2 and 6. The total is 14. Sending eleven saves 22 − 14 = 8 points.",
                "The savings are concentrated on Monday and Thursday. An extra pair of bikes is expensive on a quiet day. The higher price of a missed request makes the busy mornings count more.",
            ),
        ],
        (
            "What if the attendant misses a queue?",
            "A fifth morning has eight bikes, eight rentals and no attendant. A colleague wants to record exactly eight requests. What can you infer, and what would you ask the station to measure next?",
            "At least eight people requested a bike. The true count could be higher, and the rental log alone gives no finite upper bound. Keep the capacity and a flag showing that the request count is incomplete.",
            "An independent request counter or an observed waiting list could recover more of the missing demand. If students leave before joining a queue, sample those arrivals too. A useful next test is to compare estimates with a week of fully observed mornings.",
        ),
        """rentals = [8, 8, 8, 10]
missed = [4, 0, 1, 3]
demand = [a + b for a, b in zip(rentals, missed)]

def cost(stock):
    total = 0
    for requests in demand:
        spare = max(stock - requests, 0)
        shortage = max(requests - stock, 0)
        total += spare + 3 * shortage
    return total

forecast = sum(demand) / len(demand)
gap = sum(missed) / len(missed)
answers = forecast, gap, cost(9) - cost(11)""",
        trace(
            "Prediction: 8.0\nAbsolute error: 3.0",
            "Adding 12 to the history changes the sum to 36 and the count to four. The new forecast is 9.0 and the error is 2.0. With that history fixed, change the actual count to 7. The error stays at 2.0 even though the direction of the miss reverses.",
            (1, "The brackets make a list of three completed days. Python stores the first count at index zero. These values are available before the next day begins."),
            (2, "The sum is 24. The length is 3. The slash performs division and produces the floating-point number 8.0. At this point no value for tomorrow is needed."),
            (5, "Only now does the example supply the actual count. The last expression subtracts the forecast from it and takes the absolute value. A count of five would also miss by three, but in the other direction."),
        ),
    ),
    "python-loops": investigation(
        "Turn a power log into an energy estimate",
        (
            "A laboratory wants to estimate how much electricity a test rig used during an hour. The logger reports average power for each fifteen-minute interval. One interval has no reading. A working rig at rest reports zero watts, which is a valid measurement.",
            "Power tells you how fast energy is being used. A device drawing one kilowatt for an hour consumes one kilowatt-hour. To convert a reading, divide watts by 1,000 and multiply by the interval length in hours. A quarter hour contributes one quarter of the hourly energy at that power.",
            "Treat each row as a promise about one time interval. Keep its place even when the measurement is missing. Our goal is to compute the measured portion, report how much we observed and give a defensible bound on the hourly total.",
        ),
        ("Start", "Minutes", "Watts"),
        [("09:00", 15, 250), ("09:15", 15, 0), ("09:30", 15, "Missing"), ("09:45", 15, 750)],
        [
            checkpoint(
                "Account for observed time",
                "A loop has two independent responsibilities. It can count an interval as observed and add its energy contribution. Zero power contributes zero energy, but its fifteen minutes still count toward coverage.",
                "What percentage of the hour was measured? Enter a number from 0 to 100.",
                75,
                "Check for a missing value explicitly. Count minutes for each measured interval.",
                "The first, second and fourth intervals were observed. They total 45 minutes. Coverage is 100 × 45/60 = 75%.",
                "A condition such as if watts would count only the two positive readings. It would report 50% coverage. This error can remain hidden in the total because removing a zero leaves the sum unchanged.",
            ),
            checkpoint(
                "Accumulate energy in the right unit",
                "A running total starts at zero. After each pass it should equal the energy of all measured intervals processed so far. This is a loop invariant. It gives you a way to check the program after a single iteration.",
                "How many kilowatt-hours are accounted for by the three measured intervals?",
                0.25,
                "Convert 250 watts and 750 watts to kilowatts. Multiply each by 15/60.",
                "The contributions are 0.25 × 0.25 = 0.0625, zero and 0.75 × 0.25 = 0.1875 kilowatt-hours. The sum is 0.25.",
                "The sum of the power readings in kilowatts is 1. That number alone has no interval length in it. If the logger changes its sampling rate, adding power values directly gives a different answer for the same physical process.",
            ),
            checkpoint(
                "Bound the missing interval",
                "A hardware limit guarantees that this rig draws between zero and two kilowatts. A limit is useful even without a good prediction of the missing value. Begin with the measured total and add the largest possible missing contribution.",
                "What is the largest hourly energy use consistent with these readings, in kilowatt-hours?",
                0.75,
                "The unobserved quarter hour could have been at the full power limit.",
                "Two kilowatts for a quarter hour contribute at most 0.5 kilowatt-hours. Add that to the measured 0.25 to obtain 0.75. The lower bound is 0.25.",
                "The interval from 0.25 to 0.75 is a range of possible totals given a physical constraint. It gives no probability for any particular value within the range.",
            ),
        ],
        (
            "Check a change in sampling rate",
            "The logger replaces the last 15-minute reading with three 5-minute readings of 750 watts. What should happen to your coverage and energy totals? Which implementation would fail this check?",
            "The last interval is still fully measured. Its contribution is three times 0.75 × 5/60, which equals 0.1875. Both the hourly coverage and the bounds stay fixed.",
            "A loop that assumes a constant duration of fifteen minutes would triple that contribution. A loop that divides the count of observed rows by the total number of rows would report 5/6 coverage. Use each row’s duration to preserve both quantities.",
        ),
        """log = [(15, 250), (15, 0), (15, None), (15, 750)]
minutes = 0
energy = 0
for duration, watts in log:
    if watts is not None:
        minutes += duration
        energy += watts / 1000 * duration / 60

total = sum(duration for duration, _ in log)
maximum = energy + 2 * (total - minutes) / 60
answers = 100 * minutes / total, energy, maximum""",
        trace(
            "[0.5, 2.5, 0.0]",
            "Add an else at the same indentation as the if and put clean.append(None) inside it. The result becomes [0.5, None, 2.5, 0.0]. Check the result at index three. It must represent the last reading, even after a missing value.",
            (2, "Defining the function gives the conversion a name. Its body runs only on a call. Passing 500 causes the return expression to send back 0.5."),
            (5, "The program stores four measurements and creates an empty list for converted values. The missing marker occupies a position just like a numeric reading."),
            (8, "The loop first appends 0.5. On the second pass the condition is false, so the list stays unchanged. The third pass appends 2.5. The last value is zero, which passes the explicit None check and becomes 0.0."),
            (9, "The print statement is outside the loop. It displays one list containing three entries. The output now loses the original index of the 2500-watt reading."),
        ),
    ),
    "rows-and-labels": investigation(
        "Build training rows for a forecast one step ahead",
        (
            "A controller reads a room’s temperature and fan speed every minute. At each reading it must predict the temperature one minute later. A useful feature is available when the forecast is issued. A useful label describes the outcome after that time.",
            "Think of two clocks. At time t, the input row contains temperature and fan speed measured at t. The target is the temperature at t + 1. A common error is to use the temperature from the same row as the label. A model can then copy the temperature input and appear perfect.",
            "Use these five consecutive observations. Fan speed has three settings, from zero to two. Assume no delays or missing minutes. You can check every training pair by writing the input time and the target time side by side.",
        ),
        ("Minute", "°C", "Fan"),
        [(0, 20, 0), (1, 22, 0), (2, 25, 1), (3, 24, 2), (4, 21, 2)],
        [
            checkpoint(
                "Choose valid prediction times",
                "The last row has usable features, so the controller can make a forecast there. Training requires an observed future target as well. Keep the last row for a live prediction and use the earlier rows to learn.",
                "How many fully labeled examples can be constructed for a one-minute forecast?",
                4,
                "Pair each row with its successor and stop when there is no successor.",
                "Minutes 0, 1, 2 and 3 have observed targets at 1, 2, 3 and 4. That gives four examples. The input matrix has four rows and two columns.",
                "The targets are [22, 25, 24, 21]. A two-minute horizon would remove another training pair because the last two prediction times would lack observed targets.",
            ),
            checkpoint(
                "Check the alignment by hand",
                "Choose a row whose temperature changes on the next minute. This gives you a test where copying the input and looking up the correct target produce different values.",
                "What target temperature in degrees Celsius belongs to the input [25, 1]?",
                24,
                "Find minute 2 and read the temperature on the next line. The fan setting for the input is still one.",
                "The input [25, 1] is observed at minute 2. Minute 3 has a temperature of 24, so the label is 24. The next fan speed of two is future information at the time of the forecast.",
                "A row created by shifting the entire table could accidentally use that future fan speed. Shift only the target column and retain the prediction time as a way to audit the join.",
            ),
            checkpoint(
                "Expose a faulty evaluation",
                "A persistence forecast predicts that the next temperature will equal the current one. With correctly aligned rows, the absolute errors measure how much the room changed each minute. With unshifted labels, every error would be zero.",
                "What is the mean absolute error in degrees for persistence on the four correctly aligned examples?",
                2.25,
                "Compute the four absolute differences between successive temperatures and divide their sum by four.",
                "The changes are +2, +3, −1 and −3. Their absolute values sum to 9. The mean miss is 9/4 = 2.25 degrees.",
                "The incorrectly aligned score of zero would be evidence about the ability to copy the current temperature. Testing a simple baseline first makes this kind of mistake easy to spot.",
            ),
        ],
        (
            "A minute disappears from the log",
            "The observation at minute 2 goes missing. A programmer deletes the row and takes the next row as the target. Which of the remaining rows now forms a misleading pair? How many valid one-minute pairs remain?",
            "Minute 1 would be paired with minute 3. The resulting target is two minutes ahead. Only 0 → 1 and 3 → 4 remain valid one-minute pairs.",
            "Check the timestamps as well as the row count. With pandas you can join the original records on a target timestamp computed as the input timestamp plus one minute. A missing match then remains visible.",
        ),
        """rows = [(20, 0), (22, 0), (25, 1), (24, 2), (21, 2)]
inputs = rows[:-1]
labels = [temp for temp, fan in rows[1:]]
errors = [abs(t - label)
          for (t, fan), label in zip(inputs, labels)]
answers = len(inputs), labels[2], sum(errors) / len(errors)""",
        trace(
            "Shape: 2 2\nTargets: [14, 20]",
            "Insert a wind value of 5 before the last entry of each row. The shape becomes two by three. The targets remain 14 and 20. Appending wind at the end would give the same shape but silently change the labels to 5 and 5.",
            (1, "The outer list holds the observations. Each inner list contains two features and a label. There are six numbers in total, but only four belong in the feature matrix."),
            (3, "The slice ending before the final element produces [18, 2] and [22, 0]. Index −1 takes the final element itself, so the targets form a flat list of two numbers."),
            (6, "The first length counts rows. The length of the first row counts columns. The assertion checks the number of targets, so it can catch a missing label but cannot detect two labels that were swapped."),
        ),
    ),
    "missing-data": investigation(
        "Repair a missing reading using its source",
        (
            "Two workshops send readings to the same monitoring service. A smaller machine usually runs at a lower temperature. A shared median would place both machines near the middle of the combined readings, even though neither normally operates there.",
            "Imputation makes a table usable for a model that expects numbers. It also makes an assumption about what the absent values would have been. Grouping by machine can help when the machine ID is known and there are enough observations per machine. A new machine needs a fallback rule.",
            "The first four rows form the training set. The last two readings are missing at prediction time. A separate sensor later supplies the audit temperatures in the rightmost column. Use those values only to evaluate the fills.",
        ),
        ("Machine", "Split", "Reading °C", "Audit °C"),
        [("A", "Train", 6, "—"), ("A", "Train", 8, "—"),
         ("B", "Train", 16, "—"), ("B", "Train", 20, "—"),
         ("A", "Test", "Missing", 7), ("B", "Test", "Missing", 17)],
        [
            checkpoint(
                "Fit a shared replacement",
                "A fitted preprocessing rule is part of the model. Compute it once from the training rows and save the result. Every missing test value will receive that same number under the shared rule.",
                "What temperature in degrees Celsius fills both gaps with a single training median?",
                12,
                "Sort the four available training readings and find the midpoint of the two central ones.",
                "The middle values are 8 and 16. The shared median is (8 + 16)/2 = 12. The two test inputs both become 12.",
                "Neither machine produced that reading during training. A median of an even number of observations can lie in a gap between two groups.",
            ),
            checkpoint(
                "Evaluate a machine-specific rule",
                "Use the training median of each machine for its own test row. Compare both imputation rules against the independent audit. Measure the absolute errors so the two machines cannot cancel each other’s misses.",
                "How many degrees of total absolute error does the grouped rule save over the shared rule across the two test readings?",
                9,
                "Measure the two errors for each rule before taking the difference of their totals.",
                "The shared rule misses by 5 degrees on A and 5 on B. The machine medians are 7 and 18. Their errors are 0 and 1. The grouped rule saves 10 − 1 = 9 degrees of total error.",
                "This improvement is specific to the two audited gaps. With only two training readings per machine, a single unusual event could move the group median substantially.",
            ),
            checkpoint(
                "Investigate an extreme value",
                "A technician recovers a fifth training reading for B. It is 80 degrees. Check the effect on the group median before deciding whether the measurement is erroneous.",
                "What is the updated median for machine B in degrees Celsius?",
                20,
                "Use only B’s original training values and the newly recovered reading.",
                "B now has [16, 20, 80]. The middle value is 20. The mean would be 116/3 ≈ 38.67. The median moves from 18 to 20 because the number of readings changes from even to odd.",
                "An extreme observation may be a real event. Check the unit, acquisition time and operating state before excluding it. If it represents a fault, it could be the most important example in the log.",
            ),
        ],
        (
            "Missing readings during overload",
            "Suppose the primary sensor drops readings whenever the machine exceeds 30 degrees. Would a small imputation error on the two audited examples justify using group medians for overload periods?",
            "The observed training temperatures describe ordinary operation. Missing rows during overload would have a different distribution. A median calculated from ordinary readings could hide the very events the monitoring service needs to detect.",
            "Keep the missing indicator, inspect independent readings during overload and evaluate those periods separately. Without a reliable fallback sensor, the service may need to report that the temperature is unknown.",
        ),
        """from statistics import median

training = {"A": [6, 8], "B": [16, 20]}
audit = {"A": 7, "B": 17}
shared = median(training["A"] + training["B"])
global_error = sum(abs(shared - y) for y in audit.values())
local_error = sum(abs(median(training[k]) - y)
                  for k, y in audit.items())
answers = shared, global_error - local_error, median([16, 20, 80])""",
        trace(
            "[7.5, 0, 12]\nFilled: [True, False, False]",
            "Replacing 90 with 900 leaves the middle pair at 7 and 8. Replacing it with 6 changes the sorted list to [4, 6, 7, 8] and the fill to 6.5. If no training values survive, choose an explicit fallback before calling median.",
            (3, "The generator supplies 4, 7, 8 and 90 to median. It skips None before comparing numbers. The two central values average to 7.5."),
            (5, "For each test entry, the conditional expression chooses fill only when the reading is None. The zero survives. The training rule stays fixed even though the test data contain other numeric values."),
            (6, "The mask records which positions need filling. It reads the original test list. Constructing it from the filled list would mark every position false and erase the evidence of missingness."),
        ),
    ),
    "histograms": investigation(
        "Read a histogram when the bins have different widths",
        (
            "A server handles twenty requests. Most finish within a few milliseconds. An engineer uses narrow bins for common latencies and a wide bin for the tail. Two bars show eight requests each. Do the observations concentrate equally in both regions?",
            "For equal widths, you can compare counts directly. With unequal widths the width itself affects how many observations fall inside a bin. A density histogram uses area to represent probability. Divide the fraction of observations in a bin by its width to get its height.",
            "The intervals below include their left endpoint and exclude their right endpoint. All twenty requests are represented. The table supplies counts rather than exact latencies, so any question about variation inside a bin needs an additional assumption.",
        ),
        ("From (ms)", "To (ms)", "Requests"),
        [(0, 1, 3), (1, 3, 8), (3, 7, 8), (7, 8, 1)],
        [
            checkpoint(
                "Estimate probability from counts",
                "The number of requests in a bin is a frequency. Dividing by the total gives its relative frequency. Each request contributes one observation, regardless of how long it took.",
                "What percentage of requests took at least 3 ms but less than 7 ms?",
                40,
                "Use the count in the third row and the total count across all rows.",
                "The interval contains 8 of the 20 requests. Its relative frequency is 0.4, or 40%. The interval from 1 to 3 ms has exactly the same mass.",
                "A latency of exactly 7 ms belongs to the final bin. Changing the boundary convention can move observations that sit on an edge, especially when a timer rounds to whole milliseconds.",
            ),
            checkpoint(
                "Compute a height that preserves area",
                "The interval from 1 to 3 ms covers two milliseconds. The interval from 3 to 7 covers four. A rectangle spanning twice the width can carry the same area at half the height.",
                "What should the density height of the 1 to 3 ms bar be, in probability per millisecond?",
                0.2,
                "First find the fraction of requests in the interval. Divide by the interval width.",
                "The mass is 8/20 = 0.4. Dividing by two gives 0.2 per millisecond. The third bar has density 0.4/4 = 0.1 per millisecond. The second region has twice the density.",
                "The other heights are 0.15 and 0.05. Multiply each height by its width and sum to recover one. A density height can exceed one for a very narrow interval. The area still represents a probability.",
            ),
            checkpoint(
                "Audit the chart’s geometry",
                "Suppose a plotting routine uses the raw counts as heights on an axis with the actual bin widths. The total area is now in request-milliseconds. A viewer who interprets the area as the share of requests will get a misleading picture.",
                "What total area would those four count-height rectangles occupy, in request-milliseconds?",
                52,
                "Multiply each count by its width and add the four products.",
                "The areas are 3 × 1, 8 × 2, 8 × 4 and 1 × 1. The total is 52. The third bin alone occupies 32/52 ≈ 61.5% of this area, although it contains just 40% of the requests.",
                "For counts, an equal-width categorical bar chart with interval labels avoids this particular problem. For a continuous latency axis, use density heights and keep the real interval widths.",
            ),
        ],
        (
            "Can you estimate the delayed fraction?",
            "The service target is a latency strictly below 5 ms. How many requests missed it? Give the tightest bounds you can obtain from the table.",
            "The last interval guarantees at least one miss. All eight records in the third interval could be below 5 ms, or all eight could be at least 5 ms. The count therefore ranges from 1 to 9.",
            "A uniform distribution inside that interval would suggest four misses there and five overall. That is an estimate based on an extra assumption. For a service report, keep the raw times or place a bin boundary at the target.",
        ),
        """bins = [(0, 1, 3), (1, 3, 8), (3, 7, 8), (7, 8, 1)]
n = sum(count for lo, hi, count in bins)
widths = [hi - lo for lo, hi, count in bins]
density = [count / n / (hi - lo) for lo, hi, count in bins]
area = sum(count * (hi - lo) for lo, hi, count in bins)
assert abs(sum(w * h for w, h in zip(widths, density)) - 1) < 1e-9
answers = 100 * bins[2][2] / n, density[1], area""",
        trace(
            "0 to 5 ***\n5 to 10 **\n10 to 15 *",
            "Width 2 gives six bins starting at 0, 2, 4, 6, 8 and 10. The counts are 1, 1, 2, 0, 1 and 1. With width 10 the counts are 5 and 1. To cover negative integers too, start at (min(values) // width) * width.",
            (2, "The list has six entries. The width is in the same units as the values. Here every value is an integer and the smallest is zero."),
            (3, "The range starts at zero and advances by five. Its stop is 11, so it visits 0, 5 and 10. The extra one allows the maximum to start a bin when it falls exactly on an edge."),
            (5, "The chained comparison tests both ends. Python counts True as one and False as zero when summing. Multiplying a string by the resulting count repeats the star that many times. The three lines contain six stars in total."),
        ),
    ),
    "baseline-error": investigation(
        "Is a better forecast worth its operating cost?",
        (
            "A campus shuttle team can keep a fixed forecast or use a second service that predicts attendance from a timetable. The service charges a fee for every day it runs. We need to know how much error it removes and whether the improvement pays for the fee.",
            "Keep the forecasts in the same row as the corresponding outcome. That makes each day a paired comparison. Define a positive improvement as the baseline’s absolute error minus the candidate’s absolute error. A positive average can conceal days where the candidate does worse.",
            "These are four later days that neither method used for training. The unit is the number of passengers. Each absolute error costs one point per passenger, and the timetable service charges two points per day.",
        ),
        ("Day", "Actual", "Baseline", "Timetable"),
        [("Mon", 6, 10, 7), ("Tue", 9, 10, 10), ("Wed", 12, 10, 12), ("Thu", 18, 10, 14)],
        [
            checkpoint(
                "Compare errors on the same days",
                "Find the absolute errors for both columns. Work day by day so that you can identify the observations that explain the difference in their averages.",
                "How much lower is the timetable forecast’s mean absolute error, in passengers?",
                2.25,
                "Subtract the two sums of absolute errors and divide by four.",
                "The baseline errors are 4, 1, 2 and 8. The timetable errors are 1, 1, 0 and 4. The means are 15/4 = 3.75 and 6/4 = 1.5. The improvement is 2.25 passengers.",
                "The paired improvements are 3, 0, 2 and 4. Tuesday contributes no improvement because the predictions were identical. The busiest day contributes four of the nine passengers saved.",
            ),
            checkpoint(
                "Express improvement relative to the baseline",
                "A relative improvement answers a different question. Divide the reduction by the original error. This is sometimes called skill relative to a reference forecast. State the reference and the metric whenever you report it.",
                "What percentage of the original mean absolute error does the timetable remove? Enter a number from 0 to 100.",
                60,
                "Use the reduction of 2.25 and the baseline error of 3.75.",
                "The fraction is 2.25/3.75 = 0.6. The candidate removes 60% of the baseline error. It retains the other 40%.",
                "The same absolute gain would look smaller against a weaker baseline with a larger error. When the baseline error is zero, this ratio is undefined. Report absolute errors alongside it.",
            ),
            checkpoint(
                "Include the fee",
                "Convert the reduction to points using the stated price per passenger. The fee applies on every day, including Tuesday when both models make the same forecast.",
                "How many net points does the timetable service save over all four days after paying its fee?",
                1,
                "Subtract four daily fees from the total reduction in error.",
                "The baseline costs 15 points. The timetable costs 6 for errors plus 8 in fees, for a total of 14. The net saving is one point. The break-even daily fee is 9/4 = 2.25.",
                "There is little room for variation. If Thursday’s saving vanished, the total reduction would be five and the fee would exceed it. Inspect the distribution of improvements before signing up for a fixed fee.",
            ),
        ],
        (
            "What if you can choose when to pay?",
            "A dispatcher suggests buying forecasts only on Monday, Wednesday and Thursday. How much would that have saved here? What would you need to know before repeating this strategy?",
            "Skipping Tuesday keeps all nine points of error reduction while lowering fees to six. That saves three points. The selection was made after seeing each outcome.",
            "A usable strategy must decide before observing attendance. You could use a published timetable to identify event days in advance. Freeze that rule, then measure its costs on a later set of days.",
        ),
        """days = [(6, 10, 7), (9, 10, 10), (12, 10, 12), (18, 10, 14)]
old = sum(abs(y - a) for y, a, b in days)
new = sum(abs(y - b) for y, a, b in days)
saved = old - new
answers = saved / len(days), 100 * saved / old, saved - 2 * len(days)""",
        trace(
            "2.67\n1.33",
            "With a double charge for shortages the totals become 12 and 7. For a reversal, change the last prediction of the second rule to 7. Its ordinary total is now 7 against 8, but the weighted cost rises to 13, one point above the baseline. Check the signs before adding.",
            (3, "The assertion requires a nonempty pair of equal lengths. Without it, zip would stop at the shorter sequence. The sum would then cover fewer observations than the denominator."),
            (5, "The actual counts are fixed for both comparisons. The function takes the absolute value of each individual error before summing, so a four-passenger shortage cannot cancel a surplus."),
            (7, "The first rule misses by 4, 0 and 4. The second misses by 1, 1 and 2. The two means are 8/3 and 4/3. Rounding happens only when printing."),
        ),
    ),
}
