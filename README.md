# RedMagic Astra Linux (`NP05J` / `PQ84P01`)

Native Linux bringup and porting workspace for the 1st-generation **RedMagic Astra Gaming Tablet** (China: RedMagic Gaming Tablet 3 Pro, model `NP05J`, EEA variant).

## Current Status

**Phase 0 — Offline Foundation & Research (No Hardware Flashing Yet).**

- **Done offline:** Upstream SM8750 reference matrix (mainline Linux `7.4.0`, Mesa Adreno 830, postmarketOS, Mu-Silicium `PakalaPkg`, Project-SunUEFI), stock firmware/boot-chain analysis (`vendor_boot` v4 SoC FDTs and `reserved-memory` audit), skeleton board DTS, mainline kernel config fragment, UEFI bringup blueprint + memory-map template, and offline extraction/validation scripts.
- **Blocked on target hardware extraction (`TODO(np05j-stock-dtb)` / `TBD`):** No public NP05J `dtbo.img` or Nubia SM8750 GPL kernel source exists. Board-specific PMIC/regulator rails, panel init/DSC timings (`HX8874`), touch SPI/GPIOs, active fan control, Wi-Fi/BT/audio wiring, live `/memory` banks, framebuffer carveout, and XBL `uefiplat.cfg` must be extracted non-destructively from a real tablet (or official OTA `payload.bin`) before hardware boot tests.

## Target Hardware
- **SoC:** Qualcomm Snapdragon 8 Elite (`SM8750-AB`, Oryon V2 2+6, 3 nm)
- **GPU:** Adreno 830 (`freedreno` / Mesa A8xx)
- **RAM / Storage:** 12 GB LPDDR5T / 256 GB UFS 4.1 Pro
- **Display:** 9.06" OLED, 2400x1504, up to 165 Hz
- **Cooling:** Active internal fan + RedCore R3 Pro
- **Stock OS:** Android 16 / RedMagicOS 11 (EEA), GKI `6.6.92-android15`

## Repository Layout
- `docs/` — Reference ports, hardware inventory, boot chain, and non-destructive extraction guides
  - [docs/sm8750-reference-ports.md](docs/sm8750-reference-ports.md) — Verified upstream Linux / Mesa / postmarketOS / UEFI matrix and NP05J gap analysis
  - [docs/np05j-hardware-and-boot.md](docs/np05j-hardware-and-boot.md) — Hardware inventory, stock boot chain, fail-closed EDL backup protocol, and non-destructive extraction runbook
- `dts/` — Mainline Device Tree bringup (`dts/sm8750-nubia-np05j.dts`)
- `kernel/` — Mainline Linux kernel config fragment (`kernel/sm8750-np05j.fragment`)
- `scripts/` — Reproducible offline extraction, DTS validation, and kernel cross-build tooling (`extract-stock-dtb.py`, `check-dts.sh`, `build-kernel.sh`)
- `uefi/` — Mu-Silicium / SunUEFI-style EDK2 UEFI bringup documentation
  - [uefi/README.md](uefi/README.md) — Staged UEFI bringup blueprint (`fastboot boot` temporary boot first)
  - [uefi/np05j-memory-map-template.md](uefi/np05j-memory-map-template.md) — Stock SunP `reserved-memory` table and OnePlus 13 (`dodge`) `MemoryMapLib` reference comparison

## Quick Verification

Run these offline host checks from the repository root (no device required):

```bash
scripts/extract-stock-dtb.py --self-test
scripts/check-dts.sh
scripts/build-kernel.sh --check-env
```

## Phased Roadmap

1. **Phase 0 — Backup & Non-Destructive Stock Extraction:** Perform fail-closed read-only EDL backup (`devprg_NP05J.melf`) and extract `boot`, `init_boot`, `vendor_boot`, `dtbo`, live `/sys/firmware/fdt`, and XBL `uefiplat.cfg` (or extract `dtbo`/`vendor_boot` offline from an official OTA `payload.bin`).
2. **Phase 1 — Board DTS & Mainline Kernel Bringup:** Resolve `TODO(np05j-stock-dtb)` entries in `dts/sm8750-nubia-np05j.dts` (PMICs, regulators, UFS, USB, keys, reserved-memory) and build a minimal mainline kernel + initramfs with `simpledrm` and USB gadget networking.
3. **Phase 2 — Temporary RAM-Only UEFI Bringup:** Finalize `uefi/np05j-memory-map-template.md` from NP05J `uefiplat.cfg` + live FDT, build `np05jPkg` on Mu-Silicium `PakalaPkg`, and test strictly via `fastboot boot` (never flashing `boot` first) to bring up SimpleFB, UEFI Fastboot logs, read-only UFS, and mainline Linux chainloading.
4. **Phase 3 — Native Peripheral & Graphics Enablement:** Native panel driver for the 9.06" OLED DSC panel (stock vendor files reference `HX8874_9p06`; confirm from `dtbo`), Adreno 830 (`drm/msm` a8xx + Mesa `freedreno`/`turnip`), touch controller (stock `zte_tpd.ko` bundles Himax and Synaptics TCM code; confirm from `dtbo`), active fan/thermal control, Wi-Fi/BT, and AudioReach/TFA98xx audio.
5. **Phase 4 — Dual-Boot & Upstreaming:** Evaluate a SunUEFI-style non-destructive Android + Linux dual-boot flow and upstream `sm8750-nubia-np05j.dts` and driver patches to mainline Linux.

## Safety
Never flash untested images to hardware without a verified full EDL backup (`devprg_NP05J.melf`) and explicit review.
