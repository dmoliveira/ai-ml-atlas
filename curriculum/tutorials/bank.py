from . import data, models, neural

TUTORIALS = data.TUTORIALS + models.TUTORIALS + neural.TUTORIALS
BY_SLUG = {t["slug"]: t for t in TUTORIALS}

FIGURES = {
    "NumPy": ("Which residuals belong in the loss?", "A three by three residual matrix. Only the three diagonal values 1, 0 and −1 compare corresponding stations."),
    "pandas": ("One duplicate key changes the total", "The two rides at station A each match two zones. Their additional 10 and 20 minutes turn 42 into 72."),
    "SciPy": ("Time saved on matched scenes", "Eight differences range from −1 to 4 ms. The mean is 2 ms with a paired percentile bootstrap interval of 0.750 to 3.125 ms."),
    "Matplotlib": ("Median and central 90% of latency (ms)", "Linear has median 10 and endpoints 8 and 13. Tree has 8, 7 and 12. Ensemble has 7, 5 and 8, all in milliseconds."),
    "NetworkX": ("The fewest links or the fewest minutes?", "The two-link hill route takes 13 minutes. The three-link route via Quad and Cafe takes seven."),
    "scikit-learn": ("What does each split hold out?", "KFold hides visits but leaves their machines in training. GroupKFold holds out every visit for one device at a time."),
    "XGBoost": ("Validation RMSE by boosting round", "Validation error falls to zero at round 1 and then rises twice before early stopping."),
    "PyTorch": ("One softmax or two?", "The target probability falls from 0.8808 to about 0.682 after a second softmax. The loss rises from 0.1269 to 0.3832."),
    "Transformers": ("Padding changes the denominator", "A sequence keeps four token vectors and skips two padding positions. The pooled mean divides by four."),
    "FAISS": ("The nearest direction wins on cosine", "Document 0 wins the raw inner product. Document 1 is parallel to the query and has the highest cosine."),
}
for item in TUTORIALS:
    heading, description = FIGURES[item["library"]]
    item.update(figureTitle=heading, alt=description)

HINTS = {
    "NumPy": "Cross out the second dimension only. Which axis still describes the batch?",
    "pandas": "Look at station C. Decide which table contains its key and where the uniqueness check runs.",
    "SciPy": "Write (old + 100) − (new + 100) for that one pair before averaging.",
    "Matplotlib": "Mark 7, 9 and 12 on a number line. Measure each gap from the new center.",
    "NetworkX": "Add the revised climb to the five-minute descent. The three other links still cost 2, 2 and 3.",
    "scikit-learn": "Could two visits from the same device have different row indices?",
    "XGBoost": "Count how many integers are in range(0, 4). Is iteration 4 included?",
    "PyTorch": "Factor exp(7) out of the numerator and denominator of the softmax probability.",
    "Transformers": "Which of the three dimensions should reuse a single flag across all of its coordinates?",
    "FAISS": "An inner product scales linearly in the query. Compare the norms before and after normalization.",
}
for item in TUTORIALS:
    item["hint"] = HINTS[item["library"]]
