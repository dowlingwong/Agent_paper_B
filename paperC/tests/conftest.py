"""Verify stored E-SYN engineering results against their seed source snapshot."""

import hashlib
import subprocess
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[2]
BEFORE_GUARDED_FIRST = "cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47"
GUARDED_FIRST_SOURCES = {
    "paperC/src/paperc/seeds.py": "4ef5c128bfe75abed68efadf88cdfd370bb9f120aabc3954a0b1ec81137f78e7",
    "paperC/seeds/registry_v1.json": "e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733",
}


@pytest.fixture
def esyn_seed_source_snapshot(monkeypatch):
    """Check old artifacts using the exact seed bytes they recorded.

    All other inputs still come from the current checkout. Limit the snapshot
    substitution to the reviewed guarded-first change to the seed files.
    """
    read_bytes = Path.read_bytes
    snapshots = {}
    for relative_path, expected in GUARDED_FIRST_SOURCES.items():
        path = REPO / relative_path
        assert hashlib.sha256(read_bytes(path)).hexdigest() == expected, (
            f"{relative_path} changed after the guarded-first extension; re-check E-SYN provenance"
        )
        snapshots[path] = subprocess.check_output(
            ["git", "show", f"{BEFORE_GUARDED_FIRST}:{relative_path}"], cwd=REPO
        )

    def read_seed_snapshot(path):
        if path in snapshots:
            return snapshots[path]
        return read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", read_seed_snapshot)
