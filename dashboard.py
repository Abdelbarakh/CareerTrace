"""Loopback-only read-only view of CareerTrace's local SQLite ledger."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import sqlite3
from urllib.parse import unquote, urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DATA = Path(os.getenv("LOCALAPPDATA", Path.home())) / "CareerTraceData"
DOCS = Path(__file__).resolve().parent / "docs"
try:
    TZ = ZoneInfo("Europe/Berlin")
except ZoneInfoNotFoundError:
    from datetime import timezone
    TZ = timezone.utc

ACTIVE = {"Eingang", "Unterlagen", "Interview"}
TERMINAL = {"Absage": "rejected", "Fachliche Zusage": "offer"}
ALLOWED_EXTENSIONS = {".html", ".css", ".js", ".json", ".svg", ".png", ".webp", ".ico", ".woff2"}
STATIC_NAMES = {"index.html", "dashboard.css", "dashboard.js", "react-ui.js", "logo.svg", "locales.js", "gmail-sync.js", "demo-data.js",
                "i18n.js", "app.js", "styles.css", "translations.js", "demo.js", "manifest.json"}
STATIC_DIRS = {"assets", "i18n", "locales"}


def evidence_date(stamp):
    """The mail's evidence date, never presumed to be the application date."""
    try:
        if not stamp or int(stamp) <= 0:
            return None
        return datetime.fromtimestamp(int(stamp), TZ).date().isoformat()
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def appointment_date(value):
    try:
        return datetime.fromisoformat(value).isoformat()
    except (ValueError, TypeError):
        return None


def company_hint(history):
    """Legacy events contain a sender label, not a verified employer name.

    Do not leak email addresses, rejected control characters, or subjects.
    Only use a known incoming sender's label as an employer hint.
    """
    for row in reversed(history):
        if row["status"] not in ACTIVE | TERMINAL.keys():
            continue
        label = " ".join(str(row["sender"] or "").split()).strip()
        if label and label != "?" and "@" not in label and len(label) <= 150:
            return label
    return "Unknown"


ROLE_PATTERN = re.compile(
    r"(?i)\b(?:bewerbung\s+(?:als|für(?:\s+die\s+stelle\s+als)?)|application\s+for)"
    r"\s+([^\r\n:;|<>]{3,100})"
)
ROLE_BLOCK = re.compile(
    r"(?i)@|https?://|www\.|(?:password|passwort|kennwort|credential|secret|token|api[_ -]?key)"
    r"|\b\d{4,}\b|[=\[\]{}]"
)


def role_hint(history):
    """Use only a bounded, structured job title; never a full subject fallback."""
    candidates = set()
    for row in history:
        subject = str(row["subject"] or "")
        match = ROLE_PATTERN.search(subject)
        if not match:
            continue
        label = match.group(1).strip(" .,-")
        label = re.split(r"\s+(?:bei|at|ref(?:erence)?|job[- ]?id)\b|\s+[-–—]\s+", label,
                         maxsplit=1, flags=re.I)[0].strip(" .,-")
        if (3 <= len(label) <= 80 and not ROLE_BLOCK.search(label)
                and any(ch.isalpha() for ch in label)
                and all(ch.isalnum() or ch in " ()/.,&+-–_" for ch in label)):
            candidates.add(label)
    return next(iter(candidates)) if len(candidates) == 1 else "Unknown"


def make_case(key, history):
    known = [row for row in history if row["status"] in ACTIVE | TERMINAL.keys()]
    terminal = [row for row in known if row["status"] in TERMINAL]
    outcomes = {r["status"] for r in terminal}
    if len(outcomes) == 1:
        status = TERMINAL[terminal[-1]["status"]]
        outcome_date = evidence_date(terminal[-1]["stamp"])
    elif len(outcomes) > 1:
        status, outcome_date = "unknown", None
    else:
        status, outcome_date = ("open" if known else "unknown"), None

    interviews = []
    seen = set()
    for row in history:
        if row["status"] != "Interview":
            continue
        date = appointment_date(row["appointment"])
        # Exact scheduled date/time duplicates count once per case. Undated
        # messages remain separate evidence, not confirmed interview rounds.
        if date is not None and date in seen:
            continue
        seen.add(date)
        interviews.append({"date": date, "status": "invited"})
    dates = [evidence_date(r["stamp"]) for r in history]
    return {
        "id": hashlib.sha256(json.dumps(key, ensure_ascii=False).encode()).hexdigest()[:24],
        "company": company_hint(history),
        "role": role_hint(history),
        "category": "unknown",  # No verified category in the legacy schema.
        "status": status,
        "applied_date": None,  # No verified sent application field.
        "first_evidence_date": next((d for d in dates if d), None),
        "request": any(r["status"] == "Unterlagen" for r in history),
        "interviews": interviews,
        "outcome_date": outcome_date,
    }


def read_dashboard(data_dir=DATA):
    """Read an existing DB, never create it or open any OAuth token contents."""
    data_dir = Path(data_dir)
    slots = [p for p in data_dir.glob("account-*.json")
             if re.fullmatch(r"account-[1-9][0-9]*\.json", p.name) and p.is_file()]
    result = {"mode": "local", "connected": bool(slots),
              "accounts_count": len(slots), "last_sync": None, "cases": []}
    db_path = data_dir / "events.sqlite"
    if not db_path.is_file():
        return result

    # Legacy tracker has no sync history marker. File mtime and the newest
    # message's stamp are not reliable synchronization times, so leave null.
    connection = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT account,mid,stamp,sender,subject,job,status,appointment,thread "
            "FROM events ORDER BY stamp,mid"
        )
        groups = defaultdict(list)
        for row in rows:
            # Mirror tracker.report grouping, scoped to an account. No fuzzy
            # company/title matching or cross-account merging.
            key = (row["account"], row["job"] or row["thread"] or row["mid"])
            groups[key].append(row)
        result["cases"] = [make_case(key, history) for key, history in groups.items()]
    finally:
        connection.close()
    return result


def static_path(docs, url):
    try:
        path = unquote(urlsplit(url).path)
        if path == "/":
            path = "/index.html"
        if not path.startswith("/") or "\\" in path or "\x00" in path:
            return None
        parts = path[1:].split("/")
        if any(not p or p in {".", ".."} or p.startswith(".") for p in parts):
            return None
        if not (len(parts) == 1 and parts[0] in STATIC_NAMES or
                len(parts) >= 2 and parts[0] in STATIC_DIRS):
            return None
        target = (docs / Path(*parts)).resolve()
        target.relative_to(docs.resolve())
        if target.suffix.lower() not in ALLOWED_EXTENSIONS or not target.is_file():
            return None
        return target
    except (OSError, ValueError):
        return None


class Handler(BaseHTTPRequestHandler):
    server_version = "CareerTrace"
    sys_version = ""

    def log_message(self, fmt, *args):
        # URLs and headers may contain sensitive personal data.
        pass

    def valid_host(self):
        port = self.server.server_address[1]
        return self.headers.get("Host", "").lower() in {
            f"127.0.0.1:{port}", f"localhost:{port}"
        }

    def send_payload(self, code, payload, content_type, head=False):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        if not head:
            self.wfile.write(payload)

    def serve(self, head=False):
        if not self.valid_host():
            self.send_payload(403, b"Forbidden", "text/plain; charset=utf-8", head)
            return
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers["Host"]:
            self.send_payload(403, b"Forbidden", "text/plain; charset=utf-8", head)
            return
        try:
            path = urlsplit(self.path).path
        except ValueError:
            self.send_payload(400, b"Bad request", "text/plain; charset=utf-8", head)
            return
        if path == "/api/dashboard":
            try:
                payload = json.dumps(read_dashboard(self.server.data_dir), ensure_ascii=False).encode()
                self.send_payload(200, payload, "application/json; charset=utf-8", head)
            except (sqlite3.Error, OSError, ValueError):
                self.send_payload(503, b'{"error":"Local database unavailable"}',
                                  "application/json; charset=utf-8", head)
            return
        target = static_path(self.server.docs, self.path)
        if target is None:
            self.send_payload(404, b"Not found", "text/plain; charset=utf-8", head)
            return
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if target.suffix == ".js":
            content_type = "text/javascript"
        try:
            payload = target.read_bytes()
        except OSError:
            self.send_payload(404, b"Not found", "text/plain; charset=utf-8", head)
            return
        if content_type.startswith("text/") or target.suffix == ".json":
            content_type += "; charset=utf-8"
        self.send_payload(200, payload, content_type, head)

    def do_GET(self):
        self.serve()

    def do_HEAD(self):
        self.serve(head=True)

    def do_POST(self):
        self.send_payload(405, b"Read-only endpoint", "text/plain; charset=utf-8")


class DashboardServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=8765, data_dir=DATA, docs=DOCS):
        self.data_dir = Path(data_dir)
        self.docs = Path(docs)
        super().__init__(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--data-dir", type=Path, default=DATA,
                        help="Directory holding the local tracker events.sqlite")
    args = parser.parse_args()
    with DashboardServer(args.port, args.data_dir) as server:
        print(f"CareerTrace local dashboard: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
