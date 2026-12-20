"""compute -75 add. 81 R6.3: place verified cache bytes under the Ada runtime harness root, then self-check.

Runs only after r81_verify.py PASS. Copies each R6-map file from the staging nodes dir to the same
declared path under the harness root (exclusive create, fsync), re-hashes the copy, and then runs a
standalone mirror of b4f_executor.verify_harness_tree (232e8b6f4) plus the add. 80 git-status rule:
HEAD = pin, pin tree, ls-files -v tags all H and equal to the pin paths, every pin blob by content
and mode, gitlinks empty, a foreign-path walk that admits only the declared cache files by SHA-256,
no __pycache__/.pyc, and `git status` entries limited to declared "??" paths. Exit 0 = PASS.

usage: python -I -B r81_place.py <staging_nodes_parent> <harness_root> <verify_json> <out_json>
(staging_nodes_parent holds nodes/<node>/data_cache/...)
"""
import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
PIN = "9bb416805175149eb87b71f28d77530572aa4bce"
PIN_TREE = "c520138e36ae46d6fb27715ff3a37748d5324ad8"
FILES = {"src/autoresearch/llm/langchain_client.py": "307352c9",
         "src/autoresearch/manager/langgraph_manager.py": "a71b7a52",
         "src/autoresearch/control_plane/campaign.py": "c00b884e"}


def git(root, *args, text=True):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                          text=text).stdout


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def place(src_parent: Path, root: Path, r6_map: dict) -> list:
    placed = []
    for rel, want in sorted(r6_map.items()):
        src = src_parent / rel
        dst = root / rel
        data = src.read_bytes()
        if hashlib.sha256(data).hexdigest() != want:
            raise SystemExit(f"staging file {rel} no longer has its verified sha256")
        dst.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        try:
            os.write(fd, data)
            os.fsync(fd)
        finally:
            os.close(fd)
        got = hashlib.sha256(dst.read_bytes()).hexdigest()
        if got != want:
            raise SystemExit(f"placed file {rel} sha256 {got} != {want}")
        placed.append(rel)
    for d in sorted({(root / r).parent for r in r6_map}):
        fd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return placed


def tree_check(root: Path, cache: dict) -> dict:
    top = git(root, "rev-parse", "--show-toplevel").strip()
    assert Path(top).resolve() == root, f"not top level: {top}"
    head = git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
    assert head == PIN, f"HEAD {head} != pin"
    tree = git(root, "rev-parse", "--verify", f"{PIN}^{{tree}}").strip()
    assert tree == PIN_TREE, f"tree {tree} != pinned tree"
    entries = {}
    for rec in git(root, "ls-tree", "-r", "-z", "--full-tree", PIN, text=False).split(b"\0"):
        if rec:
            meta, _, p = rec.partition(b"\t")
            mode, kind, oid = meta.decode().split(" ")
            entries[p.decode("utf-8", "surrogateescape")] = (mode, kind, oid)
    tags = {}
    for rec in git(root, "ls-files", "-v", "-z", "--full-name", text=False).split(b"\0"):
        if rec:
            t, _, p = rec.partition(b" ")
            tags[p.decode("utf-8", "surrogateescape")] = t.decode()
    assert all(t == "H" for t in tags.values()), "non-H ls-files tag"
    assert set(tags) == set(entries), "index paths differ from pin tree"
    allowed = {""}
    for rel in list(entries) + list(cache):
        parts = rel.split("/")
        for i in range(1, len(parts)):
            allowed.add("/".join(parts[:i]))
    verified = 0
    for rel, (mode, kind, oid) in sorted(entries.items()):
        p = root / rel
        st = os.lstat(p)
        if kind == "commit":
            assert stat.S_ISDIR(st.st_mode) and not any(os.scandir(p)), f"gitlink {rel} not empty dir"
        elif mode == "120000":
            assert stat.S_ISLNK(st.st_mode) and blob_id(os.fsencode(os.readlink(p))) == oid, rel
        else:
            assert stat.S_ISREG(st.st_mode), rel
            assert bool(st.st_mode & 0o100) == (mode == "100755"), f"exec bit {rel}"
            assert blob_id(p.read_bytes()) == oid, f"blob {rel}"
        verified += 1
    gitlinks = {r for r, (_m, k, _o) in entries.items() if k == "commit"}
    seen, stack = set(), [""]
    while stack:
        d = stack.pop()
        with os.scandir(root / d if d else root) as it:
            for de in it:
                rel = f"{d}/{de.name}" if d else de.name
                if rel == ".git" or rel in gitlinks:
                    continue
                assert de.name != "__pycache__" and not de.name.endswith(".pyc"), f"bytecode {rel}"
                if de.is_dir(follow_symlinks=False):
                    assert rel in allowed, f"foreign directory {rel}"
                    stack.append(rel)
                elif rel in entries:
                    continue
                elif rel in cache and de.is_file(follow_symlinks=False):
                    assert hashlib.sha256(Path(de.path).read_bytes()).hexdigest() == cache[rel], rel
                    seen.add(rel)
                else:
                    raise AssertionError(f"foreign path {rel}")
    assert seen == set(cache), f"declared cache files missing: {sorted(set(cache) - seen)[:3]}"
    status = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all",
                 "--ignore-submodules=none", text=False)
    entries_status = [r.decode("utf-8", "surrogateescape") for r in status.split(b"\0") if r]
    undeclared = [e for e in entries_status if not (e.startswith("?? ") and e[3:] in cache)]
    assert not undeclared, f"git status entries not admitted: {undeclared[:3]}"
    digests = {rel: hashlib.sha256((root / rel).read_bytes()).hexdigest() for rel in FILES}
    for rel, prefix in FILES.items():
        assert digests[rel].startswith(prefix), f"{rel} sha256 {digests[rel]} not {prefix}..."
    return {"commit": head, "tree": tree, "verified_files": verified, "data_cache_files": len(seen),
            "status_untracked_declared": sorted(e[3:] for e in entries_status),
            "file_sha256": digests}


def main(src_parent: str, root: str, verify_json: str, out_json: str) -> int:
    v = json.loads(Path(verify_json).read_text())
    if not v.get("pass"):
        raise SystemExit("verify did not PASS; nothing placed")
    root_p = Path(root).resolve()
    out = {"harness_root": str(root_p), "r6_map_sha256": v["r6_map_sha256"]}
    out["placed"] = place(Path(src_parent).resolve(), root_p, v["r6_map"])
    try:
        out["tree_check"] = tree_check(root_p, v["r6_map"])
        out["pass"] = True
    except AssertionError as exc:
        out["tree_check_error"] = str(exc)
        out["pass"] = False
    Path(out_json).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": out["pass"], "placed": len(out["placed"]),
                      "error": out.get("tree_check_error")}))
    return 0 if out["pass"] else 4


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:5]))
