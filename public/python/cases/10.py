# A one-pixel shift changes the whole feature map
# A camera moves by one pixel. A row of alternating stripes now produces the opposite output at every sampled location. Can a small filter help?
# Mean absolute change
# Change the signal to [0, 0, 1, 1] * 2. Predict both rows. Does the average guarantee invariance?

from statistics import mean

signal = [0, 1] * 4
shifted = signal[-1:] + signal[:-1]

def sample(x):
    return x[::2]

def blur_sample(x):
    return [(a + b) / 2 for a, b in zip(x[::2], x[1::2])]

def change(transform):
    a, b = transform(signal), transform(shifted)
    return mean(abs(u - v) for u, v in zip(a, b))

rows = [("Stride 2", change(sample)),
        ("Average then stride", change(blur_sample))]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
