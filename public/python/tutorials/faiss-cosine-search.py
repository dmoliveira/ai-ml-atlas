"""Turn FAISS inner product search into cosine retrieval and verify the scores."""

# %% See how vector length affects retrieval
import faiss
import numpy as np

docs = np.array([[10, 10], [1, 0], [0, 2]], dtype="float32")
query = np.array([[2, 0]], dtype="float32")

def search(matrix, q):
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    scores, ids = index.search(q, len(matrix))
    return scores[0], ids[0]

raw, order = search(docs, query)
print("Inner product IDs", order.tolist())
print("Raw scores", raw.tolist())

# %% Normalize copies of documents and queries
def unit(matrix):
    result = matrix.copy()
    if np.any(np.linalg.norm(result, axis=1) == 0):
        raise ValueError("Cosine requires nonzero vectors")
    faiss.normalize_L2(result)
    return result

vectors, q = unit(docs), unit(query)
scores, ids = search(vectors, q)
print("Cosine IDs", ids.tolist())
print("Cosines", [round(x, 4) for x in scores.tolist()])

# %% Check the score for each returned ID
direct = (docs @ query[0]) / (
    np.linalg.norm(docs, axis=1) * np.linalg.norm(query[0])
)
np.testing.assert_allclose(scores, direct[ids], atol=1e-6)
assert ids[0] == 1 and docs[0, 0] == 10
print("Each score matches its document")
