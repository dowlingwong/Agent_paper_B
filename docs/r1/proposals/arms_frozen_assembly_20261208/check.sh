#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 8 ]]; then
    echo 'Usage: bash check.sh RECORD ARTIFACT_ROOT SWEEP1_RELEASE SWEEP2_RELEASE G5_RELEASE SWEEP2_FEATURES G5_FEATURES WORK' >&2
    exit 2
fi
package_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=$(git rev-parse --show-toplevel)
record=$1
artifact_root=$(cd "$2" && pwd)
release_sweep1=$(cd "$3" && pwd)
release_sweep2=$(cd "$4" && pwd)
release_g5=$(cd "$5" && pwd)
sweep2_features=$(cd "$6" && pwd -P)
g5_features=$(cd "$7" && pwd -P)
work=$(cd "$8" && pwd -P)
python=${ARMS_PYTHON:-/work/dwong/arms_t0_20261123/venv/bin/python}

cd "$repo"
if [[ $record != docs/r1/arms_frozen/*.md || ! -f $record ]]; then
    echo 'STOP: supply the rendered arms-frozen Markdown path relative to the repository' >&2
    exit 2
fi
if [[ -n $(git status --porcelain --untracked-files=no) ]]; then
    echo 'STOP: use a clean checkout of the committed checker and authority' >&2
    exit 2
fi
git merge-base --is-ancestor HEAD refs/remotes/origin/main
(
    cd "$artifact_root"
    sha256sum --check --strict --quiet "$package_dir/STATIC.sha256"
)
(
    set -o noclobber
    "$python" -B -m docs.r1.proposals.arms_frozen_assembly_20261208.check_a5 \
        "$record" "$artifact_root" "$sweep2_features" "$g5_features" "$work/p4-supplementary.sha256" \
        > "$work/p4-supplementary.json"
)
exec "$python" -B -m r1.c3.arms_freeze check \
    --record "$record" \
    --artefact-root "$artifact_root" \
    --release-root "sweep1=$release_sweep1" \
    --release-root "sweep2=$release_sweep2" \
    --release-root "g5=$release_g5"
