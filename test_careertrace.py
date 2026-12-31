"""Desktop launcher and offline-transfer smoke tests, using empty/synthetic data."""
import json
from pathlib import Path
import re
import sqlite3
from contextlib import closing
import subprocess
import sys
import tempfile
import unittest
from urllib.request import urlopen

from careertrace import export_snapshot, main, status_summary


class CareerTraceDesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "local"
        self.data.mkdir()
        self.addCleanup(self.temp.cleanup)

    def test_export_is_explicit_private_and_non_overwriting(self):
        (self.data / "account-1.json").write_text("FAKE SECRET")
        with closing(sqlite3.connect(self.data / "events.sqlite")) as db, db:
            db.execute("CREATE TABLE events(account,mid,stamp,sender,subject,job,status,appointment,thread)")
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?)", (
                "private@example.test", "abc", 1700000000, "Example AG",
                "Application for Developer", "REF1234", "Eingang", "", "t1"))
        destination = self.root / "offline.json"
        export_snapshot(destination, self.data)
        exported = json.loads(destination.read_text())
        self.assertFalse(exported["connected"])
        self.assertEqual(exported["accounts_count"], 0)
        self.assertEqual(exported["cases"][0]["company"], "Example AG")
        summary = status_summary(self.data)
        self.assertEqual(summary["applications"], 1)
        self.assertEqual(summary["outcomes"]["open"], 1)
        self.assertEqual(summary["responses"], 0)
        self.assertNotIn("FAKE SECRET", destination.read_text())
        self.assertNotIn("private@example.test", destination.read_text())
        self.assertNotIn("Application for Developer", destination.read_text())
        with self.assertRaises(FileExistsError):
            export_snapshot(destination, self.data)

    def test_export_empty_does_not_create_db(self):
        destination = self.root / "empty.json"
        self.assertEqual(main(["export", str(destination), "--data-dir", str(self.data)]), 0)
        self.assertEqual(json.loads(destination.read_text())["cases"], [])
        self.assertFalse((self.data / "events.sqlite").exists())

    def test_terminal_status_is_read_only_and_machine_readable(self):
        from contextlib import redirect_stdout
        from io import StringIO
        self.assertEqual(status_summary(self.data)["applications"], 0)
        buf=StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["status", "--data-dir", str(self.data), "--json"]), 0)
        result=json.loads(buf.getvalue())
        self.assertEqual(result["offers"], 0)
        self.assertFalse((self.data / "events.sqlite").exists())
        buf=StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["status", "--data-dir", str(self.data), "--no-color"]), 0)
        self.assertIn("CAREERTRACE / ORBIT", buf.getvalue())
        self.assertNotIn("\x1b[", buf.getvalue())

    def test_subprocess_launcher_loopback(self):
        script = Path(__file__).parent / "careertrace.py"
        proc = subprocess.Popen([sys.executable, str(script), "--no-browser", "--data-dir",
                                 str(self.data)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            first = proc.stdout.readline()
            match = re.search(r"http://127\.0\.0\.1:(\d+)", first)
            self.assertIsNotNone(match, first)
            url = match.group(0)
            with urlopen(url + "/api/dashboard", timeout=5) as response:
                self.assertEqual(json.load(response)["cases"], [])
            with urlopen(url, timeout=5) as response:
                self.assertEqual(response.status, 200)
        finally:
            proc.terminate()
            proc.communicate(timeout=5)


if __name__ == "__main__":
    unittest.main()
