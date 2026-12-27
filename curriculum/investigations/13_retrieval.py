from math import log, log2

from . import checkpoint, investigation, trace


leak_weight = 1 + log(4 / 3)
ideal_dcg = 3 + 1 / log2(3)

STUDIES = {
    "tf-idf": investigation(
        "Explain a ranking change after normalizing document length",
        (
            "A search engine returns a long maintenance log ahead of a short note. Both mention the requested fault. The log also contains several unrelated observations. Inspect the term weights before deciding whether the ranking is useful.",
            "Use raw term counts multiplied by smoothed inverse document frequency. Then normalize each document vector by its Euclidean length. For a query containing a single word, the normalized query vector has one nonzero coordinate equal to one.",
            "The collection has three documents. The query contains only leak. Use idf = 1 + ln((1 + N)/(1 + df)), where df counts the documents containing a term. The table contains all terms in this miniature collection.",
        ),
        ("Document", "leak", "valve", "pressure"),
        [("Short note", 1, 1, 0), ("Log", 2, 4, 4), ("Manual", 0, 1, 1)],
        [
            checkpoint(
                "Fit the inverse frequencies on the collection",
                "The query term appears in two documents, even though the collection contains three occurrences. The term valve appears in all three documents. The term pressure appears in the log and the manual.",
                "What is the smoothed inverse document frequency of leak?",
                leak_weight,
                "Substitute N = 3 and df = 2 into 1 + ln((1 + N)/(1 + df)).",
                "The weight is 1 + ln(4/3) ≈ 1.288. Pressure gets the same weight. Valve receives 1 + ln(4/4) = 1.",
                "The unsmoothed count of occurrences in the log affects its term frequency. Counting those occurrences as three separate documents would understate the rarity of leak.",
            ),
            checkpoint(
                "Score the short note after normalization",
                "Write the leak weight as w. The short note has vector (w, 1, 0). The normalized query is (1, 0, 0). The cosine score is the document’s first coordinate divided by its length.",
                "What is the normalized score of the short note?",
                leak_weight / (leak_weight**2 + 1)**0.5,
                "Divide w by √(w² + 1).",
                "The score is w/√(w² + 1) ≈ 0.790. The manual has no leak term and receives zero. The log has a larger raw leak weight, 2w.",
                "Before normalization the log would outrank the note under a dot-product score. A document’s length can increase its raw score even when it contains many words outside the query.",
            ),
            checkpoint(
                "Check the long document’s direction",
                "The log vector is (2w, 4, 4w). The pressure entries increase its length even though they contribute nothing to the dot product with this query.",
                "What is the normalized score of the log?",
                2 * leak_weight / (20 * leak_weight**2 + 16)**0.5,
                "Its squared norm is (2w)² + 4² + (4w)² = 20w² + 16.",
                "The score is 2w/√(20w² + 16) ≈ 0.367. The short note now ranks first. Its vector points more closely toward the query term.",
                "Normalization rewards concentration of query terms under this representation. A short matching note may still lack the evidence needed to answer a question. Check the ranking with relevance judgments.",
            ),
        ],
        (
            "Duplicate an entire document",
            "Repeat every term in the short note three times within that same document. Recompute its normalized score and explain whether the collection frequencies change.",
            "The document vector becomes (3w, 3, 0). Its length is three times the old length, so its normalized score stays the same. The number of documents containing each term is also unchanged.",
            "Adding three separate copies as new documents would change the collection and its document frequencies. Fit the vectorizer on the intended corpus and reuse the same vocabulary and weights for queries.",
        ),
        """from math import log, sqrt

counts = [[1, 1, 0], [2, 4, 4], [0, 1, 1]]
n = len(counts)
df = [sum(c > 0 for c in column) for column in zip(*counts)]
idf = [1 + log((1+n)/(1+d)) for d in df]
vectors = [[c*w for c, w in zip(row, idf)] for row in counts]

def score(vector):
    return vector[0] / sqrt(sum(v*v for v in vector))

answers = idf[0], score(vectors[0]), score(vectors[1])""",
        trace(
            "model 3 1.0\ntree 1 1.693\nfit 1 1.693",
            "Repeating tree inside its first document leaves df at one and the weight at 1 + ln(2). Adding tree to a second document raises df to two, so the weight falls to 1 + ln(4/3) ≈ 1.288.",
            (2, "The three strings are treated as separate documents. The first one contains model twice and tree once."),
            (4, "The membership test gives a Boolean for each document. Summing these values counts each document at most once, regardless of how often the word appears."),
            (6, "The smoothed weight for model is one because it occurs in all three documents. The other two words occur in one document each, so they receive equal weights."),
        ),
    ),
    "cosine": investigation(
        "Understand what a query assembled from examples represents",
        (
            "A reader selects two relevant documents to refine a search. One has a much larger embedding norm than the other. Averaging their raw vectors points the query toward the longer vector, even though the reader gave both examples equal importance.",
            "Cosine similarity compares directions. Normalizing the final query removes the length of that query, but it cannot undo an unequal weighting that happened while constructing it.",
            "Use the two example vectors below. Candidate X is the unit vector (1, 0). Candidate Y is the unit vector (0.6, 0.8). Compare the raw centroid with a centroid formed after normalizing each example.",
        ),
        ("Example", "First coordinate", "Second coordinate"),
        [("A", 6, 0), ("B", 0, 2)],
        [
            checkpoint(
                "Score the raw centroid",
                "Averaging the two examples gives q = (3, 1). Its length is √10. Candidate X has length one, so its dot product with q is three.",
                "What is the cosine similarity between this raw centroid and X?",
                3 / 10**0.5,
                "Divide the dot product by the length of q.",
                "The score is 3/√10 ≈ 0.949. The score for Y is (3 × 0.6 + 1 × 0.8)/√10 = 2.6/√10 ≈ 0.822. X ranks first.",
                "The direction of the centroid is closer to A because A is three times as long as B. Normalizing q after averaging preserves that direction.",
            ),
            checkpoint(
                "Normalize the examples before averaging",
                "The two unit directions are (1, 0) and (0, 1). Their centroid is (0.5, 0.5). Its unit direction has both components equal to 1/√2.",
                "What is the cosine similarity between the new centroid and Y?",
                1.4 / 2**0.5,
                "The dot product of (1, 1) with Y is 1.4. Divide by √2.",
                "The score is 1.4/√2 ≈ 0.990. Candidate X scores 1/√2 ≈ 0.707. The ranking reverses, and Y now comes first.",
                "The new query is a compromise between the two directions. Averaging normalized examples gives each example equal weight before comparing the query with the candidates.",
            ),
            checkpoint(
                "Match the two query constructions",
                "Suppose you want to average raw vectors but give B an explicit weight relative to A. The unnormalized query direction is then proportional to A + wB.",
                "Which weight w on B produces the same direction as the average of the unit vectors?",
                3,
                "The weighted sum is (6, 2w). The two components must be equal.",
                "Solving 2w = 6 gives w = 3. The weighted sum is (6, 6). Normalizing it gives the same unit direction as normalizing (0.5, 0.5).",
                "You can interpret normalizing examples as scaling each by the inverse of its length. If relevance feedback has explicit confidence weights, decide whether vector length should also influence the query.",
            ),
        ],
        (
            "Handle cancellation between examples",
            "Replace B with (−2, 0). What happens when the examples are normalized before averaging? How could a search system handle this result?",
            "The two unit directions are exact opposites. Their average is zero. Cosine similarity with a zero query is undefined because the query has no direction.",
            "A system could request another example, retain the original query as a separate component or run two searches and combine the rankings. Test such cases explicitly before normalizing an average.",
        ),
        """from math import hypot

a, b = (6, 0), (0, 2)
x, y = (1, 0), (0.6, 0.8)

def unit(v):
    return [c / hypot(*v) for c in v]

def cosine(u, v):
    return sum(s*t for s, t in zip(unit(u), unit(v)))

raw = [(s+t)/2 for s, t in zip(a, b)]
balanced = [(s+t)/2 for s, t in zip(unit(a), unit(b))]
answers = cosine(raw, x), cosine(balanced, y), hypot(*a) / hypot(*b)""",
        trace(
            "(3, 4) 3 0.6\n(2, 0) 2 1.0\n(0, 0) 0 None",
            "Scale the first candidate to (300, 400). Its dot product rises from three to 300 while its cosine stays 0.6. The second candidate wins by cosine and the first wins by dot product. A vector of event counts can encode total activity in its length, which may matter when comparing volume.",
            (2, "The query is a unit vector pointing along the first axis. The dot product therefore selects the first component of each document."),
            (4, "The first document has dot product three. The second has dot product two. A raw dot-product ranking would place the first document ahead."),
            (6, "The first length is five and the second length is two. Normalization changes the ordering. The zero vector has no direction, so the program prints None instead of dividing by zero."),
        ),
    ),
    "flat-index": investigation(
        "Merge exact search results from two shards",
        (
            "A document collection is divided across two machines. Each searches its own vectors exactly. The coordinator wants the global top three without requesting every score. How many local results must each machine return?",
            "For squared Euclidean distance, smaller is closer. A sharded search can merge local candidates if every shard uses the same metric and tie rule. Here equal distances are ordered by the smaller document ID.",
            "Use query (0, 0) and the six vectors below. The rows are deliberately unsorted. Compute squared distances as a flat L2 index would report them, without taking square roots.",
        ),
        ("Shard", "Document ID", "Vector"),
        [("West", 12, "(2, 0)"), ("West", 10, "(1, 0)"), ("West", 11, "(1, 1)"),
         ("East", 20, "(0, 3)"), ("East", 21, "(2, 2)"), ("East", 22, "(0, 4)")],
        [
            checkpoint(
                "Sort the local candidates",
                "On the west shard the three squared distances are four, one and two in table order. On the east shard they are nine, eight and 16.",
                "Which document ID is the nearest on the east shard?",
                21,
                "The point (2, 2) has squared distance eight.",
                "Document 21 is closest in the east, followed by 20 and 22. The west ranking is 10, 11 and 12.",
                "The east shard’s best result is further away than every west result. A global ranking can legitimately contain only documents from one shard.",
            ),
            checkpoint(
                "Merge a truncated set of local answers",
                "Suppose each shard returns just its top two. The coordinator receives west IDs 10 and 11 and east IDs 21 and 20. It selects the best three among those four candidates.",
                "What squared distance does the coordinator incorrectly report for the third result?",
                8,
                "The visible distances sort to one, two, eight and nine.",
                "The coordinator returns IDs 10, 11 and 21, with third distance eight. The true third result is ID 12 at distance four. It was removed before the global sort.",
                "Exact local search cannot recover a candidate that the coordinator never receives. The local cutoff is part of the accuracy contract of a distributed search.",
            ),
            checkpoint(
                "Set a sufficient local cutoff",
                "The coordinator wants a guaranteed global top three for any partition. A candidate ranked fourth on one shard already has three better candidates on that shard alone.",
                "How many results must a shard with at least three documents be prepared to return?",
                3,
                "All three global winners could be on the same shard, as they are in the table.",
                "Returning three per shard is sufficient. Every globally eligible document ranks at most third on its own shard. The merged top three are 10, 11 and 12.",
                "The proof assumes a consistent total ordering. If shards break ties differently, the coordinator may lose a document that its own rule would have selected.",
            ),
        ],
        (
            "Reduce the number of returned scores",
            "The west shard sends its three best candidates first. The east shard reports a lower bound of eight for every local distance. Can the coordinator skip fetching the east results?",
            "The current third-best distance is four. The east lower bound is strictly greater than four. No east result can enter the global top three, so the coordinator can stop.",
            "If the bound equaled four, a document with a smaller ID might win the tie. A safe stopping rule must also account for the tie policy. A bound that is only a heuristic would turn the procedure into an approximate search.",
        ),
        """west = [(12, (2, 0)), (10, (1, 0)), (11, (1, 1))]
east = [(20, (0, 3)), (21, (2, 2)), (22, (0, 4))]
query = (0, 0)
k = 3

def local(rows):
    return sorted((sum((a-b)**2 for a, b in zip(query, v)), doc)
                  for doc, v in rows)

a, b = local(west), local(east)
exact = sorted(a+b)[:k]

def merge(limit):
    return sorted(a[:limit] + b[:limit])[:k]

needed = next(n for n in range(1, k+1) if merge(n) == exact)
answers = b[0][1], merge(2)[-1][0], needed""",
        trace(
            "0 1.0 0.0 0.0\n1 0.6 0.8 0.8\n2 0.0 2.0 2.0",
            "For (4, 0) the inner product is four and the squared distance is nine. The expression 2 − 2 × 4 gives −6, so the unit-vector identity fails. Normalizing the document gives (1, 0), restoring inner product one and squared distance zero.",
            (2, "The query and all three documents have unit length. This lets the program compare inner products and squared distances using the same ordering."),
            (5, "The loop computes the dot product and the sum of squared coordinate differences separately. For the second document the squared distance is 0.4² + 0.8² = 0.8."),
            (6, "The printed columns are document index, inner product, squared distance and the value predicted by the unit-vector identity. The last two columns agree on all three rows."),
        ),
    ),
    "approximate-search": investigation(
        "Rerank candidates after compressing the vectors",
        (
            "A search system stores compact codes instead of full vectors in its first-stage index. Two nearby vectors receive the same code. The index can still scan every code, but its ranking may differ from the exact result.",
            "In this two-dimensional product quantizer, each coordinate is encoded separately. The first codebook has centers zero and four. The second has centers zero and six. Each coordinate takes the code of its nearest center.",
            "Use query (1.8, 1) and the three documents below. The search compares the original query with the reconstructed code vectors using squared Euclidean distance. Break any tie by document ID and keep the original vectors for reranking.",
        ),
        ("Document ID", "First coordinate", "Second coordinate"),
        [(10, 0.1, 0.1), (11, 1.9, 1.1), (12, 3.9, 1.0)],
        [
            checkpoint(
                "Identify two documents with the same code",
                "The first coordinate switches code at two. The second switches at three. Both coordinates of document 11 are below those boundaries.",
                "What squared distance does the compressed index compute for document 11?",
                1.8**2 + 1,
                "Document 11 reconstructs to (0, 0). The query stays at (1.8, 1).",
                "The squared distance is 1.8² + 1² = 4.24. Document 10 also reconstructs to (0, 0), so both receive the same score.",
                "Document 12 reconstructs to (4, 0) and gets distance squared 2.2² + 1 = 5.84. The compressed ranking is 10, 11, 12 after the tie rule.",
            ),
            checkpoint(
                "Recover the exact distance of the hidden neighbor",
                "Use the original vector for 11. Its first coordinate differs from the query by 0.1 and its second also differs by 0.1.",
                "What is the exact squared distance for document 11?",
                0.02,
                "Square the two coordinate differences and add them.",
                "The distance squared is 0.1² + 0.1² = 0.02. Document 10 has exact squared distance 1.7² + 0.9² = 3.70. Document 12 has distance squared 2.1² = 4.41.",
                "The true nearest document is 11. Returning just the first compressed result gives index recall at one of zero. The failure occurs even though the first stage visited every code.",
            ),
            checkpoint(
                "Choose how many candidates to rerank",
                "The second stage fetches the original vectors of the first L compressed results and recomputes their exact distances. Its final output is the best of those L candidates.",
                "What is the smallest L that recovers the exact nearest document for this query?",
                2,
                "The true nearest document is second in the compressed ranking.",
                "With L = 1 the only candidate is 10. With L = 2 the reranker compares 10 and 11 and selects 11. The minimum is two.",
                "Reranking can correct the order of retrieved candidates. Its success depends on including the desired document in the first-stage shortlist. Measure shortlist coverage separately from the reranker’s ordering quality.",
            ),
        ],
        (
            "Estimate the code size",
            "Each coordinate has two possible codes. How many bits are needed per document if both codes are packed without padding? Compare this with two float32 coordinates.",
            "A two-entry codebook needs one bit per coordinate. Together the codes require two bits. The original pair of float32 values uses 64 bits.",
            "The ideal code storage is a factor of 32 smaller for this example. A system still needs codebooks, identifiers and possibly the original vectors for reranking. Count those separately when planning the complete index.",
        ),
        """query = (1.8, 1)
docs = {10: (0.1, 0.1), 11: (1.9, 1.1), 12: (3.9, 1)}
codebooks = [(0, 4), (0, 6)]

def reconstruct(v):
    return [min(book, key=lambda c: abs(x-c)) for x, book in zip(v, codebooks)]

def distance(v):
    return sum((x-y)**2 for x, y in zip(query, v))

approx = {i: distance(reconstruct(v)) for i, v in docs.items()}
exact = {i: distance(v) for i, v in docs.items()}
order = sorted(docs, key=lambda i: (approx[i], i))
best = min(docs, key=lambda i: (exact[i], i))
answers = approx[11], exact[11], order.index(best) + 1""",
        trace(
            "Index recall: 0.75 missed [9]\nIndex recall: 1.0 missed []",
            "Reversing either list leaves its set of IDs unchanged, so both recall scores stay fixed. Assume the exact first result is ID two. The original first-result indicators are zero and one. The reversed lists start with 11 and nine, giving zero for both.",
            (2, "The exact results are stored as a set. The approximate results are lists so their order is available, even though the calculation will ignore it."),
            (4, "The first run shares three IDs with the exact set. The second contains all four. The intersection discards the order of the returned items."),
            (5, "Dividing by four gives index recall. The set difference finds exact neighbors that were missed. This compares retrieval with an exact index, independent of whether a person considers the documents relevant."),
        ),
    ),
    "ranking": investigation(
        "Evaluate a ranking with partial relevance",
        (
            "A search engine returns three documents for a technical question. One contains the complete answer, a second provides useful background and a third is irrelevant. A binary hit metric would give the first two the same credit.",
            "Discounted cumulative gain rewards useful documents near the top. Use the gain 2 raised to the relevance grade minus one. Divide each gain by log₂(rank + 1), with ranks starting at one. Normalize by the score of the ideal ranking.",
            "Use the three judged documents below. System X returns B, C, A. System Y returns A, C, B. Both return every relevant document, but readers may stop after the first result.",
        ),
        ("Document", "Grade", "Meaning"),
        [("A", 2, "Complete answer"), ("B", 1, "Useful background"), ("C", 0, "Irrelevant")],
        [
            checkpoint(
                "Compute the gain of the best document",
                "With grades zero, one and two, the gain transform gives increasingly large credit to a complete answer. A rank-one result has discount denominator log₂(2) = 1.",
                "What contribution does A make when it appears first?",
                3,
                "Evaluate 2² − 1 and divide by one.",
                "A contributes three at rank one. B contributes one in the same position. C contributes zero at every position.",
                "The gain scale encodes a preference for a complete answer. A linear gain scale would instead give A twice B’s credit. State the gain convention when comparing results.",
            ),
            checkpoint(
                "Compute the score of the ideal order",
                "The ideal ranking puts A first, B second and C third. The second position has discount denominator log₂(3). This ideal score is the normalizer for both systems.",
                "What is the ideal discounted cumulative gain at three?",
                ideal_dcg,
                "Add three and 1/log₂(3). The irrelevant document adds zero.",
                "The ideal score is 3 + 1/log₂(3) ≈ 3.631. Putting the largest gain at the smallest rank maximizes the sum because the discount decreases with rank.",
                "The ideal score depends on the judged set. If you judge only one system’s returned results, you may miss documents that would change the reference order.",
            ),
            checkpoint(
                "Normalize the less useful ordering",
                "System X places B first and A third. Its discounted gains are one, zero and 3/log₂(4). Divide their sum by the ideal score.",
                "What is system X’s normalized discounted cumulative gain at three?",
                2.5 / ideal_dcg,
                "The numerator is 1 + 3/2. Use the ideal score computed above.",
                "The result is 2.5/3.631 ≈ 0.689. System Y earns 3 + 1/2 = 3.5 before normalization, for a normalized score of about 0.964.",
                "Both systems have relevance recall at three of one and reciprocal rank of one when either positive grade counts as relevant. The graded metric distinguishes them because the highest-value result is earlier in Y.",
            ),
        ],
        (
            "Choose a cutoff for a short answer box",
            "Only one result fits on a small screen. Compute normalized discounted gain at one for both systems and compare it with their scores at three.",
            "The ideal gain at one is three. System X receives one for B, so its normalized score is 1/3. System Y receives three for A, giving one.",
            "The difference is larger at the shorter cutoff. Choose a cutoff that reflects how many results users can actually see. A metric computed far down the ranking may hide poor first-result quality.",
        ),
        """from math import log2

grades = {"A": 2, "B": 1, "C": 0}

def dcg(order):
    return sum((2**grades[d] - 1) / log2(rank+1)
               for rank, d in enumerate(order, start=1))

ideal = sorted(grades, key=grades.get, reverse=True)
normalizer = dcg(ideal)
answers = dcg("A"), normalizer, dcg("BCA") / normalizer""",
        trace(
            "ABCD 0.5 recall@3 0.5\nDABC 1.0 recall@3 1.0\nAXYZ 0 recall@3 0.0",
            "The mean reciprocal rank is (0.5 + 1 + 0)/3 = 0.5. For a query with ten relevant items, return one relevant item first and two irrelevant items next. Reciprocal rank is one and recall at three is only 1/10.",
            (2, "The relevant documents are B and D. Each result string encodes a ranked list using one character per identifier."),
            (4, "Enumeration starts at rank one. In ABCD the relevant ranks are two and four, so reciprocal rank is 1/2. A list with no relevant result receives zero."),
            (5, "Recall uses only the top three positions. DABC contains both relevant documents there. ABCD contains only B within the cutoff, even though D appears later."),
        ),
    ),
    "rag": investigation(
        "Locate the stage that lost an answer",
        (
            "A retrieval-augmented assistant answers questions about a laboratory’s equipment. Its answer quality drops after a context budget change. You have the retrieved passages, the passages actually packed into the prompt and a human judgment about whether the answer is supported.",
            "For this audit each question has one required evidence passage. Count retrieval success when it appears in the shortlist. Count packing success when that retrieved passage reaches the prompt. Count generation success only when a supported answer is produced from the packed evidence.",
            "The six questions below are equally weighted. A dash means the stage cannot be evaluated because the preceding stage failed. An unsupported guess receives no credit even if it happens to be correct.",
        ),
        ("Question", "Required passage retrieved?", "Passage packed?", "Supported answer?"),
        [("Q1", "Yes", "Yes", "Yes"), ("Q2", "Yes", "Yes", "No"),
         ("Q3", "Yes", "No", "—"), ("Q4", "No", "—", "—"),
         ("Q5", "Yes", "Yes", "Yes"), ("Q6", "No", "—", "—")],
        [
            checkpoint(
                "Measure retrieval coverage",
                "The shortlist contains the required passage for Q1, Q2, Q3 and Q5. This is the first stage, so every question belongs in the denominator.",
                "What fraction of all questions have the required passage in the shortlist?",
                4 / 6,
                "Count the four successful retrievals and divide by six.",
                "The retrieval coverage is 4/6 = 2/3 ≈ 0.667. For Q4 and Q6 the evidence never reached the shortlist.",
                "Inspect the queries and candidate rankings for those two cases. Adding more prompt space alone cannot recover a passage that was never retrieved.",
            ),
            checkpoint(
                "Measure retention during packing",
                "Restrict attention to the four questions with successful retrieval. The required passage reaches the prompt for three of them. The packing step drops the passage for Q3.",
                "What fraction of successful retrievals keep their evidence in the prompt?",
                3 / 4,
                "The denominator is four retrieved cases. The numerator is three packed cases.",
                "Conditional packing success is 3/4 = 0.75. Across all six questions the evidence reaches the prompt in half the cases.",
                "These rates answer different questions. The conditional rate isolates the packing step. The overall rate tells you how often the generator actually sees the necessary evidence.",
            ),
            checkpoint(
                "Compute the end-to-end supported answer rate",
                "The generator produces supported answers for Q1 and Q5. Q2 fails despite having the evidence. Evaluate the whole system using all six questions.",
                "What fraction of questions receive a supported answer end to end?",
                2 / 6,
                "Multiply the three conditional rates, 4/6, 3/4 and 2/3.",
                "The supported answer rate is 2/6 = 1/3 ≈ 0.333. The product (4/6) × (3/4) × (2/3) gives the same result because the intermediate counts cancel.",
                "This decomposition follows the chain of conditional events. It requires no independence assumption. The generator’s conditional success of 2/3 describes only the cases in which the evidence was available.",
            ),
        ],
        (
            "Test a packing change with a paired evaluation",
            "A new packer retains the evidence for Q3 without changing any other prompt. What is the largest possible end-to-end improvement on these six questions? What should you inspect before attributing it to the new packer?",
            "At most one additional question can succeed. If Q3 now receives a supported answer, the total rises from two to three and the rate rises from 1/3 to 1/2, a gain of 1/6.",
            "Check the actual generated answer and its citation against the passage. A larger context alone does not ensure the evidence is used. Keep the same questions, retrieval results and generation settings for the paired comparison.",
        ),
        """cases = [
    (True, True, True), (True, True, False), (True, False, None),
    (False, None, None), (True, True, True), (False, None, None),
]
retrieved = [row for row in cases if row[0]]
packed = [row for row in retrieved if row[1]]
supported = [row for row in packed if row[2]]
coverage = len(retrieved) / len(cases)
retention = len(packed) / len(retrieved)
success = len(supported) / len(packed)
answers = coverage, retention, coverage * retention * success""",
        trace(
            "['doc-a', 'doc-c'] unused 400",
            "The budget is 1,200 tokens. Starting with doc-b leaves 400, enough for doc-c but too little for doc-a. The pair b and c uses 1,150 tokens. Starting with doc-a blocks b and yields only 800 tokens from a and c. If b contains the only required evidence, prioritize it or abstain when it is missing.",
            (2, "The reserved space leaves 1,200 tokens for evidence. The three candidate lengths sum to 1,600, so all three cannot fit."),
            (5, "The loop checks each chunk against the remaining capacity. It skips a chunk that would overflow and continues to later candidates."),
            (8, "Taking doc-a leaves 750. Doc-b needs 800, so it is skipped. Doc-c uses 350 and leaves 400 unused. The chosen sources depend on the input order."),
        ),
    ),
}
