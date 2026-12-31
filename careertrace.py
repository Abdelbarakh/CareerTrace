"""CareerTrace desktop launcher and explicit offline dashboard export.

Run from source with Python 3.10+ or from a locally built desktop package.
Credentials and SQLite remain in the tracker data directory, never in the app.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
import webbrowser

from dashboard import DATA, DOCS, DashboardServer, read_dashboard


def export_snapshot(destination: Path, data_dir: Path = DATA) -> Path:
    """Save an offline snapshot containing case summaries only.

    The output can still contain personal employer/role/date information.
    It has no OAuth/session claims, raw messages, account email, or tokens.
    Existing files are never overwritten.
    """
    snapshot = read_dashboard(data_dir)
    snapshot["connected"] = False
    snapshot["accounts_count"] = 0
    payload = (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    destination = Path(destination).expanduser()
    fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(payload)
    except OSError:
        destination.unlink(missing_ok=True)
        raise
    return destination


def launch(port: int = 0, data_dir: Path = DATA, no_browser: bool = False) -> int:
    """Serve the dashboard exclusively on the loopback interface until stopped."""
    if not (DOCS / "index.html").is_file():
        print("CareerTrace UI assets are missing. Reinstall or rebuild the desktop package.",
              file=sys.stderr)
        return 2
    try:
        with DashboardServer(port, data_dir) as server:
            url = f"http://127.0.0.1:{server.server_port}/?mode=local"
            print(f"CareerTrace desktop is running: {url}", flush=True)
            print("Keep this window open. Press Ctrl+C to stop CareerTrace.", flush=True)
            if not no_browser:
                try:
                    if not webbrowser.open(url, new=2):
                        print("Open the address above in your browser.", flush=True)
                except (webbrowser.Error, OSError):
                    print("Open the address above in your browser.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    except OSError:
        print("Unable to start the loopback server. Try another --port.", file=sys.stderr)
        return 1
    return 0


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "tracker":
        from tracker import main as tracker_main
        tracker_main(args[1:])
        return 0
    if args and args[0] == "export":
        parser = argparse.ArgumentParser(
            prog="careertrace export",
            description="Export an offline JSON snapshot (contains personal case summaries).")
        parser.add_argument("destination", type=Path, help="New .json file; never overwritten")
        parser.add_argument("--data-dir", type=Path, default=DATA)
        options = parser.parse_args(args[1:])
        if options.destination.suffix.lower() != ".json":
            parser.error("Choose a destination ending in .json")
        try:
            path = export_snapshot(options.destination, options.data_dir)
        except FileExistsError:
            print("Destination already exists; choose a different filename.", file=sys.stderr)
            return 1
        except (OSError, sqlite3.Error, ValueError):
            print("Unable to export snapshot. Check the local database and destination.", file=sys.stderr)
            return 1
        print(f"Snapshot saved: {path}")
        print("This file is personal. Transfer it securely; do not commit it to GitHub.")
        return 0

    if args and args[0] == "open":
        args.pop(0)
    parser = argparse.ArgumentParser(description=__doc__,
        epilog="Mail: careertrace tracker login|sync|mbox|export. Mobile: careertrace export snapshot.json")
    parser.add_argument("--port", type=int, default=0,
                        help="Loopback port (0 selects a free port)")
    parser.add_argument("--data-dir", type=Path, default=DATA,
                        help="Local tracker data directory")
    parser.add_argument("--no-browser", action="store_true", help="Print address without opening browser")
    options = parser.parse_args(args)
    if not 0 <= options.port <= 65535:
        parser.error("Port must be between 0 and 65535")
    return launch(options.port, options.data_dir, options.no_browser)


if __name__ == "__main__":
    raise SystemExit(main())
