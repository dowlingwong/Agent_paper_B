import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import r1.c3.a4_run as A
import r1.c3.a4_freeze as F

CODE = "faaf7cc4da6b86451a91990bc2e87c572451a408"
REVIEW = "e5d177409973b461ca84f4221a16480213fb0cf9"
fix = Path.cwd()
main = (fix.parent / ".rr-221-main").resolve()
code = (fix.parent / ".wt-221-code").resolve()

print("A._execution_root() =", A._execution_root())

def show(label, fn):
    try:
        fn()
        print(f"{label}: PASS")
    except Exception as exc:  # noqa: BLE001 - evidence harness
        print(f"{label}: {type(exc).__name__}: {exc}")

show("authority verify at main, no head", lambda: F.verify_code_review_commits(main, CODE, REVIEW))
show("two-root execution=code checkout", lambda: A._verify_code_commits(main, CODE, REVIEW, execution_root=code))
show("two-root execution=fix checkout (must STOP)", lambda: A._verify_code_commits(main, CODE, REVIEW, execution_root=fix))
print("authority HEAD =", A.subprocess.check_output(["git", "-C", str(main), "rev-parse", "HEAD"]).decode().strip())
print("code HEAD      =", A.subprocess.check_output(["git", "-C", str(code), "rev-parse", "HEAD"]).decode().strip())
print("fix HEAD       =", A.subprocess.check_output(["git", "-C", str(fix), "rev-parse", "HEAD"]).decode().strip())
