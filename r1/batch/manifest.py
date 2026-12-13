"""Stage manifest for the batch host adapter.

The manifest is the adapter's contract with the Coordinator-approved stage.
Local owns the manifest/ledger/validator unit; this module deliberately keeps the
schema small and exposes ``load``/``validate`` so Local's validator can replace
or wrap it without changing the monitor.  The interchange schema is documented
in ``docs/r1/reports/batch_adapter_20261213/SCHEMA.md`` (delivered with the
card) and in the card report.

Nothing here grants a stage: ``authorization.authorized`` is a claim the
Coordinator records in the reviewed manifest, and the monitor refuses a manifest
whose authorization block is absent.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .util import canonical_json, sha256_bytes, sha256_file

SCHEMA = "r1.batch.stage/v1"

# BATCH_EXECUTION §1 exclusions: a scheduler must never be able to reach these
# paths.  The check normalises case and punctuation, so ``r1.c3``,
# ``r1/c3`` and a split ``'r1.c' + '3'`` are the same token, and it scans the
# command, every root field that can reach a shell or a path, and the host
# block, before any ledger event is written.
FORBIDDEN_STEMS = (
    "r1c3release",
    "releasepy",
    "release",
    "c1rates",
    "gateread",
    "scorepublic",
    "scoreprivate",
    "a4preselect",
    "sealed",
    "unblind",
    "r1c3",
    "r1c1",
    "r1gate",
    "r1scoring",
)
# B5: device/module basenames that reach the real gate, freeze and analysis
# code even when the literal ``r1/c3`` prefix is hidden by a symlink or a bare
# stem.  Matched on the final path component only, so an unrelated temporary
# directory whose name happens to contain "freeze" is not refused.
FORBIDDEN_BASENAME_STEMS = ("gate", "freeze", "analysis")
FORBIDDEN_ARGUMENT_TOKENS = {
    "release", "gate", "c1", "scoring", "score", "analysis", "publication",
    "sealed", "unblind", "blind", "freeze", "formalread", "onewrite", "oneread",
    "d3csmoke", "d3cengineeringsmoke", "armsfreeze", "modelfreeze", "testrelease",
    "blindedscoring", "c1chainrebind", "gateread", "preregisteredgate",
}
FORBIDDEN_COMPACT_ARGUMENT_PREFIXES = (
    "analysis", "scoring", "release", "publication", "sealed", "unblind", "blind",
    "freeze", "c1", "formalread", "onewrite", "oneread", "d3csmoke",
    "d3cengineeringsmoke", "armsfreeze", "modelfreeze", "testrelease",
    "blindedscoring", "c1chainrebind", "gateread", "preregisteredgate",
)
INFRA_REASONS = frozenset(
    {
        "infrastructure_ssh",
        "infrastructure_node",
        "infrastructure_card",
        "infrastructure_disk",
        "infrastructure_scheduler",
        "infrastructure_lost_ack",
    }
)


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class CommandSpec:
    """The exact command the validator approved and the script it will run."""

    command: tuple[str, ...]
    script_index: int
    script_sha256: str
    executable_sha256: str = ""


@dataclass(frozen=True)
class Root:
    root_id: str
    command: tuple[str, ...]
    task: str | None = None
    arm: str = "default"
    repeat: int = 0
    seed: int | None = None
    reserved_bytes: int = 0
    peak_bytes: int = 0
    gpu_uuid: str | None = None
    gpu_hours: float = 0.0
    cpu_hours: float = 0.0
    money_cny: float = 0.0
    script_index: int = 1
    script_sha256: str = ""
    executable_sha256: str = ""
    # Integration with Local's manifest: one Compute root is one indivisible
    # Local root (all of its children run inside this unit).  ``local`` carries
    # the accepted Local root verbatim so the receipt can be projected back.
    local: dict | None = None
    worker: str | None = None
    arms: tuple[str, ...] = ()
    tokens: float = 0.0
    device_hours: float | None = None
    money_usd: float = 0.0


@dataclass(frozen=True)
class StageManifest:
    stage_id: str
    stage_digest: str
    roots: tuple[Root, ...]
    host: dict
    batch_size: int
    concurrency: int
    caps: dict
    retry: dict
    authorization: dict
    accounting: dict
    body_digest: str
    stop: dict = field(default_factory=dict)
    pins: dict = field(default_factory=dict)
    batch_boundaries: tuple[str, ...] = ()

    def root(self, root_id: str) -> Root:
        for root in self.roots:
            if root.root_id == root_id:
                return root
        raise KeyError(root_id)


def _need(obj: dict, key: str, kind: type | tuple[type, ...], where: str) -> Any:
    if key not in obj:
        raise ManifestError(f"{where}: missing {key!r}")
    value = obj[key]
    if not isinstance(value, kind):
        raise ManifestError(f"{where}: {key!r} must be {kind}, got {type(value).__name__}")
    return value


def _forbidden_in(value: str) -> str | None:
    normalised = re.sub(r"[^a-z0-9]+", "", value.lower())
    for stem in FORBIDDEN_STEMS:
        if stem in normalised:
            return stem
    return None


def _check_text(value: str, where: str, what: str) -> None:
    if not value.isascii():
        raise ManifestError(f"{where}: {what} must use ASCII text; Unicode confusables are refused")
    stem = _forbidden_in(value)
    if stem is not None:
        raise ManifestError(
            f"{where}: {what} names the excluded path {stem!r}; batch execution may not reach "
            "release, gate, C1, scoring, unblinding or sealed data"
        )


def _check_basename(value: str, where: str, what: str) -> None:
    # Tokenise the basename before normalising: ``d3_analysis``, ``arms_freeze``
    # and ``gate`` are excluded, while an unrelated ``aggregate`` is not.
    base = Path(value).stem.lower()
    tokens = [token for token in re.split(r"[^a-z0-9]+", base) if token]
    for forbidden in FORBIDDEN_BASENAME_STEMS:
        if forbidden in tokens:
            raise ManifestError(
                f"{where}: {what} {value!r} names the excluded {forbidden!r} module; batch execution "
                "may not reach gate, freeze or analysis code"
            )


def _check_argument(value: str, where: str) -> None:
    # Paths are already checked literally, after symlink resolution and by
    # basename. Scan every non-path argument for operation names.
    if "/" in value or "\\" in value:
        return
    normalised = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    tokens = set(re.sub(r"[^a-z0-9]+", "_", normalised.casefold()).strip("_").split("_"))
    compact = re.sub(r"[^a-z0-9]+", "", value.casefold())
    forbidden = sorted(token for token in tokens if token in FORBIDDEN_ARGUMENT_TOKENS)
    forbidden += [token for token in FORBIDDEN_ARGUMENT_TOKENS if token == compact]
    forbidden += [prefix for prefix in FORBIDDEN_COMPACT_ARGUMENT_PREFIXES if compact.startswith(prefix)]
    if forbidden:
        raise ManifestError(
            f"{where}: command argument names excluded operation {forbidden[0]!r}; batch execution may not reach "
            "release, gate, C1, scoring, analysis, publication or sealed data"
        )


def _repo_root() -> Path:
    # r1/batch/manifest.py -> r1/batch -> r1 -> checkout root.
    return Path(__file__).resolve().parents[2]


def _check_root(value: str, where: str, what: str) -> Path:
    """Check a stage root literally and after symlink resolution (B5).

    A symlinked or over-broad root turns the per-unit confinement into an
    arbitrary-path allowlist.  Refuse symlinks, ``/``, the home directory, the
    research checkout itself and every ancestor of it, then scan the resolved
    spelling too.
    """
    _check_text(value, where, what)
    _check_basename(value, where, what)
    path = Path(value)
    if path.is_symlink():
        raise ManifestError(f"{where}: {what} {value!r} must not be a symlink")
    try:
        resolved = path.resolve()
    except OSError as exc:
        raise ManifestError(f"{where}: {what} {value!r} cannot be resolved: {exc}") from exc
    _check_text(str(resolved), where, what)
    _check_basename(str(resolved), where, what)
    if resolved == Path("/"):
        raise ManifestError(f"{where}: {what} must not be the filesystem root")
    if resolved == Path.home():
        raise ManifestError(f"{where}: {what} must not be the home directory")
    # m1: a stage root inside any Git work tree can add the checkout to
    # sys.path and import the excluded modules.  Refuse a root that is itself a
    # work-tree root, contains ``r1/c3``, or lies anywhere under a work tree.
    if (resolved / ".git").exists():
        raise ManifestError(
            f"{where}: {what} {value!r} is a Git work-tree root; a stage root must be a "
            "dedicated directory outside every checkout"
        )
    if (resolved / "r1" / "c3").exists():
        raise ManifestError(
            f"{where}: {what} {value!r} contains r1/c3; a stage root must not expose the "
            "release/gate package"
        )
    cursor = resolved
    while True:
        if (cursor / ".git").exists():
            raise ManifestError(
                f"{where}: {what} {value!r} lies inside the Git work tree {cursor}; a stage "
                "root must be a dedicated directory outside every checkout"
            )
        if cursor == cursor.parent:
            break
        cursor = cursor.parent
    repo = _repo_root()
    if resolved == repo or repo.is_relative_to(resolved):
        raise ManifestError(
            f"{where}: {what} {value!r} resolves to {resolved} and is the research checkout or "
            "an ancestor of it; a stage root must be a dedicated directory"
        )
    return resolved


SHELL_EXECUTABLES = frozenset({"sh", "bash", "zsh", "dash", "ksh"})
INLINE_EXECUTABLES = frozenset({"python", "python3", "python3.11", "perl", "ruby", "node", "nodejs"})
SCRIPT_SUFFIXES = (".py", ".sh", ".bash", ".zsh", ".pl", ".rb", ".js", ".mjs", ".cjs")
# A literal denylist cannot see through ``python -c`` / ``bash -lc`` /
# ``base64`` payloads.  Refuse inline-code flags for interpreters and shells,
# and confine every script path to the stage's own run/code roots.  The command
# itself is still scanned by ``_check_text`` so a literal protected name is
# refused even when it appears in a script path.
INLINE_FLAGS = frozenset({"-c", "-lc", "-ec", "-xc", "-e", "-E", "-p", "-m", "--command", "--eval", "--module"})
# The scheduler may only start a *stage-local script* through one of these
# interpreters/shells.  A denylist of script paths cannot see through a program
# that takes an embedded command (awk, ssh, env, xargs, find, make, ...), so the
# executable itself is allowlisted.  The script argument is then confined to the
# stage's run/code roots after symlink resolution.
ALLOWED_EXECUTABLES = frozenset({"python", "python3", "python3.10", "python3.11", "python3.12", "bash", "sh", "dash", "zsh"})


def _is_under(path: str, root: str) -> bool:
    try:
        return Path(path).resolve().is_relative_to(Path(root).resolve())
    except (OSError, ValueError):
        return False


SAFE_INTERPRETER_FLAGS = frozenset({"-u", "-B", "-O", "-OO", "-S", "-q", "-v", "-I"})
SAFE_SHELL_FLAGS = frozenset({"-u", "-e", "-x", "-v", "-n"})


def _check_command(command: Any, where: str, allowed_roots: tuple[str, ...] = ()) -> CommandSpec:
    if not isinstance(command, (list, tuple)) or not command or not all(isinstance(p, str) and p for p in command):
        raise ManifestError(f"{where}: command must be a non-empty list of non-empty strings")
    if any("\x00" in p or "\n" in p for p in command):
        raise ManifestError(f"{where}: command contains a control character")
    _check_text(" ".join(command), where, "command")
    for argument in command:
        _check_argument(argument, where)
    exe = Path(command[0]).name
    if exe not in ALLOWED_EXECUTABLES:
        raise ManifestError(
            f"{where}: executable {exe!r} is not on the stage allowlist; only "
            f"{', '.join(sorted(ALLOWED_EXECUTABLES))} may run a stage-local script"
        )
    executable_sha256 = ""
    if "/" in command[0]:
        # A bare name resolves on PATH; any path-valued executable must stay
        # under a stage root and be the same regular file the validator saw.
        if ".." in Path(command[0]).parts:
            raise ManifestError(f"{where}: command executable path escapes its root: {command[0]!r}")
        if not os.path.isabs(command[0]):
            raise ManifestError(
                f"{where}: path-valued command executable {command[0]!r} must be absolute under "
                "the stage run/code roots; relative executables are refused"
            )
        if not allowed_roots or not any(_is_under(command[0], root) for root in allowed_roots):
            raise ManifestError(
                f"{where}: command executable {command[0]!r} is outside the stage run/code roots; "
                "batch execution may only run a stage-local executable"
            )
        executable = Path(command[0])
        if executable.is_symlink():
            raise ManifestError(f"{where}: command executable {command[0]!r} must not be a symlink")
        if not executable.is_file():
            raise ManifestError(f"{where}: command executable {command[0]!r} must be an existing regular file")
        _check_text(str(executable.resolve()), where, "command executable")
        _check_basename(str(executable.resolve()), where, "command executable")
        if not any(
            executable.resolve().is_relative_to(Path(root).resolve()) for root in allowed_roots
        ):
            raise ManifestError(
                f"{where}: command executable {command[0]!r} resolves outside the stage run/code roots"
            )
        executable_sha256 = sha256_file(executable)
    shell = exe in SHELL_EXECUTABLES
    interpreter = exe in INLINE_EXECUTABLES or exe.startswith("python")
    safe_flags = SAFE_SHELL_FLAGS if shell else SAFE_INTERPRETER_FLAGS if interpreter else frozenset()
    script_index: int | None = None
    script_sha256 = ""
    for index, arg in enumerate(command[1:], start=1):
        if script_index is not None:
            # Arguments after the script are data for the unit.  They may be
            # option-like; the interpreter will not treat them as its own
            # flags.  Only the substitution check still applies.
            if "$(" in arg or "`" in arg or "${" in arg:
                raise ManifestError(f"{where}: command argument contains shell substitution {arg!r}")
            continue
        if arg == "--":
            continue
        if arg.startswith("-"):
            if arg in INLINE_FLAGS:
                raise ManifestError(f"{where}: inline-code flag {arg!r} is refused; use a script under the stage root")
            if shell and not arg.startswith("--") and "c" in arg[1:]:
                raise ManifestError(f"{where}: shell flag {arg!r} would evaluate inline code")
            if interpreter and not arg.startswith("--") and any(flag in arg[1:] for flag in "eEp"):
                raise ManifestError(f"{where}: interpreter flag {arg!r} would evaluate inline code")
            if arg not in safe_flags:
                raise ManifestError(
                    f"{where}: flag {arg!r} is not an allowed boolean flag; valued flags can hide the "
                    "script argument, so only the reviewed no-value flags are accepted"
                )
            continue
        if "$(" in arg or "`" in arg or "${" in arg:
            raise ManifestError(f"{where}: command argument contains shell substitution {arg!r}")
        if script_index is None:
            if ".." in Path(arg).parts:
                raise ManifestError(f"{where}: command path escapes its root: {arg!r}")
            if not os.path.isabs(arg):
                # The wrapper runs with cwd=run_dir, which is a per-attempt
                # subdirectory of run_root; a relative path cannot be
                # validated once and then trusted in that different base.
                raise ManifestError(
                    f"{where}: command script {arg!r} must be an absolute path under the stage "
                    "run/code roots; relative script paths are refused"
                )
            if not allowed_roots or not any(_is_under(arg, root) for root in allowed_roots):
                raise ManifestError(
                    f"{where}: command script {arg!r} is outside the stage run/code roots; "
                    "batch execution may only run stage-local scripts"
                )
            script = Path(arg)
            if script.is_symlink():
                raise ManifestError(f"{where}: command script {arg!r} must not be a symlink")
            if not script.is_file():
                raise ManifestError(f"{where}: command script {arg!r} must be an existing regular file")
            _check_text(str(script.resolve()), where, "command script")
            _check_basename(str(script.resolve()), where, "command script")
            if not any(script.resolve().is_relative_to(Path(root).resolve()) for root in allowed_roots):
                raise ManifestError(
                    f"{where}: command script {arg!r} resolves outside the stage run/code roots"
                )
            script_index = index
            script_sha256 = sha256_file(script)
            continue
        if "/" in arg or arg.endswith(SCRIPT_SUFFIXES):
            raise ManifestError(
                f"{where}: exactly one stage-local script argument is allowed; extra path {arg!r} is refused"
            )
    if script_index is None:
        raise ManifestError(
            f"{where}: exactly one stage-local script argument is required; the scheduler runs a script, "
            "not an embedded command"
        )
    return CommandSpec(tuple(command), script_index, script_sha256, executable_sha256)

def _check_int(obj: dict, key: str, where: str, *, minimum: int, maximum: int | None = None) -> int:
    value = _need(obj, key, int, where)
    if isinstance(value, bool):
        raise ManifestError(f"{where}: {key!r} must be an integer")
    if value < minimum or (maximum is not None and value > maximum):
        raise ManifestError(f"{where}: {key!r}={value} outside [{minimum}, {maximum}]")
    return value


def _check_number(obj: dict, key: str, where: str, *, default: float = 0.0) -> float:
    value = obj.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ManifestError(f"{where}: {key!r} must be a number")
    if value < 0:
        raise ManifestError(f"{where}: {key!r} must not be negative")
    return float(value)


def digest_of(obj: Any) -> str:
    return sha256_bytes(canonical_json(obj))


def normalize_digest(value: str) -> str:
    value = value.strip()
    if value.startswith("sha256:"):
        value = value[len("sha256:") :]
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ManifestError("stage_digest must be 64 lowercase hex characters (optionally prefixed sha256:)")
    return value


def validate(obj: dict[str, Any]) -> StageManifest:
    if not isinstance(obj, dict):
        raise ManifestError("manifest must be a JSON object")
    if obj.get("schema") != SCHEMA:
        raise ManifestError(f"manifest schema must be {SCHEMA!r}")
    stage_id = _need(obj, "stage_id", str, "manifest")
    if not stage_id or not re.fullmatch(r"[A-Za-z0-9._:-]{3,120}", stage_id):
        raise ManifestError("stage_id must be 3-120 characters of [A-Za-z0-9._:-]")
    stage_digest = normalize_digest(_need(obj, "stage_digest", str, "manifest"))
    auth = _need(obj, "authorization", dict, "manifest")
    if auth.get("authorized") is not True:
        raise ManifestError("authorization.authorized must be true: the manifest must be the reviewed, authorised stage")
    for key in ("note_path", "note_sha256"):
        if key in auth and not isinstance(auth[key], str):
            raise ManifestError(f"authorization.{key} must be a string")
    if auth.get("scope") not in (None, "engineering", "development", "evidence"):
        raise ManifestError("authorization.scope must be engineering, development or evidence")
    if auth.get("scope") != "engineering" and "note_sha256" not in auth:
        raise ManifestError("non-engineering manifests must bind a signed note hash")
    pins_raw = obj.get("pins", {})
    if not isinstance(pins_raw, dict):
        raise ManifestError("pins must be an object")
    pins = dict(pins_raw)

    host = _need(obj, "host", dict, "manifest")
    if host.get("kind") not in ("local", "tmux-ssh", "synthetic"):
        raise ManifestError("host.kind must be local, tmux-ssh or synthetic")
    if host.get("kind") == "tmux-ssh" and not host.get("alias"):
        raise ManifestError("host.alias is required for tmux-ssh")
    if not host.get("run_root"):
        raise ManifestError("host.run_root is required")
    _check_root(str(host["run_root"]), "host", "run_root")
    if host.get("alias"):
        _check_text(str(host["alias"]), "host", "alias")
    allowed_roots = [str(host["run_root"])]
    if host.get("code_root"):
        _check_root(str(host["code_root"]), "host", "code_root")
        allowed_roots.append(str(host["code_root"]))

    roots_raw = _need(obj, "roots", list, "manifest")
    if not roots_raw:
        raise ManifestError("roots must not be empty")
    roots: list[Root] = []
    seen: set[str] = set()
    for i, raw in enumerate(roots_raw):
        where = f"roots[{i}]"
        if not isinstance(raw, dict):
            raise ManifestError(f"{where}: must be an object")
        root_id = _need(raw, "root_id", str, where)
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,80}", root_id):
            raise ManifestError(f"{where}: invalid root_id")
        if root_id in seen:
            raise ManifestError(f"{where}: duplicate root_id {root_id!r}")
        seen.add(root_id)
        _check_text(root_id, where, "root_id")
        task = raw.get("task")
        if task is not None and not isinstance(task, str):
            raise ManifestError(f"{where}: task must be a string or null")
        if task:
            _check_text(task, where, "task")
        arm = str(raw.get("arm", "default"))
        _check_text(arm, where, "arm")
        if raw.get("gpu_uuid"):
            _check_text(str(raw["gpu_uuid"]), where, "gpu_uuid")
        spec = _check_command(_need(raw, "command", (list, tuple), where), where, tuple(allowed_roots))
        # B5: the approval binds the reviewed script/executable content.  The
        # validator computes the digest at validation time and must compare it
        # with the Coordinator-supplied value, never substitute its own.
        expected_script = raw.get("script_sha256")
        if not isinstance(expected_script, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_script):
            raise ManifestError(
                f"{where}: script_sha256 must be the 64-character lowercase sha256 supplied by the "
                "Coordinator for the reviewed script"
            )
        if expected_script != spec.script_sha256:
            raise ManifestError(
                f"{where}: script_sha256 {expected_script} does not match the on-disk script "
                f"({spec.script_sha256}); the reviewed content changed"
            )
        expected_executable = raw.get("executable_sha256", "")
        if "/" in spec.command[0]:
            if not isinstance(expected_executable, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_executable):
                raise ManifestError(
                    f"{where}: executable_sha256 must be the 64-character lowercase sha256 supplied by the "
                    "Coordinator for a path-valued executable"
                )
            if expected_executable != spec.executable_sha256:
                raise ManifestError(
                    f"{where}: executable_sha256 {expected_executable} does not match the on-disk executable "
                    f"({spec.executable_sha256}); the reviewed content changed"
                )
        elif expected_executable:
            raise ManifestError(
                f"{where}: executable_sha256 is only valid for a path-valued executable; "
                f"{spec.command[0]!r} resolves on PATH"
            )
        seed = raw.get("seed")
        if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
            raise ManifestError(f"{where}: seed must be an integer or null")
        gpu_uuid = raw.get("gpu_uuid")
        if gpu_uuid is not None and not isinstance(gpu_uuid, str):
            raise ManifestError(f"{where}: gpu_uuid must be a string or null")
        reserved_bytes = int(raw.get("reserved_bytes", 0))
        peak_bytes = int(raw.get("peak_bytes", 0))
        if reserved_bytes < 0 or peak_bytes < 0:
            raise ManifestError(f"{where}: reserved_bytes and peak_bytes must be non-negative")
        gpu_hours = _check_number(raw, "gpu_hours", where)
        cpu_hours = _check_number(raw, "cpu_hours", where)
        money_cny = _check_number(raw, "money_cny", where)
        for name, value in (("gpu_hours", gpu_hours), ("cpu_hours", cpu_hours), ("money_cny", money_cny)):
            if value < 0:
                raise ManifestError(f"{where}: {name} must be non-negative")
        local = raw.get("local")
        if local is not None:
            if not isinstance(local, dict):
                raise ManifestError(f"{where}: local must be an object")
            if local.get("root_id") != root_id:
                raise ManifestError(f"{where}: local.root_id must equal root_id")
            children = local.get("children")
            if not isinstance(children, list) or not children:
                raise ManifestError(f"{where}: local.children must be a non-empty ordered list")
            if not isinstance(local.get("budgets"), dict) or not isinstance(local.get("audit_policy"), dict):
                raise ManifestError(f"{where}: local.budgets and local.audit_policy are required")
        worker = raw.get("worker")
        if worker is not None and not isinstance(worker, str):
            raise ManifestError(f"{where}: worker must be a string or null")
        arms_raw = raw.get("arms", [])
        if not isinstance(arms_raw, list) or any(not isinstance(arm, str) or not arm for arm in arms_raw):
            raise ManifestError(f"{where}: arms must be a list of non-empty strings")
        arms = tuple(dict.fromkeys(arms_raw))
        tokens = _check_number(raw, "tokens", where)
        money_usd = _check_number(raw, "money_usd", where)
        device_raw = raw.get("device_hours")
        device_hours: float | None
        if device_raw is None:
            device_hours = None
        else:
            if isinstance(device_raw, bool) or not isinstance(device_raw, (int, float)) or device_raw < 0:
                raise ManifestError(f"{where}: device_hours must be a non-negative number or null")
            device_hours = float(device_raw)
        roots.append(
            Root(
                root_id=root_id,
                command=spec.command,
                task=task,
                arm=arm,
                repeat=int(raw.get("repeat", 0)),
                seed=seed,
                reserved_bytes=reserved_bytes,
                peak_bytes=peak_bytes,
                gpu_uuid=gpu_uuid,
                gpu_hours=gpu_hours,
                cpu_hours=cpu_hours,
                money_cny=money_cny,
                script_index=spec.script_index,
                script_sha256=spec.script_sha256,
                executable_sha256=spec.executable_sha256,
                local=local,
                worker=worker,
                arms=arms,
                tokens=tokens,
                device_hours=device_hours,
                money_usd=money_usd,
            )
        )

    batch = _need(obj, "batch", dict, "manifest")
    size = _check_int(batch, "size", "batch", minimum=1, maximum=10_000)
    concurrency = _check_int(batch, "concurrency", "batch", minimum=1, maximum=2)
    if concurrency > size:
        raise ManifestError("batch.concurrency cannot exceed batch.size")
    boundaries_raw = batch.get("boundaries", [])
    if not isinstance(boundaries_raw, list) or any(item != "task" for item in boundaries_raw):
        raise ManifestError('batch.boundaries must be a list containing only "task"')
    boundaries = tuple(dict.fromkeys(boundaries_raw))

    caps = _need(obj, "caps", dict, "manifest")
    for key in ("max_units", "gpu_hours", "cpu_hours", "money_cny"):
        if key not in caps:
            raise ManifestError(f"caps: missing {key!r}")
    if int(caps["max_units"]) < 1:
        raise ManifestError("caps.max_units must be positive")
    for key in ("gpu_hours", "cpu_hours", "money_cny"):
        try:
            value = float(caps[key])
        except (TypeError, ValueError):
            raise ManifestError(f"caps.{key} must be numeric") from None
        if value < 0:
            raise ManifestError(f"caps.{key} must be non-negative")
    if len(roots) > int(caps["max_units"]):
        raise ManifestError("caps.max_units is smaller than the roster")
    for key in ("per_arm", "per_worker"):
        value = caps.get(key, {})
        if not isinstance(value, dict):
            raise ManifestError(f"caps.{key} must be an object")
        for label, limit in value.items():
            if not isinstance(label, str) or not label:
                raise ManifestError(f"caps.{key} keys must be non-empty strings")
            if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
                raise ManifestError(f"caps.{key}[{label!r}] must be a non-negative integer")
    for key in ("max_tokens", "max_device_hours", "max_money_usd"):
        if key in caps:
            try:
                value = float(caps[key])
            except (TypeError, ValueError):
                raise ManifestError(f"caps.{key} must be numeric") from None
            if value < 0:
                raise ManifestError(f"caps.{key} must be non-negative")

    retry = _need(obj, "retry", dict, "manifest")
    allow = retry.get("allowlist", [])
    if not isinstance(allow, list) or any(reason not in INFRA_REASONS for reason in allow):
        raise ManifestError(f"retry.allowlist must be a subset of {sorted(INFRA_REASONS)}")
    if int(retry.get("max_per_unit", 1)) > 1:
        raise ManifestError("retry.max_per_unit above 1 is refused (BATCH_EXECUTION §4)")
    if int(retry.get("streak_limit", 2)) > 2:
        raise ManifestError("retry.streak_limit above 2 is refused (BATCH_EXECUTION §4)")

    stop = obj.get("stop", {})
    if not isinstance(stop, dict):
        raise ManifestError("stop must be an object")
    if int(stop.get("max_consecutive_failures", 2)) > 2:
        raise ManifestError("stop.max_consecutive_failures above 2 is refused")
    if "liveness_timeout_seconds" in stop:
        value = stop["liveness_timeout_seconds"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ManifestError("stop.liveness_timeout_seconds must be a positive number")
    accounting_raw = obj.get("accounting", {})
    if not isinstance(accounting_raw, dict):
        raise ManifestError("accounting must be an object")
    accounting = {
        "require_independent_charge": bool(accounting_raw.get("require_independent_charge", True)),
    }
    if "max_charge_age_seconds" in accounting_raw:
        value = accounting_raw["max_charge_age_seconds"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ManifestError("accounting.max_charge_age_seconds must be a positive number")
        accounting["max_charge_age_seconds"] = float(value)
    if "charge_tolerance" in accounting_raw:
        value = accounting_raw["charge_tolerance"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ManifestError("accounting.charge_tolerance must be a non-negative number")
        accounting["charge_tolerance"] = float(value)

    body = {k: v for k, v in obj.items() if k not in ("stage_digest", "stage_digest_matches_body")}
    body_digest = digest_of(body)

    manifest = StageManifest(
        stage_id=stage_id,
        stage_digest=stage_digest,
        roots=tuple(roots),
        host=dict(host),
        batch_size=size,
        concurrency=concurrency,
        caps=dict(caps),
        retry=dict(retry),
        authorization=dict(auth),
        accounting=accounting,
        body_digest=body_digest,
        stop=dict(stop),
        pins=pins,
        batch_boundaries=boundaries,
    )
    # Reject a manifest whose digest does not match its own canonical body when
    # the field claims to be a self-digest (optional but caught early).
    if obj.get("stage_digest_matches_body") is True:
        if body_digest != stage_digest:
            raise ManifestError("stage_digest does not match the manifest body")
    return manifest


def load(path: str | Path) -> StageManifest:
    raw = json.loads(Path(path).read_text())
    return validate(raw)
