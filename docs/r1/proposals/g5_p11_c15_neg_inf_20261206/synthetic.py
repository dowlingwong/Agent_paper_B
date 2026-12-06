"""Rehearse the signed readings overlay on private, generated G.5 seals."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

PRIOR = Path(__file__).resolve().parent.parent / "g5_p11_c15_recoverage_20261205" / "synthetic.py"
prior_spec = importlib.util.spec_from_file_location("c15_previous", PRIOR)
prior = importlib.util.module_from_spec(prior_spec)
prior_spec.loader.exec_module(prior)
A, W, R = prior.A, prior.W, prior.R
from r1.c3 import dataset


def reject_constant(token):
    raise ValueError(f"non-JSON proposal token {token}")


def run_readings(scratch, *, signed):
    scratch.mkdir(mode=0o700)
    with prior.pytest.MonkeyPatch.context() as patch:
        ledger = W.campaign_ledger
        patch.setattr(W, "campaign_ledger", lambda inst, wave: ledger(inst, wave, divergent=(10,)))
        spec, note, paths, summaries, publish = prior.make_world(scratch, patch, include_forest=True)
        publish(summaries)
        chosen = [paths[n] for n in sorted(summaries.keys() & paths.keys())]
        table, evidence, out = (scratch / n for n in ("table", "evidence", "release"))
        if not signed:
            with prior.P.recording() as opened:
                with prior.pytest.raises(A.Stop, match="signed refuse reading"):
                    A.assemble(spec, "traindev", table, evidence, note_path=note, addendum_paths=chosen)
            archive_opens = [Path(name).resolve() for name in opened if Path(name).suffix == ".tar"]
            prior.require(archive_opens and all(path.is_relative_to(scratch / "synthetic-seals")
                                                for path in archive_opens),
                          "refuse control must read archives only inside the generated seal root")
            prior.require(not table.exists() and not evidence.exists() and not out.exists(),
                          "refuse control produced output")
            return {"verdict": "STOP", "outputs": 0, "generated_archive_opens": len(archive_opens)}

        repo = A.S.REPO_ROOT
        raw = (f"# T1 G.5 campaign-divergent reading amendment\n\n```\n"
               f"approved: true\nsigned_by: author\nrun_id: {json.loads(spec.read_bytes())['run_id']}\n"
               f"spec_sha256: {prior.sha(spec.read_bytes())}\nnote_sha256: {prior.sha(note.read_bytes())}\n"
               f"campaign_divergent_delta_hat: neg_inf\n{A.READINGS_WIRE_LINE}\n```\n").encode()
        digest = hashlib.sha256(raw).hexdigest()
        (repo / A.READINGS_AMENDMENT).write_bytes(raw)
        with (repo / "docs/r1/PLAN.md").open("a") as plan:
            plan.write(f"| {A.READINGS_ROW} | {A.READINGS_CELL}`{digest}`.{A.READINGS_CELL_END} |\n")
        prior.P._git(repo, "add", "docs/r1")
        prior.P._git(repo, "-c", "user.name=C15 Synthetic", "-c", "user.email=c15@example.invalid",
                     "commit", "-q", "-m", "Bind synthetic readings amendment")
        prior.P._git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")

        A.assemble(spec, "traindev", table, evidence, note_path=note, addendum_paths=chosen)
        checked = {}
        for node in ("primary", prior.FOREST):
            td = table if node == "primary" else table / "extra_tasks" / node
            ed = evidence if node == "primary" else evidence / "extra_tasks" / node
            build = json.loads((td / "build.json").read_bytes())
            proposals = td / "proposals.jsonl"
            rows = [json.loads(line, parse_constant=reject_constant) for line in proposals.read_bytes().splitlines()]
            divergents = {r["proposal_id"] for r in rows if r["decision"] == "discarded_divergent"}
            labels = {row["proposal_id"]: row for line in (ed / "label_block.jsonl").read_bytes().splitlines()
                      if (row := json.loads(line, parse_constant=reject_constant))}
            expected = prior.PRIMARY if node == "primary" else {prior.FOREST}
            prior.require({r["node"] for r in rows if r["proposal_id"] in divergents} == expected,
                          f"{node}: wrong roster of divergent proposals")
            prior.require(all(r["delta_hat"] == "-Infinity" and labels[r["proposal_id"]]["label_kind"] == "audit"
                              for r in rows if r["proposal_id"] in divergents),
                          f"{node}: divergent row lost its sentinel or audit label")
            prior.require(all(r["delta_hat"] == float("-inf")
                              for r in dataset.load_table(td) if r["proposal_id"] in divergents),
                          f"{node}: decision reader did not decode negative infinity")
            prior.require(build["readings"]["amendment"]["sha256"] == digest, f"{node}: amendment provenance")
            checked[node] = {"divergent": len(divergents), "table_sha256": prior.sha(proposals.read_bytes())}
        with prior.pytest.raises(R.ReleaseStop, match="R1-T1-LABELS-TEST-RELEASE.*absent"):
            R.release("test", source="g5", table_dir=table, audit_dir=evidence, out_root=out, integrity_args={})
        receipt = R.release("traindev", source="g5", table_dir=table, audit_dir=evidence, out_root=out, integrity_args={})
        released = out / "g5/traindev"
        labels = [json.loads(line) for line in (released / "label_block.traindev.jsonl").read_bytes().splitlines()]
        prior.require({r["node"] for r in labels if r["proposal_id"].endswith(":t010")} == prior.PRIMARY,
                      "train/dev release lost divergent labels or admitted the descriptive sibling")
        prior.require(receipt["integrity"]["pass"] and receipt["counts"]["evaluation_rows"] == 0,
                      "train/dev release integrity or stage")
        return {"verdict": "PASS", "amendment_sha256": digest, "checked": checked,
                "receipt_sha256": prior.sha((released / "RECEIPT.json").read_bytes())}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: synthetic.py EMPTY_SCRATCH")
    local_git_env = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).splitlines()
    overrides = sorted(set(os.environ) & {*local_git_env, "GIT_TEMPLATE_DIR"})
    prior.require(not overrides, f"remove Git-local environment overrides for fixture isolation: {overrides}")
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    scratch = Path(sys.argv[1]).resolve(strict=True)
    prior.require(not any(scratch.iterdir()), "fresh empty scratch directory required")
    result = {
        "label": "C15_SYNTHETIC",
        "raw_digest_controls": [prior.run_raw_digest_control(scratch / name, node) for name, node in
                                (("raw_main", prior.RAW_MAIN_NODE), ("raw_addendum", prior.TITANIC))],
        "prior_cases": [prior.run_case(scratch / name, forest)
                        for name, forest in (("primary", False), ("with_sibling", True))],
        "refuse_control": run_readings(scratch / "refuse", signed=False),
        "neg_inf": run_readings(scratch / "neg_inf", signed=True),
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
