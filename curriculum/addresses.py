"""Stable public slugs for chapters, experiments and projects. Keep study keys separate."""
PATHS = [
    ("python-for-data-science", "outliers-mean-and-median", "bike-demand-forecast"),
    ("mathematics-for-machine-learning", "gradient-descent-3d", "gradient-descent-sensor-calibration"),
    ("machine-learning-evaluation", "classification-threshold", "data-leakage-fault-detection"),
    ("ai-search-and-planning", "rover-pathfinding", "astar-route-planning"),
    ("regression", "linear-regression", "server-power-regression"),
    ("classification", "knn-decision-boundary", "classifying-moons"),
    ("trees-and-gradient-boosting", "gradient-boosting", "xgboost-vs-random-forest"),
    ("unsupervised-learning", "pca-3d", "clustering-handwritten-digits"),
    ("neural-networks", "relu-network", "pytorch-xor"),
    ("computer-vision", "convolution-filters", "pytorch-digit-classifier"),
    ("time-series-and-sequences", "signal-sampling", "gru-load-forecast"),
    ("transformers-and-language", "attention-mask", "train-a-tiny-bert"),
    ("vector-search-and-retrieval", "vector-search-3d", "faiss-search-index"),
    ("generative-models", "diffusion-noise", "diffusion-denoising"),
    ("reinforcement-learning", "value-iteration", "rover-q-learning"),
    ("responsible-ml-systems", "release-criteria", "model-release-audit"),
]


def paths(number):
    chapter, lab, project = PATHS[number - 1]
    return dict(chapter=f"chapters/{chapter}/", lab=f"labs/{lab}/", project=f"projects/{project}/")
