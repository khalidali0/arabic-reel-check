from __future__ import annotations
import json, re, subprocess
from .core import Probe

def probe_video(path: str) -> Probe:
    meta = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
        check=True, capture_output=True, text=True)
    data = json.loads(meta.stdout)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), {})
    vol = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True)
    def grab(label):
        m = re.search(rf"{label}:\s*(-?[\d.]+) dB", vol.stderr)
        return float(m.group(1)) if m else None
    return Probe(width=int(video["width"]), height=int(video["height"]),
                 duration=float(data["format"].get("duration", 0)),
                 audio_channels=int(audio.get("channels", 0)),
                 mean_volume_db=grab("mean_volume"), max_volume_db=grab("max_volume"))
