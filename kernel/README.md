# ARM64 kernel bring-up

`sm8750-np05j.fragment` augments mainline arm64 `defconfig`. Its 78 settings
were checked against Linux `a79543c10b20`. The fragment builds early drivers
into the kernel so they are available before a root filesystem supplies
modules. It covers SM8750 clocks, interconnects and pin control, RPMh and
SPMI, GENI serial and earlycon, UFS, DWC3, configfs ACM/NCM/RNDIS, Type-C
and UCSI via PMIC GLINK, simpledrm, MSM display, pstore/ramoops, keys,
thermal monitoring and PWM fan support.

Driver availability alone does not establish board wiring. **TODO(np05j-stock-dtb)**
Verify the firmware framebuffer, persistent memory region, serial routing,
power rails and peripheral connections before using them on NP05J.
Userspace must configure any USB gadget functions.

## Build from the repository root

```sh
scripts/build-kernel.sh --check-env
export LINUX_SRC=/tmp/sm8750-refs/linux
scripts/build-kernel.sh --toolchain llvm --out /tmp/np05j-kernel-out -j 8
```

The environment check is informational and works without Linux sources.
Use a clean source tree and a dedicated output directory outside it.
The helper chooses `LLVM=1` when Clang is present and otherwise uses
`CROSS_COMPILE=aarch64-linux-gnu-`. It sets `ARCH=arm64`, runs the selected
defconfig, merges the fragment with the kernel's `scripts/kconfig/merge_config.sh`,
and runs `olddefconfig`. It stops if any requested setting changes or disappears.
Each invocation regenerates the output directory's `.config`.

The default goals are `Image modules dtbs`. The kernel image is under
`arch/arm64/boot/Image` in the output directory. Modules stay in the build
tree. No install or flashing step runs.

For a GNU DTB build or a targeted LLVM build, use

```sh
scripts/build-kernel.sh --src "$LINUX_SRC" --out /tmp/np05j-gnu \
    --toolchain gnu --dtbs-only
scripts/build-kernel.sh --defconfig defconfig --fragment kernel/sm8750-np05j.fragment \
    --targets "qcom/sm8750-lenovo-elden.dtb qcom/sm8750-mtp.dtb"
```

DTB targets refer to boards already in the selected Linux tree. The NP05J
skeleton remains in this repository. Check it separately with
`scripts/check-dts.sh` as described in [the DTS guide](../dts/README.md).
