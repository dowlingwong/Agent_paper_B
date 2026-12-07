"""Run and pair the two pinned Gemma CIFAR-10 development interfaces."""

import argparse
from pathlib import Path

from r1.scripts import qwen4_cifar_pilot as pilot

SPEC_DIR = pilot.ROOT / "docs/r1/proposals/cifar10_context_dev_20261207"
ORIGINAL_PILOT_SHA256 = "d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016"
MODEL = "gemma4_31b"
INTERFACES = ("original", "corrected")
CAMPAIGN_PATH = "src/autoresearch/trackg/campaign_v2_diff.py"


def load_pair(digests):
    paths = {arm: SPEC_DIR / f"SPEC_{arm.upper()}.json" for arm in INTERFACES}
    specs = {arm: pilot.read_pin(path, digests[arm]) for arm, path in paths.items()}
    original, corrected = (specs[arm] for arm in INTERFACES)
    if tuple(spec["interface"] for spec in (original, corrected)) != INTERFACES:
        raise ValueError("unexpected interface identity")
    historical = pilot.read_pin(pilot.SPEC, ORIGINAL_PILOT_SHA256)
    if (original["arms"] != {MODEL: historical["arms"][MODEL]}
            or any(original[key] != historical[key] for key in (
                "harness_base", "patch_sha256", "patched_files", "baseline_train_sha256", "settings",
                "gpu_model", "baseline_data_manifest_sha256", "validation_kit_frozen_sha256",
                "node", "scope", "train_steps", "candidate_timeout_census_seconds",
                "run_cap", "call_cap", "retry", "registered_sources", "additional_reserved_ranges",
                "prompt", "proposal_schema", "controller",
            ))):
        raise ValueError("original interface differs from the frozen Gemma pilot inputs")
    if (corrected != original | {"interface": "corrected", "patched_files": corrected["patched_files"],
                                 "context_patch_sha256": corrected["context_patch_sha256"]}
            or corrected["patched_files"] != original["patched_files"] | {
                CAMPAIGN_PATH: corrected["patched_files"][CAMPAIGN_PATH],
            }):
        raise ValueError("paired specs differ outside the recorded context patch")
    validation_patch = pilot.SPEC.with_name("validation_only.patch")
    if (pilot.sha(validation_patch) != original["patch_sha256"]
            or pilot.sha(SPEC_DIR / "context_only.patch") != corrected["context_patch_sha256"]):
        raise ValueError("paired harness patch bytes differ from the pinned specs")
    if (len(original["roots"]) != 8 or original["audit_pairs_per_arm"] != 10
            or any(len(root["audit_seeds"]) != 10 for root in original["roots"])):
        raise ValueError("expected eight paired starts with ten audits per start")
    seeds = pilot.check_namespaces(original)
    if set(pilot.namespace_seeds(original)) & set(pilot.namespace_seeds(historical)):
        raise ValueError("a new seed collides with the earlier CIFAR-10 pilot")
    return paths, original, seeds


def readout(spec, rows, digests):
    interfaces = {digest: arm for arm, digest in digests.items()}
    bound = []
    for row in rows:
        if (row["arm"] != MODEL or row["spec_sha256"] not in interfaces
                or row["schema"] != "qwen4-cifar10-attempt/1" or row["label_status"] != "development"):
            raise ValueError("foreign attempt in Gemma context readout")
        bound.append(row | {"arm": interfaces[row["spec_sha256"]]})
    paired = spec | {"arms": dict.fromkeys(INTERFACES)}
    result = pilot.readout(paired, bound, digests, contrast=("corrected", "original"), final_accuracy=True)
    return result | {"estimand": spec["estimand"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arm in INTERFACES:
        parser.add_argument(f"--{arm}-sha256", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check-pair")
    for arm in INTERFACES:
        commands.add_parser(arm).add_argument("pilot_args", nargs=argparse.REMAINDER)
    score = commands.add_parser("readout")
    score.add_argument("--attempt", nargs=2, action="append", metavar=("FILE", "SHA256"), required=True)
    score.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    digests = {arm: getattr(args, f"{arm}_sha256") for arm in INTERFACES}
    paths, spec, seeds = load_pair(digests)
    if args.command == "check-pair":
        print(f"{seeds} distinct seeds for eight paired starts; neither spec collides with prior assignments")
    elif args.command == "readout":
        rows = [pilot.read_pin(path, digest) for path, digest in args.attempt]
        pilot.save(args.out, readout(spec, rows, digests))
    else:
        first = args.pilot_args[:1]
        if first not in [["prepare-data"], ["run"]] or any(
            flag.startswith("--spec-") for flag in args.pilot_args
        ):
            parser.error("interface command expects prepare-data or run and their arguments")
        pilot.main(["--spec-sha256", digests[args.command], *args.pilot_args], spec_path=paths[args.command])


if __name__ == "__main__":
    main()
