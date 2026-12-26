# When every route improves but the total falls
# A dispatcher improved on-time delivery on both short and long routes. Why did the overall rate fall from 87% to 72.5%?
# On-time deliveries (%)
# Set w to 0.8. Predict both fixed-mix bars and the gap. Which two bars must stay unchanged?

# Each pair is (on time, attempted). Keep the order short, long.
a = [(810, 900), (60, 100)]
b = [(95, 100), (630, 900)]
w = 0.5

def observed(counts):
    hits, total = zip(*counts)
    return 100 * sum(hits) / sum(total)

def fixed(counts, share):
    short, long = [s / n for s, n in counts]
    return 100 * (share * short + (1 - share) * long)

rows = [("A observed", observed(a)), ("B observed", observed(b)),
        ("A fixed mix", fixed(a, w)), ("B fixed mix", fixed(b, w))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
