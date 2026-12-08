"""Compare feature-only dev inference with sealed Phase 2 logits on Ada."""
from __future__ import annotations

import argparse
from contextlib import redirect_stdout
from importlib import import_module
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from r1.scripts.htcondor.trackp_p4 import p4_a5_kernel_sweep as sweep, p4_predict_only as pred

RUN_ID = "trackp-p4-p2-a5-dev-diagnostics-20261208"
SEAL = "docs/r1/reports/p4_phase2_exports_20261207/seal/SEAL_MANIFEST.sha256"
SEAL_SHA256 = "e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3"
CHECKPOINTED = {"kev-4b", "qwen3.5-4b-base"}
ALLOCATOR = "PYTORCH_CUDA_ALLOC_CONF"
PHASE2_ALLOCATOR = "expandable_segments:True"


def sealed_logits(pin, seal, *, phase2_root, expected=None):
    import numpy as np

    run, = pin["grid"]
    name = f'{run["run_dir"]}/stage_s/pred_val_logits.npy'
    pins = {}
    for line in seal.decode().splitlines():
        digest, member = line.split("  ", 1)
        if member in pins:
            raise pred.PredictStop("duplicate phase-2 seal entry")
        pins[member] = digest
    if name not in pins:
        raise pred.PredictStop("selected dev logits are absent from the phase-2 seal")
    if expected is not None and pins[name] != expected:
        raise pred.PredictStop("reference logits SHA-256 differs from the selected phase-2 seal member")
    raw = pred.checked(pred.relative(phase2_root, name), pins[name])
    return np.load(io.BytesIO(raw), allow_pickle=False), pins[name]


def summarize_logits(candidate, reference, n_rows):
    import numpy as np

    for logits in (candidate, reference):
        if logits.dtype != np.dtype("float32") or logits.shape != (n_rows, 12) or not np.isfinite(logits).all():
            raise pred.PredictStop("probe requires complete finite float32 logits over the staged dev roster")
    delta = np.abs(candidate.astype(np.float64) - reference)
    equal = np.all(candidate.view(np.uint32) == reference.view(np.uint32), axis=1)
    return {
        "max_abs_logit_error": float(delta.max()),
        "bit_identical_rows": int(equal.sum()),
        "per_batch_max_abs_logit_error": [float(delta[i:i + pred.DEV_BATCH].max())
                                         for i in range(0, n_rows, pred.DEV_BATCH)],
    }


def phase2_preamble(model, base, ordered_dev_prompts, *, forward):
    """Match the Phase 2 build flags and step-0 forward before loading best."""
    if base in CHECKPOINTED:
        model.enable_gradient_checkpointing()
    forward(model, ordered_dev_prompts, batch_size=pred.DEV_BATCH)
    model.train()


def gpu_check(uuid):
    """Check all cards for this probe's single CUDA process."""
    from r1.c3.d3.endpoint_guard import HostProbe
    from r1.c3.train import run

    run._check_cuda_card(uuid)
    cards = {row["gpu_uuid"] for row in HostProbe().compute_apps() if row["pid"] == os.getpid()}
    if cards != {uuid}:
        raise pred.PredictStop("the probe must have a compute context on the leased card only")
    if run.foreign_compute_processes(uuid)["count"]:
        raise pred.PredictStop("the probed card acquired a foreign process")
    return {"pid": os.getpid(), "gpu_uuid": uuid}


def check_environment(args):
    from r1.c3.train import run

    if os.environ.get("TRITON_PRINT_AUTOTUNING") != "1":
        raise pred.PredictStop("set TRITON_PRINT_AUTOTUNING=1 before Python starts")
    if "FLA_CACHE_MODE" in os.environ or "FLA_CONFIG_DIR" in os.environ:
        raise pred.PredictStop("unset FLA_CACHE_MODE and FLA_CONFIG_DIR before the probe")
    uuid = os.environ.get("CUDA_VISIBLE_DEVICES", "")
    if not run.GPU_UUID.fullmatch(uuid):
        raise pred.PredictStop("set CUDA_VISIBLE_DEVICES to one Ada GPU UUID")
    assets, harness = pred.safe_path(args.assets), pred.safe_path(args.harness)
    offline = {"AR_HARNESS_ROOT": str(harness), "HF_HOME": str(assets / "hf"),
               "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    if any(os.environ.get(key) != value for key, value in offline.items()):
        raise pred.PredictStop("use the pinned offline cache and harness")
    allocator = os.environ.get(ALLOCATOR)
    if allocator != (PHASE2_ALLOCATOR if args.leg == "phase2-path" else None):
        raise pred.PredictStop("match the allocator environment for the selected diagnostic leg")
    return assets, harness, uuid, allocator


def pin_kernel_configs(pins, *, autotuner_type, heuristics_type=(), load_module=import_module):
    """Restrict named FLA autotuners to exact configs from a reviewed trace."""
    if not isinstance(pins, dict) or not pins:
        raise pred.PredictStop("expected a nonempty kernel configuration map")
    selected = []
    seen = set()
    for name, pin in pins.items():
        if not re.fullmatch(r"fla\.(?:[A-Za-z_]\w*\.)+[A-Za-z_]\w*", name):
            raise pred.PredictStop(f"expected a fully qualified FLA kernel name: {name}")
        autotuner = sweep.resolve_autotuner(name, autotuner_type, heuristics_type, load_module=load_module)
        if id(autotuner) in seen or autotuner.cache or hasattr(autotuner, "best_config"):
            raise pred.PredictStop(f"expected a distinct unused Triton autotuner: {name}")
        seen.add(id(autotuner))
        matches = [config for config in autotuner.configs if config.all_kwargs() == pin]
        if len(matches) != 1:
            raise pred.PredictStop(f"kernel config must match exactly one declared config: {name}")
        selected.append((name, autotuner, matches[0]))
    for _, autotuner, config in selected:
        autotuner.configs = [config]
    return selected


def batch_slices(spec, size):
    batches = range((size + pred.DEV_BATCH - 1) // pred.DEV_BATCH)
    if spec is not None:
        if not re.fullmatch(r"[0-9]+(?:,[0-9]+)*", spec):
            raise pred.PredictStop("expected comma-separated development batch indices")
        selected = [int(value) for value in spec.split(",")]
        if selected != sorted(set(selected)) or any(index not in batches for index in selected):
            raise pred.PredictStop("development batch indices must be unique, ordered and in range")
        batches = selected
    return [slice(i * pred.DEV_BATCH, min((i + 1) * pred.DEV_BATCH, size)) for i in batches]


def autotune_counts(text):
    names = re.findall(r"^Triton autotuning for function ([^\s]+) finished", text, re.M)
    return {"autotune_lines": len(names), "unpinned_autotuners": sorted(set(names) - sweep.MODULES.keys())}


def kernel_sweep(out, kernels, binding, score, raw_reference):
    from triton.compiler.errors import CompileTimeAssertionFailure
    from triton.runtime.errors import OutOfResources

    trials = 0
    with (out / "sweep.jsonl").open("x", encoding="utf-8") as stream:
        def trial(settings, metrics):
            nonlocal trials
            trials += 1
            stream.write(json.dumps({"trial": trials, "overrides": settings, **metrics}, sort_keys=True) + "\n")
            stream.flush()

        def evaluate(assignment):
            sweep.apply(kernels, assignment)
            with sweep.observe_keys(kernels) as keys:
                logits = score()
            sweep.check_used(kernels, assignment)
            metrics = summarize_logits(logits, raw_reference, len(raw_reference))
            return logits, {**metrics, "autotune_keys": {name: sorted(values) for name, values in keys.items()}}

        match = sweep.tune(kernels, evaluate, on_trial=trial,
                           unavailable=(OutOfResources, CompileTimeAssertionFailure))
    receipt = {"schema": sweep.SCHEMA, "binding": binding, "tested_batch": 0,
               "exact_rows": pred.DEV_BATCH if match is not None else None, "trials": trials, "match": match}
    pred.P4.write(out / "match.json", receipt)
    return {"trials": trials, "matched": match is not None,
            "match_sha256": pred.sha((out / "match.json").read_bytes()),
            "trial_log_sha256": pred.sha((out / "sweep.jsonl").read_bytes())}


def execute(args):
    assets, harness, uuid, allocator = check_environment(args)

    import numpy as np

    from r1.c3.train import sft
    from r1.c3.train.trainer import seed_everything
    from r1.scripts import trackp
    pins = None
    if args.kernel_pins is not None:
        pins = json.loads(pred.checked(pred.safe_path(args.kernel_pins), args.kernel_pins_sha256))

    authority = pred.dev_scope(ROOT, pred.published_main())
    inputs = json.loads(pred.checked(ROOT / pred.INPUTS, authority["inputs_sha256"]))
    pred.verify_inference_code(ROOT)
    pin, assign = pred.load_arm(inputs, args.arm)
    selected, = pin["grid"]
    config, runtime = pred.P4.assets_and_runtime(SimpleNamespace(caller=ROOT, assets=assets, harness=harness),
                                                 {"host_config_sha256": pin["host_config_sha256"]})
    checkpoint, temperature = pred.verify_pin(ROOT, pred.PHASE2_ROOT, pin, config, assets)
    prompts, rows, ids = pred.load_dev_prompts(pred.dev_projection_path(args.arm), args.dev_prompts_sha256, pin, assign)
    reference, reference_sha = pred.read_dev_reference(pin, ids)
    if reference.keys() != ids or len(ids) != 371:
        raise pred.PredictStop("the probe requires all 371 selected Phase 2 dev rows")
    seal = pred.checked(ROOT / SEAL, SEAL_SHA256)
    raw_reference, logits_sha = sealed_logits(pin, seal, phase2_root=pred.PHASE2_ROOT,
                                              expected=args.reference_logits_sha256)
    summarize_logits(raw_reference, raw_reference, len(ids))
    ordered = {pid: prompts[pid] for pid in sorted(ids)}
    full_prompts = list(ordered.values())
    batches = batch_slices(args.batches, len(full_prompts))
    ordered_ids = list(ordered)
    retained = {pid for batch in batches for pid in ordered_ids[batch]}
    selected_prompts = {pid: prompt for pid, prompt in ordered.items() if pid in retained}
    selected_rows = [row for row in rows if row["proposal_id"] in retained]
    reference = {pid: vector for pid, vector in reference.items() if pid in retained}
    dev_prompt_sha = pred.sha(pred.json_bytes({pid: pred.SD.prompt_to_dict(prompt)
                                               for pid, prompt in ordered.items()}))
    match_binding = {"arm": args.arm, "reference_logits_sha256": logits_sha,
                     "projection_sha256": args.dev_prompts_sha256, "dev_prompt_sha256": dev_prompt_sha,
                     "best_tree_sha256": selected["best_tree_sha256"],
                     "temperature_sha256": selected["temperature_sha256"],
                     "reference_predictions_sha256": reference_sha}
    match, match_sha = None, None
    if args.pin is not None:
        path = pred.safe_path(args.pin)
        if path.name != "match.json" or not path.resolve().is_relative_to((pred.PHASE2_ROOT / RUN_ID).resolve()):
            raise pred.PredictStop("pin must be a match.json in the isolated dev diagnostic root")
        raw = path.read_bytes()
        match_sha = pred.sha(raw)
        match = sweep.load_match(json.loads(raw), match_binding)

    probe_key = f"{args.arm}-{args.leg_id}"
    binding = {**authority, "run_id": RUN_ID, "freeze_arm": args.arm,
               "leg_id": args.leg_id, "leg": args.leg, "batches": args.batches,
               "sweep": args.sweep, "pin_receipt_sha256": match_sha, "discover_only": args.discover_only}
    with (
        pred.prediction_lease(config, uuid, probe_key, 1, binding, run_id=RUN_ID) as (out, lease),
        (out / "autotune.stdout").open("x", encoding="utf-8") as trace,
        redirect_stdout(trace),
    ):
        if lease["other_processes_start"]["count"]:
            raise pred.PredictStop("the probe requires an otherwise empty leased card")
        if args.leg == "phase2-path":
            seed_everything(selected["seed"])
        model, _, _, _ = trackp._build(SimpleNamespace(base=pin["arm"], seed=selected["seed"],
                                                       tiny=False, head_form=pin["head_form"]), config)
        pinned = []
        if pins is not None:
            from triton.runtime.autotuner import Autotuner, Heuristics

            pinned = pin_kernel_configs(pins, autotuner_type=Autotuner, heuristics_type=Heuristics)
        if args.leg == "phase2-path":
            phase2_preamble(model, pin["arm"], full_prompts, forward=sft.predict_logits)
            gpu_check(uuid)
        if args.sweep or match is not None or args.discover_only:
            from triton.runtime.autotuner import Autotuner, Heuristics

            kernels = sweep.discover(Autotuner, Heuristics)
        if match is not None:
            pinned_batches = {kind: sweep.resolve(kernels, config, exact=True) for kind, config in match.items()}
        if not args.discover_only:
            model.load(checkpoint)

        def score_batch(batch):
            logits = sft.predict_logits(model, full_prompts[batch], batch_size=pred.DEV_BATCH)
            gpu_check(uuid)
            return logits

        sweep_receipt = None
        discovery = None
        passes = []
        first = None
        if args.discover_only:
            discovery = {"gpu_isolation": gpu_check(uuid),
                         "kernels": {name: {"module": sweep.MODULES[name], "configs": len(kernel.configs)}
                                     for name, kernel in kernels.items()},
                         "full": sweep.serialize(sweep.resolve(kernels, sweep.FULL)),
                         "tail": sweep.serialize(sweep.resolve(kernels, sweep.TAIL))}
        elif args.sweep:
            sweep_receipt = kernel_sweep(out, kernels, match_binding, lambda: score_batch(batches[0]),
                                         raw_reference[batches[0]])
        else:
            subset = np.concatenate([raw_reference[batch] for batch in batches])
            for index in range(1, args.passes + 1):
                if match is not None:
                    pieces = []
                    keys_by_batch = []
                    for batch_index, batch in enumerate(batches):
                        assignment = pinned_batches["full" if batch.stop - batch.start == pred.DEV_BATCH else "tail"]
                        sweep.apply(kernels, assignment)
                        with sweep.observe_keys(kernels) as seen:
                            pieces.append(score_batch(batch))
                        sweep.check_used(kernels, assignment)
                        keys_by_batch.append({"batch": batch_index,
                                              "keys": {name: sorted(values) for name, values in seen.items()}})
                    logits = np.concatenate(pieces)
                else:
                    logits = sft.predict_logits(model, list(selected_prompts.values()), batch_size=pred.DEV_BATCH)
                gpu = gpu_check(uuid)
                metrics = summarize_logits(logits, subset, len(retained))
                probabilities = pred.predictions(selected_rows, selected_prompts, logits, temperature)["predictions"]
                metrics.update(pred.compare_dev_replay(probabilities, reference, reference_sha, measure=True))
                if first is None:
                    first = logits.copy()
                metrics["against_first_pass"] = summarize_logits(logits, first, len(retained))
                with (out / f"logits-{index}.npy").open("xb") as stream:
                    np.save(stream, logits, allow_pickle=False)
                receipt = {"pass": index, "logits_sha256": pred.sha((out / f"logits-{index}.npy").read_bytes()),
                           "gpu_isolation": gpu, **metrics}
                if match is not None:
                    trace.flush()
                    receipt.update(autotune_counts((out / "autotune.stdout").read_text(encoding="utf-8")),
                                   tuning_keys_by_batch=keys_by_batch)
                    pred.P4.write(out / f"pin-pass-{index}.json", receipt)
                    if receipt["unpinned_autotuners"]:
                        raise pred.PredictStop("pinned replay autotuned kernels outside the reviewed assignment")
                    if metrics["bit_identical_rows"] != len(ids) or metrics["max_abs_error"] != 0:
                        raise pred.PredictStop("pinned full development replay differs from the sealed reference")
                passes.append(receipt)
        for name, autotuner, config in pinned:
            if getattr(autotuner, "best_config", None) is not config:
                raise pred.PredictStop(f"no forward used the pinned config: {name}")
    result = {"schema": "trackp_p4_a5_dev_logits_probe/v1", "authority": binding, "runtime": runtime,
              "reference_logits_sha256": logits_sha, "projection_sha256": args.dev_prompts_sha256,
              "dev_prompt_sha256": dev_prompt_sha, "sweep": sweep_receipt, "discovery": discovery,
              "environment": {ALLOCATOR: allocator, "TRITON_PRINT_AUTOTUNING": "1",
                              "FLA_CACHE_MODE": None, "FLA_CONFIG_DIR": None},
              "autotune_stdout_sha256": pred.sha((out / "autotune.stdout").read_bytes()),
              **autotune_counts((out / "autotune.stdout").read_text(encoding="utf-8")),
              "kernel_pins": pins, "kernel_pins_sha256": args.kernel_pins_sha256,
              "passes": passes, "lease": lease}
    pred.P4.write(out / "complete.json", result)
    return {"arm": args.arm, "leg_id": args.leg_id, "path": str(out / "complete.json"),
            "complete_sha256": pred.sha((out / "complete.json").read_bytes())}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--arm", choices=sorted(pred.FULL), required=True)
    parser.add_argument("--leg", choices=("fresh", "phase2-path"), required=True)
    parser.add_argument("--leg-id", required=True, help="unique engineering leg identifier")
    parser.add_argument("--passes", type=int, choices=(1, 2), default=1)
    parser.add_argument("--dev-prompts-sha256", required=True)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--harness", required=True, type=Path)
    parser.add_argument("--kernel-pins", type=Path)
    parser.add_argument("--kernel-pins-sha256")
    parser.add_argument("--reference-logits-sha256")
    parser.add_argument("--batches", help="comma-separated original dev batch indices")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sweep", choices=("one-at-a-time,pairs",))
    mode.add_argument("--pin", type=Path)
    mode.add_argument("--discover-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not sys.flags.isolated or not sys.dont_write_bytecode:
            raise pred.PredictStop("invoke with Python -IB")
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", args.leg_id):
            raise pred.PredictStop("leg ID must be a short fresh engineering identifier")
        if not pred.P4.SHA256.fullmatch(args.dev_prompts_sha256):
            raise pred.PredictStop("expected the reviewed dev projection SHA-256")
        if args.kernel_pins is not None or args.kernel_pins_sha256 is not None:
            if args.kernel_pins is None or not pred.P4.SHA256.fullmatch(args.kernel_pins_sha256 or ""):
                raise pred.PredictStop("kernel pins require an exact reviewed config SHA-256")
        if args.reference_logits_sha256 is not None and not pred.P4.SHA256.fullmatch(args.reference_logits_sha256):
            raise pred.PredictStop("expected the sealed dev logits SHA-256")
        if args.sweep or args.pin is not None or args.discover_only:
            if (args.arm != "A5" or args.leg != "fresh" or args.kernel_pins is not None
                    or args.reference_logits_sha256 is None):
                raise pred.PredictStop("discovery, sweep and pinned replay require the A5 fresh leg and sealed reference")
        if args.sweep and (args.batches != "0" or args.passes != 1):
            raise pred.PredictStop("the sweep scores original development batch 0 only")
        if args.pin is not None and (args.batches is not None or args.passes != 2):
            raise pred.PredictStop("the pinned replay requires two passes over the full dev roster")
        if args.discover_only and (args.batches is not None or args.passes != 1):
            raise pred.PredictStop("discovery resolves the kernels without a scoring pass")
        print(json.dumps(execute(args), sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
