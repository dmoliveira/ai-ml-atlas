from . import session, explain, worked, experiment, problem


SESSIONS = {
    "honest-splits": session(
        "Choose a test set that represents the next prediction and quantify how repeated observations can inflate a score.",
        explain(
            "Who or what will be new at deployment?",
            "A vibration monitor records several clips per motor. A model might learn the pitch of each individual motor and associate that pitch with its usual label. A random split of clips can reward that memory. If the next prediction concerns a motor the model has never seen, keep all its recordings together.",
            "Write a one-sentence deployment goal. For a new motor, split by motor ID. For tomorrow’s readings from known motors, use a time cutoff. For a new factory, hold out entire factories. If you need new motors at future dates, enforce both requirements and test whether there are enough examples of each fault type.",
            "Training selects parameters. Validation selects the model, preprocessing and threshold. A final test estimates how the chosen procedure performs on fresh cases. If you inspect the test results and then adjust the model, those cases have influenced your choice. Reserve fresh evidence for the revised procedure.",
        ),
        worked(
            "Estimate the risk of overlap",
            "Each motor produces four clips. Put each clip independently into training with probability 0.8 and into testing otherwise. This is a simple random assignment model with no fixed split size.",
            [
                "For one motor, the chance of all four clips entering training is 0.8⁴ = 0.4096. The chance that all four enter testing is 0.2⁴ = 0.0016.",
                "The two events are mutually exclusive. Every other assignment puts that motor in both sets. The overlap probability is 1 − 0.4096 − 0.0016 = 0.5888.",
                "With 100 motors the expected number shared is about 59. Even a test clip chosen at random has a high chance of familiar neighbors. Given that clip is in testing, the probability its three siblings are all in testing is 0.2³ = 0.008.",
                "Assign each motor once and carry all its clips with it. The probability of overlap drops to zero. Check actual IDs after the split because duplicates, aliases or missing serial numbers can defeat a correct splitting algorithm.",
            ],
            "A fixed-size random split has slightly different probabilities. The practical test is the intersection of group identifiers. Include the rule used to construct those identifiers in the experiment record.",
        ),
        experiment(
            "How quickly does clip overlap grow?",
            "Hold the training fraction at 80%. Increase the number of clips per motor. Predict both the chance of a shared motor and the chance a test clip has a sibling in training.",
            """p = 0.8
for clips in [1, 2, 4, 8]:
    shared = 1 - p**clips - (1-p)**clips
    familiar = 1 - (1-p)**(clips-1)
    print(clips, f"{shared:.2%}", f"{familiar:.2%}", sep=" | ")""",
            ("Clips", "Shared motor", "Familiar test clip"),
            [(1, "0.00%", "0.00%"), (2, "32.00%", "80.00%"),
             (4, "58.88%", "99.20%"), (8, "83.22%", "100.00%")],
            "The last percentage rounds up. There is still a small probability that all eight clips are in testing. The third column conditions on one clip already being in testing. The second asks about any motor, including one whose clips all went to training.",
            "Set p to 0.5 and compare the overlap for four clips. Try 0.95 next. Explain why the shared-motor fraction can fall while the familiar-test-clip fraction rises.",
        ),
        problem(
            "Design a test for a new factory",
            "You have sites A, B and C, each with monthly inspections from January to June. You need a July forecast at an unfamiliar site. Sketch a training, validation and test split that evaluates both site transfer and time. Which rows can supply features if a label takes 30 days to arrive?",
            "Choose a site and a prediction date for each evaluation. At every fit, check the date on which the label becomes available.",
            "One design trains on A through March, validates on B in May and reserves C in June as the final test. Recreate the data available at the start of May and June. Training on March labels requires that they have arrived by the May fit. Keep all C labels and records out of fitting and model selection.",
            "For the final test, a procedure could refit on available A and B labels through April if that was specified before looking at C. May labels near the end of the month arrive too late for an early June fit. Use the actual arrival dates. June on C is one proxy for July at a new site. Report that the site-to-site uncertainty remains large.",
        ),
    ),
    "pipeline": session(
        "Fit transformations on training data, apply the same parameters to new rows and identify the exact operation that leaks information.",
        explain(
            "Separate fitting from applying a rule",
            "A pipeline is an ordered sequence of operations. A median imputer learns a fill value, a scaler learns a center and scale, and a model learns prediction parameters. Each stage receives the output of the previous one. A transformation that looks harmless may use statistics from rows that are supposed to be unseen.",
            "For a min–max scaler, store the training minimum a and maximum b. For b > a, transform x to (x − a)/(b − a). Training values lie between zero and one. A later observation can be outside that range. This can be useful evidence of change. Clipping is a separate decision that discards information about how far a value lies outside the training range.",
            "During validation, fit the whole sequence on that fold’s training rows. Apply those stored parameters to the held-out rows. Recompute the parameters for the next fold. Even a step that ignores labels can leak information about the future distribution. A feature selector that reads labels needs the same discipline.",
        ),
        worked(
            "Follow a missing reading into a model",
            "The training column is [2, missing, 8, 14]. The validation column is [missing, 20]. The model raises an alarm when the scaled value exceeds 0.75.",
            [
                "The observed training values have median 8. Fill the training gap with 8. The training minimum and maximum are 2 and 14. The scale width is 12.",
                "Apply the fitted imputer to validation. Its missing value becomes 8. The scaled values are (8 − 2)/12 = 0.5 and (20 − 2)/12 = 1.5. Only the second row raises an alarm.",
                "If you fit the scaler on validation itself after filling, its endpoints are 8 and 20. The same physical reading of 8 now maps to zero. A model that learned a threshold on one scale receives another.",
                "If you fit both stages on the union before splitting, the observed median becomes 11. The endpoints become 2 and 20. A training reading of 14 now maps to 12/18 = 0.667 instead of 1. The held-out set has altered the training representation.",
            ],
            "Store the imputer, scaler and model together. A useful deployment test sends the same raw row through the saved pipeline and the training implementation and compares the final scores.",
        ),
        experiment(
            "Can a future measurement change a past score?",
            "Hold the physical reading at 14. Fit a scaler on the same three training measurements with and without one extra observation. Which version can change the score of 14?",
            """train = [2, 8, 14]
for future in [14, 20, 50]:
    fixed = (14 - min(train)) / (max(train) - min(train))
    leaked = train + [future]
    value = (14 - min(leaked)) / (max(leaked) - min(leaked))
    print(future, f"{fixed:.3f}", f"{value:.3f}", sep=" | ")""",
            ("Future reading", "Train only", "Combined"),
            [(14, "1.000", "1.000"), (20, "1.000", "0.667"), (50, "1.000", "0.250")],
            "The train-only column stays fixed. The combined column changes because the future row moves the maximum. A test using only the first row would tell you both approaches behave alike. Use a value outside the observed range when checking a data pipeline for leakage.",
            "Try a future value of −10. The score of 14 stays at one because 14 remains the maximum. Replace 14 in the score calculation with 8 and test again. Which endpoint changed?",
        ),
        problem(
            "Find a leak that does not use a label",
            "Training values are 1, 3 and 5. The validation value is 9. A teammate centers the combined column and then splits it. Find the resulting training and validation inputs. Give a test that would catch the problem even if you could not read the source code.",
            "The centered value is x minus the fitted mean. Change the validation row and see whether the training inputs change.",
            "The combined mean is 18 ÷ 4 = 4.5. The training inputs become −3.5, −1.5 and 0.5, and validation becomes 4.5. With a training mean of 3, the correct inputs are −2, 0 and 2, and validation becomes 6.",
            "Keep the training data fixed, replace 9 with 101 and rerun the preprocessing. Properly fitted training inputs stay at −2, 0 and 2. The combined mean rises to 27.5. A change to the training inputs reveals an unwanted dependency. This test is useful even if the labels were completely hidden.",
        ),
    ),
    "confusion": session(
        "Reconstruct a confusion matrix from operational counts and choose a metric that answers the question an operator actually asked.",
        explain(
            "Read the matrix from either direction",
            "Define the positive class before counting. In an inspection problem it might mean a defective part. A true positive is a real defect sent to inspection. A false positive is a good part sent there. A false negative is a defect that slips through. A true negative is a good part that passes. Write these descriptions next to the cells before using abbreviations.",
            "Recall asks what fraction of actual defects the model caught. Precision asks what fraction of the inspection queue actually needs repair. Specificity asks what fraction of good parts the model passed. Higher recall can require a larger queue. Which measure matters depends on the cost and capacity of the next action.",
            "When a class is rare, accuracy can be high even if every defect is missed. Compare with a rule that always predicts the common class. If a model produces no alarms, precision has an empty denominator. Report the number of alarms and the convention your software uses for that case.",
        ),
        worked(
            "Translate an inspection log into metrics",
            "A factory ships 2,000 parts. Of these, 50 are defective. The model sends 80 parts for inspection and catches 40 of the defects.",
            [
                "The 40 caught defects are true positives. The other 10 defects are false negatives. Of the 80 inspections, 40 were unnecessary, so there are 40 false positives.",
                "There are 1,950 good parts. Subtract 40 false alarms to get 1,910 true negatives. Check that all four counts add to 2,000.",
                "Precision is 40/80 = 50%. Recall is 40/50 = 80%. Specificity is 1,910/1,950 ≈ 97.95%. The false positive rate is its complement, about 2.05%.",
                "Accuracy is (1,910 + 40)/2,000 = 97.5%. An always-pass rule also has accuracy 97.5%. It catches zero defects. Both rules make 50 errors, but their consequences differ.",
            ],
            "Balanced accuracy averages recall and specificity. It is about 88.97% here and 50% for the always-pass rule. It gives equal weight to the two classes, which may differ from the costs of the two mistakes.",
        ),
        experiment(
            "Which operating rule fits the queue?",
            "All three rules process the same 50 defective and 1,950 good parts. The queue holds 80 inspections. Find the feasible rule with the highest recall.",
            """for name, tp, fp in [("Strict", 25, 5), ("Middle", 40, 40),
                     ("Loose", 48, 130)]:
    queued = tp + fp
    precision = tp / queued
    recall = tp / 50
    print(name, queued, f"{precision:.1%}", f"{recall:.1%}",
          sep=" | ")""",
            ("Rule", "Queue", "Precision", "Recall"),
            [("Strict", 30, "83.3%", "50.0%"), ("Middle", 80, "50.0%", "80.0%"),
             ("Loose", 178, "27.0%", "96.0%")],
            "The middle policy exactly fills the queue and catches 40 defects. The loose policy catches eight more but sends an extra 98 parts for inspection. A feasible rule must account for true and false alarms together.",
            "Add a fourth policy that catches 42 defects with 38 false alarms. Compare it with the middle policy. Now try a rule with zero alarms and report precision as undefined.",
        ),
        problem(
            "Recover the missing cells",
            "A detector catches 24 of 30 defects in 600 parts. Its precision is exactly 40%. Recover all four counts and the number of safe parts that pass. An engineer says the false positive rate is 60%. Check that claim.",
            "First use precision to reconstruct the total number of alarms. For the false positive rate, use all the good parts as your denominator.",
            "The 24 true positives are 40% of the alarms, so 60 parts are inspected. That leaves 36 false positives. Six defects are missed. Of the 570 good parts, 570 − 36 = 534 pass. The counts in the order TN, FP, FN, TP are [534, 36, 6, 24].",
            "The false positive rate is 36/570 ≈ 6.32%. The value 60% describes the fraction of alarms that were false, 36/60. Both statistics use the same numerator. Which one matters depends on whether the question concerns good parts or the inspection queue.",
        ),
    ),
    "thresholds": session(
        "Select an operating threshold from validation scores, accounting for error costs, ties and the number of cases a team can inspect.",
        explain(
            "A score becomes an action at a threshold",
            "A model ranks cases by risk. An operator still needs a rule for deciding which cases to inspect. With the convention score ≥ threshold, lowering the cutoff can only add cases to the queue. Recall cannot fall. Precision can rise or fall because it depends on the mix of new cases.",
            "If the score is a calibrated probability p of a fault, compare the expected cost of two actions. Ignoring a case costs p times the price of a miss. Inspecting it costs (1 − p) times the price of a false alarm, assuming correct decisions cost nothing. With costs M and F, the inspection rule is p ≥ F/(M + F). This gives a tie at the cutoff.",
            "A ranking score need not be a probability. You can still sweep its distinct values on validation data and calculate the cost of each policy. Include the action of flagging nobody. When several scores tie, a single threshold admits all of them together. Capacity can require an explicit tie-breaking rule.",
        ),
        worked(
            "Choose a threshold with tied scores",
            "Five validation cases have scores 0.90, 0.75, 0.75, 0.40 and 0.20. Their labels in that order are fault, healthy, fault, healthy and fault. A miss costs 4 and a false alarm costs 1.",
            [
                "A cutoff above 0.90 flags nobody and costs 3 × 4 = 12. At 0.90 the first fault is caught, leaving two misses and a cost of 8.",
                "At 0.75 two more cases enter the queue. One adds a false alarm, the other removes a miss. The total falls to 1 + 4 = 5. At 0.40 another false alarm raises it to 6.",
                "At 0.20 all five enter. All three faults are caught, so the cost is 2. This is the cheapest of the available thresholds under the stated prices.",
                "Now limit the queue to three cases. The lowest feasible cost is 5 at 0.75. With a limit of two cases, no threshold produces a queue of exactly two because of the tie. A separate, predefined rule for ties could fill that slot.",
            ],
            "A threshold chosen on these five cases can fit their accidents. Estimate performance on fresh data and check the queue size under realistic volumes. Costs and capacity should be specified before that evaluation.",
        ),
        experiment(
            "How much is another inspection worth?",
            "Use the five validation cases. Compare the total price under two different penalties for a missed fault. Which policy wins when both mistakes cost one point?",
            """scores = [0.90, 0.75, 0.75, 0.40, 0.20]
labels = [1, 0, 1, 0, 1]
for t in [1, 0.9, 0.75, 0.4, 0.2]:
    selected = [s >= t for s in scores]
    missed = sum(y and not a for y, a in zip(labels, selected))
    false = sum(a and not y for y, a in zip(labels, selected))
    print(t, sum(selected), false + missed, false + 4*missed,
          sep=" | ")""",
            ("Cutoff", "Queue", "Cost ×1", "Cost ×4"),
            [(1, 0, 3, 12), (0.9, 1, 2, 8), (0.75, 3, 2, 5),
             (0.4, 4, 3, 6), (0.2, 5, 2, 2)],
            "Equal prices give a three-way tie between queue sizes one, three and five. If processing time matters, the smallest queue wins that tie. A higher penalty for misses changes the ordering. The two cost columns use the same cases and differ only in the weight of each missed fault.",
            "Change the comparison from >= to >. Compare the result at 0.75. Then change one of the tied scores to 0.76 and compute the cost of inspecting just the first two rows.",
        ),
        problem(
            "A probability cutoff under a capacity limit",
            "A calibrated model assigns four cases probabilities 0.8, 0.5, 0.25 and 0.1. A missed fault costs 9 and an unnecessary inspection costs 3. Find the optimal rule without capacity constraints. If only two inspections are possible, choose the two and calculate the expected total cost.",
            "For each case, compare 9p for leaving it alone with 3(1 − p) for inspecting. Rank cases by the expected savings.",
            "The cutoff is 3/(9 + 3) = 0.25. The first two cases benefit from inspection. The third has equal expected cost under either action. The last should pass. With no capacity limit you can inspect the first three or just the first two.",
            "The savings from inspection are 12p − 3, giving 6.6, 3, 0 and −1.8. Select the first two. The expected total is 0.6 + 1.5 + 2.25 + 0.9 = 5.25. This is an expectation across possible labels. It is not a guarantee about one batch.",
        ),
    ),
    "cross-validation": session(
        "Compare two models on shared folds, combine errors with the right weights and explain what a cross-validation score estimates.",
        explain(
            "What happens when you rotate the held-out data?",
            "In k-fold cross-validation, partition the training collection into k folds. For each fold, fit on the other k − 1 folds and predict the held-out rows. Every observation receives one prediction from a fit that excluded it. These are out-of-fold predictions. A final model trained on all available data can differ from any of those fits.",
            "For a fair comparison, give both candidates the same folds. Then inspect the paired differences and the predictions on difficult rows. The rows inside a held-out group may be strongly related. Choose the splitting unit to match deployment. For forecasting, use past data to predict later measurements instead of rotating future observations into training.",
            "Averaging fold scores gives each fold equal influence. Pooling the individual errors gives each row equal influence. For a mean loss these approaches agree when all folds have the same size. For nonlinear metrics such as F1, even equal fold sizes need not make the two calculations agree.",
        ),
        worked(
            "Two sensible averages can choose different models",
            "Three validation folds contain 10, 20 and 70 rows. Their mean absolute errors for A are 1, 2 and 5. For B they are 3, 3 and 3. Lower is better.",
            [
                "Give each fold equal weight. A scores (1 + 2 + 5)/3 ≈ 2.67. B scores 3. A wins two of the three folds and has the lower average fold loss.",
                "Reconstruct absolute error totals for A. These are 10, 40 and 350. The total is 400 across 100 rows, giving a pooled MAE of 4. B has a total of 300 and a pooled MAE of 3.",
                "The row-weighted comparison favors B because the largest fold carries most of the observations. If each fold represents a factory and the target is a typical factory, an equal-factory average may better express the question.",
                "Choose the unit before seeing the result. Keep the other calculation as a sensitivity analysis. A model that fails on the largest factory can still look good if every factory counts equally.",
            ],
            "Cross-validation folds share much of their training data. Their outcomes are dependent. A small spread across folds alone does not justify a narrow confidence interval for future performance.",
        ),
        experiment(
            "How much does the largest fold matter?",
            "Keep the first two fold sizes and all six losses fixed. Vary the size of the third group. Which group size produces a tie in pooled loss?",
            """for n in [10, 20, 30, 70]:
    sizes = [10, 20, n]
    def pooled(losses):
        total = sum(s*x for s, x in zip(sizes, losses))
        return total / sum(sizes)
    a, b = pooled([1, 2, 5]), pooled([3, 3, 3])
    print(n, f"{a:.2f}", f"{b:.2f}",
          "A" if a < b else "B" if b < a else "Tie", sep=" | ")""",
            ("Last group", "MAE A", "MAE B", "Winner"),
            [(10, "2.50", "3.00", "A"), (20, "3.00", "3.00", "Tie"),
             (30, "3.33", "3.00", "B"), (70, "4.00", "3.00", "B")],
            "The third group adds two units of excess error per row for A. The first two give A an advantage of 20 + 20 = 40. Twenty rows in the third group exactly cancel that advantage. This is a weighting experiment with fixed losses. A new real split could also change the fitted models.",
            "Set the last loss of A to 4 and find the new break-even group size. Check the result by calculating the paired differences before pooling.",
        ),
        problem(
            "Keep tuning out of the performance estimate",
            "You have five outer folds. Inside each outer training set, you compare six hyperparameter values with four inner folds, then refit the winner once. How many fits are required before the final deployment fit? Can you pick the best setting using all five outer scores and still report those scores as independent evidence?",
            "Count the inner fits for one outer round. Add one refit before moving to the next outer fold.",
            "Each outer round needs 6 × 4 = 24 inner fits and one refit on its training portion. The total is 5 × 25 = 125. Each outer test fold evaluates a complete model-selection procedure. It may receive a different winning setting from the others.",
            "Selecting settings using those outer outcomes turns them into validation information. To deploy, run the same inner selection procedure on all available development rows, then refit the selected model. Use the outer scores to describe that procedure. If you revise it after reviewing those scores, assess the revision on fresh cases.",
        ),
    ),
    "calibration": session(
        "Check whether predicted probabilities agree with observed rates and distinguish calibration, discrimination and overall probability error.",
        explain(
            "What does a prediction of 0.8 mean?",
            "For a well-calibrated binary model, cases assigned probability 0.8 should include about 80% positives over many comparable decisions. A single case has a label of zero or one. It cannot settle the question. Group similar probabilities, count the observations and compare the average prediction with the observed fraction in each group.",
            "A reliability diagram places the mean prediction on the horizontal axis and the observed rate on the vertical axis. Points below the diagonal indicate overprediction of the positive class. A small group can land far from the line by chance. Show the counts and check whether the pattern survives a different grouping.",
            "A model that gives every case the base rate can be calibrated overall while offering no useful ranking. A discriminating model can rank cases correctly yet exaggerate its certainty. The Brier score tracks squared probability errors. It rewards confident correct predictions and penalizes confident mistakes. Lower is better.",
        ),
        worked(
            "Compare two forecasts on the same four outcomes",
            "The labels are [0, 0, 1, 1]. Model A gives every case probability 0.5. Model B predicts [0.1, 0.1, 0.8, 0.8].",
            [
                "For A the single group has predicted probability 0.5 and observed rate 0.5. Its squared errors are all 0.25, giving Brier score 0.25.",
                "For B the low group has observed rate 0 and the high group has observed rate 1. The prediction gaps are 0.1 and 0.2 in magnitude. Both groups have only two observations.",
                "Model B’s errors are 0.01, 0.01, 0.04 and 0.04. Its Brier score is 0.10 ÷ 4 = 0.025. Its average score is 0.45 and its observed overall rate is 0.5.",
                "The constant model gets the overall rate exactly right. B separates all positives from negatives and has the lower Brier score. Both findings can hold at once.",
            ],
            "A four-case sample illustrates the distinction. Use many independent cases to assess calibration and reserve separate data to fit any adjustment. Recheck the probabilities when the population changes.",
        ),
        experiment(
            "Can the ranking stay fixed while probability quality changes?",
            "Each candidate assigns a lower probability to the first two cases and a higher one to the last two. The labels are 0, 1, 1 and 1. Compare the observed fraction in each pair with the predicted probability.",
            """labels = [0, 1, 1, 1]
for name, a, b in [("Cautious", 0.4, 0.6),
                   ("Matched", 0.5, 1.0), ("Sharp", 0.1, 0.99)]:
    p = [a, a, b, b]
    loss = sum((x-y)**2 for x, y in zip(p, labels)) / len(p)
    print(name, a, b, f"{loss:.4f}", sep=" | ")""",
            ("Rule", "Low pair", "High pair", "Brier"),
            [("Cautious", 0.4, 0.6, "0.2100"), ("Matched", 0.5, 1.0, "0.1250"),
             ("Sharp", 0.1, 0.99, "0.2051")],
            "All rankings have the same ties and order. The matched probabilities equal the observed frequencies. The sharp model nearly solves the high group but takes a large loss on the positive case in the low group. The best constant probability within each group under squared loss is that group’s empirical mean.",
            "Set the high probabilities to 0.9 for all three rules. Search over the low probability in steps of 0.1. Then change the second label to zero and repeat. Which low probability now minimizes the loss?",
        ),
        problem(
            "Spot a hidden calibration error",
            "A model assigns probability 0.2 to 100 cases and 0.8 to another 100. The first group contains 40 positives and the second 60. Calculate the overall predicted and observed rates, each group’s gap and the Brier score. Would one large bin show the error?",
            "Use the four combinations of predicted probability and binary label. A positive case contributes (1 − p)² and a negative one contributes p².",
            "Both overall rates equal 0.5. The low group underpredicts by 0.2 and the high group overpredicts by 0.2. One bin would show perfect agreement. The two errors have opposite signs and cancel.",
            "The first group contributes 40 × 0.64 + 60 × 0.04 = 28. The second contributes 60 × 0.04 + 40 × 0.64 = 28. The Brier score is 56 ÷ 200 = 0.28. A constant 0.5 forecast would score 0.25. Check whether recalibration improves performance on new rows.",
        ),
    ),
}
