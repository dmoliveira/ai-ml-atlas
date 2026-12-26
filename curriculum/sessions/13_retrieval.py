from . import session, explain, worked, experiment, problem


SESSIONS = {
    "tf-idf": session(
        "Build a term-weighted document vector, calculate a query score and diagnose failures caused by vocabulary and corpus changes.",
        explain(
            "A word can be common in one document and rare across the collection",
            "Term frequency measures how often a term appears in one document. Document frequency counts how many documents contain it at least once. A collection of manuals may mention device on every page. The word calibration may occur many times in just one chapter. The second term can be more useful for selecting that chapter.",
            "In this lesson use raw counts for term frequency and a smoothed inverse document frequency of 1 + ln((1 + N)/(1 + df)). The additive constants avoid division by zero and give a term found in every document weight one. Multiplying the two quantities gives an unnormalized TF-IDF feature.",
            "Fit the vocabulary and document frequencies on the indexed documents. Encode queries with the same columns and weights. A query containing only unknown terms becomes a zero vector. Detect that case before ranking. A useful fallback can ask for a different spelling or search a separate index that handles character fragments.",
        ),
        worked(
            "Rank two passages about a faulty motor",
            "The corpus contains three documents. A says motor motor alarm. B says motor service. C says motor service service. Use columns [motor, alarm, service] and query motor alarm.",
            [
                "Motor appears in all three documents, alarm in one and service in two. Their inverse document frequencies are 1, 1 + ln 2 ≈ 1.693 and 1 + ln(4/3) ≈ 1.288.",
                "A’s vector is [2, 1.693, 0]. B’s is [1, 0, 1.288] and C’s is [1, 0, 2.575]. The query is [1, 1.693, 0].",
                "A’s dot product is 2 + 1.693² ≈ 4.867. B and C each score 1. The extra occurrence of service adds no direct evidence because its query weight is zero.",
                "With cosine normalization, C falls behind B. Its additional service weight increases its length without increasing its product with the query. A’s cosine is about 0.944, B’s about 0.312 and C’s about 0.184.",
            ],
            "A lexical match is evidence of shared terms. A relevant passage that says actuator warning could receive no weight for either query term. Include a paraphrase test when evaluating retrieval.",
        ),
        experiment(
            "When does a repeated word dominate the score?",
            "Keep the corpus weights fixed. Add repetitions of a common term to a document with one rare matching term. Compare the raw product and cosine with the query.",
            """from math import log, hypot
rare = 1 + log(2)
qnorm = hypot(1, rare)
for count in [0, 1, 2, 10]:
    product = count + rare**2
    cosine = product / (qnorm * hypot(count, rare))
    print(count, f"{product:.3f}", f"{cosine:.3f}", sep=" | ")""",
            ("Motor count", "Product", "Cosine"),
            [(0, "2.867", "0.861"), (1, "3.867", "1.000"),
             (2, "4.867", "0.944"), (10, "12.867", "0.645")],
            "The raw product rises with every repeat. Cosine peaks at one when the document has the same term proportions as the query. The ten-repeat document contains both words but its direction is dominated by motor.",
            "Change rare to 1 to simulate a term present everywhere. Compare the two scores at count ten. Try logarithmic term frequency for positive counts and see how the effect of repetition changes.",
        ),
        problem(
            "Update an index when the collection grows",
            "Four documents contain a term in exactly one document. Its count there is three. Add a fifth document containing that term five times. Compute the old and new inverse document frequency and the first document’s weight under each version.",
            "Increase document frequency by one regardless of the five occurrences in the new document.",
            "The original weight per occurrence is 1 + ln(5/2) ≈ 1.916. The document’s raw TF-IDF entry is about 5.749.",
            "After the update, N = 5 and df = 2. The weight per occurrence is 1 + ln(6/3) ≈ 1.693. The old document’s entry falls to about 5.079 even though its text is unchanged. To compare scores consistently, use one version of the vocabulary and weights for all indexed vectors and queries.",
        ),
    ),
    "cosine": session(
        "Compare inner product, cosine and distance rankings and identify which vectors must be normalized to recover the intended score.",
        explain(
            "A similarity measure encodes what counts as a match",
            "The inner product grows with vector length as well as directional agreement. Cosine divides out both lengths. It equals one for vectors in the same direction, zero for orthogonal vectors and minus one for opposite directions. A zero vector has no defined cosine.",
            "If the task rewards repeated evidence or confidence encoded in the norm, removing length can lose useful information. If length largely reflects document size, normalization can reduce the preference for long passages. Use labeled queries to decide which behavior fits the task.",
            "For a fixed nonzero query, normalizing only that query divides every product by the same positive constant, leaving the ranking unchanged. Normalizing the documents affects their relative scores. Normalize both sides to report actual cosine values. This distinction matters when a later component uses a score cutoff.",
        ),
        worked(
            "Find the effect of normalizing one side",
            "The query is q = (3, 4). Documents A, B and C are (3, 4), (8, 6) and (0, −2). Their lengths are 5, 10 and 2.",
            [
                "The raw products are 25, 48 and −8. The order is B, A, C. Normalizing just the query gives 5, 9.6 and −1.6, with the same order.",
                "Normalize only the documents. Their products with q become 5, 4.8 and −4. A now comes first. These are five times the cosine values.",
                "Normalize both sides. The scores are 1, 0.96 and −0.8. The first two directions differ slightly even though B has nearly twice the original raw product of A.",
                "For unit vectors the squared distance is 2 − 2 cos. It gives 0, 0.08 and 3.6. Smaller distance yields the same order as larger cosine.",
            ],
            "A document-only normalization is sufficient for the ordering of one query. It is insufficient for comparing scores across queries of different lengths. Log both the metric and the normalization steps.",
        ),
        experiment(
            "Compare rankings under three normalization choices",
            "For the query and documents above, compute a raw score, the score after normalizing documents and the fully normalized cosine.",
            """from math import hypot
q = (3, 4)
for name, doc in [("A", (3, 4)), ("B", (8, 6)), ("C", (0, -2))]:
    score = sum(x*y for x, y in zip(q, doc))
    scaled = score / hypot(*doc)
    print(name, score, f"{scaled:g}", f"{scaled/hypot(*q):g}",
          sep=" | ")""",
            ("Document", "Product", "Unit docs", "Cosine"),
            [("A", 25, 5, 1), ("B", 48, 4.8, 0.96), ("C", -8, -4, -0.8)],
            "A cutoff of 0.97 accepts A alone on the cosine scale. The same cutoff on the document-only score admits B as well. A ranking test by itself would miss this difference because both orders are A, B, C.",
            "Double the query vector and compare the columns. Add a perpendicular document (4, −3). Finally handle a zero vector explicitly and decide whether to exclude it from the index.",
        ),
        problem(
            "Debug a threshold shared by two queries",
            "An index stores normalized documents. A query of length 2 gives a top inner product of 1.6. A query of length 10 gives a top product of 7.5. Which query has the better angular match? A team accepts scores above 1.5. What would a cosine threshold of 0.78 do?",
            "Divide each product by its query norm. The document norms are already one.",
            "The cosine values are 1.6/2 = 0.8 and 7.5/10 = 0.75. The first query has the better angular match even though its raw product is smaller.",
            "The raw threshold accepts both results. The cosine threshold accepts only the first. A single product cutoff on unnormalized queries sets a different angular requirement for every norm. Validate any new cutoff against relevance judgments.",
        ),
    ),
    "flat-index": session(
        "Implement an exact nearest-neighbor reference, convert squared distances to the correct units and budget its storage and computation.",
        explain(
            "Search every vector to establish a reference",
            "A flat index computes a score against every stored vector. For N documents of width d, a direct inner-product scan computes N dot products of length d. The cost of that stage grows with N × d. A full sort orders all scores, while a bounded heap can retain just the best k candidates.",
            "In FAISS, an L2 search returns squared Euclidean distances. The square root preserves their order. It changes thresholds and reported physical units. An inner-product search instead ranks larger scores first. Record which score you have before comparing a result with an exact reference.",
            "For normalized vectors, squared L2 equals 2 − 2 times the inner product. Without normalization, two documents can have different norms, so this shortcut is invalid. An exact ranking is exact for the chosen metric and stored vectors. It says nothing by itself about whether the documents answer a user’s question.",
        ),
        worked(
            "Reconstruct the top two from a small index",
            "The query is (1, 2). The documents are A = (1, 1), B = (4, 2) and C = (0, 3). Rank them by squared Euclidean distance and inner product.",
            [
                "Squared distances are 0² + 1² = 1, 3² + 0² = 9 and 1² + (−1)² = 2. The two nearest documents are A and C. Their distances are 1 and √2.",
                "The products are 3, 8 and 6. The top two by inner product are B and C. The longer vector B is far from the query in Euclidean distance but has a large projection onto it.",
                "With a search radius of 1.5, accept squared distance at most 2.25. Both A and C qualify. Comparing the squared values directly with 1.5 would drop C.",
                "If another vector ties C at distance √2, decide whether the contract accepts either result or requires a stable tie order. For a reproducible teaching reference, sort by distance and then by document ID.",
            ],
            "Run the exact reference on a small sample before evaluating an approximate index. Check distances, IDs, tie handling and whether the query or its own duplicate appears in the collection.",
        ),
        experiment(
            "Check the units of a radius search",
            "Try several radii for the three documents. Compare the correct count with the count from treating a squared distance as an ordinary distance.",
            """squared = [1, 9, 2]
for radius in [0.5, 1, 1.5, 2, 3]:
    correct = sum(d <= radius**2 for d in squared)
    wrong = sum(d <= radius for d in squared)
    print(radius, correct, wrong, sep=" | ")""",
            ("Radius", "Correct", "Wrong units"),
            [(0.5, 0, 0), (1, 1, 1), (1.5, 2, 1), (2, 2, 2), (3, 3, 2)],
            "The incorrect comparison happens to agree at radii one and two on this dataset. A test at radius one is especially weak because one and its square are equal. A case just above an actual distance exposes the mismatch.",
            "Add a document at distance 0.6 by appending 0.36 to the list. At radius 0.5, which method now reports a false hit? Check both sides of a threshold.",
        ),
        problem(
            "Estimate the cost of an exact search",
            "An index contains 250,000 vectors of width 384 in float32. Find the raw storage and the number of multiplications for one inner-product scan. A team wants to keep the same vectors and retrieve only five hits. Does this reduce the cost of the scan?",
            "Count the coordinates first. Each one occupies four bytes and participates in one product per query.",
            "The index has 250,000 × 384 = 96,000,000 scalars. The raw payload is 384,000,000 bytes, about 366.2 MiB, before IDs or temporary arrays. One query uses 96 million multiplications in the score calculation.",
            "A top-five heap can reduce sorting and temporary storage, but every vector still needs a score. To reduce the number of comparisons, examine an approximate index and measure its overlap with this flat reference.",
        ),
    ),
    "approximate-search": session(
        "Trace a coarse vector index, measure the work saved by probing fewer lists and separate retrieval fidelity from relevance.",
        explain(
            "Search a subset of the collection",
            "An inverted file index partitions vectors into lists using coarse centroids. At indexing time assign each vector to a list. At query time find the nearest centroids, visit their lists and score the candidates. With a flat representation inside each list, the within-list scores can be exact while the overall search misses a neighbor in an unvisited list.",
            "The number of lists and the number of probes control different things. More lists can make a typical list smaller. More probes usually increase the candidate count. The fraction of lists visited is only a rough guide to the fraction of vectors examined because list sizes vary. Count the actual candidates.",
            "Measure index recall at k against a frozen exact search using the same representation, metric and tie policy. Separately judge relevance against a labeled query set. A perfect approximate match to a bad exact ranking can still be useless. Track latency under a consistent workload, including warm-up and tail behavior.",
        ),
        worked(
            "A neighbor hides across a partition boundary",
            "Use one-dimensional centroids at 0, 10 and 20. Their lists contain [0, 1, 4], [6, 7, 14] and [16, 19, 20]. The query is 4.9. Retrieve two nearest values by absolute distance.",
            [
                "The centroid distances are 4.9, 5.1 and 15.1. A one-probe search visits the first list and sees candidates 0, 1 and 4.",
                "The nearest two in that list are 4 and 1, with distances 0.9 and 3.9. The exact top two are 4 and 6, with distances 0.9 and 1.1. One of two IDs matches, giving recall 0.5.",
                "A second probe includes 6. The new top two match the exact ranking, so recall becomes one. The query examined six of the nine vectors.",
                "The third list adds three more candidates and no better neighbor. For this particular query the extra work has no benefit. Another query may need that list.",
            ],
            "A coarse centroid is only a summary of its region. Near a partition boundary, a slightly more distant centroid can own a much closer vector. Evaluate queries near boundaries as well as easy central cases.",
        ),
        experiment(
            "Compare candidate count with index recall",
            "Run the same query at all three probe counts. The program uses the full scan to construct the exact top two separately.",
            """cells = [(0, [0, 1, 4]), (10, [6, 7, 14]), (20, [16, 19, 20])]
q = 4.9
cells.sort(key=lambda p: abs(p[0]-q))

def top(values):
    return sorted(values, key=lambda x: (abs(x-q), x))[:2]

exact = set(top([x for _, cell in cells for x in cell]))
for probes in [1, 2, 3]:
    pool = [x for _, cell in cells[:probes] for x in cell]
    hits = top(pool)
    recall = len(set(hits) & exact) / 2
    print(probes, len(pool), str(hits), recall, sep=" | ")""",
            ("Probes", "Scanned", "Top two", "Recall"),
            [(1, 3, "[4, 1]", 0.5), (2, 6, "[4, 6]", 1.0), (3, 9, "[4, 6]", 1.0)],
            "Visiting two lists recovers both nearest neighbors. The last probe spends additional work without moving the result. Here the stored values are unique IDs as well as coordinates. A real index should use stable IDs even when two vectors are identical.",
            "Set q to 1.1 and repeat. Then add extra points near 18 to the last list and query 18. Compare the actual fraction scanned with the fraction of centroids visited.",
        ),
        problem(
            "Choose an index configuration under a latency budget",
            "Three configurations have mean index recall at ten of 0.85, 0.97 and 1.00. Their 95th-percentile latencies are 12, 24 and 45 ms. Relevance recall is 0.62, 0.65 and 0.65. Choose a setting with index recall at least 0.95 and p95 latency at most 30 ms. What would you investigate next?",
            "Check both constraints for each configuration. Compare relevance separately with overlap against the exact reference.",
            "The first choice misses the fidelity target and the last misses the latency budget. The middle setting meets both with recall 0.97 and p95 of 24 ms. Its relevance recall is 0.65, the same as the full reference on these queries.",
            "The remaining relevance gap could involve the representation, the query formulation, the available passages or the relevance labels. Inspect missed relevant documents before adding more probes. The stated measurements also need repeating on a representative query distribution.",
        ),
    ),
    "ranking": session(
        "Compute a first-hit score, coverage and average precision, then choose a ranking metric that matches the user’s task.",
        explain(
            "The position of a hit and the number of hits answer different questions",
            "A help desk may need the first correct instruction. A researcher may need all supporting sources. Reciprocal rank gives 1/r when the first relevant result is at rank r. Its value is zero when no hit is returned. Mean reciprocal rank averages over queries and emphasizes early success.",
            "Precision at k divides relevant results in the first k slots by k. Recall at k divides distinct relevant results by the total number known to be relevant. Specify what happens for short lists and duplicates. Here each repeated result occupies a slot without counting as another relevant document.",
            "Average precision for a binary relevance judgment adds precision at the ranks where a new relevant document appears, then divides by the total relevant count. Missing relevant documents contribute zero. It rewards retrieving several relevant documents early. The protocol must state how unjudged results and queries with no known relevant sources are handled.",
        ),
        worked(
            "Two systems serve different reading tasks",
            "Only P and Q are relevant. System A returns [P, X, Y, Q]. System B returns [X, P, Q, Y]. All documents are distinct.",
            [
                "A’s first hit is at rank one, giving reciprocal rank 1. B’s first hit is at rank two, giving 1/2. A is better for a reader who stops at the first hit.",
                "At k = 3, A has precision 1/3 and recall 1/2. B has precision 2/3 and recall 1. B is the only system that gives both pieces of evidence in three slots.",
                "A’s precisions at relevant ranks are 1 and 2/4. Average precision is (1 + 0.5)/2 = 0.75.",
                "B’s relevant ranks are two and three. Average precision is (1/2 + 2/3)/2 = 7/12 ≈ 0.583. The early first hit gives A the larger average precision despite its lower recall at three.",
            ],
            "There is no universal ranking winner here. Choose a metric before running the comparison. For a generator that requires both documents and reads only three, coverage within that budget takes priority.",
        ),
        experiment(
            "When does a duplicate cost a useful slot?",
            "Evaluate three rankings against {P, Q}. Count a relevant ID only at its first appearance. Compare reciprocal rank, recall at three and average precision.",
            """relevant = {"P", "Q"}
for order in ["PXYQ", "XPQY", "PPXQ", "XYZZ"]:
    seen, precisions = set(), []
    first, covered = 0, 0
    for rank, doc in enumerate(order, 1):
        if doc in relevant and doc not in seen:
            seen.add(doc)
            if not first:
                first = 1 / rank
            if rank <= 3:
                covered += 1
            precisions.append(len(seen)/rank)
    print(order, f"{first:.3f}", covered/len(relevant),
          f"{sum(precisions)/len(relevant):.3f}", sep=" | ")""",
            ("Ranking", "RR", "Recall@3", "AP"),
            [("PXYQ", "1.000", 0.5, "0.750"), ("XPQY", "0.500", 1.0, "0.583"),
             ("PPXQ", "1.000", 0.5, "0.750"), ("XYZZ", "0.000", 0.0, "0.000")],
            "PXYQ and PPXQ have the same relevant ranks under this duplicate policy. Neither retrieves Q by rank three. A deduplication step that removes the second P and fills the slot from later results could improve coverage. The last row has no hit under any metric.",
            "Add PQXX and PQPP. Compare their scores. Then expand the relevant set to {P, Q, R} without changing the returned lists. Which metrics respond to the missing evidence?",
        ),
        problem(
            "Evaluate a ranking with an incomplete result list",
            "A query has three known relevant documents. Its first four returned items are [A, B, A, C]. A and C are relevant. Use duplicate suppression for hits, keep the duplicate slot, and assume no further results. Compute reciprocal rank, precision at four, recall at four and average precision.",
            "The first distinct hit comes at rank one and the second at rank four. The third known relevant document is absent.",
            "Reciprocal rank is 1. Precision at four is 2/4 = 0.5 and recall at four is 2/3. The duplicate A does not add a hit.",
            "The precisions at the two first appearances are 1 and 2/4. The absent document contributes zero. Average precision is (1 + 0.5 + 0)/3 = 0.5. The first result looks ideal but the list leaves one third of the known evidence uncovered.",
        ),
    ),
    "rag": session(
        "Build a retrieval-augmented answer under a context limit and distinguish retrieval, passage selection and unsupported generation errors.",
        explain(
            "Follow a claim back to a passage",
            "In retrieval-augmented generation, a search system finds candidate passages and a language model uses selected passages to answer a question. A practical pipeline also needs to track document versions, passage boundaries and source identifiers. The generator can only use evidence that reaches its context.",
            "Separate three questions. Did retrieval find the necessary information? Did the selected passages preserve it within the token budget? Did the final answer represent that evidence accurately? A correct-looking answer can cite the wrong source. A well-retrieved source can be omitted during packing or misread during generation.",
            "Reserve space for instructions, the question, source markers and the answer before packing evidence. Count tokens with the model’s tokenizer. A greedy policy that takes passages in score order is inexpensive. It can waste the budget on redundant evidence. Test a policy that covers distinct needed facts and compare it with the greedy baseline.",
        ),
        worked(
            "Answer a question that requires two facts",
            "A student asks when a lab opens and whether a reservation is required. Passage A is a general overview of 400 tokens. B is a 240-token schedule with the opening time. C is a 200-token booking policy. Their retrieval order is A, B, C. The evidence budget is 500 tokens, including markers.",
            [
                "Greedy packing takes A, leaving 100 tokens. Neither B nor C fits. The input now contains an overview and lacks both requested facts.",
                "Packing B and C takes 440 tokens and leaves 60. The answer can cite a source for each claim. This policy depends on recognizing which passages provide distinct evidence.",
                "Suppose B says the lab opens at 8 a.m. on weekdays and C says reservations are required on weekends. The question has no day. A faithful answer states the conditions and asks for the day before making a more specific claim.",
                "If the generator says reservations are required every day, the retrieval and packing succeeded. The failure is in the inference from the two passages. Log the selected passages with the answer so the source of the error is visible.",
            ],
            "A citation is useful only if its passage supports the claim it accompanies. For a test set, label required facts and compare them with the packed context and the final answer separately.",
        ),
        experiment(
            "Can a larger budget still miss a needed fact?",
            "Use the three passages above and a greedy packer. Compare the selected IDs with the required set {B, C}. Predict how much space the original order needs to include both.",
            """passages = [("A", 400), ("B", 240), ("C", 200)]
for budget in [400, 500, 640, 840]:
    chosen, remaining = [], budget
    for name, size in passages:
        if size <= remaining:
            chosen.append(name)
            remaining -= size
    facts = len(set(chosen) & {"B", "C"})
    print(budget, "".join(chosen), remaining, facts, sep=" | ")""",
            ("Budget", "Selected", "Unused", "Facts"),
            [(400, "A", 0, 0), (500, "A", 100, 0), (640, "AB", 0, 1), (840, "ABC", 0, 2)],
            "With this order the two required facts arrive together only at 840 tokens. A different ranking can fit them within 440. The coverage column assumes that we know which passages support each fact. In deployment, a learned or rule-based selector must estimate that relevance.",
            "Move B and C before A. Find the smallest budget that includes both. Then add a second schedule passage and check whether your new policy still covers the booking fact.",
        ),
        problem(
            "Audit a citation after a policy change",
            "A model has a 1,024-token limit. Instructions and the question take 224 tokens, and 256 are reserved for output. Two dated policy passages take 300 and 260 tokens including markers. The newer one supersedes the older. The search ranks the older one first. Can both fit? Explain how to answer a question about the current policy.",
            "Subtract fixed costs first. Determine which version is authoritative before choosing which passage to include.",
            "The budget is 1,024 − 224 − 256 = 544. Both passages need 560 tokens, so they cannot fit together. Greedy packing takes the older one and leaves 244, too little for the newer passage.",
            "Use the version metadata to prefer the effective policy and include its 260 tokens. Cite its date and exact supporting clause. If the dates or scope are ambiguous, report the ambiguity instead of guessing. Record this as a selection failure if the newer passage was retrieved but never reached the model.",
        ),
    ),
}
