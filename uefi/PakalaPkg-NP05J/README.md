<!-- SPDX-License-Identifier: BSD-2-Clause-Patent -->

# RedMagic Astra NP05J UEFI scaffold

**Offline scaffold only. Nothing may be flashed.** This package lacks the
runtime memory map, firmware configuration and device drivers needed to boot.
After validation, the only permitted hardware test is temporary RAM boot on
an already unlocked development unit with a verified recovery path.

The target is Mu-Silicium `afbb34fc538b`, AARCH64, Qualcomm PakalaPkg,
`SOC_TYPE = 0` (SM8750-AB). The layout follows `Platforms/OnePlus/dodgePkg`.
The DSC platform GUID `1F30448B-C86D-4E1D-B579-2E5768B71604` is a new random
UUID for this port. The package and library GUIDs are also new. The FDF keeps
Mu's firmware volume, compression and device tree identifiers.

## Collect the target unit's data first

Follow the [bring-up prerequisites](../README.md) and
[backup protocol](../../docs/np05j-hardware-and-boot.md) before building a
test image. Keep the dumps and proprietary binaries out of git.

1. Complete a full **read-only EDL** backup of the GPT and partitions,
   including both slots. Verify repeat reads of critical partitions with
   SHA-256. Retain the matching stock boot, init_boot, vendor_boot and dtbo.
2. Capture the live `/sys/firmware/fdt` from the same unit running stock
   Android. Decompile the saved blob with
   `dtc -I dtb -O dts -o live.dts live.fdt`. Record every `/memory` bank,
   applied overlays, reserved ranges and the active splash framebuffer.
3. Extract `uefiplat.cfg` and the firmware volumes offline from the unit's own
   `uefi` partition in that backup. Check the GPT and active slot. If the
   configuration is packaged separately, inspect the matching `xbl` and
   `xbl_config` dumps. Stop if the target configuration cannot be established.

## Install in a separate Mu-Silicium checkout

From this repository's root, set `MU` to a complete, writable Mu-Silicium
checkout with submodules and follow its `Building.md` for host dependencies.
Use a fresh destination. The directory name here is `Devices/nubia-np05j`.
Mu discovers `np05jPkg` under `Platforms/ZTE`, which Stuart adds to its package
search path. Keep the uppercase `NP05J.dsc`, `NP05J.dec` and `NP05J.fdf`
filenames. Copy the directory so that `DeviceBuild.py` resolves the Mu root.

```bash
set -eo pipefail
MU=/absolute/path/to/Mu-Silicium
pkg="$MU/Platforms/ZTE/np05jPkg"
mkdir -p "$MU/Platforms/ZTE"
test ! -e "$pkg"
cp -R uefi/PakalaPkg-NP05J/Devices/nubia-np05j "$pkg"

cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I dts/vendor/arch/arm64/boot/dts/qcom \
    -I dts/vendor/scripts/dtc/include-prefixes \
    dts/sm8750-nubia-np05j.dts |
    dtc -I dts -O dtb -b 0 -o dts/sm8750-nubia-np05j.dtb
install -Dm644 dts/sm8750-nubia-np05j.dtb "$pkg/FdtBlob/sm8750-nubia-np05j.dtb"
```

The embedded DTB comes from the repository DTS. Use the live FDT separately
as evidence for the memory and display settings.

## Complete the copied package

- Resolve every `TODO(np05j-live-fdt)` against the live FDT and
  `uefiplat.cfg` before building. `DeviceMemoryMapLib` contains exactly the
  45 fixed reservations from [the stock table](../np05j-memory-map-template.md)
  section 1.1. The 14 dynamic pools have no fixed base. All fixed entries
  initially use reserved resource HOBs without early MMU mappings, including
  reusable pools and ramoops. Only the ranges are verified. Review attributes,
  firmware lookup names and required MMIO mappings against the target firmware.
- Reconcile `[MemoryMap]` with the live banks. Split usable RAM around all
  reservations. Verify the FD, stack, heaps, page tables, dump buffers and
  display regions for overlaps, especially `DXE_Heap` against `hwfence-shmem`.
  Fill the DSC memory and stack PCDs. Keep the FD base and size identical in
  the map, BootShim and FDF. Populate `DeviceConfigurationMapLib` from
  `[ConfigParameters]`. It currently returns zero entries.
- Verify XBL framebuffer base, size, stride, format and orientation. The panel
  supports 2400×1504 landscape and 1504×2400 portrait. Panel dimensions alone
  cannot establish the handed-off buffer layout. Enable the width, height
  and color depth PCDs only after checking that layout.
- Regenerate `Include/APRIORI.inc`, `DXE.inc` and `RAW.inc` from this NP05J's
  own `uefi` volume. Audit dependencies and dispatch order. Keep extracted
  drivers and raw sections local. The three include files ship as comments.

## Build after verification

In the Mu checkout create a local `Resources/Configs/np05j.toml`. Its
`[uefi_fd]` section needs integer `base` and `size` values verified above.
The wrapper derives `FD_BLOCKS` from `size / 0x1000`. The builder checks
alignment and size consistency only. For Android image packaging, also
configure `[boot_shim]`, `[boot_image_kernel]` and `[boot_image]` for the
verified NP05J boot chain. If `append_dtb` is enabled, the wrapper additionally
requires `Resources/DTBs/np05j.dtb`. Verify that separate bootloader input.

```bash
cd "$MU"
python3 build_uefi.py -d np05j -r DEBUG
python3 build_uefi.py -d np05j -r RELEASE
```

Inspect `Build/np05jPkg/<TARGET>_CLANGPDB/FV/SILICIUM_UEFI.fd` and the build
report. Check the final addresses and packaged contents before considering
`fastboot boot Mu-np05j.img` with a validated Android boot image. Never pass
the raw FD to fastboot. **Temporary boot only. Never flash any partition.**
