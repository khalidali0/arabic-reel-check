from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Cue:
    index: int
    start: float
    end: float
    text: str


@dataclass(frozen=True)
class Issue:
    cue: int
    kind: str
    detail: str


def _ass_time(value: str) -> float:
    hours, minutes, seconds = value.strip().split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _srt_time(value: str) -> float:
    return _ass_time(value.strip().replace(",", "."))


def parse_ass(text: str) -> list[Cue]:
    cues: list[Cue] = []
    fields: list[str] | None = None
    in_events = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("["):
            in_events = stripped.lower() == "[events]"
            continue
        if not in_events:
            continue
        if stripped.lower().startswith("format:"):
            fields = [f.strip().lower() for f in stripped.split(":", 1)[1].split(",")]
        elif stripped.lower().startswith("dialogue:"):
            body = stripped.split(":", 1)[1].lstrip()
            # Text is the last field and may itself contain commas.
            parts = body.split(",", (len(fields) - 1) if fields else 9)
            if fields and len(parts) == len(fields):
                row = dict(zip(fields, parts))
                start, end, cue_text = row["start"], row["end"], row["text"]
            else:
                start, end, cue_text = parts[1], parts[2], parts[-1]
            clean = re.sub(r"\{[^}]*\}", "", cue_text).replace(r"\N", " ").strip()
            cues.append(Cue(len(cues) + 1, _ass_time(start), _ass_time(end), clean))
    return cues


def parse_srt(text: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.strip())
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        timing = next((line for line in lines if "-->" in line), None)
        if timing is None:
            continue
        start, end = timing.split("-->", 1)
        text_lines = [line for line in lines if "-->" not in line and not line.isdigit()]
        clean = re.sub(r"<[^>]+>", "", " ".join(text_lines)).strip()
        cues.append(Cue(len(cues) + 1, _srt_time(start), _srt_time(end), clean))
    return cues


def parse_subtitles(text: str, filename: str = "") -> list[Cue]:
    if filename.lower().endswith(".srt") or "-->" in text:
        return parse_srt(text)
    return parse_ass(text)


def lint_cues(
    cues: list[Cue],
    *,
    min_duration: float = 0.8,
    max_chars_per_second: float = 20.0,
    max_line_chars: int = 42,
) -> list[Issue]:
    """Flag timing and readability problems that break Arabic short-form captions."""
    issues: list[Issue] = []
    previous: Cue | None = None
    for cue in cues:
        duration = cue.end - cue.start
        if not cue.text:
            issues.append(Issue(cue.index, "empty_text", "cue has no text"))
        if duration <= 0:
            issues.append(
                Issue(cue.index, "invalid_timing", f"end {cue.end:.2f}s is not after start {cue.start:.2f}s")
            )
        elif duration < min_duration:
            issues.append(
                Issue(cue.index, "too_short", f"shows for {duration:.2f}s (minimum {min_duration:.2f}s)")
            )
        elif cue.text and len(cue.text) / duration > max_chars_per_second:
            issues.append(
                Issue(
                    cue.index,
                    "too_fast",
                    f"{len(cue.text) / duration:.1f} chars/sec (maximum {max_chars_per_second:.0f})",
                )
            )
        if len(cue.text) > max_line_chars:
            issues.append(
                Issue(cue.index, "line_too_long", f"{len(cue.text)} chars (maximum {max_line_chars})")
            )
        if previous is not None:
            if cue.start < previous.start:
                issues.append(Issue(cue.index, "out_of_order", "starts before the previous cue"))
            elif cue.start < previous.end:
                issues.append(
                    Issue(cue.index, "overlap", f"starts at {cue.start:.2f}s before cue {previous.index} ends at {previous.end:.2f}s")
                )
        previous = cue
    return issues
