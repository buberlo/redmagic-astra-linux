#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail

usage() {
    cat <<'HELP'
Usage: build-kernel.sh [--check-env] [--src DIR] [--out DIR]
       [--toolchain llvm|gnu] [--fragment FILE] [--defconfig NAME]
       [-j N] [--dtbs-only | --targets "Image modules dtbs"]
Defaults: LINUX_SRC, /tmp/np05j-kernel-out, LLVM if available, arm64 defconfig,
kernel/sm8750-np05j.fragment, all available CPUs, Image modules dtbs.
HELP
}

die() { echo "Error: $*" >&2; exit 1; }

root=$(cd -- "$(dirname -- "$0")/.." && pwd)
src=${LINUX_SRC:-}
out=/tmp/np05j-kernel-out
fragment=$root/kernel/sm8750-np05j.fragment
defconfig=defconfig
jobs=$(nproc)
targets=(Image modules dtbs)
toolchain=gnu
if command -v clang >/dev/null; then
    toolchain=llvm
    # Some distributions install unsuffixed LLVM tools only beside clang.
    llvm_bin=$(dirname -- "$(readlink -f "$(command -v clang)")")
    if ! command -v llvm-nm >/dev/null && [[ -x $llvm_bin/llvm-nm ]]; then
        export PATH="$llvm_bin:$PATH"
    fi
fi
check=false
while (( $# )); do
    case $1 in
        -h|--help) usage; exit 0 ;;
        --check-env) check=true ;;
        --dtbs-only) targets=(dtbs) ;;
        --src|--out|--toolchain|--fragment|--defconfig|-j|--targets)
            [[ -n ${2:-} ]] || die "$1 needs a value"
            case $1 in
                --src) src=$2 ;;
                --out) out=$2 ;;
                --toolchain) toolchain=$2 ;;
                --fragment) fragment=$2 ;;
                --defconfig) defconfig=$2 ;;
                -j) jobs=$2 ;;
                --targets) read -r -a targets <<< "$2" ;;
            esac
            shift ;;
        *) die "unknown option: $1" ;;
    esac
    shift
done
case $toolchain in
    llvm) compiler=(LLVM=1) ;;
    gnu) compiler=(CROSS_COMPILE=aarch64-linux-gnu-) ;;
    *) die "expected --toolchain llvm or gnu" ;;
esac
[[ $jobs =~ ^[1-9][0-9]*$ ]] || die "expected a positive job count"
(( ${#targets[@]} )) || die "empty target list"
for goal in "$defconfig" "${targets[@]}"; do
    [[ $goal =~ ^[a-zA-Z0-9_][a-zA-Z0-9_./+-]*$ ]] || die "invalid make goal: $goal"
done

if $check; then
    for tool in clang ld.lld llvm-ar llvm-nm llvm-objcopy llvm-objdump llvm-readelf \
                llvm-strip llvm-ranlib aarch64-linux-gnu-gcc make bc flex bison dtc python3; do
        printf '%-24s %s\n' "$tool" "$(command -v "$tool" || echo missing)"
    done
    if printf '#include <openssl/ssl.h>\n#include <openssl/opensslv.h>\n' |
        cc -E -x c - >/dev/null 2>&1; then
        echo "OpenSSL headers: available"
    else
        echo "OpenSSL headers: missing or no host C compiler"
    fi
    echo "Toolchain: $toolchain"
    echo "LINUX_SRC / --src: ${src:-unset}"
    if [[ -z $src || ! -f $src/scripts/kconfig/merge_config.sh ]]; then
        echo "Linux sources unavailable"
    fi
    exit 0
fi

[[ -n $src && -f $src/Makefile && -x $src/scripts/kconfig/merge_config.sh ]] ||
    die "set LINUX_SRC or --src to a Linux source tree"
[[ -f $fragment ]] || die "missing fragment: $fragment"
src=$(realpath -- "$src")
fragment=$(realpath -- "$fragment")
out=$(realpath -m -- "$out")
[[ $out/ != "$src/"* ]] || die "choose --out outside the source tree"
mkdir -p -- "$out"

export ARCH=arm64 KCONFIG_CONFIG=.config
build=(make -C "$src" "O=$out" "ARCH=$ARCH" "${compiler[@]}" -j "$jobs")
"${build[@]}" "$defconfig"
(
    cd -- "$out"
    # merge_config splits fragment names on whitespace. Use a simple local
    # name and keep all of its temporary files in the build directory.
    local_fragment=$(mktemp .fragment.XXXXXXXX)
    trap 'rm -f -- "$local_fragment"' EXIT
    cp -- "$fragment" "$local_fragment"
    "$src/scripts/kconfig/merge_config.sh" -m .config "$local_fragment"
)
"${build[@]}" olddefconfig

# Kconfig can silently demote built-ins when a dependency is modular.
awk '
    /^CONFIG_[A-Za-z0-9_]+=/ || /^# CONFIG_[A-Za-z0-9_]+ is not set$/ {
        if (/^# CONFIG_/) $0 = $2 "=n"
        if (FILENAME == ARGV[1]) requested[$0] = 1
        else delete requested[$0]
    }
    END {
        for (line in requested) {
            print "Unmet fragment setting: " line > "/dev/stderr"
            failed = 1
        }
        exit failed
    }
' "$fragment" "$out/.config"
"${build[@]}" "${targets[@]}"
