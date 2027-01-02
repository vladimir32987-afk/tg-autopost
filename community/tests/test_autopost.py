import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

from autopost import due_posts, plan, run


class AutopostTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = datetime(2027, 1, 2, 12, tzinfo=timezone.utc)

    def post(self, name="2027-01-02_1100_demo", text="Hello"):
        p = self.root / name
        p.mkdir()
        if text is not None:
            (p / "text.md").write_text(text, encoding="utf-8")
        return p

    def test_schedule(self):
        due = self.post()
        self.post("2027-01-02_1300_future")
        self.post("2026-12-30_1100_old")
        self.post("2027-02-30_1100_invalid")
        self.post("2027-01-02_1000_done").joinpath(".published").touch()
        self.assertEqual(due_posts(self.root, self.now), [due])

    def test_dry_run_never_calls_api_or_marks(self):
        folder = self.post()
        request = Mock(side_effect=AssertionError("network forbidden"))
        self.assertEqual(run(self.root, self.now, request=request), 0)
        request.assert_not_called()
        self.assertFalse((folder / ".published").exists())

    def test_media_and_pdf(self):
        folder = self.post(text="caption")
        for name in ["10.jpg", "2.jpg", "report.pdf"]:
            (folder / name).touch()
        actions = plan(folder, "test")
        self.assertEqual([a[0] for a in actions], ["sendMediaGroup", "sendDocument"])
        self.assertEqual(actions[0][2]["media0"].name, "2.jpg")
        self.assertEqual(actions[0][1]["media"][0]["caption"], "caption")

    def test_long_caption_separate(self):
        folder = self.post(text="x" * 1025)
        (folder / "1.png").touch()
        self.assertEqual([a[0] for a in plan(folder, "test")], ["sendPhoto", "sendMessage"])

    def test_document_only(self):
        folder = self.post(text=None)
        (folder / "file.pdf").touch()
        self.assertEqual([a[0] for a in plan(folder, "test")], ["sendDocument"])

    def test_success_marks_once(self):
        folder = self.post()
        request = Mock(return_value={"ok": True})
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 0)
        self.assertTrue((folder / ".published").exists())
        self.assertFalse((folder / ".sending").exists())
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 0)
        self.assertEqual(request.call_count, 1)

    def test_failure_blocks_retry(self):
        folder = self.post()
        request = Mock(side_effect=RuntimeError("simulated provider error"))
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 1)
        self.assertFalse((folder / ".published").exists())
        self.assertTrue((folder / ".sending").exists())
        request.reset_mock()
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 1)
        request.assert_not_called()

    def test_partial_failure_blocks_retry_and_dry_run(self):
        folder = self.post()
        (folder / "report.pdf").touch()
        request = Mock(side_effect=[{"ok": True}, RuntimeError("ambiguous second call")])
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 1)
        self.assertEqual(request.call_count, 2)
        self.assertTrue((folder / ".sending").exists())
        self.assertFalse((folder / ".published").exists())
        request.reset_mock()
        self.assertEqual(run(self.root, self.now, request=request), 1)
        request.assert_not_called()

    def test_published_symlink_is_never_written_through(self):
        folder = self.post()
        target = self.root / "outside-marker"
        try:
            (folder / ".published").symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink not supported on this system")
        self.assertEqual(due_posts(self.root, self.now), [])
        request = Mock()
        self.assertEqual(run(self.root, self.now, True, "fake", "fake", request=request), 0)
        request.assert_not_called()
        self.assertFalse(target.exists())

    def test_send_needs_credentials(self):
        with self.assertRaises(ValueError):
            run(self.root, self.now, True)

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            plan(self.post(text=None), "test")


if __name__ == "__main__":
    unittest.main()
