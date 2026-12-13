"""dual_track.py offline parts: prep writes both tracks, and render survives a Windows ANSI-code-page pipe."""
import json
import os
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "dual_track.py"


def run(*args, env=None):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, timeout=120,
                       env={**os.environ, **(env or {})})
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", errors="replace")


def prep(tmp_path):
    notes = tmp_path / "notes.txt"
    notes.write_text("- fixed the add function\n", encoding="utf-8")
    rel = tmp_path / "rel"
    code, out = run("release", "prep", "--input", notes, "--output-dir", rel, "--project", "calc", "--version", "v1",
                    "--no-auto-context")
    assert code == 0, out
    return rel


def test_release_prep_writes_both_tracks(tmp_path):
    rel = prep(tmp_path)
    for track in ("layman", "developer"):
        d = json.loads((rel / f"release_{track}.prep.json").read_text(encoding="utf-8"))
        assert d["json_schema"]["type"] == "object" and "write_completion_to" in d


def test_release_render_writes_to_a_cp1252_pipe_without_crashing(tmp_path):
    """Windows gives a pipe the ANSI code page; the quality report's check marks crashed render with
    UnicodeEncodeError (2026-12-13). main() now writes UTF-8."""
    rel = prep(tmp_path)
    (rel / "release_layman.filled.json").write_text(json.dumps({
        "title": "Fix add \u2713", "concept": {"story": "add returned 3 for 1+1."}, "install_task": {"steps": []},
        "privacy_and_security": "No change.", "bottom_line": "Fixed.", "claim_sources": []}), encoding="utf-8")
    (rel / "release_developer.filled.json").write_text(json.dumps({
        "title": "add: fix \u2713", "concept": {"summary": "off by one"}, "reference": {},
        "deployment_task": {"steps": []}, "claim_sources": []}), encoding="utf-8")
    code, out = run("release", "render", "--output-dir", rel, "--project", "calc", "--version", "v1",
                    "--min-score", "0", env={"PYTHONIOENCODING": "cp1252"})
    assert "UnicodeEncodeError" not in out and "Auto-generated DITA" in out, out[-600:]
