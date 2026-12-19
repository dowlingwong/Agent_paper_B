"""§4F consumer isolation for arm outputs, caches, history/ledger, audits and refits.

Reuses the cleared ``r1.c3.d3c_audit_isolation`` module (exact rev-5 branch
content, sha256 ``0df87f3edd2705f1b7ff6fec8dc7d31748e6709ea670f062cffa9f033a725336``)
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

from r1.c3 import d3c_audit_isolation as AI


class B4FConsumerError(RuntimeError):
    """A §4F consumer request fails the launch-binding isolation contract."""


class B4FBaselineIdentity:
    """Interface for the shared baseline-fit identity supplied by Local -74 add. 5.

    The baseline fits carry a separate start and attempt identity; they are not
    campaign/attempt outputs of any arm.  Refit/search/audit readers never read
    them directly; only ``scoring_join_baseline`` accepts the identity at the
    scoring join after its digest matches the bound expectation.
    """

    SCHEMA = "b4f_shared_baseline_identity/v1"

    def __init__(self, *, identity: Mapping[str, Any], expected_sha256: str):
        if not isinstance(identity, Mapping):
            raise B4FConsumerError("baseline identity must be a mapping")
        if identity.get("schema") != self.SCHEMA:
            raise B4FConsumerError("baseline identity schema differs")
        start_identity = identity.get("separate_start_identity")
        attempt_identity = identity.get("separate_attempt_identity")
        if not start_identity or not attempt_identity:
            raise B4FConsumerError("baseline identity requires separate start and attempt identities")
        if identity.get("arm_campaign_output") is not False:
            raise B4FConsumerError("baseline identity must not be an arm campaign output")
        digest = identity.get("sha256")
        if not isinstance(digest, str) or len(digest) != 64:
            raise B4FConsumerError("baseline identity requires its 64-hex sha256")
        if digest != expected_sha256:
            raise B4FConsumerError("baseline identity digest differs from the bound expectation")
        self.identity = dict(identity)
        self.sha256 = digest

    def join_identity(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "separate_start_identity": self.identity["separate_start_identity"],
            "separate_attempt_identity": self.identity["separate_attempt_identity"],
            "arm_campaign_output": False,
            "sha256": self.sha256,
            "joined_at": "scoring_only",
        }


class B4FConsumerBoundary:
    """Per-attempt consumer boundary bound to the §4F isolation key."""

    ARMS = ("K", "P", "L", "X")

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

    def campaign_id(self, arm: str) -> str:
        if arm not in self.ARMS:
            raise B4FConsumerError(f"unknown §4F arm {arm!r}")
        return f"b4f:{arm}:{self.admission_unit_id}"

    def guard(self, campaign_id: str) -> AI.AuditIsolationGuard:
        if not isinstance(campaign_id, str) or not campaign_id.startswith("b4f:"):
            raise B4FConsumerError("campaign_id must be a b4f:<arm>:<unit_id> identity")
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

    def campaign_limits(self, arm: str):
        from r1.c3 import b4f_guards as G
        cid = self.campaign_id(arm)
        if cid not in self._limits:
            self._limits[cid] = G.B4FCampaignLimits(cid)
        return self._limits[cid]

    # ---- actual consumers (all go through the guard) ----
    def prepare_roots(self) -> dict[str, Path]:
        base = self.guard(self.campaign_id("K"))
        paths = {}
        for name in ("search", "cache", "ledger", "audits", "refits", "logs", "evidence"):
            p = self.unit_root / name
            paths[name] = base.check_write(p)
            p.mkdir(parents=True, exist_ok=True)
        return paths

    def search_write(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_write(path)

    def search_read(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_read(path)

    def cache_write(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_write(path)

    def cache_read(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_read(path)

    def history_validate(self, campaign_id: str,
                         entries: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
        return self.guard(campaign_id).validate_history(
            entries, unit_id=self.admission_unit_id,
            campaign_id=campaign_id, attempt_id=self.attempt_id)

    def history_write(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_write(path)

    def history_read(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_read(path)

    def audit_write(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_write(path)

    def audit_read_search(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_read(path)

    def audit_reuse_allowed(self, campaign_id: str, *, source_unit_id: str,
                            source_attempt_id: str, source_campaign_id: str,
                            same_tree: bool) -> bool:
        return self.guard(campaign_id).allow_audit_reuse(
            source_unit_id=source_unit_id, current_unit_id=self.admission_unit_id,
            source_attempt_id=source_attempt_id, current_attempt_id=self.attempt_id,
            source_campaign_id=source_campaign_id, current_campaign_id=campaign_id,
            same_tree=same_tree)

    def refit_write(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_write(path)

    def refit_read_input(self, campaign_id: str, path: str | Path) -> Path:
        return self.guard(campaign_id).check_read(path)

    def scoring_join_baseline(self, identity: Mapping[str, Any]) -> B4FBaselineIdentity:
        if self.baseline_expected_sha256 is None:
            raise B4FConsumerError("no baseline identity digest is bound; scoring join refuses")
        return B4FBaselineIdentity(identity=identity,
                                   expected_sha256=self.baseline_expected_sha256)
