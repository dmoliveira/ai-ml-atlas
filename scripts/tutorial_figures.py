"""Rebuild the ten illustrated tutorial cards with Matplotlib and bundled fonts."""
from math import exp, log
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum.tutorials.bank import TUTORIALS

INK, MUTED, TEAL, ORANGE = "#102F35", "#486269", "#006D63", "#A44B1B"
PAPER, MINT, PEACH, FAINT, LINE = "#FBFCFA", "#D7F2E9", "#FFE8D5", "#EDF2F0", "#CFDCD8"
OUT = ROOT / "public/plots/tutorials"


def label(x, y, value, size=21, color=INK, bold=False, align="center"):
    return ax.text(x, y, str(value), size=size, color=color, ha=align, va="center",
                   weight="bold" if bold else "normal", linespacing=1.3, zorder=5)


def box(x, y, w, h, color, text=None, fg=INK, size=20, radius=14):
    ax.add_patch(FancyBboxPatch((x, y), w, h, facecolor=color, edgecolor="none",
                               boxstyle=f"round,pad=0,rounding_size={radius}", zorder=2))
    if text is not None:
        label(x + w/2, y + h/2, text, size, fg, True)


def line(x, y, x2, y2, color=LINE, width=2, style="-"):
    ax.add_line(Line2D([x, x2], [y, y2], c=color, lw=width, ls=style, zorder=1))


def arrow(x, y, x2, y2, color=TEAL, width=3):
    ax.add_patch(FancyArrowPatch((x, y), (x2, y2), arrowstyle="-|>", color=color,
                                 lw=width, mutation_scale=24, zorder=3))


def dot(x, y, color, radius=10):
    ax.add_patch(Circle((x, y), radius, fc=color, ec=PAPER, lw=2, zorder=4))


def scatter_note(x, y, title, value):
    label(x, y, title, 17, MUTED, True, "left")
    label(x, y+52, value, 27, TEAL, True, "left")


def numpy():
    pred, obs = [2, 5, 9], [1, 5, 10]
    label(405, 195, "Observed", 18, MUTED, True)
    label(57, 250, "Predicted", 17, MUTED, True, "left")
    for j, value in enumerate(obs):
        label(260+145*j, 250, value, 20, MUTED, True)
    for i, value in enumerate(pred):
        label(120, 320+90*i, value, 20, MUTED, True)
        for j, target in enumerate(obs):
            box(195+j*145, 282+i*90, 130, 76, TEAL if i == j else FAINT,
                value-target, "white" if i == j else MUTED, 24)
    scatter_note(710, 248, "All nine pairs", "MAE  3.778")
    scatter_note(710, 414, "Three matched pairs", "MAE  0.667")
    label(58, 587, "Only the diagonal compares a forecast to its own target.", 18, MUTED, align="left")


def pandas():
    label(215, 194, "Four rides", 19, MUTED, True)
    label(818, 194, "Six joined rows", 19, MUTED, True)
    targets = [(0, "A · west"), (0, "A · east"), (1, "B · north"),
               (2, "A · west"), (2, "A · east"), (3, "C · unknown")]
    rides = [("A", 10), ("B", 5), ("A", 20), ("C", 7)]
    for i, (station, minutes) in enumerate(rides):
        box(60, 228+i*80, 310, 60, MINT, f"{station}    {minutes} min", TEAL)
    for j, (i, station) in enumerate(targets):
        extra = j in (1, 4)
        y = 218+j*55
        line(370, 258+i*80, 622, y+23, ORANGE if extra else TEAL, 2.5)
        box(622, y, 395, 46, PEACH if extra else FAINT,
            f"{station}     {rides[i][1]} min", ORANGE if extra else INK, 17, 9)
    label(214, 584, "42 min", 23, TEAL, True)
    label(820, 584, "72 min  (+30)", 23, ORANGE, True)


def scipy():
    values = [1, 3, 0, 2, 4, 3, -1, 4]
    x = lambda v: 185+145*(v+1)
    for v in range(-1, 6):
        line(x(v), 223, x(v), 330, LINE)
        line(x(v), 405, x(v), 494, LINE)
        label(x(v), 531, v, 18, MUTED)
    label(60, 190, "Paired savings for eight scenes", 19, MUTED, True, "left")
    for i, v in enumerate(values):
        dot(x(v), 258+40*values[:i].count(v), ORANGE if v < 0 else TEAL, 16)
    label(60, 373, "95% bootstrap interval for the mean", 18, MUTED, True, "left")
    line(x(.75), 435, x(3.125), 435, TEAL, 9)
    for v in (.75, 3.125):
        line(x(v), 415, x(v), 455, TEAL, 3)
        label(x(v), 483, v, 17, TEAL, True)
    dot(x(2), 435, ORANGE, 16)
    label(610, 583, "Time saved per scene (ms)", 18, MUTED, True)


def matplotlib_errors():
    y = lambda value: 530-22*value
    for value in (0, 5, 10, 15):
        line(120, y(value), 1125, y(value))
        label(81, y(value), value, 17, MUTED)
    for j, (name, center, lo, hi) in enumerate([
        ("Linear", 10, 8, 13), ("Tree", 8, 7, 12), ("Ensemble", 7, 5, 8)
    ]):
        x = 300 + 310*j
        color = ORANGE if j == 1 else TEAL
        line(x, y(lo), x, y(hi), color, 5)
        for value in (lo, hi):
            line(x-23, y(value), x+23, y(value), color, 4)
            label(x+50, y(value), value, 18, color, True)
        dot(x, y(center), color, 14)
        label(x-45, y(center), center, 20, color, True)
        label(x, 574, name, 20, INK, True)


def networkx():
    points = [(132, 352), (590, 235), (1060, 352), (425, 472), (758, 472)]
    for a, b, duration, color in [(0, 1, 8, ORANGE), (1, 2, 5, ORANGE),
                                  (0, 3, 2, TEAL), (3, 4, 2, TEAL), (4, 2, 3, TEAL)]:
        x, y = points[a]
        u, v = points[b]
        arrow(x+75, y, u-78, v, color, 3)
        label((x+u)/2, (y+v)/2 + (32 if color == TEAL else -32), duration, 23, color, True)
    for (x, y), place in zip(points, ("Lab", "Hill", "Hall", "Quad", "Cafe")):
        box(x-72, y-32, 144, 64, FAINT, place, INK)
    label(322, 582, "Two links · 13 minutes", 20, ORANGE, True)
    label(879, 582, "Three links · 7 minutes", 20, TEAL, True)


def scikit():
    for left, title in [(90, "Rows"), (672, "Machines")]:
        label(left+210, 201, title, 21, INK, True)
        for j in range(6):
            label(left+j*70+30, 257, j, 17, MUTED)
            for i in range(3):
                excluded = i == 0 and j < 3 if left == 90 else j == 5
                box(left+j*70, 287+i*57, 60, 47, PEACH if excluded else MINT,
                    "T" if excluded else "·", ORANGE if excluded else TEAL, 17, 10)
        label(left+210, 508, "100% accuracy" if left == 90 else "0% accuracy", 22, TEAL, True)
    label(600, 579, "Each column is one machine. T marks a held-out visit in one fold.", 18, MUTED)


def xgboost():
    points = [(185 + i*276, 461-878*y) for i,y in enumerate([.25, 0, .125, .1875])]
    line(114, 461, 1110, 461)
    for i, ((x, y), n) in enumerate(zip(points, ["0.25", "0", "0.125", "0.1875"])):
        if i:
            line(*points[i-1], x, y, TEAL, 4)
        dot(x, y, ORANGE if i==1 else TEAL, 14)
        label(x, y-44, n, 20, INK, True)
        label(x, 511, f"Round {i}", 18, MUTED)
    box(338, 543, 246, 50, PEACH, "Selected", ORANGE, 18)
    label(880, 567, "Two more rounds of patience", 17, MUTED)


def pytorch():
    p = 1/(1+exp(-2))
    q = 1/(1+exp(1-2*p))
    for i, (title, value, color) in enumerate([
        ("Softmax on logits", p, TEAL), ("After a second softmax", q, ORANGE)
    ]):
        y = 229+175*i
        label(60, y, title, 20, INK, True, "left")
        box(60, y+32, 720, 55, FAINT)
        box(60, y+32, 720*value, 55, color, f"p = {value:.4f}", "white", 19)
        label(960, y+59, f"Loss  {(-log(value)):.4f}", 21, color, True)
    label(60, 565, "Both choose class zero. The losses differ.", 19, MUTED, align="left")


def transformers():
    for i, title in enumerate(("Token ID", "Keep mask", "Pool")):
        label(60, 243+i*100, title, 20, INK, True, "left")
    for j, token in enumerate((1,4,8,2,0,0)):
        x = 274+j*145
        box(x, 206, 130, 72, FAINT, token, INK, 21)
        box(x, 306, 130, 72, TEAL if token else PEACH, 1 if token else 0,
            "white" if token else ORANGE, 21)
        box(x, 406, 130, 72, MINT if token else FAINT, "Keep" if token else "Skip",
            TEAL if token else MUTED, 18)
    label(600, 558, "Sum the four kept vectors and divide by four.", 21, TEAL, True)


def faiss():
    x, y = 117, 512
    line(x, y, 585, y)
    line(x, y, x, 182)
    arrow(x, y, 385, 244, ORANGE, 5)
    arrow(x, y, x, 216, MUTED, 5)
    arrow(x, y, 565, y, TEAL, 5)
    label(421, 214, "ID 0", 19, ORANGE, True)
    label(172, 195, "ID 2", 19, MUTED, True)
    label(415, 552, "Query and ID 1", 18, TEAL, True)
    scatter_note(679, 219, "Raw inner products", "20  ·  2  ·  0")
    scatter_note(679, 389, "Cosines by ID", "0.707  ·  1  ·  0")
    label(680, 542, "Arrows show direction only.", 17, MUTED, align="left")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    drawers = {"NumPy": numpy, "pandas": pandas, "SciPy": scipy, "Matplotlib": matplotlib_errors,
               "NetworkX": networkx, "scikit-learn": scikit, "XGBoost": xgboost,
               "PyTorch": pytorch, "Transformers": transformers, "FAISS": faiss}
    for t in TUTORIALS:
        draw = drawers[t["library"]]
        fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor=PAPER)
        ax = fig.add_axes((0,0,1,1), xlim=(0,1200), ylim=(630,0))
        ax.axis("off")
        box(58, 37, 12, 25, TEAL, radius=4)
        label(87, 50, "AI/ML ATLAS     /     " + t["library"], 16, TEAL, True, "left")
        label(58, 111, t["figureTitle"], 28, INK, True, "left")
        line(58, 158, 1142, 158)
        draw()
        fig.canvas.draw()
        for item in ax.texts:
            bounds = item.get_window_extent()
            assert bounds.x0 > 12 and bounds.x1 < 1188 and bounds.y0 > 10, item.get_text()
        fig.savefig(OUT / (t["slug"] + ".png"), metadata={"Software": "AI/ML Atlas"})
        plt.close(fig)
