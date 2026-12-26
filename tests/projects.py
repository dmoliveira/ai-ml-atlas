"""Run actual notebook cells in independent CPU processes without IPython magic."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def verify(nb_path):
    from PIL import Image

    document = json.loads(nb_path.read_text())
    cells = document["cells"]
    assert len({cell["id"] for cell in cells}) == len(cells)
    ns = {"__name__": "__main__"}
    for i, cell in enumerate(cells):
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            exec(compile(source, f"{nb_path.name} cell {i}", "exec"), ns)
    with Image.open(Path("runs")/(nb_path.stem+".png")) as plot:
        assert plot.width > 400 and plot.height > 300
        assert any(lo != hi for lo,hi in plot.getextrema())
        plot.load()


def run(ids):
    os.environ.update(MPLBACKEND="Agg", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                      MKL_NUM_THREADS="1", HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
    with tempfile.TemporaryDirectory(prefix="atlas-experiments-") as temp:
        os.environ.setdefault("MPLCONFIGDIR", str(Path(temp)/"mpl"))
        for i in ids:
            path = ROOT / f"public/notebooks/{i:02}.ipynb"
            print("Checking", path.name, flush=True)
            subprocess.run([sys.executable, "-u", str(Path(__file__).resolve()), "--one", str(path)],
                           cwd=temp, check=True)
    print(f"Verified {len(ids)} complete notebooks and plots.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", type=int, nargs="*")
    parser.add_argument("--one", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.one:
        verify(args.one)
    else:
        run(args.ids or list(range(1, 17)))
