# Can changing units rotate a PCA axis?
# A compression system stores only one principal component. A change in the unit used for position makes every temperature reading disappear from the reconstruction. Why?
# Variance retained (%)
# Use scale 3 instead of 100. Why should the code refuse to choose a unique first axis? What happens just below and above that scale?

points = [(x, t) for x in (-1, 1) for t in (-3, 3)]

def retain(scale):
    n = len(points)
    vx = sum((x*scale)**2 for x, _ in points) / n
    vt = sum(t**2 for _, t in points) / n
    if vx == vt:
        raise ValueError("Tied eigenvalues: choose an axis explicitly")
    overall = 100 * max(vx, vt) / (vx + vt)
    return overall, (100 if vt > vx else 0)

m, tm = retain(1)
unit_scale = 100
scaled, ts = retain(unit_scale)
rows = [("Overall, meters", m), ("Temperature, m", tm),
        ("Overall, rescaled", scaled), ("Temp., rescaled", ts)]

for label, value in rows:
    print(f"{label}\t{value:.10g}")
