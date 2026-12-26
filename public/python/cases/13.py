# When two search engines agree on second place
# A student searches for a lab manual. The keyword and vector indexes return different top hits. Why might the document ranked second by both appear first?
# Fusion score × 1,000
# Change depth to 1. Then restore depth to 3 and try the mathematical boundary k = 0. Who ties in each run?

from collections import defaultdict

keyword = ["A", "B", "C"]
vector = ["D", "B", "E"]
k = 60
depth = 3
scores = defaultdict(float)

for ranking in [keyword, vector]:
    for rank, doc in enumerate(ranking[:depth], start=1):
        scores[doc] += 1 / (k + rank)

order = sorted(scores, key=lambda d: (-scores[d], d))
rows = [(doc, 1000 * scores[doc]) for doc in order]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
