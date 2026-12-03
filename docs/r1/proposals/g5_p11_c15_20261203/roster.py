"""Check only the pinned published metadata projection, with a pre-open canary."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys

TITANIC = "mlgym_titanic"
FOREST = "gc7rc_forestcover"
EXCLUDED = {"autoresearch_fixedtokens", "mlgym_metamaze", "gc7rc_etth1"}
PRIMARY = {"mlab_cifar10", "mlab_imdb", "mlab_ogbn_arxiv", "mlgym_breakout_minatar",
           "mlgym_cifar10", "mlgym_fmnist", "mlgym_houseprice", TITANIC}
STUDENT = {"mlab_ogbn_arxiv", "mlgym_breakout_minatar"}
SPLITS = "r1/c3/splits/c3_p3_split_v{}.json"
MAIN_SPEC = "sweep2/t1_tasl/g5_tasl_spec.json"
MAIN_NOTE = "docs/r1/authorizations/c3_t1_labels_20261128.md"
MAIN_LEDGER = "docs/r1/reports/g5_t1_release_inputs_20261202/seals.json"
CHECKLIST = "docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md"
AMENDMENT = "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_SPLIT_V2_20261127.md"
ADDENDA = [TITANIC, "mlgym_metamaze", "gc7rc_etth1", FOREST]
PLAN = "docs/r1/PLAN.md"
CANARY = "protected-label-canary.jsonl"
FOREST_EXCLUSION = ("**G.5 addendum 4 `gc7rc_forestcover` is excluded from the T1 train/dev release "
                    "by its timing STOP**")
MAIN_RUN_SHA = "198330e5fab74d9c55331bec7c515de2fff02239c9dede71199d8947ed4715a4"
NODE8_SHA = "f76ca62730254325dd5d580b28ee9df83f007bc5df410407a1649893d4e2625e"


def check_roster(nodes, include_forest):
    expected = PRIMARY | ({FOREST} if include_forest else set())
    if set(nodes) != expected:
        raise ValueError(f"release roster mismatch: missing {sorted(expected - set(nodes))}, "
                         f"extra {sorted(set(nodes) - expected)}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def indexed(i, name):
    return (f"sweep2/t1_tasl/g5_tasl_addendum_{name}_20261128.json",
            f"docs/r1/authorizations/c3_t1_labels_20261128_addendum_{i}.md",
            f"docs/r1/reports/g5_addenda_run_final_20261203/run_final_addendum_{i}.json")


PINNED_FILES = {
    MAIN_SPEC, MAIN_NOTE, MAIN_LEDGER, CHECKLIST, AMENDMENT, SPLITS.format(1), SPLITS.format(2),
    *(path for i, name in enumerate(ADDENDA, 1) for path in indexed(i, name)),
}


def read_projection(root, pins):
    paths = {root / name: name for name in PINNED_FILES | {PLAN}}
    require(root.is_dir() and not root.is_symlink(), "metadata projection directory required")
    for path in paths.keys() | {root / CANARY}:
        require(path.is_file() and path.resolve() == path, "metadata projection requires regular paths")
    opened, denied = set(), []

    def guard(event, args):
        if event != "open":
            return
        raw_path, _, flags = args
        path = Path(os.fsdecode(raw_path)) if isinstance(raw_path, (str, bytes)) else None
        if path not in paths or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            denied.append(path)
            raise PermissionError("metadata open outside the read-only projection allowlist")
        opened.add(path)

    sys.addaudithook(guard)
    try:
        (root / CANARY).read_bytes()
    except PermissionError:
        pass
    require(denied == [root / CANARY] and not opened, "metadata canary did not refuse before open")
    values = {name: path.read_bytes() for path, name in sorted(paths.items())}
    require(opened == paths.keys() and denied == [root / CANARY], "metadata open trace mismatch")
    require({name: sha(values[name]) for name in PINNED_FILES} == pins, "metadata digest mismatch")
    return values, sorted(paths.values())


def author_cell(plan, row):
    # The operator and reviewer also check its unique author heading on the published commit.
    lines = [line for line in plan.decode().splitlines() if line.startswith(f"| {row} |")]
    require(len(lines) == 1, f"one published {row} row required")
    return lines[0]


def require_forest_exclusion(cell):
    require(cell.startswith(FOREST_EXCLUSION), "published affirmative Forest Cover release exclusion required")


def validate(values, disposition_row):
    plan = values[PLAN]
    auth = author_cell(plan, "R1-G5-P11-C15-REHEARSAL")
    disposition = author_cell(plan, disposition_row)
    require_forest_exclusion(disposition.split("|", 3)[2].strip())
    for row in ("R1-G5-NODE8-EXCLUDED", "R1-G5-METAMAZE-EXCLUDED", "R1-G5-TAILS",
                "R1-G5-TAILS-EXPANSION", "R1-G5-S9", "R1-G5-S13-DISPOSITION"):
        author_cell(plan, row)
    first, second = (json.loads(values[SPLITS.format(i)]) for i in (1, 2))
    originals = first["t1"]["nodes"]
    require(set(originals) == (PRIMARY - {TITANIC}) | {"autoresearch_fixedtokens"}, "original T1 split roster")
    require(first["t0"] == second["t0"] and all(second["t1"]["nodes"][n] == v for n, v in originals.items()),
            "split v2 reassigned an original T1 or T0 instance")
    parts = Counter({p: sum(len(second["t1"]["nodes"][n][p]) for n in PRIMARY) for p in ("train", "dev", "test")})
    require(parts == {"train": 32, "dev": 16, "test": 48}, "primary split-slot counts")

    main_spec = json.loads(values[MAIN_SPEC])
    main = json.loads(values[MAIN_LEDGER])["nodes"]
    require(set(main) == PRIMARY - {TITANIC}, "main seal roster mismatch")
    main_attempts = {}
    for name, record in sorted(main.items()):
        attempts = record["attempts"]
        require(attempts and all(a["K"] == 10 and a["sha256sum_rc"] == 0 and not a["sha256sum_fail"]
                                 for a in attempts), f"main attempt verification metadata for {name}")
        main_attempts[name] = {a["rel"]: a["seal_sha256"] for a in attempts}
        require(len(main_attempts[name]) == len(attempts), f"duplicate attempt path for {name}")
    require(sum(len(attempts) for attempts in main_attempts.values()) == 29, "main attempt ledger count")
    laws = {}
    for node in main_spec["nodes"]:
        name = node["node"]
        if name in main:
            laws[name] = (node["tails"], node.get("tails_nu"))
            require(not main[name]["errors"] and main[name]["node_receipt"]["ended"] == "wave 2 checked",
                    f"main seal metadata error for {name}")
    require(f"spec_sha256: {sha(values[MAIN_SPEC])}".encode() in values[MAIN_NOTE], "main note/spec mismatch")
    require(all(x.encode() in values[CHECKLIST] for x in (MAIN_RUN_SHA, NODE8_SHA)), "main run or node 8 pin")
    checklist = values[CHECKLIST].decode()
    require("STOP 3" in checklist and "STOP 9" in checklist and "G5-DIV A node STOP" in checklist,
            "published STOP metadata missing")
    receipts = {name: record["node_receipt"]["sha256"] for name, record in main.items()}
    receipts["autoresearch_fixedtokens"] = NODE8_SHA
    runs = {main_spec["run_id"]: MAIN_RUN_SHA}
    routing = {name: second["t1"]["membership"][name] for name in sorted(second["t1"]["nodes"])}
    for i, name in enumerate(ADDENDA, 1):
        spec, note, ledger = indexed(i, name)
        config, record = json.loads(values[spec]), json.loads(values[ledger])
        require(config["node"] == record["node"] == name and config["run_id"] == record["run_id"] and
                record["spec_sha256"] == sha(values[spec]) and record["addendum_note_sha256"] == sha(values[note]),
                f"spec/note/seal metadata mismatch for {name}")
        require(not record["run_seal_partial_exists"] and not record["remote"]["claims_count"] and
                not record["run_receipt"]["remote_final"] and all(j["K"] == 10 for j in record["jobs"]),
                f"incomplete run receipt for {name}")
        require(record["node_receipt"]["ended"].startswith("STOP on record:") == (i in {2, 4}),
                f"timing STOP metadata mismatch for {name}")
        role, suite, supply = (("g5_addendum_mlgym", "MLGym", "arms_and_gate_after_g5_addendum") if i <= 2 else
                               ("g5_addendum_extra_task", None, "never"))
        require(routing[name] == {"role": role, "suite": suite, "supply": supply} and config["supply"] == role,
                f"split v2 role mismatch for {name}")
        receipts[name] = record["node_receipt"]["sha256"]
        runs[config["run_id"]] = record["run_receipt"]["sha256"]
        laws[name] = (config["tail"]["tails"], config["tail"].get("tails_nu"))
    check_roster(set(main) | {TITANIC}, include_forest=False)
    require(all(laws[n] == (("student_t", 5) if n in STUDENT else ("gaussian", None)) for n in PRIMARY | {FOREST}),
            "declared tail law mismatch")
    return {"label": "C15_LABEL_FREE", "primary": sorted(PRIMARY), "descriptive": [],
            "excluded": sorted(EXCLUDED | {FOREST}), "split_slots": dict(parts),
            "original_main_assignments_preserved": len(originals) * 12,
            "laws": {n: laws[n] for n in sorted(PRIMARY)},
            "node_receipt_sha256": receipts, "run_receipt_sha256": runs, "main_attempt_receipt_sha256": main_attempts,
            "routing": routing, "disclosures": ["R1-G5-S13-DISPOSITION", "R1-G5-NODE8-EXCLUDED"],
            "authority_row_sha256": sha(auth.encode()), "forest_disposition_row_sha256": sha(disposition.encode()),
            "metadata_file_sha256": {n: sha(raw) for n, raw in values.items()}}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: roster.py METADATA_DIR FOREST_DISPOSITION_ROW")
    root = Path(sys.argv[1]).absolute()
    sums = Path(__file__).with_name("METADATA_SHA256SUMS").read_text().splitlines()
    pins = dict((name, digest) for digest, name in (line.split() for line in sums))
    require(set(pins) == PINNED_FILES and len(pins) == len(sums), "pin manifest does not equal the allowlist")
    values, opens = read_projection(root, pins)
    report = validate(values, sys.argv[2])
    print(json.dumps({**report, "opened": opens, "protected_canary_denied_before_open": True},
                     sort_keys=True, indent=2))
