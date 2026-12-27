# Vendored upstream headers for standalone DTS checks

These files are unmodified copies from mainline Linux `torvalds/linux` master
commit `a79543c10b20` (2026-12-24, Makefile version 7.4.0):

- `arch/arm64/boot/dts/qcom/sm8750.dtsi`
- the `scripts/dtc/include-prefixes/dt-bindings/**` headers that `sm8750.dtsi`
  and `dts/sm8750-nubia-np05j.dts` include (transitive closure)

They let `scripts/check-dts.sh` compile the NP05J skeleton without a kernel
tree. Each file keeps its upstream SPDX license identifier. When `LINUX_SRC`
is set, `scripts/check-dts.sh` uses the kernel tree instead of this directory.
Refresh these copies whenever the skeleton starts including more upstream
files (for example PMIC `.dtsi` files).
