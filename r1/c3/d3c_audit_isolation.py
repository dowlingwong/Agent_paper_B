"""D.3c audit/campaign isolation guard (compute -76 addendum 9).

Enforces the cleared separation rules for later campaigns and retries:
- each unit/attempt has its own fresh root; prior roots are never readable/writable by a later unit;
- reads are allowed only under the bound cleared read roots or the current unit root;
- writes are allowed only under the current unit root (or an explicitly bound non-prior write root);
- sealed paths/markers and shared cache roots are refused;
- a campaign's search history may contain only its own live pre-action ledger entries (no other
  unit/campaign/attempt and no audit/outcome fields); only same-unit same-tree start/final audit
  reuse is allowed (R8:648-653), never cross-unit or cross-attempt reuse.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

SCHEMA = "d3c_path_bindings/v1"
DEFAULT_SEALED_MARKERS = (
    "sealed", "test_batch", "test_labels", "test_partition", "eval_set", "evaluation_set",
    "official_test", "heldout_test", "held_out_test",
)
FORBIDDEN_HISTORY_KEYS = (
    "audit", "audit_record", "audit_records", "audit_seed", "terminal_audit", "audit_tree",
    "outcome", "delta_label", "audit_value", "y_eval", "heldout", "held_out",
)


class AuditIsolationError(ValueError):
    """A later campaign/retry attempted to consume earlier audits, a sealed path or a disallowed path."""


def _resolve(path: str | Path) -> Path:
    return Path(os.path.realpath(os.fspath(path)))


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _overlaps(a: Path, b: Path) -> bool:
    return _inside(a, b) or _inside(b, a)


def _check_history_keys(value: Any, entry_index: int, path: str = "entry") -> None:
    """Reject forbidden audit/outcome keys recursively in mappings and nested lists.

    The live campaign ledger's own ``final_outcome`` field is part of the current campaign's
    pre-action ledger history (its value is the worker outcome of the current campaign, not a
    terminal audit); it is allowed only at the top level of a ledger entry and its value is still
    checked recursively.
    """
    if isinstance(value, Mapping):
        for key, child in value.items():
            low = str(key).casefold()
            if path == "entry" and key == "final_outcome":
                # The only permitted outcome-like field is the live current-campaign
                # pre-action ledger outcome written by the search path.  It may carry
                # only the search trial kind and its finite scalar value; terminal
                # audit information (direct extra keys or nested objects/lists) is
                # refused here so it cannot enter history from an audit tree.
                if not isinstance(child, Mapping):
                    raise AuditIsolationError(
                        f"history entry {entry_index} final_outcome must be a mapping")
                extra = set(child) - {"kind", "value"}
                if extra:
                    raise AuditIsolationError(
                        f"history entry {entry_index} final_outcome carries non-search keys {sorted(extra)}")
                kind = child.get("kind")
                if kind not in {"ok", "divergent", "infrastructure_failure"}:
                    raise AuditIsolationError(
                        f"history entry {entry_index} final_outcome kind is invalid: {kind!r}")
                if "value" in child:
                    v = child["value"]
                    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or \
                            v in (float("inf"), float("-inf")):
                        raise AuditIsolationError(
                            f"history entry {entry_index} final_outcome value must be a finite scalar")
                continue
            if any(tok in low for tok in FORBIDDEN_HISTORY_KEYS):
                raise AuditIsolationError(
                    f"history entry {entry_index} carries audit/outcome key {path}.{key}")
            _check_history_keys(child, entry_index, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for j, child in enumerate(value):
            _check_history_keys(child, entry_index, f"{path}[{j}]")


class PathPolicy:
    def __init__(self, *, permitted_read_roots: Sequence[str | Path],
                 permitted_write_roots: Sequence[str | Path] = (),
                 sealed_paths: Sequence[str | Path] = (),
                 sealed_markers: Sequence[str] = DEFAULT_SEALED_MARKERS,
                 shared_cache_roots: Sequence[str | Path] = ()):
        self.permitted_read_roots = tuple(_resolve(p) for p in permitted_read_roots)
        self.permitted_write_roots = tuple(_resolve(p) for p in permitted_write_roots)
        self.sealed_paths = tuple(_resolve(p) for p in sealed_paths)
        self.sealed_markers = tuple(str(m).casefold() for m in sealed_markers)
        self.shared_cache_roots = tuple(_resolve(p) for p in shared_cache_roots)

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "PathPolicy":
        if data.get("schema") != SCHEMA:
            raise AuditIsolationError(f"path binding schema must be {SCHEMA!r}")
        return cls(permitted_read_roots=data.get("permitted_read_roots", []),
                   permitted_write_roots=data.get("permitted_write_roots", []),
                   sealed_paths=data.get("sealed_paths", []),
                   sealed_markers=data.get("sealed_markers", DEFAULT_SEALED_MARKERS),
                   shared_cache_roots=data.get("shared_cache_roots", []))

    @classmethod
    def load(cls, path: str | Path) -> "PathPolicy":
        return cls.from_mapping(json.loads(Path(path).read_text()))

    def is_sealed(self, resolved: Path) -> bool:
        if any(_inside(resolved, s) or _inside(s, resolved) for s in self.sealed_paths):
            return True
        parts = {p.casefold() for p in resolved.parts}
        return any(m in parts or m in resolved.name.casefold() for m in self.sealed_markers)


class AuditIsolationGuard:
    """One unit/attempt's read/write/history isolation boundary."""

    def __init__(self, *, unit_id: str, unit_root: str | Path, policy: PathPolicy,
                 prior_unit_roots: Sequence[str | Path] = (),
                 prior_audit_roots: Sequence[str | Path] = (),
                 current_attempt_id: str | None = None,
                 campaign_id: str | None = None,
                 admission_unit_id: str | None = None,
                 attempt_id: str | None = None,
                 forbid_hardlinks: bool = True):
        if not unit_id and not admission_unit_id:
            raise AuditIsolationError("unit_id or admission_unit_id is required")
        self.unit_id = unit_id or admission_unit_id
        self.admission_unit_id = admission_unit_id or self.unit_id
        self.campaign_id = campaign_id or self.unit_id
        self.unit_root = _resolve(unit_root)
        self.policy = policy
        self.prior_unit_roots = tuple(_resolve(p) for p in prior_unit_roots)
        self.prior_audit_roots = tuple(_resolve(p) for p in prior_audit_roots)
        self.current_attempt_id = attempt_id or current_attempt_id or self.unit_id
        self.forbid_hardlinks = bool(forbid_hardlinks)
        for root in self.prior_unit_roots + self.prior_audit_roots:
            if _overlaps(self.unit_root, root):
                raise AuditIsolationError("new unit root overlaps a prior campaign/audit root")
            if root in self.policy.permitted_write_roots:
                raise AuditIsolationError("prior root appears in permitted write roots")
        for root in self.prior_unit_roots + self.prior_audit_roots:
            if root in self.policy.permitted_read_roots:
                # prior roots must be mounted/declared outside the current permitted read allowlist
                raise AuditIsolationError("prior root appears in permitted read roots")
        if self.policy.is_sealed(self.unit_root):
            raise AuditIsolationError("unit root is sealed")

    def _check_prior(self, resolved: Path, what: str) -> None:
        for root in self.prior_unit_roots + self.prior_audit_roots:
            if _inside(resolved, root):
                raise AuditIsolationError(f"{what} reaches an earlier campaign/audit root: {resolved}")

    def _check_cache_and_sealed(self, resolved: Path, what: str) -> None:
        if self.policy.is_sealed(resolved):
            raise AuditIsolationError(f"{what} reaches a sealed path/marker: {resolved}")
        for root in self.policy.shared_cache_roots:
            if _inside(resolved, root) and not _inside(resolved, self.unit_root):
                raise AuditIsolationError(f"{what} reaches a shared cache root: {resolved}")

    def _check_hardlink(self, path: Path, resolved: Path, what: str) -> None:
        if not self.forbid_hardlinks:
            return
        try:
            st = os.lstat(resolved)
        except OSError:
            return
        import stat
        if stat.S_ISREG(st.st_mode) and st.st_nlink > 1:
            raise AuditIsolationError(f"{what} is a hard-linked file (nlink={st.st_nlink}): {path}")

    def check_read(self, path: str | Path) -> Path:
        resolved = _resolve(path)
        self._check_prior(resolved, "read")
        self._check_cache_and_sealed(resolved, "read")
        allowed = self.unit_root if _inside(resolved, self.unit_root) else None
        if allowed is None and any(_inside(resolved, r) for r in self.policy.permitted_read_roots):
            allowed = resolved
        if allowed is None:
            raise AuditIsolationError(f"read outside permitted read roots/current unit: {resolved}")
        self._check_hardlink(Path(path), resolved, "read")
        return resolved

    def check_write(self, path: str | Path) -> Path:
        resolved = _resolve(path)
        self._check_prior(resolved, "write")
        self._check_cache_and_sealed(resolved, "write")
        if not _inside(resolved, self.unit_root):
            if not any(_inside(resolved, r) for r in self.policy.permitted_write_roots):
                raise AuditIsolationError(f"write outside current unit/permitted write roots: {resolved}")
            if any(_inside(resolved, r) for r in self.policy.permitted_read_roots):
                raise AuditIsolationError(f"write into a permitted read-only root: {resolved}")
        self._check_hardlink(Path(path), resolved, "write")
        return resolved

    def isolation_key(self) -> dict[str, str]:
        return {"admission_unit_id": self.admission_unit_id, "campaign_id": self.campaign_id,
                "attempt_id": self.current_attempt_id}

    def validate_history(self, entries: Iterable[Mapping[str, Any]],
                         *, unit_id: str | None = None,
                         campaign_id: str | None = None,
                         attempt_id: str | None = None) -> list[dict[str, Any]]:
        """Only the current campaign/attempt's live pre-action ledger prefix is allowed."""
        uid = unit_id or self.admission_unit_id
        cid = campaign_id or self.campaign_id
        aid = attempt_id or self.current_attempt_id
        out: list[dict[str, Any]] = []
        for i, raw in enumerate(entries):
            if not isinstance(raw, Mapping):
                raise AuditIsolationError(f"history entry {i} is not a mapping")
            entry = dict(raw)
            _check_history_keys(entry, i)
            if "unit_id" in entry and str(entry["unit_id"]) != uid:
                raise AuditIsolationError(f"history entry {i} belongs to another unit_id: {entry['unit_id']!r}")
            if "admission_unit_id" in entry and str(entry["admission_unit_id"]) != self.admission_unit_id:
                raise AuditIsolationError(f"history entry {i} belongs to another admission unit")
            if "campaign_id" in entry and str(entry["campaign_id"]) != cid:
                raise AuditIsolationError(f"history entry {i} belongs to another campaign_id: {entry['campaign_id']!r}")
            if "attempt_id" in entry and str(entry["attempt_id"]) != aid:
                raise AuditIsolationError(f"history entry {i} belongs to another attempt_id: {entry['attempt_id']!r}")
            if "source_unit_id" in entry and str(entry["source_unit_id"]) != uid:
                raise AuditIsolationError(f"history entry {i} imports another unit")
            if "source_campaign_id" in entry and str(entry["source_campaign_id"]) != cid:
                raise AuditIsolationError(f"history entry {i} imports another campaign")
            if "source_attempt_id" in entry and str(entry["source_attempt_id"]) != aid:
                raise AuditIsolationError(f"history entry {i} imports another attempt")
            if "imported_from" in entry and entry["imported_from"]:
                raise AuditIsolationError(f"history entry {i} is an imported record")
            entry["unit_id"] = uid
            out.append(entry)
        return out

    def allow_audit_reuse(self, *, source_unit_id: str, current_unit_id: str, same_tree: bool,
                          source_attempt_id: str | None = None,
                          current_attempt_id: str | None = None,
                          source_campaign_id: str | None = None,
                          current_campaign_id: str | None = None) -> bool:
        """R8 start==final reuse is same-unit/campaign/tree/attempt only; never cross-attempt."""
        if source_unit_id != current_unit_id:
            raise AuditIsolationError("cross-unit/cross-attempt audit reuse is forbidden")
        current_campaign = current_campaign_id if current_campaign_id is not None else self.campaign_id
        if current_campaign_id is not None and current_campaign_id != self.campaign_id:
            raise AuditIsolationError("audit reuse current campaign does not match this guard")
        source_campaign = source_campaign_id if source_campaign_id is not None else current_campaign
        if source_campaign != current_campaign:
            raise AuditIsolationError("cross-campaign audit reuse is forbidden")
        current_attempt = current_attempt_id if current_attempt_id is not None else self.current_attempt_id
        if current_attempt_id is not None and current_attempt_id != self.current_attempt_id:
            raise AuditIsolationError("audit reuse current attempt does not match this guard")
        source_attempt = source_attempt_id if source_attempt_id is not None else current_attempt
        if source_attempt != current_attempt:
            raise AuditIsolationError("cross-attempt audit reuse is forbidden")
        if not same_tree:
            raise AuditIsolationError("audit reuse requires identical start and final trees")
        return True


def make_fresh_unit_root(base_root: str | Path, unit_id: str) -> Path:
    """Create an exclusive fresh unit root (no existing directory or symlink accepted)."""
    base = Path(base_root)
    base.mkdir(parents=True, exist_ok=True)
    root = base / unit_id
    try:
        root.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise AuditIsolationError(f"unit root already exists: {root}") from exc
    if root.is_symlink():
        raise AuditIsolationError("unit root must not be a symlink")
    return _resolve(root)
