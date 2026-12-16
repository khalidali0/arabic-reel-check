"""Batch-check every video in a folder before a publishing session."""
from __future__ import annotations

from pathlib import Path

from .core import evaluate
from .probe import probe_video

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def find_videos(folder: str, recursive: bool = False) -> list[Path]:
    root = Path(folder)
    if not root.is_dir():
        raise ValueError(f"not a folder: {folder}")
    pattern = "**/*" if recursive else "*"
    return sorted(p for p in root.glob(pattern)
                  if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS)


def check_one(path: str) -> dict:
    """Machine-readable report for one video (shared by check/batch)."""
    try:
        checks = evaluate(probe_video(path))
    except Exception as exc:  # unreadable file: report, don't crash the batch
        return {"file": path, "passed": False, "error": str(exc), "checks": []}
    return {
        "file": path,
        "passed": all(c.passed for c in checks),
        "checks": [c.__dict__ for c in checks],
    }


def batch_check(folder: str, recursive: bool = False) -> dict:
    reports = [check_one(str(p)) for p in find_videos(folder, recursive)]
    return {
        "folder": folder,
        "total": len(reports),
        "passed": sum(1 for r in reports if r["passed"]),
        "failed": sum(1 for r in reports if not r["passed"]),
        "videos": reports,
    }
