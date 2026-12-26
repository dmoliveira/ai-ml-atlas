from .titles import LESSONS
from .foundations import DATA, MATH, EVALUATION, SEARCH
from .machine_learning import REGRESSION, CLASSIFICATION, ENSEMBLES, UNSUPERVISED
from .deep_learning import NETWORKS, VISION, SEQUENCES, LANGUAGE
from .advanced import RETRIEVAL, GENERATION, DECISIONS, SYSTEMS

CHAPTERS = (
    DATA, MATH, EVALUATION, SEARCH,
    REGRESSION, CLASSIFICATION, ENSEMBLES, UNSUPERVISED,
    NETWORKS, VISION, SEQUENCES, LANGUAGE,
    RETRIEVAL, GENERATION, DECISIONS, SYSTEMS,
)

# Specific implementation details that students can check against upstream docs.
SOURCES = {
    "density": ("scikit-learn · DBSCAN", "https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html"),
    "xgb-leaves": ("XGBoost · Tree boosting math", "https://xgboost.readthedocs.io/en/stable/tutorials/model.html"),
    "permutation": ("scikit-learn · Permutation importance", "https://scikit-learn.org/stable/modules/permutation_importance.html"),
    "dropout": ("PyTorch · Dropout", "https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout"),
    "convolution": ("PyTorch · Conv2d", "https://docs.pytorch.org/docs/stable/generated/torch.nn.modules.conv.Conv2d.html"),
    "language-loss": ("Hugging Face · Perplexity", "https://huggingface.co/docs/transformers/en/perplexity"),
    "flat-index": ("FAISS · Metrics and distances", "https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances"),
    "td": ("Gymnasium · Handling time limits", "https://gymnasium.farama.org/tutorials/gymnasium_basics/handling_time_limits/"),
}


def lookup(number, slug):
    return {**CHAPTERS[number - 1][slug], "source": SOURCES.get(slug), "title": LESSONS[slug],
            "reverse": bool(sum(ord(c) for c in slug) % 2)}
