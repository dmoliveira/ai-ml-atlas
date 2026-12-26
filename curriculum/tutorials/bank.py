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
