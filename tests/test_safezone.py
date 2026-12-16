import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arabic_reel_check.safezone import HEIGHT, WIDTH, ZONES, render_png, safe_rect


class SafeZoneTest(unittest.TestCase):
    def test_png_header_and_dimensions(self):
        png = render_png("tiktok")
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", png[16:24])
        self.assertEqual((width, height), (WIDTH, HEIGHT))

    def test_both_platforms_render(self):
        for platform in ZONES:
            self.assertGreater(len(render_png(platform)), 1000)

    def test_unknown_platform_rejected(self):
        with self.assertRaises(ValueError):
            render_png("snapchat")

    def test_safe_rect_clears_all_zones(self):
        for platform, zones in ZONES.items():
            safe = safe_rect(platform)
            for zone in zones:
                overlaps = (safe.x0 < zone.x1 and zone.x0 < safe.x1
                            and safe.y0 < zone.y1 and zone.y0 < safe.y1)
                self.assertFalse(overlaps, f"{platform}: safe rect overlaps {zone.name}")
            self.assertGreater(safe.x1 - safe.x0, 600)
            self.assertGreater(safe.y1 - safe.y0, 800)


if __name__ == "__main__":
    unittest.main()
