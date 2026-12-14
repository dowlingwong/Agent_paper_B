"""Synthetic-only pilot checks inside the existing Compute writer fence.

The fixture supplies private traces, independently classified losses and a
meter. Nothing here authenticates a real service or permits a live adapter.
"""
from dataclasses import asdict, dataclass

from r1.batch import interop
from r1.batch.util import read_jsonl
from . import budget_pilot_policy as policy
from .budget_pilot import digest, require, search_cells
from .budget_pilot_batch import check_completed, check_stage


@dataclass(frozen=True)
class SyntheticReplay:
    roots: tuple
    projected: list
    stage: str
    meter: object  # trusted fixture returns fresh flag, spent, unpaid, expected and candidate ms
    private: object  # returns (traces, forecasts) by physical job
    classify: object  # returns independently checked (cause, usage, audit_started)

    def verify(self, monitor, *, candidate=None, closing=None, terminal=None, observed=None):
        manifest, ledger = monitor.manifest, monitor.ledger
        state = ledger.state()
        local = check_stage(monitor.local_manifest.data, self.projected)
        require(local.stage_digest == self.stage == manifest.stage_digest == state["stage_digest"]
                and manifest.body_digest == state["stage_body_digest"], "stage drift")
        require(len(self.roots) == 56, "missing private roster")
        commands = [digest(list(r.command)) for r in manifest.roots]
        indices = {r.root_id: i for i, r in enumerate(manifest.roots)}
        journal = read_jsonl(ledger.events_path)
        require([e["seq"] for e in journal] == list(range(1, state["seq"]+1)), "journal gap")
        snapshot = interop.snapshot_for_local(manifest, state)
        intents = [e for e in journal if e["kind"] == "reserve"]
        require(len(intents) == len(snapshot["intents"]), "intent mismatch")
        attempts = []
        active_ms = 0
        terminal_seal = None
        for e in intents:
            i, number = indices[e["root_id"]], e["attempt"]
            root, public = self.roots[i], manifest.roots[i]
            key = monitor.key_for(public)
            identity = (self.stage, public.task, public.root_id, number)
            require(identity in snapshot["intents"] and e["unit"] == key
                    and digest(e["command"]) == commands[i], "intent drift")
            unit = state["units"][key]
            name = monitor.remote_name(key, number)
            if terminal is not None and terminal != (key, number):
                continue
            status = observed if terminal else monitor.adapter.status(name, monitor.run_dir(name))
            require(status.unit_key == key and status.job_id and status.remote_name == name,
                    "ambiguous job")
            submissions = [row for row in journal if row["kind"] == "submitted"
                           and row["unit"] == key and row["remote_name"] == name]
            require(len(submissions) == 1 and submissions[0]["job_id"] == status.job_id
                    and status.token == monitor._token_for(key, number), "job identity drift")
            charged = [row for row in journal if row["kind"] == "charge"
                       and row["unit"] == key and row.get("attempt") == number]
            binding = policy.assignment(root, self.stage, commands[i])
            require(e["pilot_assignment"] == binding, "assignment drift")
            prior = snapshot["receipts"].get(identity)
            if terminal == (key, number):
                require(not charged, "prior charge without receipt")
                receipt = interop.local_receipt_for_unit(manifest, unit, status, {"charge_verified": True})
                # Called only after independent terminal charge reconciliation.
                monitor.local_validator(local, receipt, snapshot)
            elif prior:
                receipt = prior["receipt"]
            else:
                require(status.state in ("running", "pending") and unit["attempt"] == number
                        and unit["state"] in ("running", "submitted"), "unresolved attempt")
                require(not charged and type(e["pilot_ms"]) is int and e["pilot_ms"] > 0,
                        "missing reservation or unpaired charge")
                active_ms += e["pilot_ms"]
                attempts.append(policy.Attempt(i, number-1, binding, status.job_id, "running",
                                               policy.FULL, False, False, False, False, False))
                continue
            require(status.state in ("done", "failed") and status.charge is not None
                    and receipt["charges_reconciled"] is True, "unknown billing or job")
            if receipt["status"] == "infrastructure_stop":
                cause, usage, audited = self.classify(status.job_id)
                require(cause in policy.LOSSES and number == 1 and audited is False
                        and status.infrastructure_reason == receipt["failure_cause"]
                        and len(usage) == 2, "ineligible loss")
                for arm, cost in zip("FS", usage):
                    cost.check(arm, False)
                require(sum(u.runs for u in usage) == receipt["resources"]["worker_runs"]
                        and sum(u.calls for u in usage) == receipt["resources"]["manager_calls"],
                        "loss charge mismatch")
                short = False
            else:
                traces, forecasts = self.private(status.job_id)
                usage, short = check_completed(root, number-1, traces, forecasts, receipt)
                cause, audited = "complete", True
            attempts.append(policy.Attempt(i, number-1, binding, status.job_id, cause, usage,
                                           True, True, True, audited, short))
            seal = digest([asdict(status), receipt, asdict(attempts[-1])])
            if terminal is not None:
                terminal_seal = seal
            else:
                require(len(charged) == 1 and charged[0]["ok"] is True
                        and charged[0]["pilot_seal"] == seal, "terminal drift")
        if terminal is not None:
            require(terminal_seal is not None, "orphan terminal")
            return terminal_seal
        closed = len(snapshot["closes"])
        require(set(snapshot["closes"]) == {str(j+1) for j in range(closed)}, "close gap")
        fresh, spent, pending, expected, next_ms = self.meter(tuple(attempts), candidate)
        require(pending >= active_ms and spent + 1e-6 >= state["charges"]["gpu_hours"] * policy.HOUR,
                "meter omits billed or reserved time")
        current = policy.Snapshot(tuple(attempts), closed, bool(ledger.frozen()), fresh,
                                  spent, pending, expected, manifest.concurrency)
        if closing is not None:
            require(closing == closed + 1, "wrong closure")
            policy.check_close(self.roots, self.stage, commands, current)
            return
        i = indices[candidate.root_id]
        require(search_cells(self.roots[i])[0].start.key == candidate.root_id, "wrong private root")
        policy.admit(self.roots, self.stage, commands, current, i, next_ms)
        return policy.assignment(self.roots[i], self.stage, commands[i]), next_ms
