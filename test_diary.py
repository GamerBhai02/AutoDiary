import unittest
from tempfile import TemporaryDirectory
from diary import timestamp, store, datetime, Path


class DiaryTests(unittest.TestCase):
    now = datetime(2026, 1, 1, 15, 20)

    def test_times(self):
        for note, expected in [
            ("yesterday at eight p.m.", "2025-12-31 20:00"),
            ("12 am", "2026-01-01 00:00"),
            ("12:30 PM", "2026-01-01 12:30"),
            ("2025-06-02 07:45", "2025-06-02 07:45"),
            ("noon", "2026-01-01 12:00"),
            ("no time", "2026-01-01 15:20"),
        ]:
            self.assertEqual(str(timestamp(note, self.now))[:16], expected)

    def test_order_and_edits(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            page = root / "2026-01-01.txt"
            def writer(note, stamp):
                return "I " + note
            store(root, self.now, "ran", writer)
            store(root, self.now.replace(hour=7), "ate", writer)
            text = page.read_text(encoding="utf-8")
            self.assertLess(text.index("I ate"), text.index("I ran"))
            page.write_text("Manual edit", encoding="utf-8")
            store(root, self.now, "read", writer)
            self.assertEqual(next(root.glob("*edited*.txt")).read_text(), "Manual edit")

    def test_offline(self):
        def failed(*args):
            raise ConnectionError("offline")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertIn("failed", store(root, self.now, "café", failed))
            for ext in ["txt", "json"]:
                self.assertIn("café", (root / ("2026-01-01."+ext)).read_text(encoding="utf-8"))
