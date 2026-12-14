"""Loudness normalization with a stereo guarantee.

Wraps ffmpeg's ``loudnorm`` filter (EBU R128) so a quiet or mono export
comes back at a clearly audible integrated loudness, true-peak limited,
and always in stereo at 48 kHz. The video stream is copied untouched.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

DEFAULT_TARGET_LUFS = -14.0  # typical TikTok/Reels playback level
DEFAULT_TRUE_PEAK = -1.0
DEFAULT_LRA = 11.0


def loudnorm_filter(target_lufs: float = DEFAULT_TARGET_LUFS,
                    true_peak: float = DEFAULT_TRUE_PEAK,
                    lra: float = DEFAULT_LRA) -> str:
    if not -23.0 <= target_lufs <= -9.0:
        raise ValueError("target loudness must be between -23 and -9 LUFS")
    if not -3.0 <= true_peak <= 0.0:
        raise ValueError("true peak must be between -3 and 0 dBTP")
    if not 1.0 <= lra <= 20.0:
        raise ValueError("loudness range must be between 1 and 20 LU")
    return f"loudnorm=I={target_lufs:g}:TP={true_peak:g}:LRA={lra:g}"


def build_command(source: str, output: str,
                  target_lufs: float = DEFAULT_TARGET_LUFS,
                  true_peak: float = DEFAULT_TRUE_PEAK,
                  lra: float = DEFAULT_LRA) -> list[str]:
    if Path(source).resolve() == Path(output).resolve():
        raise ValueError("output must differ from input; refusing to overwrite the source")
    return [
        "ffmpeg", "-y", "-v", "error",
        "-i", source,
        "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "copy",
        "-af", loudnorm_filter(target_lufs, true_peak, lra),
        "-ac", "2", "-ar", "48000",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        output,
    ]


def normalize(source: str, output: str,
              target_lufs: float = DEFAULT_TARGET_LUFS,
              true_peak: float = DEFAULT_TRUE_PEAK,
              lra: float = DEFAULT_LRA) -> None:
    cmd = build_command(source, output, target_lufs, true_peak, lra)
    subprocess.run(cmd, check=True)
