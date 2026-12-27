# RedMagic Astra (NP05J) device tree

`sm8750-nubia-np05j.dts` is a compile-checkable board skeleton. It identifies
the tablet and inherits the upstream SM8750 SoC description. The four clock
nodes follow the MTP and Lenovo Elden boards. **TODO(np05j-stock-dtb)** Verify
the oscillator rates on NP05J. The proposed `nubia,np05j` compatible still
needs an entry in the upstream Qualcomm board binding.

The stock SunP base trees select QUP UART at `0xa9c000` for stdout. This
matches mainline `uart7`. The alias and chosen path record that mapping while
the UART and its parent retain their upstream disabled status. The stock
vendor command line also requests `console=ttynull`. A working debug console
has yet to be verified.

## Check the DTS

From the repository root, install Bash, `cpp` and `dtc`, then run

```sh
export LINUX_SRC=/tmp/sm8750-refs/linux
scripts/check-dts.sh
KERNEL_BUILD=1 scripts/check-dts.sh dts/sm8750-nubia-np05j.dts
```

Both commands preprocess against the kernel's Qualcomm DTS directory,
`scripts/dtc/include-prefixes` and `include`. The second requires a kernel tree.
All intermediate files and DTBs go into a temporary directory and are removed
on exit. The script leaves warnings visible, including duplicate addresses
for alternate QUP functions and empty DSI buses in upstream `sm8750.dtsi`.
It checks compilation only. Binding validation and hardware tests are separate.

With `LINUX_SRC` unset, the script falls back to the vendored upstream copies
in `dts/vendor/` (see `dts/vendor/README.md`), so `scripts/check-dts.sh` also
works standalone. Local binding headers may additionally live under
`dts/include/dt-bindings/`.

## Inspect firmware

```sh
python3 scripts/extract-stock-dtb.py --self-test
stock=/tmp/sm8750-refs/Astroid/stock/kernel/NP05J_3.0.0.0.0A16
python3 scripts/extract-stock-dtb.py --out /tmp/np05j-trees --report-prefix stock \
    "$stock/vendor_boot.img" "$stock/boot.img"
```

The Python 3 extractor accepts Android boot v0–4, vendor_boot v3–4, DTBO
tables, raw or embedded FDTs (v16/v17), gzip and LZ4 streams. Install the
`lz4` CLI for legacy and modern LZ4 frames. The self-test requires `dtc`.
Extraction without it, or with `--no-decompile`, still produces binary trees
and both inventories. A directory input scans regular files recursively.
A malformed image stops the batch before publication. Use a fresh output
directory for each run to avoid mixing old and new artifacts.

By default the output is `./dtb-extract-out/inventory.{json,md}` plus indexed
trees. The example uses `stock.json`, `stock.md` and `stock-000.dtb` onwards.
JSON lists container metadata in `images` and recovered trees in `dtbs`.
Each offset is relative to its named origin (file or decompressed stream).
The original big-endian cells appear as integer arrays in JSON and hexadecimal
in Markdown. Node matches are candidates and may include disabled hardware.
The extractor does not apply overlays or select a board variant.

## Evidence still needed

Build `NP05J_3.0.0.0.0A16` yielded ten SoC trees from `vendor_boot.img` and
none from `boot.img`. No panel, touch or fan nodes were identified in those
trees. **TODO(np05j-stock-dtb)** Obtain the matching stock DTBO and confirm
the active overlay and firmware handoff before enabling any peripherals.

- Check memory reservations, clock rates, UART routing and pin ownership.
- Confirm PMIC models, SPMI IDs, regulator constraints and supply consumers.
- Trace UFS and USB PHY supplies, resets, Type-C routing and role control.
- Identify the display links, panel power sequence, touch bus and fan control.
