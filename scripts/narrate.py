"""Render lesson narration and optional lab cues with Kokoro ONNX and FFmpeg."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from kokoro_onnx import Kokoro

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from curriculum import chapters


def speakable(text):
    names = {
        "AI": "A I", "ML": "M L", "MAE": "M A E", "MSE": "M S E", "RMSE": "R M S E",
        "AUC": "A U C", "ROC": "R O C", "GPU": "G P U", "CPU": "C P U",
        "IDF": "I D F", "TF": "T F", "RNN": "R N N", "CNN": "C N N", "BFS": "B F S",
        "KNN": "K N N", "kNN": "K N N", "PCA": "P C A", "SVD": "S V D", "RAG": "rag",
        "MLP": "M L P", "DBSCAN": "D B scan", "ReLU": "ray loo", "SGD": "S G D",
        "A*": "A star", "KL": "K L", "VAE": "V A E", "GAN": "gan", "API": "A P I",
        "IoU": "I O U", "FAISS": "fice", "RGB": "R G B", "XGBoost": "X G Boost",
        "SVM": "S V M", "IVF": "I V F", "MDP": "M D P", "TD": "T D", "EMA": "E M A",
        "BPE": "B P E", "IID": "I I D", "LLM": "L L M", "HNSW": "H N S W",
        "PyTorch": "pie torch", "NumPy": "num pie", "SARSA": "sarsa", "MLOps": "M L ops"
    }
    return re.sub(r"(?<!\w)(" + "|".join(map(re.escape, names)) + r")(?!\w)",
                  lambda m: names[m.group()], text.replace("−", " minus "))


def render(model, output, text, voice):
    output.parent.mkdir(parents=True, exist_ok=True)
    frames, rate = model.create(speakable(text), voice=voice, speed=1.02, lang="en-us")
    assert len(frames) > rate and all(map(lambda x: x == x, frames[::100]))
    temp = output.with_suffix(".tmp" + output.suffix)
    codec = ["-c:a","libmp3lame","-b:a","56k"] if output.suffix == ".mp3" else []
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","f32le","-ar",str(rate),
                    "-ac","1","-i","-","-af","apad=pad_dur=0.4",*codec,str(temp)],
                   input=frames.astype("<f4").tobytes(), check=True)
    temp.replace(output)
    print(output.name, f"{len(frames)/rate:.1f} seconds", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", type=Path, help="Directory with the .onnx and voice bank")
    parser.add_argument("--chapters", nargs="+", type=int)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--videos", action="store_true")
    opts = parser.parse_args()
    model = Kokoro(str(opts.models / "kokoro-v1.0.int8.onnx"), str(opts.models / "voices-v1.0.bin"))
    if opts.videos:
        videos = json.loads(subprocess.check_output(["node", "--input-type=module", "-e",
            "import {labs} from './src/labs/catalog.js'; console.log(JSON.stringify(labs.map(l=>l.shots)))"], cwd=root))
    for unit in chapters():
        n = unit["id"]
        if opts.chapters and n not in opts.chapters:
            continue
        if opts.videos:
            for j, shot in enumerate(videos[n-1]):
                output = root / ".work" / "speech" / f"{n}-{j}.wav"
                if opts.force or not output.exists():
                    render(model, output, shot[-1], "af_heart")
        else:
            for lesson in unit["lessons"]:
                output = root / "public" / "audio" / f"{lesson['slug']}.mp3"
                if opts.force or not output.exists():
                    render(model, output, lesson["lead"] + " " + lesson["why"], "af_heart")


if __name__ == "__main__":
    main()
