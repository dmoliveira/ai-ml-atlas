from . import problem

QUESTIONS = {
    1: problem(
        "Use Python to turn rows into a forecast. Decide what a blank means, plot the data and compare two predictions with mean absolute error.",
        "missing-data",
        "What did the bike counter miss?",
        "A rack logged 12, 18, blank and 30 returns on four Mondays. Your classmate calls the average 15 and uses it to plan next Monday’s staffing. Reproduce that answer, then show what a different interpretation of the blank would do.",
        "Adding the three readings gives 60. Dividing by four quietly assigns zero to the blank. If the counter lost power, you have three observations and their mean is 20. The mean for all four days is still unknown. A maintenance log could distinguish an outage from a day when the rack was closed.",
        "The counter was offline. A separate door sensor proves between 8 and 16 bikes entered that day. Can either earlier number be the exact four-day average?",
        "The smallest possible mean is (60 + 8) ÷ 4 = 17. The largest is (60 + 16) ÷ 4 = 19. Both 15 and 20 fall outside that interval. This is a bound on the past, so a forecast for next Monday still needs a check on later data.",
    ),
    2: problem(
        "Use vectors and matrices to represent a sensor, reason about uncertainty and trace how a derivative changes one gradient descent step.",
        "gradient-descent",
        "Why did changing units break the optimizer?",
        "Calibrate one sensor with prediction w × x and loss ½(wx − y)². Use x = 2, y = 6, w = 0 and learning rate 0.1. Calculate the first new weight and loss. Your partner must explain the sign of the update.",
        "The derivative with respect to w is (wx − y)x. It starts at −12, so subtracting 0.1 × (−12) raises w to 1.2. The prediction is 2.4 and the loss falls from 18 to 6.48. A positive input and a low prediction make increasing the weight helpful here.",
        "Express the input in tenths of the old unit, so x becomes 20 while y stays 6. What learning rate gives the same first prediction from zero?",
        "The gradient is now −120. A weight of 0.12 gives the desired 2.4, so the step size must be 0.001. Scaling x by ten scales both the update and its effect on the prediction by ten. This calculation assumes one weight, one sample and no intercept.",
    ),
    3: problem(
        "Design a leakage-free experiment, read a confusion matrix and choose a classification threshold that reflects the cost of errors.",
        "thresholds",
        "Which alarm rule can the team afford?",
        "Two thresholds were tested on the same labeled validation set. A misses 2 faults and raises 18 false alarms. B misses 5 faults and raises 3 false alarms. Treat a false alarm as one unit of work. How costly must a miss be for A to win?",
        "Write the costs as 2m + 18 and 5m + 3, where m is the cost per missed fault. The costs tie at m = 5. Above 5, the three faults that A catches are worth more than its fifteen extra false alarms. Below 5, B costs less.",
        "A missed fault costs 8 units. The inspection team can process at most 12 false alarms. Which of these policies could be deployed under that constraint?",
        "A costs 34 and B costs 43. Only B meets the stated limit. Ask whether the cap really applies to false alarms or to all alarms. A cap on all alarms also requires true positive counts. Test the selected policy on untouched cases.",
    ),
    4: problem(
        "Choose a state representation and compare breadth-first search, uniform-cost search and A*. Extend the reasoning to constraints and games.",
        "a-star",
        "Can a route estimate be too optimistic?",
        "A robot has two routes. Start → A costs 2 and A → Goal costs 6. Start → B costs 4 and B → Goal costs 2. Use A* with estimates h(A) = 1, h(B) = 2 and h(Goal) = 0. List the nodes removed from the priority queue until the first goal is removed.",
        "After Start, A has priority 2 + 1 = 3 and B has priority 4 + 2 = 6. A proposes a goal costing 8. B still has lower priority and finds a goal costing 6. The removal order is Start, A, B, Goal. The low estimate at A costs an extra expansion.",
        "A traffic model changes h(B) to 5. Can the same stopping rule return a route that costs too much?",
        "Yes. B now has priority 9 and the goal reached via A has priority 8. The search returns 8 even though the route via B costs 6. The estimate of 5 exceeds the remaining cost of 2. Overestimating can invalidate the usual optimality guarantee.",
    ),
}
