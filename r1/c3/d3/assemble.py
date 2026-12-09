"""Assemble the G7 outcome table directly from G1 and G6 production output.

ENGINEERING code for task ``compute/20261127-23``.  It reads the per-campaign
``summary.json`` records G1 writes (the exact ``SUMMARY_KEYS`` shape) and the six-key
``g7_rows.jsonl`` records G6 writes, then calls G7's reviewed ``build_table``.  No fixture
summary or hand-supplied audit is accepted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Iterable

from r1.c3 import d3_analysis as D3
from r1.c3 import d3_outcome_table as table
from r1.c3.analysis_guard import refuse_sealed


class AssembleStop(RuntimeError):
    """The production records are incomplete or ambiguous; nothing is written."""


def load_summaries(chunk_dirs: Iterable[str | Path]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for chunk in map(Path, chunk_dirs):
        if not (chunk / "campaigns").is_dir():
            raise AssembleStop(f"{chunk}: no campaigns/ directory")
        for path in sorted((chunk / "campaigns").glob("*/summary.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            if payload.get("schema") != table.SUMMARY_SCHEMA:
                raise AssembleStop(f"{path}: not a {table.SUMMARY_SCHEMA} summary")
            out.append(payload)
    if not out:
        raise AssembleStop("no campaign summaries found")
    return out


def load_audits(audit_dirs: Iterable[str | Path]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for audit in map(Path, audit_dirs):
        path = audit / "g7_rows.jsonl"
        if not path.is_file():
            raise AssembleStop(f"{path}: no G6 g7_rows.jsonl")
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    if not out:
        raise AssembleStop("no audit rows found")
    return out


def check_stage_b_fallbacks(chunk_dirs: Iterable[str | Path], *, a6_entered: bool = False,
                            require_manager_usage: bool = False) -> dict:
    """Check cumulative fallback after each selected chunk and at final assembly.

    The caller supplies only attempts admitted by the operator's retry and
    completion records. A chunk's own seal establishes integrity after that
    selection. It cannot establish that a later receipt did not mark it lost.
    """
    from r1.c3.d3.summary import SummaryStop, manager_token_counts
    from r1.c3.d3_sidecar import SIDECAR_ARMS, fallback_stop

    sidecar_compute_seconds = []

    def accepted_events():
        seen = set()
        admitted = D3.ARMS_D3B_WITH_A6 if a6_entered else D3.ARMS_D3B
        for chunk in map(Path, chunk_dirs):
            chunk_record = chunk / "chunk.json"
            refuse_sealed(chunk_record)
            metadata_bytes = chunk_record.read_bytes()
            metadata = json.loads(metadata_bytes)
            if metadata.get("stage") not in ("b", "D.3b"):
                raise AssembleStop(f"{chunk}: expected a D.3b chunk")
            if metadata.get("status") != "complete":
                raise AssembleStop(f"{chunk}: D.3b needs a complete accepted attempt")
            arm = metadata.get("arm")
            node, repetition = metadata.get("node"), metadata.get("repetition")
            if arm not in admitted or node not in D3.NODES or type(repetition) is not int or repetition < 0:
                raise AssembleStop(f"{chunk}: unexpected D.3b arm")
            seal = chunk / "SHA256SUMS"
            refuse_sealed(seal)
            sums = {}
            for line in seal.read_text().splitlines():
                digest, name = line.split("  ", 1)
                name = name.removeprefix("./")
                if name in sums:
                    raise AssembleStop(f"{chunk}: repeated seal entry {name}")
                sums[name] = digest
            if hashlib.sha256(metadata_bytes).hexdigest() != sums.get(chunk_record.name):
                raise AssembleStop(f"{chunk_record}: SHA-256 differs from the accepted chunk seal")

            campaign_dirs = sorted((chunk / "campaigns").iterdir())
            if not campaign_dirs or [p.name for p in campaign_dirs] != sorted(metadata.get("instances") or ()):
                raise AssembleStop(f"{chunk}: sidecar campaign directories disagree with the chunk")
            for campaign in campaign_dirs:
                summary, events = campaign / "summary.json", campaign / "events.jsonl"
                paths = (summary, events) if require_manager_usage or arm in SIDECAR_ARMS else (summary,)
                sealed = {}
                for path in paths:
                    refuse_sealed(path)
                    if not path.resolve().is_relative_to(chunk.resolve()):
                        raise AssembleStop(f"{path}: artifact is outside the accepted chunk")
                    data = path.read_bytes()
                    if hashlib.sha256(data).hexdigest() != sums.get(path.relative_to(chunk).as_posix()):
                        raise AssembleStop(f"{path}: SHA-256 differs from the accepted chunk seal")
                    sealed[path] = data
                record = json.loads(sealed[summary])
                if (record.get("arm") != arm or record.get("node") != node or record.get("repetition") != repetition
                        or record.get("status") != "complete"
                        or campaign.name != f"{node}__s{record.get('instance_seed')}"):
                    raise AssembleStop(f"{summary}: expected a completed {arm} campaign")
                key = (arm, node, record["instance_seed"], repetition)
                if key in seen:
                    raise AssembleStop(f"{summary}: repeated logical D.3b campaign")
                seen.add(key)
                if not require_manager_usage and arm not in SIDECAR_ARMS:
                    continue
                stream = [json.loads(line) for line in sealed[events].splitlines() if line.strip()]
                if not stream or any(event.get("campaign_id") != campaign.name for event in stream):
                    raise AssembleStop(f"{events}: event stream is empty or belongs to another campaign")
                if require_manager_usage:
                    try:
                        usage = manager_token_counts(stream, record.get("llm_calls"))
                    except SummaryStop as exc:
                        raise AssembleStop(f"{summary}: {exc}") from exc
                    totals = tuple(record.get(key) for key in ("llm_tokens_prompt", "llm_tokens_completion"))
                    if any(type(total) is not int for total in totals) or usage != totals:
                        raise AssembleStop(f"{summary}: manager token totals disagree with the sealed call events")
                if arm in SIDECAR_ARMS:
                    if require_manager_usage:
                        for event in stream:
                            if event.get("event_type") != "control_decision":
                                continue
                            detail = (event.get("payload") or {}).get("detail") or {}
                            if "sidecar_compute_s" in detail:
                                seconds = detail["sidecar_compute_s"]
                                if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
                                    raise AssembleStop(f"{events}: invalid sidecar compute time")
                                sidecar_compute_seconds.append(seconds)
                    yield stream

    verdict = fallback_stop(accepted_events())
    if verdict["stop"]:
        raise AssembleStop(f"D.3b STOP: {verdict['fallbacks']}/{verdict['forecasts']} A5/A6 forecasts "
                           "used fallback (more than 1%)")
    if require_manager_usage:
        verdict["sidecar_reported_compute_seconds"] = math.fsum(sidecar_compute_seconds)
        verdict["sidecar_compute_measurements"] = len(sidecar_compute_seconds)
    return verdict


def build(stage: str, chunk_dirs: Iterable[str | Path], audit_dirs: Iterable[str | Path], *,
          predeclaration_path: str | Path = table.PREDECLARATION_PATH, d3b_note: str | Path | None = None,
          repetitions: int = D3.REPETITIONS,
          noise_summary_path: str | Path | None = None) -> dict[str, Any]:
    chunks = tuple(chunk_dirs)
    if stage == "D.3b":
        if d3b_note is None:
            raise AssembleStop("D.3b requires its signed authorization note")
        check_stage_b_fallbacks(chunks, a6_entered=D3.read_a6_declaration(d3b_note),
                               require_manager_usage=True)
    summaries = load_summaries(chunks)
    audits = load_audits(audit_dirs)
    return table.build_table(stage, summaries, audits, predeclaration_path=predeclaration_path,
                             d3b_note=d3b_note, repetitions=repetitions,
                             noise_summary_path=noise_summary_path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="D.3 G1/G6 -> G7 outcome table (ENGINEERING)")
    ap.add_argument("--stage", choices=list(D3.STAGES))
    ap.add_argument("--chunk", action="append", required=True)
    ap.add_argument("--audit", action="append")
    ap.add_argument("--predeclaration", default=table.PREDECLARATION_PATH)
    ap.add_argument("--d3b-note", default=None)
    ap.add_argument("--out")
    ap.add_argument("--check-fallbacks", action="store_true",
                    help="check the cumulative D.3b fallback share across admitted chunks")
    ap.add_argument("--check-manager-usage", action="store_true",
                    help="with --check-fallbacks, also reconcile sealed per-call usage and report sidecar time")
    args = ap.parse_args(argv)
    if args.check_manager_usage and not args.check_fallbacks:
        ap.error("--check-manager-usage is available with --check-fallbacks")
    if args.check_fallbacks:
        if args.stage or args.audit or args.out or not args.d3b_note:
            ap.error("--check-fallbacks takes admitted --chunk paths and a signed --d3b-note")
        try:
            a6 = D3.read_a6_declaration(args.d3b_note)
            result = check_stage_b_fallbacks(args.chunk, a6_entered=a6,
                                             require_manager_usage=args.check_manager_usage)
            print(json.dumps(result, sort_keys=True))
        except (AssembleStop, OSError, ValueError) as exc:
            ap.exit(2, f"STOP: {exc}\n")
        return 0
    if not (args.stage and args.audit and args.out):
        ap.error("table assembly needs --stage, --audit, and --out")
    try:
        result = build(args.stage, args.chunk, args.audit, predeclaration_path=args.predeclaration,
                       d3b_note=args.d3b_note)
    except AssembleStop as exc:
        ap.exit(2, f"STOP: {exc}\n")
    out = table.write_table(result, args.out)
    print(json.dumps({"out": str(out), "rows": len(result["rows"]), "stage": result["stage"]},
                     sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
