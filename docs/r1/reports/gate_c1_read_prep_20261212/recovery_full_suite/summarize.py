from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent
out = {}
for name in ("base", "tip"):
    log = root / f"{name}-full.log"
    text = log.read_text(errors="replace")
    summary = next(
        (line.strip("= ") for line in reversed(text.splitlines())
         if re.search(r"\b\d+ failed\b", line) and " passed" in line),
        None,
    )
    ids = []
    for line in text.splitlines():
        match = re.match(r"^(FAILED|ERROR) (.+?)(?: - .*)?$", line)
        if match:
            ids.append(f"{match.group(1)} {match.group(2)}")
    ids = sorted(ids)
    id_text = "\n".join(ids) + ("\n" if ids else "")
    (root / f"{name}-failure-ids.txt").write_text(id_text)
    out[name] = {
        "returncode": int((root / f"{name}-full.exit").read_text().strip()),
        "commit": (root / f"{name}.commit").read_text().strip(),
        "summary": summary,
        "failure_error_count": len(ids),
        "failure_error_ids_sha256": hashlib.sha256(id_text.encode()).hexdigest(),
        "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
        "tmpdir": (root / f"{name}-full-tmpdir.txt").read_text().strip(),
    }
out["command"] = (root / "command.txt").read_text().strip()
out["environment"] = json.loads((root / "environment.json").read_text())
base_ids = set((root / "base-failure-ids.txt").read_text().splitlines())
tip_ids = set((root / "tip-failure-ids.txt").read_text().splitlines())
out["comparison"] = {
    "new_failure_error_ids": sorted(tip_ids - base_ids),
    "missing_failure_error_ids": sorted(base_ids - tip_ids),
    "identical_failure_error_ids": base_ids == tip_ids,
}
(root / "suite-summary.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
print(json.dumps(out, indent=2, sort_keys=True))
