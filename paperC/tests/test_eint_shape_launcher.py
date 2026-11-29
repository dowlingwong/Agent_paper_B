"""Launcher-level test: an expected B OOM must not stop the A+B confirmation."""

from __future__ import annotations

import os
from pathlib import Path
import stat
import subprocess


def executable(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def test_confirm_continues_after_b_oom(tmp_path):
    repo = Path(__file__).resolve().parents[2]
    runner = repo / "paperC/scripts/eint_shape_run.sh"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    executable(bin_dir / "flock", "#!/bin/bash\nexit 0\n")
    executable(bin_dir / "nvidia-smi", """#!/bin/bash
args="$*"
case "$args" in
  *--query-compute-apps*) exit 0 ;;
  *--query-gpu=uuid,name,driver_version,memory.total*) echo "GPU-test, NVIDIA RTX 6000 Ada Generation, 545.23.08, 49140"; exit 0 ;;
  *--query-gpu=memory.total*) echo 49140; exit 0 ;;
  *--query-gpu=uuid*) echo "GPU-test"; exit 0 ;;
  *--query-gpu=memory.used*) echo 5; exit 0 ;;
  *) exit 0 ;;
esac
""")
    executable(bin_dir / "python", """#!/bin/bash
if [ "${1:-}" = "-m" ] && [ "${2:-}" = "pip" ]; then echo "fake-freeze"; exit 0; fi
out=""; tag=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --out) out=$2; shift 2 ;;
    --tag) tag=$2; shift 2 ;;
    *) shift ;;
  esac
done
mkdir -p "$out"
python3 - "$out" "$tag" <<'PY'
import json, sys
from pathlib import Path
out, tag = Path(sys.argv[1]), sys.argv[2]
status = "out_of_memory" if tag == "confirm-B" else "complete"
(out / "result.json").write_text(json.dumps({"kind": "confirm", "tag": tag, "status": status}) + "\\n")
PY
if [ "$tag" = "confirm-B" ]; then exit 3; fi
exit 0
""")
    brief = tmp_path / "brief.md"
    binding = tmp_path / "binding.json"
    brief.write_text("brief\n")
    binding.write_text("{}\n")
    (tmp_path / "paper").mkdir()
    (tmp_path / "data").mkdir()
    out = tmp_path / "confirm"
    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["EINT_LOCK_ROOT"] = str(tmp_path / "locks")
    completed = subprocess.run(
        ["bash", str(runner), "confirm", str(tmp_path / "paper"), str(tmp_path / "data"), str(out),
         "2", "GPU-test", "1000000", str(bin_dir / "python"), "512", str(brief), str(binding)],
        env=env, text=True, capture_output=True)
    assert completed.returncode == 0, completed.stderr + completed.stdout
    assert (out / "cases-complete.txt").read_text().split() == [
        "confirm-baseline", "confirm-A", "confirm-B", "confirm-A+B"]
    assert (out / "oom-cases.txt").read_text().strip() == "confirm-B"
    assert (out / "confirm-A+B/result.json").is_file()
    assert (out / "MEASUREMENT_STOP.txt").exists() is False
