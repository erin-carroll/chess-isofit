#!/bin/bash
#SBATCH --job-name=chess_unpack
#SBATCH --partition=savio3
#SBATCH --account=fc_mel
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --time=6:00:00
#SBATCH --mail-type=ALL
#SBATCH --mail-user=erin_carroll@berkeley.edu
#SBATCH --output=/global/home/users/erin_carroll/logs/%j_%x.out
#SBATCH --error=/global/home/users/erin_carroll/logs/%j_%x.err

set -euo pipefail

# Run from CHESS with bash unzip_node.sh ACCOUNT [QOS] [PARTITION]
root=/global/scratch/users/erin_carroll/CHESS/2018/CRBU/flightline
dest=$root/extracted
if [[ ${1:-} == --batch ]]; then
    echo "Processing $3 archives on $(hostname) in groups of up to 8 concurrent workers"
    seq 1 "$3" | xargs -P 8 -n 1 bash "$0" --worker "$2"
    exit
elif [[ ${1:-} != --worker ]]; then
    account=${1:?Supply your Savio account or use check for a dry run}
    mkdir -p logs "$dest"
    manifest=$(mktemp "$PWD/logs/archives.XXXXXXXX")
    python3 - "$root" "$dest" >"$manifest" <<'PY'
import sys
from pathlib import Path

root, dest = map(Path, sys.argv[1:])

archives = sorted(
    p for p in root.iterdir()
    if p.is_file() and p.name.endswith((".tar.gz", ".tgz"))
)

for archive in archives:
    key = archive.name.rsplit(".tar.gz", 1)[0].rsplit(".tgz", 1)[0]

    if (dest / key / ".complete").exists():
        continue

    print(f"{key}\t{archive}")
PY
    n=$(wc -l < "$manifest")
    echo "$n archives to process. Manifest: $manifest"
    head -5 "$manifest"
    if (( n == 0 )) || [[ $account == check ]]; then exit 0; fi
    options=()
    if [[ -n ${2:-} ]]; then options+=(--qos="$2"); fi
    sbatch --account="$account" "${options[@]}" --partition="${3:-savio3}" "$0" --batch "$manifest" "$n"
    exit
fi

IFS=$'\t' read -r key archive < <(sed -n "${3}p" "$2")
echo "Worker $3: $key"
exec >"logs/unpack_${SLURM_JOB_ID}_$key.log" 2>&1
out=$dest/$key
if [[ -f "$out/.complete" ]]; then echo "Already complete: $key"; exit 0; fi
stage=$(mktemp -d "$dest/.$key.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
echo "$(date) Starting $archive in $stage"
# GNU tar's default record is 10 KiB. Log about every 1 GB scanned.
tar -xzvf "$archive" -C "$stage" --no-same-owner --no-same-permissions \
    --checkpoint=100000 --checkpoint-action='echo=Scanned %u records of 10 KiB' \
    --wildcards --wildcards-match-slash --transform='s|.*/||' --keep-old-files \
    '*_rfl' '*_rfl.hdr' '*_uncert' '*_uncert.hdr'
shopt -s nullglob
files=("$stage"/*_rfl)
if (( ${#files[@]} != 1 )); then echo "Expected one reflectance file"; exit 1; fi
base=${files[0]%_rfl}
for suffix in _rfl _rfl.hdr _uncert _uncert.hdr; do
    [[ -s "$base$suffix" ]] || { echo "Missing or empty: $base$suffix"; exit 1; }
done
touch "$stage/.complete"
mv -T "$stage" "$out"
trap - EXIT
echo "$(date) Complete: $out"
