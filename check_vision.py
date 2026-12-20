"""Offline smoke test. Run after preparing the CPU model and installing npm dependencies."""
import json
from pathlib import Path
import subprocess
import tempfile
from fixture import make

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    make(root)
    subprocess.run(["python3", "rescue.py", root/"ref.mp4", root/"phone.mp4", "--out", root], check=True)
    files = [root/"preview-1.jpg", root/"preview-0.jpg"]
    for options, verdict in [([], "clear"), (["--clear-score", "1"], "uncertain")]:
        output = subprocess.check_output(["node", "classify.mjs", *options, *files])
        rows = [json.loads(line) for line in output.splitlines()]
        assert [r["path"] for r in rows] == [p.name for p in files]
        assert [r["label"] for r in rows] == ["a kitten in a gift box", "two snowmen"]
        assert all(row["confidence"] == verdict for row in rows)
        print(verdict, "OK")
