"""Check every tutorial and optionally run the exact cells in a local all-project environment."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from curriculum import chapters
from curriculum.tutorials.bank import TUTORIALS, BY_SLUG


def program(t):
    name = ROOT / "public" / "notebooks" / "tutorials" / (t["slug"] + ".ipynb")
    cells = json.loads(name.read_text())["cells"]
    assert len({c["id"] for c in cells}) == len(cells)
    code = ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]
    assert len(code) == 6 and code[0].startswith("# %pip") and code[4].startswith("#")
    assert code[1:4] == [s["code"] for s in t["steps"]]
    assert code[5] == t["change"]
    return code[1:4] + [code[5]]


def run(t):
    ns = {"__name__": "__main__"}
    blocks = program(t)
    outputs = [s["output"] for s in t["steps"]] + [t["expected"]]
    for i, (code, expected) in enumerate(zip(blocks, outputs), 1):
        with redirect_stdout(StringIO()) as log:
            exec(compile(code, f"{t['slug']} cell {i}", "exec"), ns)
        actual = log.getvalue().strip()
        assert actual == expected, (t["slug"], i, actual, expected)
    if t["library"] == "Matplotlib":
        assert Path("runs/latency.png").stat().st_size > 1000
    print(t["slug"], "passed", flush=True)


def verify():
    units = list(chapters())
    slugs = {l["slug"] for c in units for l in c["lessons"]}
    assert len(TUTORIALS) == len(BY_SLUG) == 10
    for t in TUTORIALS:
        assert re.fullmatch(r"[a-z0-9-]+", t["slug"])
        assert t["library"] in units[t["chapter"]-1]["libraries"]
        assert len(set(t["lessons"])) == 2 and set(t["lessons"]) <= slugs
        assert 100 <= len(t["summary"]) <= 165 and len(t["title"]) <= 60
        assert len(set(t["choices"])) == 3 and t["answer"] in range(3)
        assert t["source"][1].startswith("https://")
        assert len(program(t)) == 4
    print("Verified ten library tutorials, their cross-links and matching notebook cells.", flush=True)


if __name__ == "__main__":
    if "--one" in sys.argv:
        run(BY_SLUG[sys.argv[-1]])
    else:
        verify()
        if "--execute" in sys.argv:
            with TemporaryDirectory(prefix="atlas-library-") as folder:
                env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                           MKL_NUM_THREADS="1", HF_HUB_OFFLINE="1", MPLBACKEND="Agg",
                           TOKENIZERS_PARALLELISM="false")
                env.setdefault("MPLCONFIGDIR", str(Path(folder) / "mpl"))
                for t in TUTORIALS:
                    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--one", t["slug"]],
                                   cwd=folder, env=env, check=True)
            print("Compared 30 tutorial outputs and ten complete follow-up experiments.")
