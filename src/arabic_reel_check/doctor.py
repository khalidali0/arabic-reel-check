from __future__ import annotations
import shutil, subprocess, sys
from dataclasses import dataclass

@dataclass(frozen=True)
class ToolStatus:
    name: str
    found: bool
    detail: str

def _version(cmd: str) -> str:
    try:
        out = subprocess.run([cmd, "-version"], capture_output=True, text=True, timeout=10)
        first = (out.stdout or out.stderr).splitlines()[0] if (out.stdout or out.stderr) else ""
        return first.strip()
    except Exception as exc:
        return str(exc)

def doctor() -> list[ToolStatus]:
    """Check the runtime dependencies a creator needs before first use."""
    rows = [ToolStatus("python", sys.version_info >= (3, 10),
                       f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} (need 3.10+)")]
    for tool in ("ffmpeg", "ffprobe"):
        path = shutil.which(tool)
        rows.append(ToolStatus(tool, path is not None,
                               _version(tool) if path else f"{tool} not found on PATH — install ffmpeg"))
    return rows
