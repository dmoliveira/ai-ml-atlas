"""Execute the two published versions of every case and cross-check their arithmetic."""
from contextlib import redirect_stdout
from io import StringIO
from math import isclose, isfinite, isinf
from pathlib import Path
from urllib.parse import urlsplit
import re
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.cases.bank import CASES, EDITS

# Expected results for the interventions, independent of the console formatting.
CHANGES = [
    [87, 72.5, 84, 90], [2, 2, 2],
    [2/64, 2/4096, 2/64], [6, 6, 6],
    [90, 100, 80], [20/24, 12/24, 1, 2/4],
    [1/8, 1/2, (0.375**2+0.625**2)/2, 1/4],
    [90, 100, 100 * 3.01**2 / (3.01**2 + 9), 0],
    [5, 5, 4], [1, 0.5], [10, 4.5, 5],
    [12 * 1024, 3 * 1024, 384],
    [1000/61]*2, [0.875]*4, [100, 100], [24, 15, 17, 11],
]


def run(source, name):
    namespace = {}
    with redirect_stdout(StringIO()) as output:
        exec(compile(source, name, "exec"), namespace)
    rows = namespace["rows"]
    lines = output.getvalue().splitlines()
    assert 1 <= len(rows) == len(lines) <= 12
    assert len({label for label, value in rows}) == len(lines)
    for (label, value), line in zip(rows, lines):
        k, number = line.split("\t")
        assert k == label and 0 < len(label) <= 60
        assert value >= 0 and isfinite(value) and isclose(float(number), value, rel_tol=1e-8)
    return namespace


def check():
    units = list(chapters())
    slugs = {l["slug"] for c in units for l in c["lessons"]}
    assert len(units) == len(CASES) == len(EDITS) == len(CHANGES) == 16
    assert len({d["slug"] for d in CASES} | slugs) == len(CASES) + len(slugs)
    for c, expected in zip(units, CHANGES):
        d = c["caseStudy"]
        assert re.fullmatch("[a-z0-9-]+", d["slug"])
        assert c["paths"]["case"] == f"case-studies/{d['slug']}/"
        assert len(set(d["lessons"])) == 2 and set(d["lessons"]) <= slugs
        assert d["lessons"][0] in {l["slug"] for l in c["lessons"]}
        assert 100 <= len(d["summary"]) <= 165
        assert urlsplit(d["source"][1]).scheme == "https"
        code = d["code"]
        data = run(code, d["slug"])
        stem = f"{c['id']:02}"
        program = (ROOT / f"public/python/cases/{stem}.py").read_text()
        assert run(program, stem)["rows"] == data["rows"]
        book = json.loads((ROOT / f"public/notebooks/cases/{stem}.ipynb").read_text())
        cells = ["".join(cell["source"]) for cell in book["cells"] if cell["cell_type"] == "code"]
        assert len(cells) == 4 and cells[0] == code.strip()
        with redirect_stdout(StringIO()):
            ns = {}
            for cell in cells:
                exec(compile(cell, stem, "exec"), ns)
            assert ns["reference"] == dict(data["rows"])
        assert len(data["rows"]) == len(d["rows"])
        for (k, v), (label, value) in zip(data["rows"], d["rows"]):
            assert k == label and isclose(v, value, rel_tol=1e-8), d["slug"]
        edit = d["edit"]
        changed = run(code.replace(edit["before"], edit["after"]), d["slug"])
        assert len(changed["rows"]) == len(expected)
        for (_, value), y in zip(changed["rows"], expected):
            assert isclose(value, y), d["slug"]
        if c["id"] == 5:
            assert isinf(run(code.replace("0.8", "0.95"), d["slug"])["radius"])
        if c["id"] == 8:
            try:
                data["retain"](3)
            except ValueError as error:
                assert "Tied" in str(error)
            else:
                raise AssertionError("Tied axes must be explicit")
        if c["id"] == 9:
            assert data["clip_norm"]((0, 0), 2) == (0, 0)
        if c["id"] == 15:
            try:
                data["evaluate"]([("B", 0, 0)])
            except ValueError as error:
                assert "support" in str(error)
            else:
                raise AssertionError("Unsupported action")
    print("Verified 16 Python case studies, their controlled changes and four boundary conditions.")


if __name__ == "__main__":
    check()
