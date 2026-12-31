"""Synthetic fixture tests; no Gmail credentials or private data required."""
import http.client
import json
from pathlib import Path
import sqlite3
from contextlib import closing
import tempfile
import threading
import unittest

from dashboard import DashboardServer, read_dashboard

SCHEMA = """CREATE TABLE events(account,mid,stamp INTEGER,sender,subject,job,status,appointment,thread,
PRIMARY KEY(account,mid))"""


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "private"
        self.data.mkdir()
        self.docs = self.root / "docs"
        self.docs.mkdir()
        (self.docs / "index.html").write_text("<h1>Synthetic</h1>")
        (self.docs / "secret.json").write_text("never expose")
        (self.docs / "react-ui.js").write_text("/* synthetic bundle */")
        self.addCleanup(self.temp.cleanup)

    def test_empty_never_creates_database(self):
        self.assertEqual(read_dashboard(self.data), {
            "mode": "local", "connected": False, "accounts_count": 0,
            "last_sync": None, "cases": []})
        self.assertFalse((self.data / "events.sqlite").exists())

    def seed(self):
        with closing(sqlite3.connect(self.data / "events.sqlite")) as db, db:
            db.execute(SCHEMA)
            # Intentional bogus token contents prove the dashboard never parses
            # or transmits credentials; only the filename marks a local slot.
            (self.data / "account-1.json").write_text("NOT A VALID TOKEN")
            (self.data / "account-sample.json").write_text("NOT A SLOT")
            rows = [
                ("a", "m1", 1700000000, "Example GmbH", "Bewerbung als Data Engineer",
                 "JR10001", "Eingang", "", "t1"),
                ("a", "m2", 1700086400, "Example GmbH", "", "JR10001", "Unterlagen", "", "t1"),
                ("a", "m3", 1700172800, "Example GmbH", "", "JR10001", "Interview", "2024-01-02T10:00:00", "t1"),
                ("a", "m4", 1700259200, "Example GmbH", "", "JR10001", "Interview", "2024-01-02T10:00:00", "t2"),
                ("a", "m5", 1700345600, "Example GmbH", "", "JR10001", "Fachliche Zusage", "", "t1"),
                ("a", "m6", 1700432000, "Example GmbH", "", "JR10001", "Prüfen", "", "t1"),
                ("a", "m7", 1700000000, "Other AG", "", "JR10002", "Absage", "", "t3"),
                ("a", "m8", 1700086400, "Other AG", "", "JR10002", "Fachliche Zusage", "", "t3"),
                ("b", "m9", 1700000000, "Example GmbH", "", "JR10001", "Absage", "", "t1"),
                ("b", "m10", 0, "name@example.test", "SECRET SUBJECT", "", "Prüfen", "", ""),
                ("b", "m11", 1700000000, "Next AG", "Application for password 12345", "", "Interview", "", "t4"),
            ]
            db.executemany("INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?)", rows)

    def test_cases_and_ambiguity(self):
        self.seed()
        result = read_dashboard(self.data)
        self.assertEqual(result["accounts_count"], 1)
        self.assertTrue(result["connected"])
        self.assertIsNone(result["last_sync"])
        self.assertEqual(len(result["cases"]), 5)
        offer = next(c for c in result["cases"] if c["status"] == "offer")
        self.assertEqual(offer["company"], "Example GmbH")
        self.assertEqual(offer["role"], "Data Engineer")
        self.assertEqual(offer["category"], "unknown")
        self.assertIsNone(offer["applied_date"])
        self.assertEqual(offer["first_evidence_date"], "2023-11-14")
        self.assertTrue(offer["request"])
        self.assertEqual(offer["interviews"], [{"date": "2024-01-02T10:00:00", "status": "invited"}])
        self.assertIsNotNone(offer["outcome_date"])
        conflict = next(c for c in result["cases"] if c["company"] == "Other AG")
        self.assertEqual(conflict["status"], "unknown")
        self.assertIsNone(conflict["outcome_date"])
        opened = next(c for c in result["cases"] if c["status"] == "open")
        self.assertEqual(opened["interviews"], [{"date": None, "status": "invited"}])
        self.assertEqual(opened["role"], "Unknown")
        self.assertEqual(len([c for c in result["cases"] if c["status"] == "rejected"]), 1)
        self.assertEqual(len({c["id"] for c in result["cases"]}), 5)
        self.assertEqual(result, read_dashboard(self.data))
        serialized = json.dumps(result)
        for secret in ("SECRET SUBJECT", "NOT A VALID TOKEN", "name@example.test"):
            self.assertNotIn(secret, serialized)

    def test_http_and_security(self):
        self.seed()
        server = DashboardServer(0, self.data, self.docs)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_port

        def request(path, headers=None, method="GET"):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
            try:
                conn.request(method, path, headers=headers or {})
                response = conn.getresponse()
                return response.status, dict(response.getheaders()), response.read()
            finally:
                conn.close()

        status, headers, body = request("/api/dashboard")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(body), read_dashboard(self.data))
        self.assertNotIn("Access-Control-Allow-Origin", headers)
        self.assertEqual(request("/")[0], 200)
        self.assertEqual(request("/react-ui.js")[0], 200)
        self.assertIn("javascript", request("/react-ui.js")[1]["Content-Type"])
        self.assertEqual(request("/api/dashboard", {"Host": "evil.invalid"})[0], 403)
        self.assertEqual(request("/api/dashboard", {"Origin": "https://evil.invalid"})[0], 403)
        for denied in ["/secret.json", "/../private/account-1.json",
                       "/%2e%2e/private/account-1.json", "/.git/config",
                       "/api/dashboard", "/assets/../../private/account-1.json"]:
            if denied == "/api/dashboard":
                self.assertEqual(request(denied, method="POST")[0], 405)
            else:
                self.assertEqual(request(denied)[0], 404)

    def test_corrupt_db_does_not_get_created_or_modified(self):
        path = self.data / "events.sqlite"
        path.write_text("invalid sqlite fixture")
        with self.assertRaises(sqlite3.Error):
            read_dashboard(self.data)
        self.assertEqual(path.read_text(), "invalid sqlite fixture")


if __name__ == "__main__":
    unittest.main()
