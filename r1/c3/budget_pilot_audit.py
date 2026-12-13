"""Private audit adapter for the external budget pilot. No search process imports it."""
from r1.c3.budget_pilot import require, seed, valid_hash
from r1.c3.d3 import audit
from r1.c3.d3.snapshots import config_sha256


def audit_cell(cell, start, terminal, terminal_sha256, audit_seeds, runner):
    """Run in the separate auditor. Return private pairs separately from values-free receipts."""
    seeds = tuple(map(seed, audit_seeds))
    require(len(set(seeds)) == len(seeds) == 10, "ten fresh seeds required")
    require(config_sha256(start) == cell.start.start_sha256 and config_sha256(terminal) == terminal_sha256,
            "audit configuration drift")
    records, private = [], {}
    for endpoint, files in (("start", start), ("terminal", terminal)):
        private[endpoint] = {}
        for s in seeds:
            # Request one fit at a time so an invalid seed stops the unit immediately.
            result = audit.audit_config(cell.start.node, dict(files), (s,), runner, cache=None)[s]
            require(type(result.seed) is int and result.cached is False and valid_hash(result.run_sha256),
                    "unverified audit fit")
            records.append(dict(cell=cell.key, endpoint=endpoint, config=config_sha256(files),
                                seed=s, run_sha256=result.run_sha256, valid=True))
            private[endpoint][s] = result.metric
    if terminal_sha256 == cell.start.start_sha256:
        require(private["start"] == private["terminal"], "unchanged start failed replay")
    return records, private
