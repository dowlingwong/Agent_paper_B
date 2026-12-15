"""D.3c complete-tree snapshots shared by the C5 runner and the C6 audit.

ENGINEERING_ONLY.  A D.3c campaign is a code-diff loop, so the evidence that
matters is a *complete tree* (the node kit plus the applied diffs), not the T0
file map used by D.3's snapshot contract.  This module gives the two units one
canonical, fail-closed way to copy and hash such a tree.

The hash is over regular files only, with relative POSIX paths sorted and the
bytes of each file hashed.  ``.git``, ``__pycache__`` and ``*.pyc`` are ignored
exactly as the harness runner's working-copy copy ignores them, so a copy of a
run's pre-run ``code`` tree has the same digest after it is moved.  Symlinks are
never followed; a link, including a symlinked directory, is recorded by its
target and a target that escapes the root is refused.  Every entry is checked
against the sealed-path guard; no label, test, evaluation or sealed file may be
read.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3.analysis_guard import refuse_sealed

SCHEMA = "r1_d3c_tree/v1"
IGNORED_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".mypy_cache"})
IGNORED_SUFFIXES = (".pyc", ".pyo")
_MAX_BYTES = 256 * 1024 * 1024


class D3CTreeError(ValueError):
    """A fail-closed tree copy or digest refusal."""


def _safe_root(root: str | Path) -> Path:
    path = Path(root)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3CTreeError("D.3c tree refuses an r1_sealed path") from exc
    if path.is_symlink():
        raise D3CTreeError("D.3c tree root must not be a symlink")
    if not path.is_dir():
        raise D3CTreeError(f"D.3c tree root is not a directory: {path}")
    return path.resolve()


def _rel(path: Path, root: Path) -> str:
    rel = path.relative_to(root).as_posix()
    if rel.startswith("/") or rel == ".." or ".." in Path(rel).parts:
        raise D3CTreeError(f"D.3c tree path escapes its root: {rel}")
    return rel


def _ignored(name: str) -> bool:
    return name in IGNORED_DIRS or name.endswith(IGNORED_SUFFIXES)


def _link_record(path: Path, root: Path) -> dict[str, Any]:
    rel = _rel(path, root)
    try:
        target = os.readlink(path)
    except OSError as exc:
        raise D3CTreeError(f"cannot read D.3c tree symlink {rel}") from exc
    resolved = (path.parent / target).resolve()
    if os.path.isabs(target) or not str(resolved).startswith(str(root) + os.sep):
        raise D3CTreeError(f"D.3c tree symlink escapes the root: {rel}")
    return {"type": "symlink", "target": target}


def manifest(root: str | Path) -> dict[str, Any]:
    """Return the canonical manifest of *root* (regular files and symlinks)."""
    root_path = _safe_root(root)
    files: dict[str, dict[str, Any]] = {}
    dirs: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root_path, followlinks=False):
        current = Path(dirpath)
        try:
            refuse_sealed(current)
        except RuntimeError as exc:
            raise D3CTreeError("D.3c tree refuses an r1_sealed entry") from exc
        kept: list[str] = []
        for name in sorted(dirnames):
            if _ignored(name):
                continue
            path = current / name
            if path.is_symlink():
                # A directory symlink is part of the tree; record it and never descend.
                files[_rel(path, root_path)] = _link_record(path, root_path)
                continue
            kept.append(name)
        dirnames[:] = kept
        dirs.append(_rel(current, root_path))
        for name in sorted(filenames):
            if _ignored(name):
                continue
            path = current / name
            rel = _rel(path, root_path)
            try:
                refuse_sealed(path)
            except RuntimeError as exc:
                raise D3CTreeError("D.3c tree refuses an r1_sealed entry") from exc
            if path.is_symlink():
                files[rel] = _link_record(path, root_path)
                continue
            if not path.is_file():
                raise D3CTreeError(f"D.3c tree contains a special file: {rel}")
            size = path.stat().st_size
            if size > _MAX_BYTES:
                raise D3CTreeError(f"D.3c tree file is too large: {rel}")
            try:
                data = path.read_bytes()
            except OSError as exc:
                raise D3CTreeError(f"cannot read D.3c tree file {rel}") from exc
            files[rel] = {"type": "file", "sha256": hashlib.sha256(data).hexdigest(), "size": size}
    return {"schema": SCHEMA, "files": files, "dirs": sorted(set(dirs))}


def digest(root: str | Path) -> tuple[str, dict[str, Any]]:
    """Return ``(sha256, manifest)`` for *root*."""
    data = manifest(root)
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(payload).hexdigest(), data


def verify(root: str | Path, expected: str) -> dict[str, Any]:
    """Verify a tree against *expected* and return its manifest."""
    if not isinstance(expected, str) or len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise D3CTreeError("D.3c tree digest must be a lowercase sha256")
    got, data = digest(root)
    if got != expected:
        raise D3CTreeError(f"D.3c tree digest differs: {got} != {expected}")
    return data


def copy_tree(src: str | Path, dst: str | Path) -> tuple[str, dict[str, Any]]:
    """Copy *src* to an absent *dst*, verify it, and return ``(sha256, manifest)``."""
    source = _safe_root(src)
    target = Path(dst)
    if target.exists() or target.is_symlink():
        raise D3CTreeError(f"D.3c snapshot target already exists (no overwrite): {target}")
    try:
        resolved_target = target.resolve()
        resolved_target.relative_to(source)
    except ValueError:
        pass
    else:
        raise D3CTreeError("D.3c snapshot target must not be inside its source tree")
    if source.is_relative_to(target.resolve()):
        raise D3CTreeError("D.3c snapshot target must not contain its source tree")
    try:
        refuse_sealed(target)
    except RuntimeError as exc:
        raise D3CTreeError("D.3c tree refuses an r1_sealed destination") from exc
    target.parent.mkdir(parents=True, exist_ok=True)
    before, _ = digest(source)
    shutil.copytree(source, target, symlinks=True,
                    ignore=shutil.ignore_patterns(*IGNORED_DIRS, *IGNORED_SUFFIXES))
    after, data = digest(source)
    if before != after:
        raise D3CTreeError("D.3c source tree changed while it was copied")
    verify(target, before)
    return before, data


def file_map(root: str | Path) -> dict[str, str]:
    """The regular-file map ``{relative path: sha256}`` of a manifest."""
    data = manifest(root)
    return {rel: row["sha256"] for rel, row in data["files"].items() if row["type"] == "file"}


def verify_seal(root: str | Path, *, sums_name: str = "SHA256SUMS",
                required: Sequence[str] = ()) -> dict[str, str]:
    """Verify a C5/C6 seal: every listed file matches, no regular file is unlisted."""
    root_path = Path(root)
    try:
        refuse_sealed(root_path)
    except RuntimeError as exc:
        raise D3CTreeError("D.3c tree refuses an r1_sealed seal root") from exc
    sums = root_path / sums_name
    if not sums.is_file() or sums.is_symlink():
        raise D3CTreeError(f"D.3c seal is absent: {sums}")
    entries: dict[str, str] = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or len(parts[0]) != 64 or any(c not in "0123456789abcdef" for c in parts[0]):
            raise D3CTreeError("D.3c seal line is malformed")
        rel = parts[1]
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise D3CTreeError("D.3c seal path is unsafe")
        path = root_path / rel
        if not path.is_file() or path.is_symlink():
            raise D3CTreeError(f"D.3c sealed file is absent or a symlink: {rel}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != parts[0]:
            raise D3CTreeError(f"D.3c sealed file differs: {rel}")
        entries[rel] = parts[0]
    for rel in required:
        if rel not in entries:
            raise D3CTreeError(f"D.3c seal does not list required file {rel}")
    actual = {path.relative_to(root_path).as_posix() for path in root_path.rglob("*")
              if path.is_file() and not path.is_symlink() and path.name != sums_name}
    extra = sorted(actual - set(entries))
    if extra:
        raise D3CTreeError(f"D.3c seal does not cover {extra[:5]}")
    return entries


def write_json_once(path: str | Path, payload: Mapping[str, Any]) -> str:
    """Write canonical JSON once; return its sha256."""
    path = Path(path)
    try:
        refuse_sealed(path)
    except RuntimeError as exc:
        raise D3CTreeError("D.3c tree refuses an r1_sealed record destination") from exc
    if path.exists() or path.is_symlink():
        raise D3CTreeError(f"D.3c record already exists (no overwrite): {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return hashlib.sha256(text.encode()).hexdigest()


def seal(root: str | Path, *, sums_name: str = "SHA256SUMS") -> dict[str, str]:
    """Write sorted ``SHA256SUMS`` over every regular file below *root*."""
    root_path = Path(root)
    try:
        refuse_sealed(root_path)
    except RuntimeError as exc:
        raise D3CTreeError("D.3c tree refuses an r1_sealed seal root") from exc
    entries: dict[str, str] = {}
    for path in sorted(root_path.rglob("*")):
        if not path.is_file() or path.is_symlink() or path.name == sums_name:
            continue
        rel = _rel(path, root_path)
        entries[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    text = "".join(f"{digest_value}  {rel}\n" for rel, digest_value in sorted(entries.items()))
    sums_path = root_path / sums_name
    if sums_path.is_symlink():
        raise D3CTreeError(f"D.3c seal refuses a symlinked sums file: {sums_name}")
    if sums_path.exists() and not sums_path.is_file():
        raise D3CTreeError(f"D.3c seal refuses a non-regular sums path: {sums_name}")
    sums_path.write_text(text, encoding="utf-8")
    return entries


__all__ = ["D3CTreeError", "SCHEMA", "copy_tree", "digest", "file_map", "manifest", "seal", "verify",
           "verify_seal", "write_json_once"]
