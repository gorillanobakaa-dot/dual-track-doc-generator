"""A step whose text starts with a code fence must not put the fence mid-line (the page would render as code)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("dual_track", Path(__file__).resolve().parent.parent / "dual_track.py")
dt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dt)


def test_plain_text_stays_on_the_step_line():
    assert dt._step_line(1, "Open the folder.") == "**Step 1:** Open the folder."


def test_a_code_fence_goes_on_its_own_line():
    out = dt._step_line(2, "```powershell\ndir\n```")
    assert out.startswith("**Step 2:**\n\n```powershell")


def test_no_step_renders_a_fence_mid_line():
    src = (Path(__file__).resolve().parent.parent / "dual_track.py").read_text(encoding="utf-8")
    assert "{s.get('action','')}\")" not in src and "{s.get('instructions','')}\")" not in src
