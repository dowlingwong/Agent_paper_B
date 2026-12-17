#!/usr/bin/python3
"""Durable-copy record lists and receipts for the §4A local run root (tier 2, no launch).

Each pair list holds only the immutable records of its own campaign.  Shared
runtime records (start-checks, lease-records, service-records and all pair
checks) go into a separate shared list renewed at each copy and are not part of
a pair's gate.  The final list holds every record.  Every list must equal an
inventory made from the source; empty or short lists are refused.  The inventory
digest and count are carried in the receipt and checked on both sides.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, sys, time
from pathlib import Path

SCHEMA_RECEIPT = "paperb_a4_durable_copy_receipt/v1"
SCHEMA_LIST = "paperb_a4_durable_copy_list/v1"
INVENTORY_SCHEMA = "paperb_a4_durable_copy_inventory/v1"
SAFE = re.compile(r"[A-Za-z0-9_.-]+")
HEX = re.compile(r"[0-9a-f]{64}")
FINAL_LIST = "durable-copy/records.sha256"
SHARED_LIST = "durable-copy/shared.sha256"
PAIR_LIST_RE = re.compile(r"durable-copy/pairs/([A-Za-z0-9_.-]+)\.sha256")

def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
def atomic_write(path: Path, data: bytes, mode: int = 0o600):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    try:
        os.write(fd, data); os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)

def _check_rel(rel: str) -> str:
    if not rel or rel.startswith("/") or "\\" in rel:
        raise SystemExit(f"STOP: unsafe record path {rel!r}")
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise SystemExit(f"STOP: unsafe record path {rel!r}")
    return rel

def _files_under(root: Path, sub: str) -> list[str]:
    d = root / sub
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.rglob("*")):
        if p.is_symlink():
            raise SystemExit(f"STOP: symlink in records: {p}")
        if p.is_file():
            out.append(str(p.relative_to(root)).replace(os.sep, "/"))
    return out

def _safe_campaign(cid: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", cid) or "start"

def _campaign_files(root: Path, cid: str) -> list[str]:
    if not SAFE.fullmatch(cid):
        raise SystemExit(f"STOP: unsafe campaign id {cid!r}")
    out = []
    for p in sorted((root / "batch-output" / "manifests").glob(f"*-{cid}-*.json")):
        if p.is_symlink():
            raise SystemExit(f"STOP: symlink in records: {p}")
        if p.is_file():
            out.append(str(p.relative_to(root)).replace(os.sep, "/"))
    out += _files_under(root, f"batch-output/attempts/{cid}")
    safe = _safe_campaign(cid)
    p = root / "batch-output" / "pair-checks" / f"{safe}.json"
    if p.is_file() and not p.is_symlink():
        out.append(str(p.relative_to(root)).replace(os.sep, "/"))
    return sorted(set(out))

def _shared_files(root: Path) -> list[str]:
    out = []
    for sub in ("start-checks", "lease-records", "service-records", "batch-output/pair-checks"):
        out += _files_under(root, sub)
    return out

def _roster_starts(root: Path):
    doc = json.loads((root / "roster.json").read_text())
    return doc["starts"]

def _latest_attempts(root: Path, cid: str, arm: str):
    d = root / "batch-output" / "attempts" / cid / arm
    attempts = []
    if d.is_dir():
        for p in sorted(d.iterdir()):
            m = re.fullmatch(r"attempt-(\d+)", p.name)
            if m and p.is_dir():
                attempts.append((int(m.group(1)), p))
    return sorted(attempts)

def finished_pairs(root: Path) -> list[dict]:
    out = []
    for start in _roster_starts(root):
        cid = str(start["campaign_id"])
        arms = [str(a) for a in start.get("arm_order") or []]
        rows = {}
        finished = True
        for arm in arms:
            attempts = _latest_attempts(root, cid, arm)
            if not attempts:
                finished = False; break
            num, adir = attempts[-1]
            term_path = adir / "terminal.json"
            if not term_path.is_file():
                finished = False; break
            try:
                term = json.loads(term_path.read_text())
            except (OSError, ValueError):
                finished = False; break
            status = term.get("status")
            if status == "INFRASTRUCTURE_STOP" and term.get("retry_allowed") is True:
                finished = False; break
            rows[arm] = {"latest_attempt": num, "status": status,
                         "attempts": [n for n, _ in attempts]}
        if finished and rows:
            # A pair of two COMPLETE arms is finished only once its pair check
            # exists; the batch writes that check after both terminal records.
            pair_check_path = root / "batch-output" / "pair-checks" / f"{_safe_campaign(cid)}.json"
            pair_check_present = pair_check_path.is_file() and not pair_check_path.is_symlink()
            if all(row.get("status") == "COMPLETE" for row in rows.values()) \
                    and not pair_check_present:
                finished = False
        if finished and rows:
            rel_list = f"durable-copy/pairs/{cid}.sha256"
            receipt_rel = f"durable-copy/pairs/{cid}.json"
            list_path = root / rel_list
            receipt_path = root / receipt_rel
            verified = False
            list_sha = None
            if list_path.is_file() and not list_path.is_symlink():
                list_sha = sha_file(list_path)
            if receipt_path.is_file() and not receipt_path.is_symlink() and list_sha:
                try:
                    rec = json.loads(receipt_path.read_text())
                except (OSError, ValueError):
                    rec = None
                verified = isinstance(rec, dict) and rec.get("schema") == SCHEMA_RECEIPT \
                    and rec.get("status") == "verified" and rec.get("campaign_id") == cid \
                    and rec.get("digest_list_sha256") == list_sha \
                    and isinstance(rec.get("inventory_sha256"), str) \
                    and HEX.fullmatch(rec.get("inventory_sha256", "")) is not None \
                    and type(rec.get("inventory_count")) is int and rec.get("inventory_count") > 0
                if verified:
                    # The receipt is current only while the campaign's own
                    # inventory still equals the inventory recorded in it, so
                    # a pair whose own records have changed is copied again.
                    try:
                        current = source_inventory(root, campaign_id=cid)
                    except SystemExit:
                        verified = False
                    else:
                        if current["inventory_sha256"] != rec.get("inventory_sha256") \
                                or current["count"] != rec.get("inventory_count"):
                            verified = False
            out.append({"campaign_id": cid, "arms": rows,
                        "files": _campaign_files(root, cid),
                        "verified": verified, "digest_list_sha256": list_sha})
    return out

def _inventory_sha(entries: list[tuple[str, str]]) -> str:
    body = [[h, r] for h, r in entries]
    raw = json.dumps(body, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()

def _entries_for(root: Path, rels: list[str]):
    entries = []
    seen = set()
    for rel in sorted(set(rels)):
        _check_rel(rel)
        if rel in seen:
            continue
        seen.add(rel)
        p = root / rel
        if p.is_symlink() or not p.is_file():
            raise SystemExit(f"STOP: record file missing or unsafe: {rel}")
        entries.append((sha_file(p), rel))
    entries.sort(key=lambda x: x[1])
    return entries

def source_inventory(root: Path, campaign_id: str | None = None,
                     snapshot_mtime: float | None = None,
                     shared_only: bool = False) -> dict:
    """Build the exact record inventory from the source tree (never from a list).

    campaign_id selects one campaign's own records only (no shared records), so
    a pair list never contains records that can change later.  shared_only
    selects the mutable shared records for their own renewed list.  With
    neither, the final inventory holds every record.

    Mutating runtime receipt directories (start-checks, lease-records,
    service-records) may gain new records when a later local operation runs on
    a verified copy (for example an audit start-check or a summary lease
    record).  When snapshot_mtime is supplied, records under those directories
    created after the list snapshot are not required to appear in that list;
    all attempt, manifest, pair-check and pre-existing shared records remain
    required exactly.
    """
    root = root.resolve()
    if shared_only:
        rels = _shared_files(root)
    elif campaign_id is not None:
        if not SAFE.fullmatch(campaign_id):
            raise SystemExit(f"STOP: unsafe campaign id {campaign_id!r}")
        rels = _campaign_files(root, campaign_id)
    else:
        rels = []
        rels += _files_under(root, "batch-output/attempts")
        rels += _files_under(root, "batch-output/manifests")
        rels += _files_under(root, "batch-output/pair-checks")
        rels += _shared_files(root)
        br = root / "batch-output" / "batch_result.json"
        if br.is_file() and not br.is_symlink():
            rels.append("batch-output/batch_result.json")
    if snapshot_mtime is not None:
        mutating = ("start-checks/", "lease-records/", "service-records/")
        filtered = []
        for rel in rels:
            if rel.startswith(mutating):
                try:
                    if (root / rel).stat().st_mtime > snapshot_mtime:
                        continue
                except OSError:
                    pass
            filtered.append(rel)
        rels = filtered
    entries = _entries_for(root, rels)
    if not entries:
        raise SystemExit("STOP: source record inventory is empty")
    return {"schema": INVENTORY_SCHEMA, "entries": entries, "count": len(entries),
            "inventory_sha256": _inventory_sha(entries)}

def _scope_for_list(rel_list: str) -> tuple[str | None, bool]:
    """Return (campaign_id, shared_only) for a digest list path."""
    rel_list = _check_rel(rel_list)
    if rel_list == FINAL_LIST:
        return None, False
    if rel_list == SHARED_LIST:
        return None, True
    m = PAIR_LIST_RE.fullmatch(rel_list)
    if m:
        return m.group(1), False
    raise SystemExit(f"STOP: unrecognized digest list path: {rel_list}")

def _parse_list(raw: bytes, rel_list: str):
    entries = []
    seen = set()
    for line in raw.decode("utf-8").splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not m:
            raise SystemExit("STOP: malformed digest list line")
        digest, rel = m.group(1), _check_rel(m.group(2))
        if rel in seen:
            raise SystemExit(f"STOP: duplicate digest list entry: {rel}")
        seen.add(rel)
        entries.append((digest, rel))
    if not entries:
        raise SystemExit("STOP: digest list is empty")
    entries.sort(key=lambda x: x[1])
    return entries

def _write_list(root: Path, rel_list: str, entries) -> dict:
    entries = sorted(entries, key=lambda x: x[1])
    if not entries:
        raise SystemExit("STOP: refusing to write an empty digest list")
    raw = "".join(f"{h}  {r}\n" for h, r in entries).encode()
    path = root / rel_list
    atomic_write(path, raw)
    filelist = "".join(r + "\n" for _, r in entries).encode()
    fl_path = path.with_suffix(".filelist")
    atomic_write(fl_path, filelist)
    inv_sha = _inventory_sha(entries)
    return {"list": rel_list, "filelist": Path(rel_list).with_suffix(".filelist").as_posix(),
            "count": len(entries), "list_sha256": hashlib.sha256(raw).hexdigest(),
            "list_bytes": len(raw), "inventory_sha256": inv_sha,
            "inventory_count": len(entries)}

def verify_list(root: Path, rel_list: str) -> dict:
    root = root.resolve()
    rel_list = _check_rel(rel_list)
    scope, shared_only = _scope_for_list(rel_list)
    path = root / rel_list
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"STOP: digest list missing or unsafe: {rel_list}")
    raw = path.read_bytes()
    entries = _parse_list(raw, rel_list)
    for digest, rel in entries:
        p = root / rel
        if p.is_symlink() or not p.is_file():
            raise SystemExit(f"STOP: listed record missing or unsafe: {rel}")
        if sha_file(p) != digest:
            raise SystemExit(f"STOP: record digest mismatch: {rel}")
    inventory = source_inventory(root, campaign_id=scope,
                                snapshot_mtime=path.stat().st_mtime,
                                shared_only=shared_only)
    if entries != inventory["entries"]:
        listed = dict(entries)
        inv = dict(inventory["entries"])
        missing = sorted(set(inv) - set(listed))
        extra = sorted(set(listed) - set(inv))
        raise SystemExit(
            f"STOP: digest list differs from source inventory "
            f"(missing_count={len(missing)}, extra_count={len(extra)})")
    return {"ok": True, "count": len(entries), "list": rel_list,
            "list_sha256": hashlib.sha256(raw).hexdigest(),
            "inventory_sha256": inventory["inventory_sha256"],
            "inventory_count": inventory["count"]}

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("list-finished"); p.add_argument("--root", type=Path, required=True)
    p = sub.add_parser("prepare-pair"); p.add_argument("--root", type=Path, required=True)
    p.add_argument("--campaign-id", required=True)
    p = sub.add_parser("prepare-shared"); p.add_argument("--root", type=Path, required=True)
    p = sub.add_parser("build-final-list"); p.add_argument("--root", type=Path, required=True)
    p = sub.add_parser("verify-list"); p.add_argument("--root", type=Path, required=True)
    p.add_argument("--list", required=True)
    p = sub.add_parser("write-receipt"); p.add_argument("--root", type=Path, required=True)
    p.add_argument("--name", required=True)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if args.mode == "list-finished":
        print(json.dumps({"root": str(root), "finished": finished_pairs(root),
                          "checked_utc": utc()}, sort_keys=True))
        return 0
    if args.mode == "prepare-pair":
        cid = args.campaign_id
        finished = {row["campaign_id"]: row for row in finished_pairs(root)}
        if cid not in finished:
            print(json.dumps({"ok": False, "error": "pair not finished"}, sort_keys=True))
            return 2
        inventory = source_inventory(root, campaign_id=cid)
        rel_list = f"durable-copy/pairs/{cid}.sha256"
        info = _write_list(root, rel_list, inventory["entries"])
        # Shared records have their own list, renewed at each copy and not part
        # of the pair's receipt or gate.
        shared_rels = _shared_files(root)
        shared_info = None
        if shared_rels:
            shared_inv = source_inventory(root, shared_only=True)
            shared_info = _write_list(root, SHARED_LIST, shared_inv["entries"])
            shared_info.update({"ok": True, "inventory_sha256": shared_inv["inventory_sha256"],
                                "inventory_count": shared_inv["count"]})
            info.update({"shared_list": shared_info["list"],
                         "shared_filelist": shared_info["filelist"],
                         "shared_count": shared_info["count"],
                         "shared_list_sha256": shared_info["list_sha256"],
                         "shared_inventory_sha256": shared_info["inventory_sha256"],
                         "shared_inventory_count": shared_info["inventory_count"]})
        info.update({"ok": True, "campaign_id": cid, "arms": finished[cid]["arms"],
                     "inventory_sha256": inventory["inventory_sha256"],
                     "inventory_count": inventory["count"],
                     "prepared_utc": utc()})
        print(json.dumps(info, sort_keys=True))
        return 0
    if args.mode == "prepare-shared":
        inventory = source_inventory(root, shared_only=True)
        info = _write_list(root, SHARED_LIST, inventory["entries"])
        info.update({"ok": True, "inventory_sha256": inventory["inventory_sha256"],
                     "inventory_count": inventory["count"],
                     "prepared_utc": utc()})
        print(json.dumps(info, sort_keys=True))
        return 0
    if args.mode == "build-final-list":
        inventory = source_inventory(root)
        info = _write_list(root, "durable-copy/records.sha256", inventory["entries"])
        info.update({"ok": True, "built_utc": utc(),
                     "inventory_sha256": inventory["inventory_sha256"],
                     "inventory_count": inventory["count"]})
        try:
            info["finished_pairs"] = len(finished_pairs(root))
        except Exception:
            info["finished_pairs"] = None
        print(json.dumps(info, sort_keys=True))
        return 0
    if args.mode == "verify-list":
        try:
            info = verify_list(root, args.list)
        except SystemExit as exc:
            print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True))
            return 2
        print(json.dumps(info, sort_keys=True))
        return 0
    if args.mode == "write-receipt":
        if not SAFE.fullmatch(args.name):
            raise SystemExit("STOP: unsafe receipt name")
        doc = json.loads(sys.stdin.read())
        if not isinstance(doc, dict) or doc.get("schema") != SCHEMA_RECEIPT:
            raise SystemExit("STOP: invalid receipt object")
        if doc.get("status") != "verified" or not isinstance(doc.get("campaign_id"), str) \
                or not SAFE.fullmatch(doc["campaign_id"]):
            raise SystemExit("STOP: receipt must be a verified campaign pair")
        cid = doc["campaign_id"]
        if not isinstance(doc.get("digest_list_sha256"), str) \
                or not HEX.fullmatch(doc["digest_list_sha256"]) \
                or not isinstance(doc.get("inventory_sha256"), str) \
                or not HEX.fullmatch(doc["inventory_sha256"]) \
                or type(doc.get("inventory_count")) is not int or doc["inventory_count"] <= 0 \
                or type(doc.get("file_count")) is not int or doc["file_count"] <= 0:
            raise SystemExit("STOP: receipt lacks inventory digest/count or list digest")
        list_rel = f"durable-copy/pairs/{cid}.sha256"
        try:
            info = verify_list(root, list_rel)
        except SystemExit as exc:
            raise SystemExit(f"STOP: receipt list/inventory check failed: {exc}") from None
        if doc.get("digest_list_sha256") != info["list_sha256"] \
                or doc.get("inventory_sha256") != info["inventory_sha256"] \
                or doc.get("inventory_count") != info["inventory_count"] \
                or doc.get("file_count") != info["count"]:
            raise SystemExit("STOP: receipt inventory/list fields differ from source inventory")
        raw = (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
        atomic_write(root / "durable-copy" / "pairs" / f"{args.name}.json", raw)
        print(json.dumps({"ok": True, "receipt_sha256": hashlib.sha256(raw).hexdigest(),
                          "inventory_sha256": info["inventory_sha256"],
                          "inventory_count": info["inventory_count"]}))
        return 0
    return 64

if __name__ == "__main__":
    raise SystemExit(main())
