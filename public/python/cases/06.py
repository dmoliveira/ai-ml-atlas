# The better ROC AUC misses the first alarm
# Which detector should run when operators reject any threshold that produced a false alarm on validation?
# Score from 0 to 1
# Change the budget to one. Predict which detector becomes preferable and whether either AUC changes.

a = "NPPPPNNNNN"
b = "PPNNNNNNPP"
budget = 0

def auc(order):
    wins = sum(order[i+1:].count("N")
               for i, kind in enumerate(order) if kind == "P")
    return wins / (order.count("P") * order.count("N"))

def recall(order, limit):
    hits = false_alarms = 0
    for kind in order:
        false_alarms += kind == "N"
        if false_alarms > limit:
            break
        hits += kind == "P"
    return hits / order.count("P")

rows = [("A AUC", auc(a)), ("B AUC", auc(b)),
        ("A recall", recall(a, budget)), ("B recall", recall(b, budget))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
