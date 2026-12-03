"""Read-only T1 release-input collector for G.5 addendum 4 ``gc7rc_forestcover``.

Usage (run on the host that holds each part):

    python3 collect_seals.py node     # TASL-2: sealed node and its one campaign attempt
    python3 collect_seals.py server   # TASL-7: sealed proposer and its registered span

It reads only sealed metadata (receipts, job record, diagnostics, SHA256SUMS) and
hashes payload files in place. It never extracts ``out.tar`` or ``server.tar`` and
never reads a label value.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

NODE = "gc7rc_forestcover"
RUN_ID = "c3_t1_labels_20261128_addendum_4"
NODE_ROOT = Path("/home/dowling/r1_tracks/t1_tasl/sealed_g5") / RUN_ID
SERVER_ROOT = Path("/home/dowling/r1_tracks/t1_tasl/sealed_g5_proposer") / RUN_ID
RUN_ROOT = Path("/home/dowling/r1_tracks/t1_tasl/runs") / RUN_ID
PROPOSER_ROOT = Path("/home/dowling/r1_tracks/t1_tasl/proposer_g5") / RUN_ID


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_json(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else {}


def verify(d):
    sums = Path(d) / "SHA256SUMS"
    if not sums.exists():
        return {"sha256sum_rc": None, "failures": ["SHA256SUMS missing"]}
    r = subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=d, capture_output=True, text=True)
    failures = [l for l in (r.stdout + r.stderr).splitlines()
                if "OK" not in l and "成功" not in l]
    return {"sha256sum_rc": r.returncode, "failures": failures[:5]}


def collect_node():
    nd = NODE_ROOT / NODE
    rec = {"part": "node", "host": "TASL-2", "run_id": RUN_ID, "node": NODE,
           "sealed_root": str(nd), "node_receipt": None, "attempts": [], "attempt_order": [],
           "wave_checks": {}, "errors": []}
    rp = nd / "_node" / "SEAL_RECEIPT.json"
    node_receipt = read_json(rp)
    if rp.exists():
        rec["node_receipt"] = {
            "sha256": sha(rp), "sealed_utc": node_receipt.get("sealed_utc"),
            "ended": node_receipt.get("ended"), "kind": node_receipt.get("kind"),
            "run_id": node_receipt.get("run_id"),
            "addendum_note_sha256": node_receipt.get("addendum_note_sha256"),
            "spec_sha256": node_receipt.get("spec_sha256"),
            "seal_mode": node_receipt.get("seal_mode"),
            "attempts": node_receipt.get("attempts"),
            "copied": node_receipt.get("copied"), "files": node_receipt.get("files"),
        }
    else:
        rec["errors"].append("missing node receipt")

    receipt_attempts = [Path(p) for p in (node_receipt.get("attempts") or [])]
    candidates = [p for p in nd.rglob("SEAL_RECEIPT.json") if "_node" not in p.parts]
    candidates.sort()
    by_rel = {str(c.parent.relative_to(nd)): c for c in candidates}

    def receipt_rel(p):
        parts = Path(p).parts
        return str(Path(*parts[parts.index(NODE) + 1:]))

    ordered = []
    for a in receipt_attempts:
        rel = receipt_rel(a)
        if rel in by_rel:
            ordered.append(by_rel[rel])
        else:
            rec["errors"].append("node receipt attempt has no seal receipt: " + rel)
    seen = set(ordered)
    ordered += [c for c in candidates if c not in seen]
    rec["attempt_order"] = [str(p.parent.relative_to(nd)) for p in ordered]

    for rp2 in ordered:
        d = read_json(rp2)
        j = read_json(rp2.parent / "job_record.json")
        g = read_json(rp2.parent / "diagnostics.json")
        att = {
            "rel": str(rp2.parent.relative_to(nd)),
            "seal_sha256": sha(rp2), "sealed_utc": d.get("sealed_utc"),
            "job": j.get("job", d.get("job")), "chunk": j.get("chunk", d.get("chunk")),
            "attempt": j.get("attempt", d.get("attempt")), "wave": j.get("wave"),
            "engine_rc": j.get("engine_rc"), "stop": j.get("stop"),
            "stop_class": j.get("stop_class"), "finished_utc": j.get("finished_utc"),
            "gpu_seconds": j.get("gpu_seconds"), "K": j.get("K"), "K_diag": g.get("K"),
            "out_tar_sha256": j.get("out_tar_sha256"),
            "addendum_note_sha256": j.get("addendum_note_sha256"),
            "spec_sha256": j.get("spec_sha256"), "run_id": j.get("run_id"),
            "worker_host": j.get("worker_host"), "lease": j.get("lease"),
            "cpu_leases": j.get("cpu_leases"), "affinity": j.get("affinity"),
            "diag_stop": g.get("stop"), "diag_stop_class": g.get("stop_class"),
            "diag_checks": g.get("checks"), "diag_counts": g.get("counts"),
            "diag_ledgers": g.get("ledgers"), "files": d.get("files"),
            "job_record_sha256": d.get("job_record_sha256"),
        }
        # Cross-check every file the seal receipt records, including node.log, which
        # the attempt's SHA256SUMS does not list.
        att["receipt_file_mismatch"] = []
        for name, want in (d.get("files") or {}).items():
            p = rp2.parent / name
            if not p.exists():
                att["receipt_file_mismatch"].append(name + ": missing")
            elif sha(p) != want:
                att["receipt_file_mismatch"].append(name + ": hash differs from receipt")
        att.update(verify(rp2.parent))
        rec["attempts"].append(att)

    for wc in sorted((nd / "_node").glob("wave_checks_wave*.json")):
        d = read_json(wc)
        rec["wave_checks"][wc.name] = {"sha256": sha(wc), "stops": d.get("stops"),
                                       "warnings": d.get("warnings")}
    rec["has_audits_or_wave_checks"] = bool(rec["wave_checks"])

    # The client writes the registered proposer span on TASL-2 (the node host).
    span_p = RUN_ROOT / "_server_spans" / "server-1.json"
    span = read_json(span_p)
    if span_p.exists():
        rec["server_span"] = {
            "sha256": sha(span_p), "sealed_utc": span.get("sealed_utc"),
            "started_utc": span.get("started_utc"), "stopped_utc": span.get("stopped_utc"),
            "span_seconds": span.get("span_seconds"), "closed": span.get("closed"),
            "pid": span.get("pid"), "server_end_sha256": span.get("server_end_sha256"),
            "server_record_sha256": span.get("server_record_sha256"),
            "server_log_sha256": span.get("server_log_sha256"),
            "files": span.get("files"), "addendum_note_sha256": span.get("addendum_note_sha256"),
            "spec_sha256": span.get("spec_sha256"),
        }
    else:
        rec["server_span"] = None
        rec["errors"].append("missing registered server span")
    return rec


def collect_server():
    src = PROPOSER_ROOT / "server-1"
    sealed = SERVER_ROOT / "server-1"
    rec = {"part": "server", "host": "TASL-7", "run_id": RUN_ID, "server": "server-1",
           "sealed_root": str(sealed), "receipt": None, "span": None,
           "server_end": None, "reclear": None, "errors": []}
    rp = sealed / "SEAL_RECEIPT.json"
    receipt = read_json(rp)
    if rp.exists():
        rec["receipt"] = {
            "sha256": sha(rp), "sealed_utc": receipt.get("sealed_utc"),
            "kind": receipt.get("kind"), "pid": receipt.get("pid"),
            "started_utc": receipt.get("started_utc"), "stopped_utc": receipt.get("stopped_utc"),
            "span_seconds": receipt.get("span_seconds"), "closed": receipt.get("closed"),
            "server_end_sha256": receipt.get("server_end_sha256"),
            "server_record_sha256": receipt.get("server_record_sha256"),
            "server_log_sha256": receipt.get("server_log_sha256"),
            "addendum_note_sha256": receipt.get("addendum_note_sha256"),
            "spec_sha256": receipt.get("spec_sha256"), "files": receipt.get("files"),
            "seal_mode": receipt.get("seal_mode"),
        }
        tar = sealed / "server.tar"
        rec["receipt"]["server_tar_sha256"] = sha(tar) if tar.exists() else None
        rec["receipt"]["server_tar_matches_receipt"] = (
            rec["receipt"]["server_tar_sha256"] == (receipt.get("files") or {}).get("server.tar"))

        # Re-derive the clear server record's hash instead of trusting the receipt field.
        rec_src = src / "server_record.json"
        if rec_src.exists():
            live = sha(rec_src)
            rec["server_record"] = {
                "sha256": live,
                "matches_receipt": live == receipt.get("server_record_sha256"),
                "matches_server_end": live == read_json(src / "server_end.json").get("server_record_sha256"),
            }
        else:
            rec["server_record"] = None
            rec["errors"].append("clear server_record.json absent")
    else:
        rec["errors"].append("missing server seal receipt")

    end_p = src / "server_end.json"
    end = read_json(end_p)
    if end_p.exists():
        rec["server_end"] = {
            "sha256": sha(end_p), "stopped_utc": end.get("stopped_utc"),
            "server_rc": end.get("server_rc"), "stop_signal": end.get("stop_signal"),
            "closed": end.get("closed"), "closed_by": end.get("closed_by"),
            "server_record_sha256": end.get("server_record_sha256"),
            "server_log_sha256": end.get("server_log_sha256"),
        }
    else:
        # The seal unlinks llama-server.log but leaves server_end.json in the clear
        # proposer directory; its absence is recorded, not inferred.
        rec["errors"].append("clear server_end.json absent")

    rec["reclear"] = {
        "llama_server_log_present": (src / "llama-server.log").exists(),
        "server_tar_extracted": False,
    }
    return rec


def merge(node_part, server_part):
    """Cross-check the TASL-2 span and the TASL-7 server receipt without opening a payload."""
    checks = []
    span = node_part.get("server_span") or {}
    receipt = server_part.get("receipt") or {}
    end = server_part.get("server_end") or {}
    if not span:
        checks.append("no registered span in the node part")
    for k in ("started_utc", "stopped_utc", "span_seconds", "closed",
              "server_end_sha256", "server_record_sha256", "server_log_sha256"):
        if span.get(k) != receipt.get(k):
            checks.append("span/receipt differ on " + k)
    if receipt and end and receipt.get("server_end_sha256") != end.get("sha256"):
        checks.append("receipt server_end_sha256 does not hash the clear server_end.json")
    if not receipt.get("server_tar_matches_receipt"):
        checks.append("sealed server.tar does not match the receipt")
    sr = server_part.get("server_record") or {}
    if not sr:
        checks.append("clear server_record.json was not re-hashed")
    elif not sr.get("matches_receipt") or not sr.get("matches_server_end"):
        checks.append("clear server_record.json does not hash to the receipt/server_end value")
    return {
        "run_id": node_part.get("run_id"),
        "node": node_part.get("node"),
        "part_node": node_part,
        "part_server": server_part,
        "consistency_failures": checks,
    }


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in ("node", "server"):
        out = collect_node() if sys.argv[1] == "node" else collect_server()
    elif len(sys.argv) == 4 and sys.argv[1] == "merge":
        out = merge(read_json(sys.argv[2]), read_json(sys.argv[3]))
    else:
        raise SystemExit("usage: collect_seals.py node|server | merge NODE.json SERVER.json")
    print(json.dumps(out, indent=1, sort_keys=True))
