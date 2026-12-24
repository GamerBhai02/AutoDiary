import io
import json
import threading
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from diary import Diary, record, store, suggest

NOW = datetime(2026, 1, 1, 15, 20)
FIRST = dict(date="2025-12-31", time="18:00", content="I ran.")
SECOND = dict(date="2026-01-01", time="07:30", content="I ate.")


def response(entries):
    data = json.dumps({"response": json.dumps({"entries": entries})})
    stream = io.StringIO(data)
    stream.status = 200
    return stream


class DiaryTests(unittest.TestCase):
    @patch("diary.HTTPConnection")
    def test_multiple_events(self, http):
        conn = http.return_value
        conn.getresponse.return_value = response([FIRST, SECOND])
        phrases = ["Yesterday at 6 pm I ran.", "Today at 7:30 am I ate."]
        self.assertEqual(suggest(" ".join(phrases), NOW), [FIRST, SECOND])
        body = json.loads(conn.request.call_args.args[2])
        self.assertEqual(json.loads(body["prompt"]), dict(
            sentences=phrases, reference="2026-01-01 15:20", yesterday="2025-12-31"))
        self.assertEqual(body["format"]["properties"]["entries"]["items"]["required"],
                         ["date", "time", "content"])

    @patch("diary.HTTPConnection")
    def test_bad_model_output(self, http):
        for entries in ([], [FIRST, {}], [dict(FIRST, time="24:30")],
                        [dict(FIRST, content=" ")], [dict(FIRST, date="2026-02-29")]):
            http.return_value.getresponse.return_value = response(entries)
            with self.assertRaises(ValueError):
                suggest("test", NOW)

    @patch("diary.subprocess.CREATE_NO_WINDOW", 0, create=True)
    @patch("diary.subprocess.Popen")
    def test_stop_after_multiple_phrases(self, popen):
        proc = popen.return_value.__enter__.return_value
        proc.poll.return_value = None
        proc.wait.return_value = 0
        stop = threading.Event()
        sent = threading.Event()
        proc.stdin.flush.side_effect = sent.set
        def stream():
            yield "READY\n"
            yield "I ran\n"
            stop.set()
            self.assertTrue(sent.wait(2))
            yield "I ate\n"
        proc.stdout = stream()
        events = []
        record(stop, events.append)
        self.assertEqual(events, [("ready",""), ("phrase","I ran"), ("phrase","I ate")])
        proc.stdin.write.assert_called_once_with("stop\n")

    def test_edit_before_accept_and_skip(self):
        ui = Diary.__new__(Diary)
        ui.pending = [FIRST, SECOND]
        ui.review = ui.show = ui.note = ui.status = Mock()
        ui.fields = {"date": Mock(), "time": Mock()}
        ui.fields["date"].get.return_value = "2026-01-03"
        ui.fields["time"].get.return_value = "12:30"
        ui.content = Mock()
        ui.content.get.return_value = "I walked."
        with TemporaryDirectory() as folder, patch("diary.HOME", Path(folder)):
            ui.accept()
            self.assertEqual(ui.pending, [SECOND])
            ui.advance()
            self.assertEqual(ui.pending, [])
            page, = Path(folder).glob("*.txt")
            self.assertEqual(page.name, "2026-01-03.txt")
            self.assertIn("12:30\nI walked.", page.read_text())

    def test_order_and_edits(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            page = root / "2026-01-01.txt"
            store(root, dict(FIRST, date=SECOND["date"]))
            store(root, SECOND)
            text = page.read_text(encoding="utf-8")
            self.assertLess(text.index("I ate"), text.index("I ran"))
            page.write_text("Manual edit", encoding="utf-8")
            store(root, SECOND)
            self.assertEqual(next(root.glob("*edited*.txt")).read_text(), "Manual edit")
