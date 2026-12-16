import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from arabic_reel_check import batch
from arabic_reel_check.core import Probe

GOOD = Probe(1080, 1920, 30.0, 2, -14.0, -1.0)
BAD = Probe(1920, 1080, 30.0, 1, -30.0, -0.1)


class BatchTest(unittest.TestCase):
    def _folder(self, names):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name in names:
            (Path(tmp.name) / name).write_bytes(b"x")
        return tmp.name

    def test_find_videos_filters_extensions(self):
        folder = self._folder(["a.mp4", "b.MOV", "notes.txt", "cover.png"])
        found = [p.name for p in batch.find_videos(folder)]
        self.assertEqual(found, ["a.mp4", "b.MOV"])

    def test_find_videos_rejects_missing_folder(self):
        with self.assertRaises(ValueError):
            batch.find_videos("/nonexistent-folder-xyz")

    def test_batch_summary_counts(self):
        folder = self._folder(["good.mp4", "bad.mp4"])
        probes = {"good.mp4": GOOD, "bad.mp4": BAD}
        with patch.object(batch, "probe_video",
                          side_effect=lambda p: probes[Path(p).name]):
            report = batch.batch_check(folder)
        self.assertEqual((report["total"], report["passed"], report["failed"]), (2, 1, 1))
        bad = next(v for v in report["videos"] if v["file"].endswith("bad.mp4"))
        failed = {c["name"] for c in bad["checks"] if not c["passed"]}
        self.assertIn("vertical_resolution", failed)
        self.assertIn("stereo_audio", failed)

    def test_unreadable_video_reported_not_raised(self):
        with patch.object(batch, "probe_video", side_effect=RuntimeError("boom")):
            report = batch.check_one("broken.mp4")
        self.assertFalse(report["passed"])
        self.assertEqual(report["error"], "boom")


if __name__ == "__main__":
    unittest.main()
