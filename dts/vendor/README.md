# Vendored upstream headers for standalone DTS checks

These files are unmodified copies from mainline Linux `torvalds/linux` master
commit `a79543c10b20` (2026-12-24, Makefile version 7.4.0).

- `sm8750.dtsi`, `pm8010.dtsi` and `pm8550.dtsi` under `arch/arm64/boot/dts/qcom/`
- The `scripts/dtc/include-prefixes/dt-bindings/**` headers included directly
  or indirectly by `dts/sm8750-nubia-np05j.dts`. The copy of
  `input/linux-event-codes.h` contains the target of the upstream symlink.

They let `scripts/check-dts.sh` compile the NP05J board DTS without a kernel
tree. Each file keeps its upstream SPDX license identifier. When `LINUX_SRC`
is set, `scripts/check-dts.sh` uses the kernel tree instead of this directory.
Refresh these copies when the board DTS includes more upstream files.
