#!/usr/bin/env python3
"""Audit dual-v100 storage from the Mac. Changes require an explicit option."""
import argparse
import shlex
import subprocess


REMOTE = r'''
set -euo pipefail
umask 077
stop() { echo "STOP: $*" >&2; exit 1; }
[[ $(hostname -s) == dual-v100 && $(id -un) == dowling && $EUID -ne 0 ]] || stop "Unexpected host or account"
lsblk -e 7 -o NAME,TYPE,SIZE,FSTYPE,MODEL,MOUNTPOINTS
mountpoint -q /data || stop "/data is not mounted. Nothing should go to the root filesystem."
src=$(findmnt -rn -M /data -o SOURCE)
root=$(findmnt -rn -M / -o SOURCE)
[[ -b $src && -b $root && $(findmnt -rn -M /data -o FSTYPE) == ext4 ]] || stop "Check disk layout"
disk=$(lsblk -dnro PKNAME "$src")
system=$(lsblk -dnro PKNAME "$root")
[[ -n $disk && -n $system && $disk != "$system" ]] || stop "Not a separate disk"
bytes=$(lsblk -bdnro SIZE "/dev/$disk")
model=$(lsblk -dno MODEL "/dev/$disk")
[[ $model == *FX815* && $bytes -ge 500000000000 && $bytes -lt 530000000000 ]] || stop "Unrecognized data drive"
[[ ,$(findmnt -rn -M /data -o OPTIONS), == *,rw,* ]] || stop "/data is read-only"
df -hT / /data "$HOME"
base=/data/dowling
store=$base/containers/storage
conf=${XDG_CONFIG_HOME:-$HOME/.config}/containers/storage.conf
old=${XDG_DATA_HOME:-$HOME/.local/share}/containers/storage
echo "Existing paths before any changes (not necessarily active):"
for p in "$HOME"/paper* /data/models "$old" "$store" /var/lib/docker /var/lib/containers/storage; do
    [[ -e $p ]] || continue
    printf '%s -> %s (%s)\n' "$p" "$(readlink -f "$p")" "$(findmnt -rn -T "$p" -o SOURCE)"
done
if [[ $1 == audit ]]; then
    command -v podman || echo "Rootless Podman not installed"
    if [[ -f $conf ]]; then grep -E '^ *(graphroot|imagestore|rootless_storage_path) *=' "$conf" || true; fi
    exit 0
fi
[[ $1 == setup || $1 == prepare-pa49 ]] || stop "Invalid mode"
[[ -z ${CONTAINERS_STORAGE_CONF:-} && -z ${CONTAINER_HOST:-} && -z ${CONTAINER_CONNECTION:-} ]] || stop "Custom container connection or configuration"
if [[ $1 == prepare-pa49 ]]; then
    [[ -d $base && -f $conf ]] || stop "Run --setup first"
fi
if [[ ! -e $base && ! -L $base ]]; then
    if [[ -w /data ]]; then mkdir -m 700 "$base"
    else
        sudo install -d -m 700 -o "$(id -u)" -g "$(id -g)" "$base"
    fi
fi
for p in "$base" "$base/containers" "$store" "$base/papers" "$base/papers/"{A,B,C} "$base/tmp" "$base/cache"; do
    [[ ! -L $p ]] || stop "Symlink at $p"
    if [[ ! -e $p ]]; then
        [[ $1 == setup ]] || stop "Missing $p. Check --setup first."
        mkdir -m 700 "$p"
    fi
    [[ -d $p && -O $p && -w $p && $(findmnt -rn -T "$p" -o SOURCE) == "$src" ]] || stop "Check $p"
done
export TMPDIR="$base/tmp" XDG_CACHE_HOME="$base/cache"
echo "Paper roots ready: $base/papers/{A,B,C}"
[[ ! -L $conf ]] || stop "Existing configuration symlink. Inspect manually."
if [[ ! -e $conf ]]; then
    [[ $1 == setup ]] || stop "Missing storage.conf"
    if [[ -d $old && $(findmnt -rn -T "$old" -o SOURCE) != "$src" && -n $(ls -A "$old") ]]; then
        command -v podman >/dev/null || stop "Existing storage found. No changes to Podman."
        for query in 'ps -aq' 'images -aq' 'volume ls -q' 'pod ls -q'; do
            read -ra args <<< "$query"
            items=$(podman "${args[@]}") || stop "Cannot inventory current store"
            [[ -z $items ]] || stop "Existing Podman objects. Preserve the old store and plan migration."
        done
    fi
    mkdir -p "$(dirname "$conf")"
    (set -C; printf '[storage]\ndriver = "overlay"\ngraphroot = "%s"\n' "$store" > "$conf")
    echo "Created $conf"
else
    echo "Keeping existing $conf"
fi
command -v podman >/dev/null || stop "Install podman and uidmap, then repeat --setup to verify"
actual=$(podman info --format '{{.Store.GraphRoot}}')
[[ -d $actual && $(findmnt -rn -T "$actual" -o SOURCE) == "$src" ]] || stop "Podman graph root is not on /data: $actual"
if grep -Eq '^ *imagestore *=' "$conf"; then stop "Separate imagestore configured. Verify it before pulling."; fi
echo "Verified rootless Podman graph root: $actual"
if [[ $1 == prepare-pa49 ]]; then
    [[ $actual == "$store" ]] || stop "Unexpected graph root"
    cd "$base/papers/A"
    # PA-49 round0230 stage-timing and stage-check use the same PA-24 CPU image.
    image=ghcr.io/dowlingwong/pa24-cpu@sha256:91e702ad4368298c509bace94cf988a6d9199cec2e374551d805f3a965387850
    if podman image exists "$image"; then
        echo "Using cached $image"
    else
        [[ $? == 1 ]] || stop "Cannot inspect local image storage"
        podman pull "$image"
    fi
    podman run --rm -i --pull=never --network=none --cpus=1 \
        --env PYTHONNOUSERSITE=1 --env OPENBLAS_NUM_THREADS=1 --env OMP_NUM_THREADS=1 \
        --env JE_ARROW_MALLOC_CONF=background_thread:false \
        --entrypoint python3 "$image" -B - <<'PY'
import hashlib, platform, subprocess, sys

print(platform.system(), platform.machine(), platform.python_implementation(), platform.python_version())
if (platform.system(), platform.machine(), platform.python_implementation(), sys.version_info[:2]) != (
    "Linux", "x86_64", "CPython", (3, 12)
):
    raise SystemExit("STOP: PA-49 requires Linux x86_64 CPython 3.12")
lines = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True).splitlines()
digest = hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()
print("Sorted pip freeze:", len(lines), "entries, SHA256", digest)
if digest != "310bbb092f7ee2896f8533e44119ba3911643cce2e35fcc5a166361315b9e74e":
    raise SystemExit("STOP: PA-49 dependency lock mismatch")
print("PASS: PA-49 image and Python dependencies only. No experiment started.")
PY
fi
echo "Before pulls and jobs: export TMPDIR=/data/dowling/tmp XDG_CACHE_HOME=/data/dowling/cache"
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--setup", action="store_true", help="prepare dedicated paths and configure a fresh rootless Podman store")
    modes.add_argument("--prepare-pa49", action="store_true",
                       help="after setup, pull the pinned CPU image if missing and check Python and dependencies only")
    args = parser.parse_args()
    mode = "setup" if args.setup else "prepare-pa49" if args.prepare_pa49 else "audit"
    command = shlex.join(["bash", "-c", REMOTE, "dual-v100-storage", mode])
    return subprocess.call(["ssh", "-t" if args.setup else "-T", "-o", "ForwardAgent=no",
                            "-o", "ConnectTimeout=10", "dual-v100", command])


if __name__ == "__main__":
    raise SystemExit(main())
