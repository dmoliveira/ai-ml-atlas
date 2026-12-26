# Which way does a clipped gradient point?
# A training loop promises to keep the gradient norm at most 2. Why does the log show 2.83 after clipping?
# Gradient length (L2)
# Set limit to 4. Predict the new coordinates and explain why one of the two rules will do nothing. Then test g = (0, 0).

from math import hypot

g = (3.0, 4.0)
limit = 2.0

def clip_norm(vector, bound):
    norm = hypot(*vector)
    factor = bound / norm if norm > bound else 1.0
    return tuple(x * factor for x in vector)

clamped = tuple(max(-limit, min(x, limit)) for x in g)
scaled = clip_norm(g, limit)
rows = [("Original", hypot(*g)), ("By coordinate", hypot(*clamped)),
        ("By norm", hypot(*scaled))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
