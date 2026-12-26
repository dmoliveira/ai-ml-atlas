# When a category reveals its own answer
# A rare category predicts the label almost perfectly on training data. Is it useful information or a shortcut through the target column?
# Mean squared probability error
# Change the third row of results to k = 3. Predict the two probabilities after observing a single label. Does the smoothed estimate beat the prior?

families = "AABBCCDD"
labels = [1, 1, 0, 0, 1, 0, 0, 1]
prior = 0.5

def brier(cross_fit, k):
    errors = []
    for i, family in enumerate(families):
        train = [y for j, y in enumerate(labels)
                 if families[j] == family
                 and (not cross_fit or i % 2 != j % 2)]
        p = (sum(train) + k * prior) / (len(train) + k) if train else prior
        errors.append((labels[i] - p)**2)
    return sum(errors) / len(errors)

rows = [("Own row included", brier(False, 0)),
        ("Cross-fitted", brier(True, 0)),
        ("Cross-fit + prior", brier(True, 1)),
        ("Fixed prior", sum((y-prior)**2 for y in labels) / len(labels))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
