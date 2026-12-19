#!/usr/bin/env python3
"""compute/20261219-69 addendum 4: recompute and confirm digests in the -67
addendum 1 and -69 addendum 3 reports against published files and origin/main
source pins.  Reads bytes only; performs no scientific computation."""
from __future__ import annotations
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path("/Users/wongdowling/Documents/agent_paper_B-workers/compute")
STATE = Path(os.environ["PAPERB_COMPUTE_STATE"])
VERIFY = STATE / "work-rbc-69-add4-verify"
MAIN = "66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91"
COMMIT_COMPUTE = "4be2b285d8bdebba630ef3f05ad1eabc82ecb00a"

REPORTS = {
    "reports/20261219-69-addendum-3-signal-reliability-design": {
        "local": VERIFY / "reports_20261219-69-addendum-3-signal-reliability-design",
        "md": VERIFY / "20261219-69-addendum-3-signal-reliability-design.md",
    },
    "reports/20261219-67-addendum-1-science-revise": {
        "local": VERIFY / "reports_20261219-67-addendum-1-science-revise",
        "md": VERIFY / "20261219-67-addendum-1-science-revise.md",
    },
}

SOURCES = [
    "docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md",
    "docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md",
    "paperC/docs/oracle_v3_manifest.json",
    "paperC/docs/reports/oracle_v3/lock/fits.jsonl",
    "paperC/docs/reports/oracle_v3/lock/lock.json",
    "paperC/docs/reports/oracle_v3/lock/predictions.jsonl",
    "paperC/docs/reports/oracle_v3/score/test.json",
    "paperC/docs/reports/oracle_v3/score/verdict.json",
    "paperC/src/paperc/esyn/cue_rule.py",
    "paperC/src/paperc/esyn/cue_summary.py",
    "paperC/src/paperc/esyn/cue_worlds.py",
    "paperC/src/paperc/esyn/oracle_exact.py",
    "paperC/src/paperc/esyn/oracle_prices.py",
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git_show(rev: str, path: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(REPO), "show", f"{rev}:{path}"])


def main() -> None:
    source_hashes = {}
    source_actual = {}
    for path in SOURCES:
        b = git_show(MAIN, path)
        h = sha(b)
        source_hashes[h] = path
        source_actual[path] = h

    out = {
        "task": "compute/20261219-69 addendum 4",
        "source_main": MAIN,
        "published_report_commit": COMMIT_COMPUTE,
        "source_files_verified_at_main": source_actual,
        "report_dirs": {},
        "hashes_file_verification": {},
        "pins_file_verification": {},
        "report_text_digests": {},
        "erratum": {},
    }

    published_hashes = {}
    for rdir, info in REPORTS.items():
        local = info["local"]
        files = {}
        for fn in sorted(os.listdir(local)):
            h = sha((local / fn).read_bytes())
            files[fn] = h
            published_hashes[h] = f"{rdir}/{fn}"
        sums = {}
        for line in (local / "SHA256SUMS").read_text().splitlines():
            if not line.strip():
                continue
            claimed, fn = line.split(None, 1)
            fn = fn.strip()
            actual = sha((local / fn).read_bytes())
            sums[fn] = {
                "claimed": claimed,
                "actual": actual,
                "match": claimed == actual,
            }
        out["report_dirs"][rdir] = {
            "files": files,
            "SHA256SUMS_match_all": all(v["match"] for v in sums.values()),
            "SHA256SUMS": sums,
        }

        # verify hashes_*.txt entries present in this directory
        for hf in ("hashes_69_add3.txt", "hashes_67_add1.txt", "pins_hashes_add1.txt"):
            p = local / hf
            if not p.exists():
                continue
            rec = []
            for line in p.read_text().splitlines():
                if not line.strip():
                    continue
                claimed, path = line.split(None, 1)
                path = path.strip()
                if hf == "pins_hashes_add1.txt":
                    rel = path.split("/pins/", 1)[1]
                    actual = source_actual[rel]
                    rec.append({"path": rel, "claimed": claimed,
                                "actual": actual, "match": claimed == actual})
                else:
                    fn = os.path.basename(path)
                    if fn in files:
                        actual = files[fn]
                        kind = "report_file"
                    else:
                        matches = [p for p in source_actual if os.path.basename(p) == fn]
                        if len(matches) != 1:
                            raise RuntimeError(f"ambiguous source basename {fn}: {matches}")
                        actual = source_actual[matches[0]]
                        kind = f"main_source:{matches[0]}"
                    rec.append({"path": fn, "kind": kind, "claimed": claimed,
                                "actual": actual, "match": claimed == actual})
            key = f"{rdir}/{hf}"
            if hf == "pins_hashes_add1.txt":
                out["pins_file_verification"][key] = rec
            else:
                out["hashes_file_verification"][key] = rec

    for rdir, info in REPORTS.items():
        txt = info["md"].read_text()
        tokens = sorted(set(re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", txt)))
        classified = {}
        unknown = []
        for t in tokens:
            if t in published_hashes:
                where = published_hashes[t]
                status = "match_report_file"
            elif t in source_hashes:
                where = source_hashes[t]
                status = "match_main_source_pin"
            elif t == MAIN:
                where = "origin/main commit"
                status = "match_commit"
            else:
                where = None
                status = "unknown"
                unknown.append(t)
            classified[t] = {"status": status, "where": where}
        truncated = sorted(set(re.findall(r"(?<![0-9a-f])[0-9a-f]{6,}(?:…|\?|\.\.\.)", txt)))
        trunc_checks = {}
        for tok in truncated:
            prefix = re.match(r"[0-9a-f]+", tok).group(0)
            matches = [h for h in list(published_hashes) + list(source_hashes) + [MAIN]
                       if h.startswith(prefix)]
            trunc_checks[tok] = {"prefix": prefix, "matches": matches}
        out["report_text_digests"][rdir] = {
            "full_64hex_count": len(tokens),
            "unknown": unknown,
            "tokens": classified,
            "truncated_tokens": trunc_checks,
        }

    wrong = "e60b7d468b1b5a3d04f1b2418f8f0c2dfb6a7a3fe34a4b9c2a0a9d2d4a8a5f0c"
    correct = "e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144"
    stale = []
    for key, recs in out["hashes_file_verification"].items():
        for r in recs:
            if not r["match"]:
                stale.append({
                    "hashes_file": key,
                    "path": r["path"],
                    "claimed": r["claimed"],
                    "actual_published_file": r["actual"],
                    "kind": r["kind"],
                })
    out["erratum"] = {
        "file": "design_69_add3.py",
        "wrong_digest_in_69_report_prose": wrong,
        "correct_sha256_of_file_and_SHA256SUMS": correct,
        "wrong_digest_matches_any_file": wrong in published_hashes or wrong in source_hashes,
        "correct_digest_matches_file": published_hashes.get(correct)
        == "reports/20261219-69-addendum-3-signal-reliability-design/design_69_add3.py",
        "additional_stale_digests_in_hashes_files": stale,
        "all_report_md_64hex_digests_except_known_prose_erratum_confirmed": all(
            (not v["unknown"]) or (v["unknown"] == [wrong])
            for v in out["report_text_digests"].values()),
    }
    (Path(os.environ["PAPERB_COMPUTE_STATE"]) / "work-rbc-69-add4" / "digest_verification.json").write_text(
        json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({
        "erratum": out["erratum"],
        "unknown": {k: v["unknown"] for k, v in out["report_text_digests"].items()},
        "SHA256SUMS_all": {k: v["SHA256SUMS_match_all"] for k, v in out["report_dirs"].items()},
        "hashes_files_all_match": all(
            all(r["match"] for r in rec)
            for rec in list(out["hashes_file_verification"].values())
            + list(out["pins_file_verification"].values())),
    }, indent=1))


if __name__ == "__main__":
    main()
