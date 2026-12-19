"""§4F consumer isolation for arm outputs, caches, history/ledger, audits and refits.

Reuses the cleared ``r1.c3.d3c_audit_isolation`` module (exact canonical
content, sha256 ``f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d``)
with the §4F isolation key ``[admission_unit_id, campaign_id, attempt_id]``.
The actual consumers below call the guard before every read/write/history use:

* search output writes and reads (current campaign root only);
* cache access (shared cache roots and sealed paths refused);
* history/ledger validation (current unit/campaign/attempt pre-action entries only);
* audit/refit outputs and audit reads of the current campaign's search tree;
* shared baseline fits enter only through a separate baseline identity and only
  at the scoring join (Local -74 addendum 5 supplies the exact identity schema).

No launch, GPU, lease, model or data read is performed here.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

from r1.c3 import b4f_contracts as C
from r1.c3 import d3c_audit_isolation as AI


class B4FConsumerError(RuntimeError):
    """A §4F consumer request fails the launch-binding isolation contract."""


class B4FBaselineIdentity:
    """Shared baseline-fit identity contract from Local -74 addendum 5.

    Baseline fits carry a separate start/attempt identity in the
    ``b4f:baseline_shared:`` namespace and are never arm campaign outputs.
    Only ``scoring_join_baseline`` accepts them, and only after the Local
    contract validates the canonical body digest against the bound value.
    """

    SCHEMA = C.BASELINE_SCHEMA

    def __init__(self, *, identity: Mapping[str, Any], expected_sha256: str):
        if not isinstance(identity, Mapping):
            raise B4FConsumerError("baseline identity must be a mapping")
        if not isinstance(expected_sha256, str) or len(expected_sha256) != 64:
            raise B4FConsumerError("baseline expected sha256 must be 64-hex")
        try:
            validated = C.validate_shared_baseline_identity(
                identity, expected_sha256=expected_sha256)
        except Exception as exc:
            raise B4FConsumerError(f"baseline identity failed Local -74 add. 5 contract: {exc}") from exc
        self.identity = dict(validated)
        self.sha256 = str(validated["sha256"])

    def join_identity(self) -> dict[str, Any]:
        try:
            joined = C.join_baseline_for_scoring(
                self.identity, consumer="scoring", expected_sha256=self.sha256)
        except Exception as exc:  # pragma: no cover - validated above
            raise B4FConsumerError(f"scoring join refused: {exc}") from exc
        return joined


class B4FConsumerBoundary:
    """Per-attempt consumer boundary bound to the §4F isolation key."""

    ARMS = ("K", "P", "L", "X")
    ROOT_NAMES = ("search", "cache", "ledger", "audits", "refits", "logs", "evidence")

    def __init__(self, *, admission_unit_id: str, attempt_id: str, unit_root: str | Path,
                 policy: AI.PathPolicy,
                 prior_unit_roots: Sequence[str | Path] = (),
                 prior_audit_roots: Sequence[str | Path] = (),
                 baseline_expected_sha256: str | None = None):
        if not admission_unit_id or not attempt_id:
            raise B4FConsumerError("admission_unit_id and attempt_id are required")
        self.admission_unit_id = str(admission_unit_id)
        self.attempt_id = str(attempt_id)
        self.unit_root = Path(unit_root)
        self.policy = policy
        self.prior_unit_roots = tuple(prior_unit_roots)
        self.prior_audit_roots = tuple(prior_audit_roots)
        self.baseline_expected_sha256 = baseline_expected_sha256
        self._guards: dict[str, AI.AuditIsolationGuard] = {}
        self._limits: dict[str, Any] = {}
        self._path_owners: dict[Path, str] = {}
        self._audit_fit_counter: dict[str, Any] = {"fits": 0}
        self._register_arm_roots()

    def campaign_id(self, arm: str) -> str:
        if arm not in self.ARMS:
            raise B4FConsumerError(f"unknown §4F arm {arm!r}")
        return f"b4f:{arm}:{self.admission_unit_id}"

    def _assert_not_baseline(self, key: Any, consumer: str) -> None:
        try:
            C.assert_not_baseline_key(key, consumer)
        except Exception as exc:
            raise B4FConsumerError(str(exc)) from exc

    def _guard_for(self, campaign_id: str, consumer: str) -> AI.AuditIsolationGuard:
        self._assert_not_baseline(campaign_id, consumer)
        allowed = {self.campaign_id(arm) for arm in self.ARMS}
        if not isinstance(campaign_id, str) or campaign_id not in allowed:
            raise B4FConsumerError(
                "campaign_id must be exactly b4f:<arm>:<this admission unit> for one of K/P/L/X")
        return self.guard(campaign_id)

    def guard(self, campaign_id: str) -> AI.AuditIsolationGuard:
        allowed = {self.campaign_id(arm) for arm in self.ARMS}
        if not isinstance(campaign_id, str) or campaign_id not in allowed:
            raise B4FConsumerError(
                "campaign_id must be exactly b4f:<arm>:<this admission unit> for one of K/P/L/X")
        if campaign_id not in self._guards:
            self._guards[campaign_id] = AI.AuditIsolationGuard(
                unit_id=self.admission_unit_id,
                admission_unit_id=self.admission_unit_id,
                campaign_id=campaign_id,
                attempt_id=self.attempt_id,
                unit_root=self.unit_root,
                policy=self.policy,
                prior_unit_roots=self.prior_unit_roots,
                prior_audit_roots=self.prior_audit_roots,
            )
        return self._guards[campaign_id]

    def _register_arm_roots(self) -> None:
        """Pre-register every arm directory to its canonical campaign."""
        unit_root = self.unit_root.resolve()
        for name in self.ROOT_NAMES:
            for arm in self.ARMS:
                arm_root = (unit_root / name / arm).resolve()
                self._path_owners[arm_root] = self.campaign_id(arm)
        for arm in self.ARMS:
            self._path_owners[(unit_root / arm).resolve()] = self.campaign_id(arm)
            self._path_owners[
                (unit_root / f"b4f:{arm}").resolve()] = self.campaign_id(arm)

    def _arm_root(self, resolved: Path) -> Path | None:
        """Return the campaign/arm-scoped directory containing ``resolved``."""
        unit_root = self.unit_root.resolve()
        try:
            rel = resolved.relative_to(unit_root)
        except ValueError:
            return None
        parts = rel.parts
        for index, part in enumerate(parts):
            if part in self.ARMS or part.startswith("b4f:"):
                return unit_root.joinpath(*parts[: index + 1])
        return None

    def _path_campaign_claim(
            self, resolved: Path) -> tuple[Path, str | None] | None:
        """Derive the canonical campaign encoded by an arm-directory component."""
        unit_root = self.unit_root.resolve()
        try:
            rel = resolved.resolve().relative_to(unit_root)
        except ValueError:
            return None
        for index, part in enumerate(rel.parts):
            if part in self.ARMS:
                arm_root = unit_root.joinpath(*rel.parts[: index + 1])
                return arm_root, self.campaign_id(part)
            if part.startswith("b4f:"):
                arm_root = unit_root.joinpath(*rel.parts[: index + 1])
                tokens = part.split(":")
                if len(tokens) >= 3 and tokens[0] == "b4f" and tokens[1] in self.ARMS:
                    return arm_root, f"b4f:{tokens[1]}:{':'.join(tokens[2:])}"
                if len(tokens) == 2 and tokens[1] in self.ARMS:
                    return arm_root, self.campaign_id(tokens[1])
                return arm_root, None
        return None

    def _record_owner(self, resolved: Path, campaign_id: str) -> None:
        self._path_owners[resolved] = campaign_id
        arm_root = self._arm_root(resolved)
        if arm_root is not None:
            self._path_owners[arm_root] = campaign_id

    def _check_path(self, campaign_id: str, path: str | Path, *,
                    write: bool, consumer: str) -> Path:
        guard = self._guard_for(campaign_id, consumer)
        resolved = Path(guard.check_write(path) if write else guard.check_read(path))
        # Cross-arm containment is structural: an arm/campaign directory
        # component must match the requesting campaign before any write.
        claim = self._path_campaign_claim(resolved)
        if claim is not None:
            claimed_root, claimed_campaign = claim
            if claimed_campaign != campaign_id:
                raise AI.AuditIsolationError(
                    f"cross-campaign directory access refused: {resolved} is under "
                    f"{claimed_root} belonging to {claimed_campaign}, not {campaign_id}")
        # Cross-arm containment is by directory: no campaign may read or write
        # another campaign's directory or anything beneath it.
        for owned, owner in list(self._path_owners.items()):
            if owner == campaign_id:
                continue
            if resolved == owned or resolved.is_relative_to(owned):
                raise AI.AuditIsolationError(
                    f"cross-campaign directory access refused: {resolved} is under "
                    f"{owned} owned by {owner}, not {campaign_id}")
        if write:
            self._record_owner(resolved, campaign_id)
        return resolved

    def campaign_limits(self, arm: str):
        from r1.c3 import b4f_guards as G
        cid = self.campaign_id(arm)
        if cid not in self._limits:
            self._limits[cid] = G.B4FCampaignLimits(
                cid, start_audit_counter=self._audit_fit_counter)
        return self._limits[cid]

    # ---- actual consumers (all go through the guard) ----
    def prepare_roots(self) -> dict[str, Path]:
        self._register_arm_roots()
        base = self.guard(self.campaign_id("K"))
        paths = {}
        for name in self.ROOT_NAMES:
            p = self.unit_root / name
            paths[name] = base.check_write(p)
            p.mkdir(parents=True, exist_ok=True)
        return paths

    def search_write(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=True, consumer="search")

    def search_read(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=False, consumer="search")

    def cache_write(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=True, consumer="search")

    def cache_read(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=False, consumer="search")

    def history_validate(self, campaign_id: str,
                         entries: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
        return self._guard_for(campaign_id, "history").validate_history(
            entries, unit_id=self.admission_unit_id,
            campaign_id=campaign_id, attempt_id=self.attempt_id)

    def history_write(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=True, consumer="history")

    def history_read(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=False, consumer="history")

    def audit_write(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=True, consumer="audit")

    def audit_read_search(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=False, consumer="audit")

    def audit_reuse_allowed(self, campaign_id: str, *, source_unit_id: str,
                            source_attempt_id: str, source_campaign_id: str,
                            same_tree: bool) -> bool:
        return self._guard_for(campaign_id, "audit").allow_audit_reuse(
            source_unit_id=source_unit_id, current_unit_id=self.admission_unit_id,
            source_attempt_id=source_attempt_id, current_attempt_id=self.attempt_id,
            source_campaign_id=source_campaign_id, current_campaign_id=campaign_id,
            same_tree=same_tree)

    def refit_write(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=True, consumer="refit")

    def refit_read_input(self, campaign_id: str, path: str | Path) -> Path:
        return self._check_path(campaign_id, path, write=False, consumer="refit")

    def scoring_join_baseline(self, identity: Mapping[str, Any]) -> B4FBaselineIdentity:
        if self.baseline_expected_sha256 is None:
            raise B4FConsumerError("no baseline identity digest is bound; scoring join refuses")
        try:
            C.assert_not_baseline_key(str(identity.get("separate_start_identity", "")), "scoring")
        except Exception:
            pass
        return B4FBaselineIdentity(identity=identity,
                                   expected_sha256=self.baseline_expected_sha256)
