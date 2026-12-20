"""Controller process that hard-kills itself after its N-th journal append (add. 128 crash proofs).

``python -B -m r1.tests.b4f_controller_crash_stub <root> <n_roster> <span> <crash_after>``: build the
roster, close ``span`` (finalize its starts, invalidate, campaign STOP, not-run records) and SIGKILL itself
right after the ``crash_after``-th append (0 = never). A restarted controller must yield every record once.
"""
from __future__ import annotations

import os
import signal
import sys
import time

from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_roster as R


def main(argv: list[str]) -> int:
    root, n, span, crash_after = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    count = {"n": 0}

    def hook(_event: str) -> None:
        count["n"] += 1
        if crash_after and count["n"] == crash_after:
            os.kill(os.getpid(), signal.SIGKILL)
            time.sleep(60)

    ctl = BC.Controller(root, R.build_roster(n=n), crash_hook=hook)
    ctl.close_span(span)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
