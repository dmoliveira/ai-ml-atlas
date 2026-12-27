from . import workshop


WORKSHOPS = {
    "tf-idf": workshop(
        "scikit-learn", "Use word order to separate nearly identical search results",
        (
            "A maintenance index contains three titles. “Valve leak” describes an event, “leak valve” names a component and “pump noise” describes another event. An operator searches for “valve leak”. The first two titles have exactly the same individual words.",
            "Fit TfidfVectorizer on the titles alone. Compare individual words, adjacent pairs and a vocabulary containing both. Transform the query using the fitted vocabulary. The default normalization makes every nonzero vector have length one.",
            "Multiply the document vectors by the query vector to get cosine similarities. Inspect the first two scores. The third document shares no features with the query, so it scores zero under all three choices.",
        ),
        ("Features", "Exact phrase", "Reversed phrase"),
        [("Words", 1, 1), ("Pairs only", 1, 0), ("Words + pairs", 1, 0.5363)],
        (
            "Which feature set ranks the exact phrase first while still giving the reversed phrase a positive score?",
            "The reversed title shares two words and no adjacent pairs with the query.",
            "Words + pairs",
            "The exact title has the same vector as the query, giving a score of one. In the mixed vocabulary the two shared words still contribute to the dot product. The phrase feature appears in just one of the two titles. The two shared word weights are each about 1.288 before normalization. The phrase weight is about 1.693. The shared fraction of squared weight is 2 × 1.288²/(2 × 1.288² + 1.693²) ≈ 0.536.",
            "The word-only model ties the titles. The pair-only model gives the reversed phrase zero. Combining the two feature types lets you distinguish order while keeping some evidence of subject overlap.",
        ),
        (
            "Change the query to just “valve”. Which of the three vectorizers will return an empty query vector?",
            "A single word has no adjacent pair, so the pair-only vectorizer has no active feature. The other two keep a nonzero coordinate for valve. Detect all-zero queries before returning a ranking based on arbitrary ties.",
        ),
        """from sklearn.feature_extraction.text import TfidfVectorizer

titles = ["valve leak", "leak valve", "pump noise"]
rows = []
for name, span in [
    ("Words", (1, 1)), ("Pairs only", (2, 2)), ("Words + pairs", (1, 2)),
]:
    vectorizer = TfidfVectorizer(ngram_range=span)
    documents = vectorizer.fit_transform(titles)
    query = vectorizer.transform(["valve leak"])
    scores = (documents @ query.T).toarray().ravel()
    rows.append((name, scores[0], scores[1]))""",
    ),
    "cosine": workshop(
        "FAISS", "Calibrate a similarity cutoff with unit vectors",
        (
            "A retrieval service uses a minimum cosine similarity of 0.8. The query is (2, 0). One document points along the same axis at (1, 0). The other is (3, 4), a longer vector pointing partly away from the query.",
            "IndexFlatIP ranks by inner product. Run three searches using the original vectors, normalized documents alone and normalized documents and query. FAISS normalize_L2 modifies its input in place, so copy the arrays before each run.",
            "The index returns scores in descending order and their corresponding IDs. Recover the scores in original document order. This lets you check the same cutoff against each candidate, even if the ranking changes.",
        ),
        ("Normalization", "Aligned document", "Longer document"),
        [("Neither", 2, 6), ("Documents only", 2, 1.2), ("Both sides", 1, 0.6)],
        (
            "Which configuration implements the stated cosine cutoff and accepts only the aligned document?",
            "The second document has length five. Its cosine with the query is 3/5. The aligned document has cosine one.",
            "Both sides",
            "The normalized query is (1, 0). The two normalized documents are (1, 0) and (0.6, 0.8). Their inner products with the query are one and 0.6. Only the first passes the cutoff.",
            "Normalizing the documents alone restores the ordering for this query. The raw query’s length still multiplies both scores by two, so the longer document incorrectly clears a threshold meant for cosine similarity.",
        ),
        (
            "Multiply the query by ten and repeat the three searches. Which configuration preserves the cutoff decision and both scores?",
            "Only full normalization preserves both scores. The first two searches multiply their old scores by ten. A zero query has no defined cosine direction, so check its norm before normalizing.",
        ),
        """import faiss
import numpy as np

docs = np.array([[1, 0], [3, 4]], dtype="float32")
query = np.array([[2, 0]], dtype="float32")
rows = []
for name in ("Neither", "Documents only", "Both sides"):
    vectors, q = docs.copy(), query.copy()
    if name != "Neither":
        faiss.normalize_L2(vectors)
    if name == "Both sides":
        faiss.normalize_L2(q)
    index = faiss.IndexFlatIP(2)
    index.add(vectors)
    scores, ids = index.search(q, 2)
    by_id = dict(zip(ids[0], scores[0]))
    rows.append((name, by_id[0], by_id[1]))""",
    ),
    "flat-index": workshop(
        "FAISS", "Translate a distance requirement into an exact range search",
        (
            "Four measurements lie at distances 0.5, 1, 1.5 and 2 from a query at zero. A device needs every observation strictly closer than 1.5 units. It must exclude points exactly on the boundary.",
            "IndexFlatL2 returns squared Euclidean distances. Its range_search method accepts a cutoff expressed in those squared units. In this experiment all distances and cutoffs are exactly representable in float32.",
            "For a single query the first return value gives the start and end offsets of its result array. The other two arrays contain squared distances and IDs. Count the hits and convert the largest returned distance back to the original units.",
        ),
        ("Squared cutoff", "Hits", "Farthest hit"),
        [("Cutoff 1.5", 2, 1), ("Cutoff 2.25", 2, 1), ("Cutoff 4", 3, 1.5)],
        (
            "Which cutoff implements the requested strict radius even if a new point arrives at distance 1.4?",
            "Square the desired radius. The first two configurations tie on the current observations, so test the new arrival.",
            "Cutoff 2.25",
            "The correct comparison is squared distance < 1.5² = 2.25. A point at 1.4 has squared distance 1.96. It passes this test but would fail the cutoff of 1.5.",
            "A point at exactly 1.5 contributes 2.25, which fails the strict comparison. The cutoff of four would admit this boundary point. Equal hit counts on a small test collection can conceal a unit error.",
        ),
        (
            "Change the requirement to include distances up to and including 1.5. How would you check the boundary in the returned results?",
            "Ask for a slightly wider set of candidates and filter their squared distances with <= 2.25. Here you can request cutoff four, then retain the three distances that satisfy the inclusive test. In a real application define how measurement precision affects the boundary.",
        ),
        """import faiss
import numpy as np

points = np.array([[0.5], [1], [1.5], [2]], dtype="float32")
index = faiss.IndexFlatL2(1)
index.add(points)
query = np.zeros((1, 1), dtype="float32")
rows = []
for cutoff in (1.5, 2.25, 4):
    offsets, squared, ids = index.range_search(query, cutoff)
    count = offsets[1] - offsets[0]
    rows.append((f"Cutoff {cutoff}", count, np.sqrt(squared.max())))""",
    ),
    "approximate-search": workshop(
        "FAISS", "Measure recall at the boundary between two inverted lists",
        (
            "Index 120 equally spaced points along a line. Use three fixed coarse centers at −2, 0 and 2 to put forty points into each inverted list. The boundaries are at −1 and +1. Several queries sit just to one side of a boundary.",
            "Compare IndexIVFFlat with an exact IndexFlatL2 search. The coarse index already has the requested centers, so the inverted index can assign points directly. The nprobe setting controls how many lists the search visits for each query.",
            "For each query take the fraction of its eight exact neighbors recovered in the approximate results. Average these fractions across four queries. Count the candidates by summing the sizes of the lists visited per query.",
        ),
        ("Lists visited", "Candidates per query", "Mean recall at 8"),
        [("Probe 1", 40, 0.6875), ("Probe 2", 80, 1), ("Probe 3", 120, 1)],
        (
            "Which setting recovers all exact neighbors in this batch while examining the fewest candidates?",
            "At a boundary, close neighbors can belong to different lists. Each additional list costs forty distance comparisons here.",
            "Probe 2",
            "The nearest two lists contain all eight neighbors of every query in this batch. Probing them scans 80 candidates instead of 120. The third list supplies no additional exact hits here.",
            "A single list recovers 22 of the 32 exact neighbors across the four queries. The recall is 22/32 = 0.6875. The missed neighbors fall across a partition boundary. These scores measure agreement with exact search on four queries. In a larger index, measure both recall and elapsed time on representative queries before making a performance claim.",
        ),
        (
            "Replace the four queries with the three centers themselves. What should happen with one probe?",
            "Each center has at least eight near neighbors inside its own list. The one-probe search now recovers all eight at every center. An evaluation concentrated near centers can hide a problem that appears near boundaries.",
        ),
        """import faiss
import numpy as np

points = ((np.arange(120, dtype="float32") + 0.5) / 20 - 3).reshape(-1, 1)
queries = np.array([[-1.011], [0.991], [0.021], [1.117]], dtype="float32")
exact = faiss.IndexFlatL2(1)
exact.add(points)
truth = exact.search(queries, 8)[1]
coarse = faiss.IndexFlatL2(1)
coarse.add(np.array([[-2], [0], [2]], dtype="float32"))
index = faiss.IndexIVFFlat(coarse, 1, 3, faiss.METRIC_L2)
index.add(points)
rows = []
for probes in (1, 2, 3):
    index.nprobe = probes
    found = index.search(queries, 8)[1]
    recall = [len(set(a) & set(b)) / 8 for a, b in zip(truth, found)]
    lists = coarse.search(queries, probes)[1]
    counts = [sum(index.invlists.list_size(int(i)) for i in line) for line in lists]
    rows.append((f"Probe {probes}", np.mean(counts), np.mean(recall)))""",
    ),
    "ranking": workshop(
        "scikit-learn", "Compare a first relevant hit with graded ranking quality",
        (
            "Four search results have relevance grades 3, 2, 0 and 1 in document order. Grade three means a complete answer. Grades one and two provide partial evidence. Compare three systems that order the same four documents differently.",
            "Count the rank of the first result with a positive grade. Then compute normalized discounted cumulative gain at three with ndcg_score. The latter gives more credit to larger grades and discounts later positions.",
            "For these grades the ideal top three contribute 3 + 2/log₂(3) + 1/log₂(4). Divide each system’s discounted gain by that ideal. The score reaches one if its top three are in the ideal order.",
        ),
        ("Ranking", "First relevant rank", "NDCG at 3"),
        [("System A", 1, 0.84), ("System B", 1, 0.9225), ("System C", 2, 0.6075)],
        (
            "Which system delivers a relevant first result and the highest graded score at three?",
            "The orders of the first three grades are (3, 0, 2), (2, 3, 1) and (0, 3, 2). Compare how much each loses relative to (3, 2, 1).",
            "System B",
            "System B puts useful material in all three slots. Its gain is 2 + 3/log₂(3) + 1/2 ≈ 4.393. System A gives the best answer immediately, but its second result earns zero. Its gain is 3 + 2/2 = 4. Dividing by the ideal gain of about 4.762 gives 0.9225 for B and 0.84 for A.",
            "Both systems put a relevant document first. A first-hit metric ties them, while the graded score rewards the extra evidence available in the next two slots. System C delays the first useful document until rank two.",
        ),
        (
            "Set k=1 in ndcg_score. Which system wins now?",
            "System A has the highest grade at rank one, so its normalized score is 3/3 = 1. B scores 2/3 and C scores zero. The cutoff should reflect how many results a reader actually uses.",
        ),
        """import numpy as np
from sklearn.metrics import ndcg_score

grades = np.array([3, 2, 0, 1])
rows = []
for name, order in [
    ("System A", [0, 2, 1, 3]), ("System B", [1, 0, 3, 2]),
    ("System C", [2, 0, 1, 3]),
]:
    scores = np.empty(4)
    scores[order] = [4, 3, 2, 1]
    first = np.flatnonzero(grades[order] > 0)[0] + 1
    quality = ndcg_score(grades[None, :], scores[None, :], k=3)
    rows.append((name, first, quality))""",
    ),
    "rag": workshop(
        "scikit-learn", "Recover two facts by removing duplicate evidence",
        (
            "A support assistant must answer when to restart a queue and how long its timeout lasts. The collection contains two identical copies of “Restart queue after draining” and one copy of “Queue timeout is sixty seconds”.",
            "Rank the passages for “restart after queue timeout” with TF-IDF. Compare taking the first two, taking the first three and removing exact duplicates before taking two. Keep the best-ranked occurrence of each text.",
            "The exercise allocates nine whitespace-separated words for evidence. Count the words in each selection and the number of distinct facts it contains. The fact labels in the code are for evaluation only. The selection rule sees passage text and retrieval scores.",
        ),
        ("Selection rule", "Words used", "Facts covered"),
        [("Top two", 8, 1), ("Top three", 13, 2), ("Unique top two", 9, 2)],
        (
            "Which rule supplies both facts within the nine-word evidence budget?",
            "An exact copy consumes four words and adds no new fact. The passage about the timeout needs five words.",
            "Unique top two",
            "The two copies rank above the timeout passage here. Keeping just the first copy frees enough room for the five-word timeout passage. The four-word restart instruction and the five-word timeout together meet the limit exactly.",
            "The evidence now supports “Restart after draining. The timeout is sixty seconds.” A real language model has a token budget. Use its tokenizer to measure the full prompt, including instructions and any citation markers.",
        ),
        (
            "Change one copy to “Restart queue after draining.” with a full stop. Does exact string matching still remove it?",
            "The added punctuation creates a different string. The vectorizer still produces the same word features, so the duplicate can again occupy a slot. A simple normalization can handle this example. Check that stronger matching rules preserve genuine differences such as a changed timeout.",
        ),
        """import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

passages = ["Restart queue after draining"] * 2 + ["Queue timeout is sixty seconds"]
facts = ["restart", "restart", "timeout"]
vectorizer = TfidfVectorizer()
documents = vectorizer.fit_transform(passages)
query = vectorizer.transform(["restart after queue timeout"])
order = np.argsort(-(documents @ query.T).toarray().ravel(), kind="stable")
unique = list(dict.fromkeys(passages[i] for i in order))
distinct = [passages.index(text) for text in unique]
rows = []
for name, selection in [
    ("Top two", order[:2]), ("Top three", order[:3]), ("Unique top two", distinct[:2]),
]:
    words = sum(len(passages[i].split()) for i in selection)
    covered = len({facts[i] for i in selection})
    rows.append((name, words, covered))""",
    ),
}
