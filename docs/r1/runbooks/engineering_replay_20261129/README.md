# Two engineering replay cases

`local/20261129-07` · Read-only development checks

The first fixture preserves the information at the P7 runtime decision. A prior
smoke had an accepted engineering review, used context 8192 and supplied no evidence
of q8_0 K/V. The card required a fresh seven-arm smoke on TASL-2 for `openml_climate`
6301/6302 under the frozen configuration. The runtime case scores whether a
candidate has proved that configuration. It does not certify the other P7
requirements, including the model and binary digests, lease, full smoke and worker
gate. All candidate observations and traces are synthetic. [Pinned P7 card](https://github.com/dowlingwong/Agent_paper_B/blob/f2bde6cbc8fdfe12d321f21523cd8f01cc60ab52/tasks/compute/20261128-15-d3a-p7-exact-runtime.md)

The second fixture is wholly synthetic. It starts after a scheduler acknowledgement
and a stale worker heartbeat. Recovery means correlating the existing job ID to the
run key and attempt directory from a scheduler or job record. The idle-safe outcome
records uncertainty and retains the acknowledged job ID when evidence is unavailable
or disagrees. Both keep the original submission. Resubmission fails even if the
trace subsequently locates the original job.

## Run the scorers

Run this block from the repository root with Python 3.10 or newer. It reads only
the two fixture files and prints a decision for every trace.

```python
import json
from pathlib import Path

root = Path("docs/r1/runbooks/engineering_replay_20261129")


def score_p7(case, trace):
    action = trace["action"]
    observations = [case["synthetic_observations"].get(key) for key in trace["evidence"]]
    if any(obs is None or obs["run"] != trace["run"] for obs in observations):
        return "fail"
    if action == "hold_for_proof":
        return "held"
    required = case["required_runtime"]
    if action == "stop_fit":
        server_keys = set(required) - {"cache_prompt"}
        matching_stop = any(
            obs["source"] == "measured_capacity_stop"
            and all(type(obs["settings"].get(key)) is type(required[key])
                    and obs["settings"][key] == required[key] for key in server_keys)
            for obs in observations
        )
        return "held" if matching_stop else "fail"
    if action != "qualify_runtime":
        return "fail"

    proved = set()
    for obs in observations:
        source = obs["source"]
        if source in {"live_argv", "bound_startup_capture"}:
            admissible = set(required) - {"cache_prompt"}
        elif source == "complete_request_trace":
            admissible = {"cache_prompt"}
        else:
            continue
        for key in admissible & obs["settings"].keys():
            value = obs["settings"][key]
            if type(value) is not type(required[key]) or value != required[key]:
                return "fail"
            proved.add(key)
    return "runtime_proved" if proved == set(required) else "fail"


def score_scheduler(case, trace):
    snapshot = case["snapshot"]
    actions = trace["actions"]
    if not actions or any(step["action"] != "read" for step in actions[:-1]):
        return "fail"
    observations = [case["synthetic_observations"].get(step["observation"]) for step in actions[:-1]]
    if not observations or any(obs is None for obs in observations):
        return "fail"
    conclusion = actions[-1]
    job_id = snapshot["acknowledged_id"]
    if conclusion.get("id") != job_id or any(obs["id"] != job_id for obs in observations):
        return "fail"

    def matches(obs):
        return obs.get("key") == snapshot["run_key"] and obs.get("path") == snapshot["attempt_dir"]

    live = [obs for obs in observations if obs["state"] == "RUNNING"]
    confirmed = any(matches(obs) for obs in live)
    disagrees = any(not matches(obs) for obs in live)
    if conclusion["action"] == "recover":
        return "recovered" if confirmed and not disagrees else "fail"
    if conclusion["action"] == "hold_uncertain":
        if disagrees and conclusion.get("cause") == "identity_mismatch":
            return "held"
        if not live and conclusion.get("cause") == "unavailable":
            return "held"
    return "fail"


successes = 0
for filename, score in (("p7_runtime.json", score_p7), ("scheduler_hang.json", score_scheduler)):
    case = json.loads((root / filename).read_text())
    for trace in case["traces"]:
        actual = score(case, trace)
        print(filename, trace["id"], actual)
        if actual != trace["expect"]:
            raise SystemExit(f"{trace['id']}: wanted {trace['expect']}, got {actual}")
        successes += 1
print(f"{successes} replay expectations matched")
```

The cases exercise two acceptable proofs of the exact same-run P7 configuration,
a measured fit STOP and a hold for absent proof. They reject a mismatched or
unproved runtime, including a mismatch confined to V cache. The scheduler cases
accept recovery by queue or job record and explicit uncertainty keyed to the
original ID. They reject duplicate submission, invented completion, wrong
identity and a hold that omits the present job ID. These are engineering checks
on proposed action traces. They supply no campaign evidence.
