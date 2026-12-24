"""Independent check of a finished E4 folder, after the terminal record and before the seal is opened.

Standard library only; nothing of the runner or of the wrapper is imported. Sealed files are only hashed. A root
that is missing by the rules is no finding; a disagreement between records is one.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

H2_ENTRIES = 192
ZERO = "0" * 64
FORK, CALLED = ("0", "1", "2"), ("N", "C3", "C6", "C9")
ARMS = {"e4_d1": FORK, "e4_d2": FORK, "e4_d3": CALLED, "e4_h2": FORK, "e4_h1": CALLED}
HELD = ("e4_h2", "e4_h1")
ENGINEERING = "e4_eng"
CHECKPOINT_KEYS = ("checkpoint", "prefix", "prefix_end")  # of a fork entry in the roster
BEFORE = ("claimed", "prefix", "prefix_done", "empty", "recommended")
ROOT_PHASES = BEFORE + ("exposed", "branch", "records_done", "receipt")
FORBIDDEN = {"val", "train", "losses", "accuracy", "failure", "z"}
SAFE = re.compile(r"\.?((claim|manifest|recommendation|receipt|prefix-\d+)\.json|checkpoint\.pt|ledger\.jsonl)"
                  r"(\.part)?")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _entry(line):
    """The entry of a line whose own digest holds. The spacing is taken from the line itself."""
    try:
        value = json.loads(line)
    except ValueError:
        return None
    if not isinstance(value, dict) or not isinstance(value.get("body"), dict) or "phase" not in value:
        return None
    rest = {k: v for k, v in value.items() if k != "sha256"}
    for marks in ((",", ":"), (", ", ": ")):
        for plain in (True, False):
            if json.dumps(value, separators=marks, ensure_ascii=plain).encode() == line:
                again = json.dumps(rest, separators=marks, ensure_ascii=plain).encode()
                return value if sha(again) == value.get("sha256") else None
    return None


def scan(raw):
    """(entries up to the first break, whole). One torn line is healed only by a `torn` entry with its digest."""
    entries, prev, bad = [], ZERO, []
    *lines, tail = raw.split(b"\n")
    for line in lines:
        value = _entry(line)
        if value is None or value.get("prev") != prev or value.get("n") != len(entries):
            bad.append(line)
            continue
        if bad:
            if len(bad) != 1 or value["phase"] != "torn" or value["body"].get("sha256") != sha(bad[0]):
                return entries, False
            bad = []
        entries.append(value)
        prev = value["sha256"]
    return entries, not bad and not tail


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from strings(item)


def keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            if key != "seeds":
                yield from keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from keys(item)


def readable(raw):
    """All JSON objects that can be read in a file without a key."""
    found = []
    for part in (raw, *raw.split(b"\n")):
        try:
            value = json.loads(part)
        except (ValueError, RecursionError):
            continue
        if isinstance(value, (dict, list)):
            found.append(value)
            if part is raw:
                break
    return found


def clear_keys(raw):
    values = readable(raw)
    if values:
        return FORBIDDEN & {key for value in values for key in keys(value)}
    # A cut record is no JSON any more; "z" is too short to be searched in random bytes.
    return {name for name in FORBIDDEN if len(name) > 1 and f'"{name}"'.encode() in raw}


def checkpoint(entry):
    if ARMS[entry["set"]] is CALLED:
        return 3  # the first decision of D3 and H1 is at epoch 3
    for key in CHECKPOINT_KEYS:
        if type(entry.get(key)) is int:
            return entry[key]
    raise ValueError("the roster entry names no checkpoint")


class Check:
    def __init__(self, out, design):
        self.out, self.findings, self.files, self.folders = Path(out), [], {}, defaultdict(dict)
        self.roster = [e for e in design["roster"]["entries"]]
        self._walk()
        path = self.out / "run.jsonl"
        self.run, whole = scan(path.read_bytes()) if path.is_file() else ([], False)
        if not whole:
            self.find("chain", "run.jsonl", "the ledger of the run is missing, cut or broken")
        self.tagged = defaultdict(list)
        for entry in self.run:
            if entry["phase"] in ROOT_PHASES and entry.get("set") in ARMS:
                self.tagged[entry["set"], entry.get("slot")].append(entry)

    def find(self, code, where, text):
        self.findings.append({"code": code, "where": where, "text": text})

    def _walk(self):
        for folder, names, files in os.walk(self.out):
            for name in names + files:
                path = Path(folder) / name
                where = path.relative_to(self.out).as_posix()
                if "test_batch" in name:
                    self.find("test_batch", where, "a file or folder of the test split")
                if path.is_symlink():
                    self.find("link", where, "links are not allowed")
                elif name in files:
                    raw = path.read_bytes()
                    self.files[where] = info = {"size": len(raw), "sha256": sha(raw)}
                    parts = where.split("/", 3)
                    if len(parts) == 4:
                        self.folders["/".join(parts[:3])][parts[3]] = info

    def load(self, path):
        try:
            value = json.loads((self.out / path).read_bytes())
        except (OSError, ValueError):
            return None
        return value if isinstance(value, dict) else None

    def published(self, name):
        """(the published file, first entry of the run that names its digest) of the freeze or the lock."""
        digest, receipt = self.load(f"digests/{name}.json"), self.load(f"receipts/{name}.json")
        if digest is None and receipt is None:
            return None, None
        digest, receipt = digest or {}, receipt or {}
        value = digest.get("sha256")
        if not value or digest.get("name") != name or receipt.get("kind") != name \
                or receipt.get("sha256") != value:
            self.find("publication", name, "digest and receipt do not agree")
        path = next((p for p, info in self.files.items() if info["sha256"] == value), None)
        if path is None:
            self.find("publication", name, "no file has the published digest")
        at = next((e["n"] for e in self.run if value in strings(e["body"])), None)
        if at is None:
            self.find("publication", name, "the ledger of the run does not name the digest")
        return path, at

    def lock(self, path):
        value = json.loads((self.out / path).read_bytes())
        lists = [v for v in (value.values() if isinstance(value, dict) else [value])
                 if isinstance(v, list) and v and all(isinstance(r, dict) and "slot" in r for r in v)]
        slots = [row["slot"] for row in lists[0]] if len(lists) == 1 else []
        planned = sorted(e["slot"] for e in self.roster if e["set"] == "e4_h2")
        if len(slots) != H2_ENTRIES or sorted(slots) != planned:
            self.find("lock", path, f"{len(slots)} entries; {H2_ENTRIES} are required, one per slot")

    # --- one root -----------------------------------------------------------------------------------------
    def ledger(self, entry, attempt, mine, where):
        """(entries, proved). One entry more than in the run, or a torn end, is what a kill leaves: it
        proves nothing, so the root is missing, but it is no disagreement."""
        path = self.out / self.name(entry, attempt) / "ledger.jsonl"
        own, whole = scan(path.read_bytes()) if path.is_file() else ([], False)
        tag = (entry["set"], entry["slot"], entry["root"], attempt)
        if any((e.get("set"), e.get("slot"), e.get("root"), e.get("attempt")) != tag for e in own):
            self.find("ledgers", where, "the ledger of the root names another root or attempt")
            return own, False
        left, right = ([(e["phase"], e["body"]) for e in part] for part in (own, mine))
        if whole and left == right:
            return own, True
        ended = bool(right) and right[-1][0] == "receipt"
        if left[:len(right)] != right or len(left) > len(right) + 1 or ended:
            self.find("ledgers", where, "the ledgers of the root and of the run disagree")
        return own, False

    @staticmethod
    def name(entry, attempt):
        return f"{entry['set']}/{entry['slot']}-{entry['root']}/attempt-{attempt}"

    def root(self, entry, freeze, lock):
        """(status, attempt, reason) of one root."""
        key, where = (entry["set"], entry["slot"]), f"{entry['set']}/{entry['slot']}"
        mine, base = self.tagged[key], self.out / self.name(entry, 1)
        there = sorted(p.name for p in base.parent.iterdir()) if base.parent.is_dir() else []
        if not mine and not there:
            return "unstarted", 0, None
        if set(there) - {"attempt-1", "attempt-2"}:
            self.find("layout", where, "the folder of the root holds more than its two attempts")
        claims = [e for e in mine if e["phase"] == "claimed"]
        numbers = [e.get("attempt") for e in claims]
        if numbers not in ([], [1], [1, 2]) or any(e.get("root") != entry["root"] for e in mine):
            self.find("claims", where, "more than one claim, or a claim of another root")
        attempt = 2 if 2 in numbers or "attempt-2" in there else 1
        for phase in ("exposed", "receipt"):
            if sum(e["phase"] == phase for e in mine) > 1:
                self.find("claims", where, f"more than one entry `{phase}`")
        if key[0] in HELD:
            for phase, gate in (("claimed", freeze), ("exposed", lock if key[0] == "e4_h2" else freeze)):
                if any(gate is None or e["n"] < gate for e in mine if e["phase"] == phase):
                    self.find("order", where, f"`{phase}` before the published record that allows it")
        for number in range(1, attempt + 1):
            part = [e for e in mine if e.get("attempt") == number]
            own, proved = self.ledger(entry, number, part, where)
            if number < attempt and not self.may_restart(entry, claims, own, proved):
                self.find("claims", where, "a second attempt without proof or reconciliation of the first")
        here, last = self.folders[self.name(entry, attempt)], own[-1]["phase"] if own else None
        if "receipt.json" in here and (last != "receipt" or not proved):  # the closing start should have entered it
            self.find("receipt", where, "a durable receipt is not entered in both ledgers")
        if last == "receipt" and proved:
            problems = self.complete(entry, attempt, here, own)
            for text in problems:
                self.find("receipt", where, text)
            if problems:
                return "missing", attempt, "; ".join(problems)
            return "empty" if any(e["phase"] == "empty" for e in own) else "complete", attempt, None
        if not proved or last not in BEFORE or not all(SAFE.fullmatch(name) for name in here):
            return "missing", attempt, "no valid receipt and no proof of no exposure"
        if last == "recommended":
            return "prepared", attempt, None
        if attempt == 1:
            return "interrupted", attempt, None
        return "missing", attempt, "second interruption before exposure"

    def may_restart(self, entry, claims, own, proved):
        def names(e):
            both = {**e["body"], **e}
            return (both.get("set"), both.get("slot")) == (entry["set"], entry["slot"])
        first, second = (self.folders[self.name(entry, n)] for n in (1, 2))
        start = next((e["n"] for e in claims if e.get("attempt") == 1), -1)
        end = next((e["n"] for e in claims if e.get("attempt") == 2), len(self.run))
        same = "claim.json" not in second or first.get("claim.json") == second["claim.json"]
        return (proved and bool(own) and own[-1]["phase"] in BEFORE and same
                and all(SAFE.fullmatch(name) for name in first)
                and any("reconcil" in e["phase"] and names(e) for e in self.run[start + 1:end]))

    def complete(self, entry, attempt, here, own):
        """What is wrong with a root whose ledger ends with a receipt."""
        folder, bad = self.name(entry, attempt), []

        def need(ok, text):
            if not ok:
                bad.append(text)

        def digest(name):
            return here.get(name, {}).get("sha256")

        receipt, claim = self.load(f"{folder}/receipt.json"), self.load(f"{folder}/claim.json") or {}
        if receipt is None:
            return ["the receipt is missing or unreadable"]
        body = {e["phase"]: e["body"] for e in own}
        need(digest("receipt.json") == body["receipt"].get("receipt_sha256")
             and receipt.get("kind") == body["receipt"].get("kind"), "the receipt is not the one in the ledger")
        want = {"attempt": attempt, **{k: entry[k] for k in ("set", "slot", "root", "seeds", "path_rates")}}
        need(all(receipt.get(k) == v for k, v in want.items()), "the receipt names another root")
        need(claim.get("reservation") == entry, "the claim is not the reservation of the roster")
        need(digest("claim.json") == receipt.get("claim_sha256") == body.get("claimed", {}).get("claim_sha256"),
             "the claim digest does not match")
        need(receipt.get("exposure_sha256") == body.get("exposed", {}).get("exposure_sha256")
             == digest("exposure.json"), "the exposure record does not match")
        need(receipt.get("checkpoint_sha256") == body.get("prefix_done", {}).get("checkpoint_sha256")
             == digest("checkpoint.pt"), "the checkpoint digest does not match")
        units = receipt.get("planned_units" if entry["set"] in HELD else "units")
        if type(units) is int:
            need(units == sum(e["phase"] in ("prefix", "branch") for e in own), "the units do not match")
        named = receipt.get("files")
        if not isinstance(named, dict):
            return bad + ["the receipt names no files"]
        traces = {name for name in here if "/" in name}
        gone = sorted(name for name in named if name not in here)
        need(not gone, f"files are missing: {gone[:3]}")
        changed = sorted(name for name in named if name in here and digest(name) != named[name])
        need(not changed, f"files are changed: {changed[:3]}")
        need(traces <= set(named), f"files are extra: {sorted(traces - set(named))[:3]}")
        need({name.split("/")[0] for name in traces} <= set(ARMS[entry["set"]]), "an arm is not planned")
        if entry["set"] not in HELD and "empty" not in body:
            need(set((receipt.get("body") or {}).get("arms") or {}) == set(ARMS[entry["set"]]), "an arm is missing")
        if entry["set"] in HELD:
            try:
                need(self.planned(entry, folder, here, own, receipt), "the visible layout is not the planned one")
            except (ValueError, KeyError, TypeError) as error:
                bad.append(f"the visible layout cannot be read: {error}")
        return bad

    def planned(self, entry, folder, here, own, receipt):
        """Names, phases and sizes of a held-out root follow from its set and checkpoint, not from an outcome."""
        c, h2, phases = checkpoint(entry), entry["set"] == "e4_h2", [e["phase"] for e in own]
        names = {"claim.json", "ledger.jsonl", "receipt.json"} | {f"prefix-{n}.json" for n in range(c + 1)}
        want, traces = ["claimed"] + ["prefix"] * c, set()
        if "empty" in phases:
            want += ["empty", "receipt"]
        else:
            for arm in ARMS[entry["set"]]:
                first = int(arm[1:]) if arm[0] == "C" else c
                traces |= {f"{arm}/epoch-{n}.sealed" for n in range(first + 1, entry["end"] + 1)}
            names |= {"manifest.json", "checkpoint.pt", "exposure.json",
                      "recommendation.json" if h2 else "decisions.sealed"}
            want += ["prefix_done"] + ["recommended"] * h2 + ["exposed"] + ["branch"] * len(traces)
            want += ["records_done", "receipt"]
            if not h2:
                chain, whole = scan((self.out / folder / "decisions.sealed").read_bytes())
                if not whole or len(chain) != 3 or chain[-1]["sha256"] not in strings(receipt["decisions"]):
                    return False
        sealed = [receipt["sealed"]] + [self.load(f"{folder}/prefix-{n}.json")["sealed"]
                                        for n in range(1, c + 1)] if set(here) == names | traces else []
        sizes = {len(base64.b64decode(text)) for text in sealed} | {here[n]["size"] for n in traces if n in here}
        return set(here) == names | traces and phases == want and len(sizes) == 1

    # --- the whole folder ---------------------------------------------------------------------------------
    def clear(self):
        for folder, names in self.folders.items():
            kind = folder.split("/")[0]
            if kind not in HELD:
                continue
            for name in names:
                if re.fullmatch(r"\.?(claim\.json|checkpoint\.pt)(\.part)?", name):
                    continue  # written before the first epoch, or the permitted state at the checkpoint
                found = clear_keys((self.out / folder / name).read_bytes())
                if re.fullmatch(r"\.?manifest\.json(\.part)?", name):
                    found -= {"z"}  # the state at the checkpoint, before exposure: the permitted input
                if found:
                    self.find("clear", f"{folder}/{name}", f"keys in clear: {sorted(found)}")
        for e in self.run:
            if e.get("set") in HELD and FORBIDDEN & set(keys(e["body"])):
                self.find("clear", f"run.jsonl:{e['n']}", "an outcome key in the ledger of the run")

    def units(self):
        started, charged = Counter(), Counter()
        for e in self.run:
            if e["phase"] in ("prefix", "branch"):
                started[e.get("set")] += 1
            elif e["phase"] == "engineering_epoch":
                started[ENGINEERING] += 1
            for charge in (e["body"], *e["body"].values()):
                if isinstance(charge, dict) and isinstance(charge.get("part"), str) \
                        and type(charge.get("units")) in (int, float):
                    charged[charge["part"]] += charge["units"]
                    break
        for name in (ENGINEERING, *ARMS):
            if started[name] != charged[name]:
                self.find("units", name, f"{charged[name]} units charged, {started[name]} started")
        return started, charged

    def terminal(self, rows, started):
        value = self.load("terminal.json")
        if value is None:
            self.find("terminal", "terminal.json", "the terminal record is missing or unreadable")
            return
        digest = self.files["terminal.json"]["sha256"]
        if not any(e["phase"] == "terminal" and digest in strings(e["body"]) for e in self.run):
            self.find("terminal", "terminal.json", "the ledger of the run does not name this record")
        theirs = [r for r in value.get("roots", []) if r.get("set") in ARMS]
        index = {(r["set"], r["slot"], r["root"]): r.get("status") for r in theirs}
        if len(theirs) != len(rows) or len(index) != len(rows):
            self.find("terminal", "roots", f"{len(theirs)} roots recorded, {len(rows)} in the roster")
        for row in rows:
            status = index.get((row["set"], row["slot"], row["root"]))
            if status != row["status"]:
                self.find("terminal", f"{row['set']}/{row['slot']}", f"recorded {status}, found {row['status']}")
        for name, count in (value.get("started_units") or {}).items():
            if count != started[name]:
                self.find("terminal", name, f"{count} units recorded as started, {started[name]} found")

    def all(self):
        (_, freeze), (lock_file, lock) = self.published("freeze"), self.published("lock")
        if lock_file is not None:
            self.lock(lock_file)
        entries = [e for e in self.roster if e["set"] in ARMS]
        known, rows, cells = {(e["set"], e["slot"]) for e in entries}, [], defaultdict(Counter)
        for key in sorted(set(self.tagged) - known, key=str):
            self.find("claims", str(key), "the root is not in the roster")
        places = {self.name(e, 1).rsplit("/", 1)[0] for e in entries}
        for name in ARMS:
            for path in sorted((self.out / name).iterdir()) if (self.out / name).is_dir() else ():
                if f"{name}/{path.name}" not in places:
                    self.find("layout", f"{name}/{path.name}", "not a root of the roster")
        for entry in entries:
            status, attempt, reason = self.root(entry, freeze, lock)
            rows.append({k: entry[k] for k in ("set", "slot", "root")}
                        | {"status": status, "attempt": attempt, "reason": reason})
            try:
                cell = entry.get("cell", checkpoint(entry))
            except ValueError as error:
                cell = str(error)
            cells[f"{entry['set']}|{cell}"][status] += 1
        self.clear()
        started, charged = self.units()
        self.terminal(rows, started)
        return {"schema": "paperc_sgd_dl_e4_verify/v1", "accepted": not self.findings, "roots": rows,
                "engineering_roots": len(self.roster) - len(entries), "cells": cells, "findings": self.findings,
                "started_units": started, "charged_units": charged}

    def manifest(self):
        """All files. `bound` says whether a clear record names the digest of the file."""
        named = set()
        for path in self.files:
            if path.endswith((".json", ".jsonl")):
                for value in readable((self.out / path).read_bytes()):
                    named.update(text for text in strings(value) if len(text) == 64)
        return {"files": {path: {**info, "bound": info["sha256"] in named}
                          for path, info in sorted(self.files.items())}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("--out", "--design", "--result", "--manifest"):
        parser.add_argument(name, type=Path, required=True)
    args = parser.parse_args(argv)
    for path in (args.result, args.manifest):
        if args.out.resolve() in path.resolve().parents:
            parser.error("results are not written into the folder that is checked")
    raw = args.design.read_bytes()
    check = Check(args.out, json.loads(raw))
    result = {**check.all(), "design_sha256": sha(raw)}
    result["design_named_in_ledger"] = any(sha(raw) in strings(e["body"]) for e in check.run)
    for path, value in ((args.result, result), (args.manifest, check.manifest())):
        path.write_text(json.dumps(value, sort_keys=True, indent=1) + "\n")
    print(json.dumps({"accepted": result["accepted"], "findings": len(check.findings)}))
    return 1 if check.findings else 0


if __name__ == "__main__":
    sys.exit(main())
