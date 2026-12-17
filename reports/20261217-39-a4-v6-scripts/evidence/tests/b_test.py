#!/usr/bin/env python3
"""Summary validation unit cases now live in p2_test.py for compute/20261217-39.

The old b_test fixture called the pre-v6 summary validator without the published
forecast list, frozen roster/attempt/snapshot identity or durable-copy list.
Run the planted summary identity cases in p2_test.py with the same BASE layout.
"""
import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: b_test.py BASE", file=sys.stderr)
        return 64
    base = Path(sys.argv[1]).resolve()
    p2 = Path(__file__).with_name("p2_test.py")
    if not p2.is_file():
        p2 = base / "stage" / "p2_test.py"
    proc = subprocess.run([sys.executable, "-B", str(p2), str(base)])
    print("B_UNIT", "OK" if proc.returncode == 0 else "FAILED")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
