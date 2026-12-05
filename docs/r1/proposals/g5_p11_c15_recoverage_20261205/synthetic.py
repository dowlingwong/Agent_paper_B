"""Exercise the candidate G.5 consumers on generated fixtures in a private Git repository."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = Path(__file__).resolve().parent.parent / "g5_p11_c15_20261203"
sys.path[:0] = [str(ROOT), str(ROOT / "r1/tests"), str(ORIGINAL)]

import pytest
import yaml
import test_t1_g5_seal as W
import test_c3_release as P
from r1.c3 import analysis_guard, p3_split as P3, release as R, release_checks as RC
from roster import EXCLUDED, FOREST, PRIMARY, STUDENT, TITANIC, check_roster

A, S, J, SE = W.A, W.S, W.J, W.SE
K = 10
RAW_MAIN_NODE = "mlab_cifar10"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical_sha(raw):
    # Fixture pins follow the harness format independently of the assembly implementation under test.
    canonical = json.dumps(yaml.safe_load(raw), sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, default=str)
    return sha(canonical.encode("utf-8"))


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, sort_keys=True) + "\n")


def archive(path, members):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(path, "x") as tar:
        for name, raw in sorted(members.items()):
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            tar.addfile(info, io.BytesIO(raw))


def seal(path, fields):
    dump(path / SE.RECEIPT, {"schema": SE.RECEIPT_SCHEMA, "sealed_path": str(path),
                            "files": SE._files(path), **fields})


def make_node(spec, node, binding):
    entry = S.node_entry(spec, node)
    root = SE.sealed_run(spec) / node
    meta = root / "_node"
    prior_units, prior_groups = {}, set()
    for wave in (1, 2):
        ledgers = {J.campaign_dir_name(i): W.campaign_ledger(i["instance"], wave)
                   for i in J.wave_instances(spec, wave)}
        camp = root / f"campaigns-wave{wave}" / "attempt-1"
        archive(camp / "out.tar", {f"out/campaign/{n}/campaign_ledger.jsonl": ("\n".join(lines) + "\n").encode()
                                   for n, lines in ledgers.items()})
        campaign_sha = sha((camp / "out.tar").read_bytes())
        dump(camp / "job_record.json", {**binding, "stop": None, "out_tar_sha256": campaign_sha})
        seal(camp, binding)

        plan = J.audit_plan(spec, node, wave, ledgers, prior_units=prior_units, prior_groups=prior_groups, k=K)
        prior_units.update({u["unit"]: u for u in plan["units"]})
        prior_groups.update(f"{g['parent_state']}:{g['candidate_state']}" for g in plan["groups"])
        runs = [{"unit": u["unit"], "seed": s, "train_seed": s, "split_seed": s}
                for u in plan["units"] for s in plan["seeds"]]
        plan["chunk_runs"] = [runs]
        raw = json.dumps(plan, sort_keys=True).encode()
        plan_sha = sha(raw)
        archive(meta / f"wave{wave}_plan.tar", {"plan.json": raw})
        dump(meta / f"wave{wave}_plan_index.json", {**binding, "K": K, "chunks": 1,
             "campaign_out_tar_sha256": campaign_sha, "plan_json_sha256": plan_sha})

        chunk = J.audit_chunk_file(spec, entry, plan, 0, runs, interpreter="/synthetic/python",
                                   cgroup_parent="/synthetic/cgroup", deadline_epoch=1.0)
        states = {u["unit"]: u["code_state_sha256"] for u in chunk["units"]}
        rows = [dict(schema=J.ROW_SCHEMA, unit=r["unit"], seed=r["seed"], executed=True,
                     code_state_sha256=states[r["unit"]], isolation=W.ISOLATED,
                     outcome={"kind": "ok", "value": W.value(states[r["unit"]], r["seed"])}) for r in runs]
        attempt = root / f"audits-wave{wave}" / "chunk-0" / "attempt-1"
        archive(attempt / "out.tar", {"out/chunk.json": json.dumps(chunk).encode(),
                                     "out/audit/rows.jsonl": A._lines(rows)})
        dump(attempt / "job_record.json", {**binding, "stop": None, "K": K, "chunk": 0, "plan_sha256": plan_sha})
        seal(attempt, binding)
    seal(meta, binding)


def make_world(scratch, mock, include_forest, raw_node=None):
    # Verify the original production integrity module before redirecting Git authority to synthetic fixtures.
    require(RC._g5_published() is A, "candidate G.5 publication check")
    paper = P.Paper(scratch / "paper")
    mock.setattr(R, "REPO", paper.root)
    mock.setattr(analysis_guard, "REPO", paper.root)
    mock.setattr(RC, "__file__", str(paper.root / R.CHECKS_PATH))
    mock.setattr(RC, "_g5_published", lambda: A)
    mock.setattr(S, "REPO_ROOT", paper.root)
    mock.setattr(W.G, "REPO_ROOT", paper.root)
    P._amendment(paper)

    main_nodes = sorted(PRIMARY - {TITANIC})
    main_spec = copy.deepcopy(W.SPEC)
    main_spec["run_id"] = "c3_t1_labels_20990101"
    main_spec["worker"].update(runs_root=str(scratch / "runs"), sealed_root=str(scratch / "synthetic-seals"))
    main_spec["proposer"].update(run_dir=str(scratch / "proposer"),
                                 sealed_root=str(scratch / "synthetic-proposer-seals"))
    main_spec["noise_floor"]["seven"].update(W.g1b_copy(
        paper.root, "docs/r1/reports/synthetic/seven", W.G.SUMMARY_SCHEMA, "g1b-tasl-20261121-b", main_nodes))
    specs = {}
    harness = scratch / "harness"
    harness.mkdir()
    P._git(harness, "init", "-q")
    for name in sorted(PRIMARY | {FOREST} | (EXCLUDED - {S.AR})):
        suite = A.F.T1_NODE_INFO[name]["suite"]
        metric = (f"# Synthetic node\nschema: trackg_node/v1\nname: {name}\n"
                  f"suite: {suite}\nmetric_direction: maximize\n").encode()
        canonical, raw = canonical_sha(metric), sha(metric)
        require(canonical != raw, f"fixture canonical and raw digests coincide for {name}")
        spec_rel = f"synthetic/{name}.yaml"
        fixture_path = harness / spec_rel
        fixture_path.parent.mkdir(exist_ok=True)
        fixture_path.write_bytes(metric)
        if name in main_nodes:
            entry = S.node_entry(main_spec, name)
        else:
            entry = copy.deepcopy(S.node_entry(main_spec, "mlab_imdb"))
            entry.update(node=name, tails="gaussian")
            entry.pop(S.TAILS_NU, None)
            specs[name] = entry
        entry.update(spec_path=spec_rel, node_spec_sha256=raw if name == raw_node else canonical)

    P._git(harness, "add", "--", "synthetic")
    P._git(harness, "-c", "user.name=C15 Synthetic", "-c", "user.email=c15@example.invalid",
           "commit", "-q", "-m", "Bind generated node YAML")
    fixture_commit = P._git(harness, "rev-parse", "HEAD")
    for family in main_spec["harness_families"].values():
        family.update(harness_dir=str(harness), g5_commit=fixture_commit)
    spec_path = paper.root / A.SPEC_REL
    dump(spec_path, main_spec)
    main_sha = sha(spec_path.read_bytes())
    note_rel = f"{S.NOTE_DIR}/{main_spec['run_id']}.md"
    paper.write(note_rel, f"# SYNTHETIC\napproved: true\nspec_sha256: {main_sha}\n"
                          f"t1_table_readings: {S.table_readings_line(main_spec)}\n")
    note = paper.root / note_rel
    path_to_addendum = {}
    add_paths = {}
    summaries = {n: (main_spec["noise_floor"]["seven"]["copy"], main_spec["noise_floor"]["seven"]["sha256"])
                 for n in main_nodes}
    for i, (name, entry) in enumerate(specs.items(), 1):
        run = f"{main_spec['run_id']}_addendum_{i}"
        path = paper.root / f"sweep2/t1_tasl/synthetic_{name}.json"
        noise = W.g1b_copy(paper.root, f"docs/r1/reports/synthetic/{name}", W.G.SUMMARY_SCHEMA, run, [name])
        noise.update(schema=W.G.SUMMARY_SCHEMA, run_id=run)
        dump(path, {"schema": "C15_SYNTHETIC", "node": name, "run_id": run})
        added_note = f"{S.NOTE_DIR}/{run}.md"
        paper.write(added_note, f"# SYNTHETIC {name}\n")
        add = {**main_spec, "run_id": run, "nodes": [entry], "_addendum": {
            "role": P3.role_of(name), "base_spec_sha256": main_sha, "base_run_id": main_spec["run_id"],
            "base_note": note_rel, "spec_sha256": sha(path.read_bytes()), "note": added_note,
            "note_sha256": sha((paper.root / added_note).read_bytes()), "_K": K, "noise": noise}}
        path_to_addendum[path] = add
        add_paths[name] = path
        if name == TITANIC or (name == FOREST and include_forest):
            summaries[name] = (noise["copy"], noise["sha256"])
    # Only the addendum signed-deployment loader is substituted. The production
    # assembly resolves the files in the private Git ref and checks the join pins.
    load_spec = S.load_spec
    mock.setattr(S, "load_spec", lambda path, **kw: copy.deepcopy(path_to_addendum[Path(path)])
                 if Path(path) in path_to_addendum else load_spec(path, **kw))

    runs = [(main_spec, main_nodes, main_sha)]
    for name, path in add_paths.items():
        if name in summaries:
            runs.append((path_to_addendum[path], [name], sha(path.read_bytes())))
    for spec, names, digest in runs:
        binding = {"run_id": spec["run_id"], "spec_sha256": digest, **SE.addendum_binding(spec)}
        run = SE.sealed_run(spec) / "_run"
        dump(run / "_k_lock.json", {"K": K, "K_row": None})
        seal(run, binding)
        for name in names:
            make_node(spec, name, {**binding, "node": name})

    for path in R.G5_TAILS_CODE_PINS.values():
        target = paper.root / path
        if not target.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / path).read_bytes())
    implementation = paper.commit("Bind synthetic review and deployment inputs")
    fields = {"frozen": "true", "base_preregistration_sha256": paper.prereg_sha,
              "original_gate_input_builder_sha256": paper.builder_sha,
              **{key: sha((paper.root / path).read_bytes()) for key, path in R.G5_TAILS_CODE_PINS.items()},
              "signed_by": "synthetic", "frozen_utc": "2099-01-01T00:00:00Z"}
    amendment = "# Synthetic amendment\n\n```\n" + "".join(f"{key}: {val}\n" for key, val in fields.items()) + "```\n"
    amendment_sha = sha(amendment.encode())
    paper.write(R.G5_TAILS_AMENDMENT_PATH, amendment)
    tail_decision = (f"Use the reviewed G.5 tail-law amendment `{R.G5_TAILS_AMENDMENT_PATH}` "
                     f"sha256 `{amendment_sha}` with implementation commit `{implementation}`.")

    def publish(t1_summaries):
        cell = paper.row("T1", "traindev", split=P3.P3_SPLIT_V2_SHA256, g1b=t1_summaries,
                         tail_amendment=amendment_sha, commit=implementation)
        paper.plan([("R1-G5-S9", "Synthetic split-v2 rehearsal"),
                    (R.G5_TAILS_AMENDMENT_ROW, tail_decision), (R.ROWS[("T1", "traindev")], cell)])

    return spec_path, note, add_paths, summaries, publish


def run_raw_digest_control(scratch, node):
    scratch.mkdir(mode=0o700)
    with pytest.MonkeyPatch.context() as mock:
        spec, note, paths, summaries, publish = make_world(scratch, mock, False, raw_node=node)
        publish(summaries)
        table, evidence = scratch / "table", scratch / "evidence"

        def unexpected_seal(*args, **kwargs):
            raise AssertionError(f"raw-digest control reached a sealed-tree check for {node}")

        mock.setattr(A, "sealed_run_checks", unexpected_seal)
        mock.setattr(SE, "SealedTree", unexpected_seal)
        stop = f"STOP: {node}'s node spec at the G.5 commit is missing or differs from node_spec_sha256"
        with P.recording() as opened:
            with pytest.raises(S.Stop, match=f"^{re.escape(stop)}$"):
                A.assemble(spec, "traindev", table, evidence, note_path=note, addendum_paths=[paths[TITANIC]])
        seal_roots = [scratch / name for name in ("synthetic-seals", "synthetic-proposer-seals", "runs")]
        sealed_opens = [path for path in opened if any(Path(path).resolve().is_relative_to(root)
                                                       for root in seal_roots)]
        logs = list(scratch.rglob(SE.ACCESS_LOG))
        require(not sealed_opens and not logs and not table.exists() and not evidence.exists(),
                f"raw-digest control touched seals, access logs or assembly outputs for {node}")
        return {"node": node, "stop": stop, "sealed_opens": len(sealed_opens), "access_logs": len(logs),
                "assembly_outputs": 0}


def run_case(scratch, include_forest):
    scratch.mkdir(mode=0o700)
    with pytest.MonkeyPatch.context() as mock:
        spec, note, paths, summaries, publish = make_world(scratch, mock, include_forest)
        for denied in sorted(EXCLUDED):
            supplied = {**summaries, denied: summaries["mlab_imdb"]}
            publish(supplied)
            with pytest.raises(ValueError, match="release roster"):
                check_roster(R.release_row("T1", "traindev", writing=True)["g1b_summaries"], include_forest)
        publish(summaries)
        admitted = R.release_row("T1", "traindev", writing=True)["g1b_summaries"]
        check_roster(admitted, include_forest)
        chosen = [paths[n] for n in sorted(admitted.keys() & paths.keys())]
        table, evidence, out = (scratch / n for n in ("table", "evidence", "release"))
        for denied in sorted(EXCLUDED):
            if denied in paths:
                with pytest.raises(S.Stop, match="unauthorized G.5 addendum"):
                    A.assemble(spec, "traindev", table, evidence, note_path=note,
                               addendum_paths=[*chosen, paths[denied]])
        if not include_forest:
            with pytest.raises(S.Stop, match="unauthorized G.5 addendum"):
                A.assemble(spec, "traindev", table, evidence, note_path=note, addendum_paths=[*chosen, paths[FOREST]])
        with pytest.raises(R.ReleaseStop, match="R1-T1-LABELS-TEST-RELEASE.*absent"):
            A.assemble(spec, "test", table, evidence, note_path=note, addendum_paths=chosen)
        require(not table.exists() and not evidence.exists(), "negative control wrote assembly")
        A.assemble(spec, "traindev", table, evidence, note_path=note, addendum_paths=chosen)
        build = json.loads((table / "build.json").read_bytes())
        require(set(build["nodes"]) == PRIMARY, "synthetic primary roster")
        require(build["nodes"][TITANIC]["gate_suite"] == "MLGym", "Titanic MLGym route")
        for name, node in build["nodes"].items():
            if name in STUDENT:
                require((node["tails"], node["nu"], node["t_scale"]) == ("student_t", 5, "sd_matched"),
                        "Student-t build binding")
            else:
                require(not {"tails", "nu", "t_scale"} & node.keys(), "Gaussian build binding")
        sibling = table / "extra_tasks" / FOREST / "build.json"
        require(sibling.is_file() == include_forest, "Forest Cover conditional sibling")
        if include_forest:
            extra = json.loads(sibling.read_bytes())
            require(set(extra["nodes"]) == {FOREST} and extra["source"] == "g5_extra_task" and
                    extra["nodes"][FOREST]["gate_suite"] is None and "tails" not in extra["nodes"][FOREST],
                    "Forest Cover Gaussian descriptive route")
        with P.recording() as opened:
            with pytest.raises(R.ReleaseStop, match="R1-T1-LABELS-TEST-RELEASE.*absent"):
                R.release("test", source="g5", table_dir=table, audit_dir=evidence, out_root=out, integrity_args={})
        require(not any(Path(path).name in {"label_block.jsonl", "evaluation_block.jsonl", "out.tar"}
                        for path in opened), "test refusal opened a synthetic payload")
        require(not out.exists(), "test refusal wrote a release")
        receipt = R.release("traindev", source="g5", table_dir=table, audit_dir=evidence, out_root=out, integrity_args={})
        released = out / "g5/traindev"
        names = {p.name for p in released.iterdir()}
        require(names == {"RECEIPT.json", "label_block.traindev.jsonl"}, "unexpected release output")
        require(not any(evidence.rglob("evaluation_block*.jsonl")), "unexpected evaluation output")
        counts = receipt["counts"]
        require(counts["evaluation_rows"] == 0 and counts["label_rows"]["test"] > 0 and
                counts["released_label_rows"] == counts["label_rows"]["train"] + counts["label_rows"]["dev"] and
                receipt["integrity"]["pass"], "release counts or integrity")
        assignment = P3.assignment(P3.load_pinned(P3.SPLIT_FILES[2]))
        label_rows = [json.loads(line) for line in (released / "label_block.traindev.jsonl").read_text().splitlines()]
        require({r["node"] for r in label_rows} == PRIMARY and all(
            assignment[R._instance_of_pid(r["proposal_id"])]["split"] in {"train", "dev"}
            for r in label_rows), "released test or sibling row, or missing primary node")
        audited = [row for row in label_rows if row["label_kind"] == "audit"]
        require({row["node"] for row in audited} == PRIMARY, "missing synthetic audit-label cases")
        for row in audited:
            params = row["soft_parameters"]
            law = (params.get("tails"), params.get("nu"))
            require(law == (("student_t", 5) if row["node"] in STUDENT else (None, None)),
                    "released synthetic audit label has the wrong law")
        files = [table / "build.json", table / "proposals.jsonl", evidence / "evidence_completion.json",
                 evidence / "label_block.jsonl",
                 released / "RECEIPT.json", released / "label_block.traindev.jsonl"]
        if include_forest:
            files.extend([sibling, evidence / "extra_tasks" / FOREST / "evidence_completion.json"])
        return {"sibling": include_forest, "primary": sorted(PRIMARY), "counts": counts,
                "refused_nodes": sorted(EXCLUDED), "test_release_refused": True, "test_assembly_refused": True,
                "sha256": {str(p.relative_to(scratch)): sha(p.read_bytes()) for p in files}}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: synthetic.py EMPTY_SCRATCH")
    local_git_env = subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).splitlines()
    overrides = sorted(set(os.environ) & {*local_git_env, "GIT_TEMPLATE_DIR"})
    require(not overrides, f"remove Git-local environment overrides for fixture isolation: {overrides}")
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    scratch = Path(sys.argv[1]).resolve(strict=True)
    if any(scratch.iterdir()):
        raise SystemExit("fresh empty scratch directory required")
    controls = [run_raw_digest_control(scratch / name, node) for name, node in
                (("raw_main", RAW_MAIN_NODE), ("raw_addendum", TITANIC))]
    cases = [run_case(scratch / name, forest) for name, forest in (("primary", False), ("with_sibling", True))]
    print(json.dumps({"label": "C15_SYNTHETIC", "raw_digest_controls": controls, "cases": cases},
                     sort_keys=True, indent=2))
