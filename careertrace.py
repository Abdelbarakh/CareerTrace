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


def status_summary(data_dir: Path = DATA) -> dict:
    """Aggregate only local case summaries; never read token or message content."""
    data = read_dashboard(data_dir)
    cases = data["cases"]
    outcomes = {key: 0 for key in ("open", "rejected", "offer", "withdrawn", "unknown")}
    responses = interviews = attended = 0
    for case in cases:
        state = case.get("status", "unknown")
        outcomes[state if state in outcomes else "unknown"] += 1
        meetings = case.get("interviews", [])
        interviews += len(meetings)
        attended += sum(m.get("status") in ("attended", "completed") for m in meetings)
        responses += bool(case.get("request") or meetings or state in ("offer", "rejected"))
    return {"applications": len(cases), "responses": responses, "interviews": interviews,
            "attended": attended, "offers": outcomes["offer"], "outcomes": outcomes,
            "accounts_configured": data["accounts_count"]}


def print_status(summary: dict, no_color: bool = False) -> None:
    """Readable terminal dashboard; ANSI only on a compatible interactive terminal."""
    import shutil
    width = max(24, min(76, shutil.get_terminal_size((76, 24)).columns - 2))
    color = (not no_color and "NO_COLOR" not in os.environ and sys.stdout.isatty()
             and (os.name != "nt" or bool(os.environ.get("WT_SESSION") or os.environ.get("ANSICON"))))
    def ink(text, shade="36"):
        return f"\033[{shade}m{text}\033[0m" if color else text
    total = summary["applications"]
    print(ink("CAREERTRACE / ORBIT", "1;36"))
    print(ink("Local application intelligence", "90"))
    print(ink("-" * width, "90"))
    print(f"Configured accounts: {summary['accounts_configured']}")
    for key, label, shade in (("applications", "Applications", "94"), ("responses", "Responses", "36"),
                              ("interviews", "Invitations", "95"), ("offers", "Offers", "92")):
        print(f"{label:<14} {ink(str(summary[key]).rjust(6), '1;'+shade)}")
    if not total:
        print(ink("No local application records. Use tracker login / sync or import MBOX.", "90"))
        return
    print(ink("-" * width, "90"))
    print(ink("APPLICATION OUTCOMES", "1;36"))
    bar_width = max(4, width - 27)
    for key, n in summary["outcomes"].items():
        filled = round(n / total * bar_width)
        bar = "#" * filled + "." * (bar_width-filled)
        print(f"{key.title():<11} {ink(bar, '92' if key=='offer' else '94')} {n:>5}")
    print(f"Response rate: {summary['responses']/total:.0%} | Offer rate: {summary['offers']/total:.0%}")
    print(ink("Local summaries only; classifications are inferred.", "90"))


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
    if args and args[0] == "status":
        parser = argparse.ArgumentParser(prog="careertrace status", description="Show local application analytics.")
        parser.add_argument("--data-dir", type=Path, default=DATA)
        parser.add_argument("--json", action="store_true", help="Machine-readable aggregate metrics")
        parser.add_argument("--no-color", action="store_true", help="Disable ANSI colors")
        options = parser.parse_args(args[1:])
        try:
            summary = status_summary(options.data_dir)
        except (OSError, sqlite3.Error, ValueError):
            print("Unable to read local application summaries.", file=sys.stderr)
            return 1
        if options.json:
            print(json.dumps(summary, ensure_ascii=False))
        else:
            print_status(summary, options.no_color)
        return 0
    if args == ["--version"]:
        print("CareerTrace 1.2.0")
        return 0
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
        epilog="Analytics: careertrace status [--json]. Mail: careertrace tracker login|sync|mbox|export. Mobile: careertrace export snapshot.json")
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
