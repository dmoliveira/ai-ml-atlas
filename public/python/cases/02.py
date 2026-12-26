# The sensor that lost its variance
# A vibration sensor still moves by two counts in either direction. After a firmware change its variance dashboard reads zero. Is the sensor stuck?
# Population variance (counts²)
# Set offset to 0. Then increase it to 10**12. Which method changes, and why is clipping a negative result to zero a poor fix?

offset = 10**9
signal = [-2, -1, 0, 1, 2]
values = [offset + x for x in signal]
n = len(values)
mean = sum(values) / n
direct = sum(x*x for x in values) / n - mean**2
centered = sum((x - mean)**2 for x in values) / n

running = m2 = 0.0
for count, x in enumerate(values, 1):
    delta = x - running
    running += delta / count
    m2 += delta * (x - running)

rows = [("Direct", direct), ("Centered", centered),
        ("Streaming", m2 / n)]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
