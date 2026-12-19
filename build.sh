#!/usr/bin/env bash
# Build the EU release from either source or the distribution delta.
set -euo pipefail
umask 077

fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
usage() {
    printf '%s\n' 'Usage: ./build.sh BASE.pkg UPDATE.pkg DLC.pkg LIBORBISPKG OUTPUT.pkg'
    printf '%s\n' 'LIBORBISPKG must contain the LibOrbisPkg and LibOrbisPkgTests directories.'
}
if [[ $# == 1 && ( $1 == --help || $1 == -h ) ]]; then usage; exit 0; fi
if [[ $# != 5 ]]; then usage >&2; exit 2; fi
[[ $(uname -sm) == 'Linux x86_64' ]] || fail 'Use x86-64 Linux.'
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
[[ -n $5 && $5 != */ && ! -e $5 && ! -L $5 ]] || fail "Output already exists or is invalid: $5"
parent=$(cd -- "$(dirname -- "$5")" && pwd -P)
output="$parent/$(basename -- "$5")"
base=$(realpath -e -- "$1")
update=$(realpath -e -- "$2")
dlc=$(realpath -e -- "$3")
library=$(realpath -e -- "$4")
[[ -f $base && -f $update && -f $dlc && -d $library ]] || fail 'Invalid backup or library path.'
if [[ -f $root/module.py && ! -e $root/ModuleDelta.json ]]; then
    mode=source
elif [[ -f $root/ModuleDelta.json && ! -e $root/module.py ]]; then
    mode=delta
else
    fail 'Use a clean source or delta directory. Do not mix the two.'
fi

for tool in python3 dotnet node sha256sum; do command -v "$tool" >/dev/null || fail "Missing $tool"; done
if [[ $mode == source ]]; then
    for tool in clang ld.lld; do command -v "$tool" >/dev/null || fail "Missing $tool"; done
fi
work=$(mktemp -d -- "$parent/.cuphead-build.XXXXXXXXXX")
readonly work
cleanup() {
    if [[ -d $work && ! -L $work && $work == "$parent"/.cuphead-build.?????????? ]]; then
        rm -rf -- "$work"
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
cd -- "$work"
export TMPDIR="$work" TMP="$work" TEMP="$work" DOTNET_CLI_HOME="$work"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE=1 DOTNET_CLI_UI_LANGUAGE=en-US
export NUGET_PACKAGES="$work/nuget" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
printf 'Building from %s\n' "$mode"
python3 -B "$root/linux/prepare.py" "$mode" "$library" "$base" "$update" "$dlc"
dotnet build host/PackageHost.csproj -c Release --nologo --disable-build-servers \
    --configfile host/NuGet.Config -o "$work/bin"
host="$work/bin/PackageHost.dll"
dotnet "$host" read "$update" "$dlc"
mkdir build
if [[ $mode == source ]]; then
    clang -target x86_64-unknown-freebsd -c "$root/coop.s" -o build/coop.o
    ld.lld -T "$root/coop.ld" --entry=choose_count -o build/coop.elf build/coop.o
    python3 -B "$root/module.py"
else
    python3 -B "$root/apply_delta.py"
fi
python3 -B "$root/scene.py"
python3 -B "$root/pause_profiles.py" --emit
python3 -B "$root/flight.py" source/atlas_chaliceplane --emit
dotnet "$host" package "$base"
printf '%s  verified.pkg\n' '17651b7e8ef29d28eca5efe6b237e6cf5e9e383162605596e6b8c7e90cf8b73d' | sha256sum --check -
# Publish on the same filesystem only after all checks. Never overwrite a racing writer.
mv -nT -- verified.pkg "$output"
[[ ! -e verified.pkg ]] || fail 'Another process created the output.'
printf 'Verified local package: %s\n' "$output"
