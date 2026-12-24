import io
import json
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from diary import Diary, open_voice_typing, store, suggest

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

    @patch("diary.ctypes.windll", create=True)
    def test_windows_shortcut(self, windows):
        open_voice_typing()
        keys = windows.user32.keybd_event.call_args_list
        self.assertEqual([(c.args[0], c.args[2]) for c in keys],
                         [(91, 0), (72, 0), (72, 2), (91, 2)])

    @patch("diary.messagebox.askokcancel", return_value=False)
    def test_cancel_voice(self, notice):
        ui = Diary.__new__(Diary)
        ui.voice_notice = False
        ui.root = Mock()
        ui.dictate()
        ui.root.after.assert_not_called()

    @patch("diary.open_voice_typing")
    @patch("diary.os.name", "nt")
    def test_focus_and_review(self, launch):
        ui = Diary.__new__(Diary)
        ui.root, ui.note, ui.status, ui.run = Mock(), Mock(), Mock(), Mock()
        ui.busy, ui.pending, ui.started = False, [], None
        ui.launch_voice()
        launch.assert_not_called()
        ui.root.focus_get.return_value = ui.note
        ui.launch_voice()
        launch.assert_called_once()
        ui.run.assert_not_called()
        ui.note.get.return_value = "Corrected transcript"
        with patch("diary.suggest") as writer:
            ui.generate()
            ui.run.call_args.args[0]()
            writer.assert_called_once_with("Corrected transcript", ui.started)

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

    @patch("diary.HTTPConnection")
    def test_morning_echo(self, http):
        note = ("Today morning uh at 3:35 I woke up and in the sleep I remember "
                "that I had to finish my homework so I opened my notebook")
        http.return_value.getresponse.return_value = response([dict(SECOND, time="07:33", content=note)])
        entry, = suggest(note, NOW.replace(hour=7, minute=33))
        self.assertEqual(entry["time"], "03:35")
        self.assertEqual(entry["content"], "This morning, I woke up and, in my sleep, I remembered "
                         "that I had to finish my homework, so I opened my notebook.")

    def test_clock_context(self):
        from diary import event_times
        for text, expected in [
            ("At 3:35 this evening", ["15:35"]),
            ("at 12 am and 12 pm", ["00:00", "12:00"]),
            ("Yesterday at 6 p.m. and today at 7:30 am", ["18:00", "07:30"]),
            ("I bought 3 apples", []),
            ("noon and midnight", ["12:00", "00:00"]),
        ]:
            self.assertEqual(list(event_times(text)), expected)

    @patch("diary.HTTPConnection")
    def test_changed_clock_in_prose(self, http):
        http.return_value.getresponse.return_value = response([dict(SECOND, content="I woke at 7:33.")])
        entry, = suggest("I woke at 3:35.", NOW)
        self.assertEqual(entry["content"], "I woke.")
        self.assertEqual(entry["time"], "03:35")

    def test_preserve_present(self):
        from diary import proofread
        text = "I remember that I had to leave."
        self.assertEqual(proofread(text), text)

    @patch("diary.HTTPConnection")
    def test_merged_events(self, http):
        note = ("While studying at 7:25 remember I havent packed my bag so I went to pack "
                "and by 7:30 I came back and started reading")
        merged = ("While studying at 07:25, I remember I haven't packed my bag, so I went to pack "
                  "and by 07:30 I came back and started reading.")
        for content in (merged, note, "I studied and read."):
            http.return_value.getresponse.return_value = response([dict(SECOND, time="07:39", content=content)])
            first, second = suggest(note, NOW.replace(hour=7, minute=39))
            self.assertEqual((first["time"], second["time"]), ("07:25", "07:30"))
            self.assertIn("I remembered that I hadn't packed my bag", first["content"])
            self.assertNotIn("reading", first["content"])
            self.assertNotIn("7:25", first["content"])
            self.assertEqual(second["content"], "I came back and started reading.")

    @patch("diary.HTTPConnection")
    def test_duration_is_one_event(self, http):
        note = "I read from 7:25 to 7:30."
        http.return_value.getresponse.return_value = response([dict(SECOND, content=note)])
        entry, = suggest(note, NOW)
        self.assertEqual(entry["time"], "07:25")
        self.assertEqual(entry["content"], note)

    def test_omit_event_clock(self):
        from diary import omit_event_clock
        for source, expected in [
            ("By 7:30, I returned.", "I returned."),
            ("At 7:30 a.m. we left.", "We left."),
            ("While reading at 07:30, I paused.", "While reading, I paused."),
            ("I ran at 7:30 for 20 minutes.", "I ran for 20 minutes."),
            ("The clock showed 7:30.", "The clock showed 7:30."),
            ("I stayed until 7:30.", "I stayed until 7:30."),
            ("I arrived at 8:30.", "I arrived at 8:30."),
        ]:
            self.assertEqual(omit_event_clock(source, "07:30"), expected)

    @patch("diary.HTTPConnection")
    def test_voice_typing_compact_clock(self, http):
        stamp = datetime(2026, 12, 24, 7, 48)
        for clock in ("1030", "10:30"):
            content = f"Also yesterday I slept at {clock}."
            http.return_value.getresponse.return_value = response([
                dict(date="2026-12-23", time="07:48", content=content)])
            entry, = suggest("Also yesterday I slept at 1030", stamp)
            self.assertEqual(entry, dict(date="2026-12-23", time="10:30", content="Slept."))

    def test_compact_clocks(self):
        from diary import normalize_clocks, event_times
        for text, expected in [
            ("At 725 I left and by 0730 I returned", ["07:25", "07:30"]),
            ("I slept at 1030pm", ["22:30"]),
            ("I arrived at 2230", ["22:30"]),
            ("In 2026 I walked about 1030 steps", []),
            ("At 2460", []),
        ]:
            self.assertEqual(list(event_times(normalize_clocks(text))), expected)

    @patch("diary.HTTPConnection")
    def test_sleep_review_and_saved_page(self, http):
        stamp = datetime(2026, 12, 24, 7, 49)
        for raw, clock in [("1030", "10:30"), ("1030 PM", "22:30")]:
            http.return_value.getresponse.return_value = response([
                dict(date="2026-12-24", time="07:49", content="Yesterday I slept around 10:30.")])
            entry, = suggest("Yesterday I slept around " + raw, stamp)
            self.assertEqual(entry, dict(date="2026-12-23", time=clock, content="Slept."))
            with TemporaryDirectory() as folder:
                store(Path(folder), entry)
                page = (Path(folder) / "2026-12-23.txt").read_text(encoding="utf-8")
                self.assertEqual(page.split("Dear diary,")[1].strip(), clock + "\nSlept.")

    @patch("diary.HTTPConnection")
    def test_sleep_details_survive(self, http):
        note = "Yesterday I slept around 10:30 for two hours."
        http.return_value.getresponse.return_value = response([dict(FIRST, content=note)])
        entry, = suggest(note, NOW)
        self.assertEqual(entry["content"], "I slept for two hours.")

    @patch("diary.HTTPConnection")
    def test_day_after_time(self, http):
        for note in ("I slept at 10:00 PM yesterday", "Yesterday I slept at 10:00 PM",
                     "I slept yesterday at 10:00 PM"):
            http.return_value.getresponse.return_value = response([dict(SECOND, content="Slept yesterday.")])
            entry, = suggest(note, NOW)
            self.assertEqual(entry, dict(date="2025-12-31", time="22:00", content="Slept."))
            with TemporaryDirectory() as folder:
                store(Path(folder), entry)
                page = (Path(folder) / "2025-12-31.txt").read_text(encoding="utf-8")
                self.assertTrue(page.endswith("22:00\nSlept.\n"))

    def test_meaningful_yesterday(self):
        from diary import extract_day
        text = "I felt better than yesterday."
        self.assertEqual(extract_day(text), (None, text))
