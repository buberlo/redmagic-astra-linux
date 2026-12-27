#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail

root=$(cd -- "$(dirname -- "$0")/.." && pwd)
src=${LINUX_SRC:-/tmp/sm8750-refs/linux}
out=/tmp/np05j-kernel-out
panel=$root/kernel/drivers/gpu/drm/panel
build=$root/build/panel
module=$build/panel-himax-hx8874-np05j.ko

# Debian may only provide unsuffixed LLVM tools alongside the real clang.
if ! command -v llvm-nm >/dev/null; then
    llvm_bin=$(dirname -- "$(readlink -f "$(command -v clang)")")
    export PATH="$llvm_bin:$PATH"
fi

mkdir -p -- "$build"
export LC_ALL=C TMPDIR="$build"
make -C "$src" O="$out" ARCH=arm64 LLVM=1 M="$panel" MO="$build" \
    W=1 KCFLAGS=-Werror modules 2>&1 | tee "$build/build.log"

# Include diagnostics from make, modpost and the linker as well as clang.
if grep -Eiq '(^|[[:space:]])(warning|error|fatal):' "$build/build.log"; then
    exit 1
fi
test -s "$module"
printf 'Module built with 0 errors and 0 warnings\n%s\n' "$module"
