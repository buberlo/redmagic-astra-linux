#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail

root=$(cd -- "$(dirname -- "$0")/.." && pwd)
dts=$root/dts
if (( $# == 0 )); then
    set -- "$dts/sm8750-nubia-np05j.dts"
fi

for tool in cpp dtc; do
    command -v "$tool" >/dev/null || { echo "Missing tool: $tool" >&2; exit 1; }
done

includes=()
if [[ -n ${LINUX_SRC:-} ]]; then
    qcom=$LINUX_SRC/arch/arm64/boot/dts/qcom
    if [[ ! -d $qcom || ! -d $LINUX_SRC/include ]]; then
        echo "LINUX_SRC must point to an arm64 Linux source tree: $LINUX_SRC" >&2
        exit 1
    fi
    includes+=("$qcom" "$LINUX_SRC/scripts/dtc/include-prefixes" "$LINUX_SRC/include")
elif [[ ${KERNEL_BUILD:-0} == 1 ]]; then
    echo "KERNEL_BUILD=1 requires LINUX_SRC" >&2
    exit 1
else
    includes+=("$dts/vendor" "$dts/vendor/qcom" "$dts/vendor/include"
               "$dts/vendor/arch/arm64/boot/dts/qcom" "$dts/vendor/scripts/dtc/include-prefixes")
fi
includes+=("$dts/include" "$dts")

cpp_flags=(-nostdinc -undef -D__DTS__ -x assembler-with-cpp)
dtc_flags=(-I dts -O dtb -b 0)
for dir in "${includes[@]}"; do
    if [[ -d $dir ]]; then
        cpp_flags+=(-I "$dir")
        dtc_flags+=(-i "$dir")
    fi
done

tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
for source in "$@"; do
    [[ -f $source ]] || { echo "Missing DTS: $source" >&2; exit 1; }
    echo "Checking $source"
    if ! cpp "${cpp_flags[@]}" -o "$tmp/tree.dts" "$source"; then
        echo "Preprocessing failed. For kernel includes set LINUX_SRC or provide dts/vendor/ and its binding headers." >&2
        exit 1
    fi
    dtc "${dtc_flags[@]}" -i "$(dirname -- "$source")" -o "$tmp/tree.dtb" "$tmp/tree.dts"
    echo "PASS: $source"
done
