"""Safe-zone overlay preview for TikTok/Reels UI areas.

Renders a 1080x1920 transparent PNG marking where platform UI covers the
video (top bar, right action rail, bottom caption/description zone) so
Arabic titles and subtitles can be placed where viewers actually see them.
Pure standard library: the PNG is written manually with zlib + struct.
"""
from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

WIDTH, HEIGHT = 1080, 1920


@dataclass(frozen=True)
class Zone:
    name: str
    x0: int
    y0: int
    x1: int
    y1: int


# Approximate UI coverage on a 1080x1920 canvas, from each platform's
# published safe-zone guidance. Deliberately conservative: if text clears
# these rectangles, it clears the real UI on most phones.
ZONES: dict[str, list[Zone]] = {
    "tiktok": [
        Zone("top_bar", 0, 0, WIDTH, 240),
        Zone("right_rail", 900, 900, WIDTH, 1620),
        Zone("bottom_caption", 0, 1440, WIDTH, HEIGHT),
    ],
    "reels": [
        Zone("top_bar", 0, 0, WIDTH, 260),
        Zone("right_rail", 890, 940, WIDTH, 1640),
        Zone("bottom_caption", 0, 1400, WIDTH, HEIGHT),
    ],
}

DANGER = (255, 40, 40, 110)   # translucent red over covered areas
SAFE_BORDER = (40, 220, 90, 255)


def safe_rect(platform: str = "tiktok") -> Zone:
    """The rectangle guaranteed clear of UI on the given platform."""
    zones = ZONES[platform]
    top = max(z.y1 for z in zones if z.name == "top_bar")
    bottom = min(z.y0 for z in zones if z.name == "bottom_caption")
    right = min(z.x0 for z in zones if z.name == "right_rail")
    return Zone("safe", 60, top, right, bottom)


def _chunk(tag: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def render_png(platform: str = "tiktok") -> bytes:
    """Return PNG bytes of the safe-zone overlay for `platform`."""
    if platform not in ZONES:
        raise ValueError(f"unknown platform {platform!r}; choose from {sorted(ZONES)}")
    zones = ZONES[platform]
    safe = safe_rect(platform)
    rows: list[bytes] = []
    for y in range(HEIGHT):
        row = bytearray(WIDTH * 4)
        for zone in zones:
            if zone.y0 <= y < zone.y1:
                for x in range(zone.x0, zone.x1):
                    i = x * 4
                    row[i:i + 4] = bytes(DANGER)
        # Safe-area border (4px) drawn last so it stays visible.
        if y in range(safe.y0, safe.y0 + 4) or y in range(safe.y1 - 4, safe.y1):
            for x in range(safe.x0, safe.x1):
                row[x * 4:x * 4 + 4] = bytes(SAFE_BORDER)
        elif safe.y0 <= y < safe.y1:
            for x in list(range(safe.x0, safe.x0 + 4)) + list(range(safe.x1 - 4, safe.x1)):
                row[x * 4:x * 4 + 4] = bytes(SAFE_BORDER)
        rows.append(b"\x00" + bytes(row))
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(b"".join(rows), 6))
            + _chunk(b"IEND", b""))


def write_overlay(output: str, platform: str = "tiktok") -> Path:
    path = Path(output)
    path.write_bytes(render_png(platform))
    return path
