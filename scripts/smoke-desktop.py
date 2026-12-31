"""Verify packaged CLI, readonly local API and snapshot using isolated fictional data."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
exe = root / "build" / "desktop" / "dist" / "CareerTrace" / ("CareerTrace.exe" if os.name == "nt" else "CareerTrace")
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, LOCALAPPDATA=tmp)
    subprocess.run([str(exe), "tracker", "demo"], check=True, env=env, timeout=60)
    assert list(Path(tmp).rglob("*.xlsx"))
    status = json.loads(subprocess.check_output([str(exe), "status", "--json"], env=env, text=True, timeout=30))
    assert status["applications"] == 0
    assert subprocess.check_output([str(exe), "--version"], env=env, text=True, timeout=30).strip() == "CareerTrace 1.2.0"
    proc = subprocess.Popen([str(exe), "--no-browser"], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, env=env)
    try:
        line = proc.stdout.readline()
        match = re.search(r"http://127\.0\.0\.1:\d+", line)
        assert match, line
        with urlopen(match.group() + "/api/dashboard", timeout=10) as response:
            assert json.load(response)["cases"] == []
        with urlopen(match.group(), timeout=10) as response:
            assert b"CareerTrace" in response.read()
        with urlopen(match.group() + "/react-ui.js", timeout=10) as response:
            assert b"CareerTraceReact" in response.read()
    finally:
        proc.terminate()
        proc.communicate(timeout=10)
    path = Path(tmp) / "snapshot.json"
    subprocess.run([str(exe), "export", str(path)], check=True, env=env, timeout=30)
    assert json.loads(path.read_text())["mode"] == "local"
print("Packaged desktop smoke test passed")
