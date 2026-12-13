from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Probe:
    width: int
    height: int
    duration: float
    audio_channels: int
    mean_volume_db: float | None = None
    max_volume_db: float | None = None

@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str

def evaluate(probe: Probe, *, target_width: int = 1080, target_height: int = 1920,
             min_mean_volume_db: float = -18.0) -> list[Check]:
    """Evaluate the production rules Arabic short-form creators repeatedly need."""
    checks = [
        Check("vertical_resolution",
              (probe.width, probe.height) == (target_width, target_height),
              f"{probe.width}x{probe.height} (target {target_width}x{target_height})"),
        Check("stereo_audio", probe.audio_channels >= 2,
              f"{probe.audio_channels} audio channel(s)"),
        Check("has_duration", probe.duration > 0, f"{probe.duration:.2f}s"),
    ]
    if probe.mean_volume_db is None:
        checks.append(Check("audible_loudness", False, "mean volume was not measured"))
    else:
        checks.append(Check("audible_loudness", probe.mean_volume_db >= min_mean_volume_db,
                            f"mean {probe.mean_volume_db:.1f} dB (minimum {min_mean_volume_db:.1f} dB)"))
    if probe.max_volume_db is not None:
        checks.append(Check("no_clipping", probe.max_volume_db <= -0.3,
                            f"max {probe.max_volume_db:.1f} dB"))
    return checks

def ass_template(title: str = "عنوان الفيديو") -> str:
    """Return a right-to-left friendly ASS subtitle template (1080x1920)."""
    return f"""[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Arabic,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,2,2,45,45,270,1
Style: Title,Noto Sans Arabic,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:03.00,Title,,0,0,0,,{title}
Dialogue: 0,0:00:03.00,0:00:06.00,Default,,0,0,0,,اكتب الترجمة هنا
"""
