from curriculum import L

title = "Retrieval & vector search"
summary = "Build a search engine, compare FAISS indexes and test its evidence."
libraries = ["FAISS", "NumPy", "scikit-learn", "Matplotlib"]
requires = [6, 8, 12]
reading = [
    ["FAISS · Getting started", "https://github.com/facebookresearch/faiss/wiki/Getting-started"],
    ["FAISS · Index metrics and distances", "https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances"],
    ["FAISS · Index families and search parameters", "https://github.com/facebookresearch/faiss/wiki/Faiss-indexes"],
    ["Lewis et al. · Retrieval-Augmented Generation", "https://arxiv.org/abs/2005.11401"],
]
project = "Build a searchable course index"
brief = "Retrieve short course descriptions from text queries. Separate the quality of the representation from the quality of the nearest-neighbor search implementation."
milestones = [
    "Construct a labeled query set and a TF-IDF vocabulary fitted only on documents. Inspect a query with no recognized words.",
    "Compare exact FAISS inner product search and an inverted file index at several probe counts. Report overlap with exact results and relevance separately.",
    "Add paraphrases with no shared keywords. Document retrieval failures and draft a fallback for unsupported questions."
]
lessons = [
    L("tf-idf", "Weight informative terms",
      "A search engine can start with a matrix of word counts. A term present in every document tells you little about which document to choose. Inverse document frequency gives more weight to terms that appear in fewer documents.",
      "Document frequency counts documents containing a term, regardless of repetitions inside one document. We use natural log with the smoothed convention below. Fit the vocabulary and weights on the indexed corpus. A query containing only unknown terms needs a fallback.",
      "idf(t) = ln((1 + N) / (1 + df(t))) + 1",
      "For three documents, a word present in all three has weight 1. A word in just one has weight ln(2) + 1 ≈ 1.693. With raw term frequency two, its unnormalized weight is about 3.386.",
      """from math import log
docs = ["model model tree", "model fit", "model score"]
for word in ["model", "tree", "fit"]:
    df = sum(word in doc.split() for doc in docs)
    idf = log((1+len(docs))/(1+df)) + 1
    print(word, df, round(idf, 3))""",
      "Repeat tree ten times in its original document and then add tree to a second document. Which operation changes its inverse document frequency?",
      ("A word occurs 30 times in one document and nowhere else. What is its document frequency?", "1", "30", "0", "The document is counted once regardless of term count. Repetition can affect the separate term-frequency factor."),
      [(f"A term appears in {n} of {n} documents. Its smoothed IDF is 1. With raw term count {k}, what is its unnormalized TF-IDF weight?", k, f"Multiply the count of {k} by 1. This is before any vector normalization.") for n,k in ((3,4),(8,2),(10,6),(5,1))]),

    L("cosine", "Measure direction with cosine",
      "Embedding search often compares direction. Cosine similarity divides the dot product by both vector lengths. Scaling a vector by a positive constant then has no effect, which can help when magnitude tracks document length rather than relevance.",
      "Normalize nonzero vectors to length one and the ordinary inner product becomes cosine similarity. This equivalence is convenient for vector indexes. A zero vector has no direction. Detect it explicitly instead of assigning meaning to an arbitrary tie.",
      "cos(x, y) = (x · y) / (‖x‖ ‖y‖)",
      "For a query (1, 0), document A = (3, 4) has raw dot product 3 but cosine 0.6. Document B = (2, 0) has dot product 2 and cosine 1. Normalization changes the winner.",
      """from math import hypot
q = (1, 0)
for d in [(3, 4), (2, 0), (0, 0)]:
    dot = sum(x*y for x,y in zip(q,d))
    norm = hypot(*q)*hypot(*d)
    print(d, dot, dot/norm if norm else None)""",
      "Multiply A by 100 and compare both rankings. Give an example where vector magnitude is a useful signal that normalization would discard.",
      ("Which vector has no defined cosine direction?", "The all-zero vector", "A vector with a negative coordinate", "Every unit vector", "The denominator contains the norm, which vanishes only for a zero vector in Euclidean space."),
      [(f"Two nonzero vectors have dot product {s} and lengths 2 and 5. What is their cosine similarity?", s/10, f"The product of lengths is 10. Divide {s} by 10.") for s in (-8,0,6,10)]),

    L("flat-index", "Establish an exact FAISS baseline",
      "Before optimizing vector search, compute exact neighbors for a sample of queries. A flat index scores every stored vector. It gives a reference for judging approximate indexes and a useful check on identifiers, normalization and metric direction.",
      "FAISS IndexFlatL2 reports squared Euclidean distance and smaller is better. IndexFlatIP reports inner product and larger is better. For normalized vectors, squared distance equals two minus twice their inner product. A fast exact search still cannot rescue an unsuitable embedding.",
      "for unit vectors, ‖x − y‖² = 2 − 2(x · y)",
      "A unit query has dot products 0.9, 0.5 and −0.2 with three documents. Squared distances are 0.2, 1 and 2.4. Descending dot product and ascending distance give the same ranking.",
      """docs = [(1.,0.), (0.6,0.8), (0.,1.)]
q = (1.,0.)
for i,d in enumerate(docs):
    ip = sum(a*b for a,b in zip(q,d))
    d2 = sum((a-b)**2 for a,b in zip(q,d))
    print(i, ip, round(d2,3), round(2-2*ip,3))""",
      "Replace the first document with (4, 0). Verify which equality breaks. Normalize it before recomputing both scores.",
      ("Which direction selects the nearest vector for IndexFlatL2?", "Smallest returned value", "Largest returned value", "Largest document ID", "Squared distance is nonnegative and zero at an identical vector. The direction is reversed for inner product."),
      [(f"Two unit vectors have inner product {p}. What squared L2 distance does a flat L2 index report?", round(2-2*p,4), f"Expand the square to get 1 + 1 − 2 × ({p}).") for p in (.75,-.5,1,.1)]),

    L("approximate-search", "Trade search cost for recall",
      "An inverted file index partitions a large vector collection around coarse centroids. At query time, it searches only selected lists. Probing more lists usually increases work and can recover neighbors hidden across a partition boundary.",
      "Train the partition on representative data. A flat scorer inside each list is still exact for the vectors it sees. The candidate selection is approximate. Measure recall against exact neighbors using consistent tie handling, and record latency over many warmed queries.",
      "index recall@k = |approximate top k ∩ exact top k| / k",
      "Exact IDs are [2, 7, 9, 11]. The approximate index returns [7, 2, 5, 11]. Three IDs overlap, giving 0.75 index recall. This says nothing yet about whether those documents answer the question.",
      """exact = {2, 7, 9, 11}
runs = [[7, 2, 5, 11], [2, 7, 11, 9]]
for ids in runs:
    overlap = exact.intersection(ids)
    print("Index recall:", len(overlap)/len(exact), "missed", sorted(exact-set(ids)))""",
      "Reverse each returned list. Which metric is unchanged? Add an exact first-result match indicator to distinguish these rankings.",
      ("What does high overlap with an exact index establish?", "Approximate search reproduces the chosen metric’s neighbors", "The documents are factually correct", "Users always prefer the results", "Index recall measures approximation quality. Human relevance needs separate labels or evaluations."),
      [(f"Approximate and exact top {k} lists share {n} distinct IDs. What is index recall as a decimal?", n/k, f"Divide the {n} shared IDs by k = {k}.") for n,k in ((3,5),(7,10),(1,4),(8,8))]),

    L("ranking", "Judge a ranked list",
      "Search quality depends on what users need. If one correct manual page solves a problem, its first relevant rank matters. When a literature review needs broad coverage, missing a relevant document is costly even if the first result is excellent.",
      "Reciprocal rank assigns one divided by the first relevant rank and zero to a failed query. Mean reciprocal rank averages across queries. Recall at k uses all known relevant documents as its denominator. Incomplete judgments can make either estimate misleading.",
      "RR = 1 / first relevant rank     •     relevance recall@k = hits@k / relevant count",
      "Documents B and D are relevant. Ranking [A, B, C, D] gives reciprocal rank 1/2. At k = 3 there is one relevant hit of two, so recall is 1/2 and precision is 1/3.",
      """relevant = {"B", "D"}
for result in ["ABCD", "DABC", "AXYZ"]:
    ranks = [i for i,d in enumerate(result, 1) if d in relevant]
    rr = 1/ranks[0] if ranks else 0
    print(result, rr, "recall@3", len(relevant.intersection(result[:3]))/len(relevant))""",
      "Compute mean reciprocal rank across the three lists. Create a case with perfect reciprocal rank and poor recall for a query with ten relevant items.",
      ("Which metric rewards moving the only relevant result from rank 5 to rank 1?", "Reciprocal rank", "Recall at 10 with the same top 10", "Number of indexed documents", "Both rankings still find the document within ten, but the reciprocal rank rises from 0.2 to 1."),
      [(f"The first relevant item occurs at rank {r}. What is reciprocal rank?", 1/r, f"Use one-based rank. Its reciprocal is 1/{r} = {1/r:g}.") for r in (1,2,4,5)]),

    L("rag", "Ground an answer in retrieved evidence",
      "Retrieval augmented generation supplies selected passages to a language model before it answers. The retriever must locate useful evidence, the context builder must fit it into a budget, and the generator must use it faithfully. Failures can occur at any of these stages.",
      "Track the source and location of each passage. Evaluate retrieval against evidence labels and check individual claims against their citations. A citation can point to a relevant page yet fail to support a particular sentence. Include unanswerable questions to test abstention.",
      "evidence budget = context limit − instructions − question − reserved output − overhead",
      "A 2,048-token window reserves 256 for instructions and the question, 512 for the reply and 80 for formatting. The remaining 1,200 tokens fit three passages of 400 each including their source markers.",
      """budget = 2048 - 256 - 512 - 80
chunks = [('doc-a', 450), ('doc-b', 800), ('doc-c', 350)]
chosen = []
for source, tokens in chunks:
    if tokens <= budget:
        chosen.append(source)
        budget -= tokens
print(chosen, "unused", budget)""",
      "Try every ordering. Compare total evidence packed with the coverage of a question that only doc-b can answer. Propose a policy for missing evidence.",
      ("The right passage is retrieved but the answer contradicts it. What should you inspect next?", "Context assembly and claim support", "Only the vector index speed", "Only the number of training epochs", "Check whether the passage reached the generator and whether its claims follow from that passage. Retrieval success alone is insufficient."),
      [(f"A {n}-token context reserves 300 for all input overhead and {r} for the answer. How many whole 200-token chunks can fit?", (n-300-r)//200, f"The budget is {n-300-r} tokens. Divide by 200 and round down.") for n,r in ((2000,500),(1600,400),(4096,768),(1024,250))])
]
