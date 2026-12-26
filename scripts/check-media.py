"""Check duration, stream types, captions and decoding for local course media."""
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from curriculum import chapters

def inspect(path, types):
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-of", "json", "-show_entries",
        "format=duration:stream=codec_type,codec_name", str(path)]))
    assert set(s["codec_type"] for s in info["streams"]) == types, path
    duration = float(info["format"]["duration"])
    assert 8 < duration < 150, (path, duration)
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
                    "-f", "null", "-"], check=True)
    return duration

lengths = [inspect(root/"public/audio"/(l["slug"]+".mp3"), {"audio"})
           for c in chapters() for l in c["lessons"]]
print(f"Decoded {len(lengths)} audio files, {sum(lengths)/60:.1f} minutes in total", flush=True)
if "--audio" not in sys.argv:
    movies = []
    for c in chapters():
        base = root/"public/video"/str(c["id"])
        length = inspect(base.with_suffix(".mp4"), {"video", "audio"})
        movies.append(length)
        caption = base.with_suffix(".vtt").read_text()
        assert caption.startswith("WEBVTT") and caption.count(" --> ") >= 3
        times = [60*int(m)+float(s) for m,s in re.findall(r"00:(\d\d):(\d\d\.\d\d\d)", caption)]
        assert sorted(times) == times and abs(times[-1]-length)<0.25, base
    print(f"Decoded {len(movies)} captioned videos, {sum(movies)/60:.1f} minutes in total")
