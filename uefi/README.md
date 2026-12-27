# UEFI Bringup Blueprint for RedMagic Astra (`NP05J` / `PQ84P01`)

This directory documents the staged **Mu-Silicium / Project-SunUEFI**-style chainloaded EDK2 UEFI bringup plan for booting native mainline Linux on the **RedMagic Astra (`NP05J`, SM8750)** without replacing Android.

See [np05j-memory-map-template.md](np05j-memory-map-template.md) for the stock SunP `reserved-memory` table and OnePlus 13 (`dodge`) `MemoryMapLib` reference comparison.

---

## 1. Prerequisites (Hard Gates)

Do **not** build or boot any UEFI test image on hardware until all four prerequisites are satisfied:

1. **Verified full read-only EDL backup:** Complete GPT and partition backup using `devprg_NP05J.melf` with double-read SHA-256 verification of all critical unique partitions (`persist`, `modemst1`, `modemst2`, `fsg`, `devinfo`, `ztecfg`/`zteconfig`, `frp`) and both A/B boot-chain slots (see [docs/np05j-hardware-and-boot.md](../docs/np05j-hardware-and-boot.md#3-fail-closed-edl-backup-protocol-devprg_np05jmelf)).
2. **Extracted NP05J stock firmware inputs from the target unit:**
   - Stock `boot`, `init_boot`, `vendor_boot`, and `dtbo` images (same OS baseline as the target device).
   - Live `/sys/firmware/fdt` dump (to capture runtime `/memory` banks, ABL-injected framebuffer region, and applied DTBO properties).
   - Stock `xbl` / `xbl_config` / `uefi` partitions from the user's own read-only EDL backup (for `uefiplat.cfg` and NP05J-signed Qualcomm DXE binaries).
3. **Unlocked bootloader (pre-existing requirement for `fastboot boot`):** Per XDA community reports, the stock NP05J ABL does not expose `fastboot flashing unlock` (lock state lives in `devinfo`). This project does **not** recommend unlocking a daily-driver tablet blindly or flashing untrusted ABLs; only proceed on a dedicated development unit with a verified EDL recovery path.
4. **Mainline kernel + skeleton DTS ready offline:** Kernel config fragment (`kernel/sm8750-np05j.fragment`) and device tree (`dts/sm8750-nubia-np05j.dts`) compile cleanly offline before touching hardware.

---

## 2. Staged Bringup Plan (Temporary Boot First — Never Flash First)

Following both `Project-Silicium/Mu-Silicium` (`afbb34fc538b`) and `slwyts/Project-SunUEFI` (`4da2f5f09df3`), all early UEFI validation uses **RAM-only temporary boot via `fastboot boot`**, leaving `boot_a`, `boot_b`, `init_boot`, `vendor_boot`, `dtbo`, and `vbmeta` completely unmodified on flash. A hard reboot always returns to stock Android.

| Stage | Goal | Boot Method | Exit Criteria |
| --- | --- | --- | --- |
| **Stage 0: Offline Audit** | Extract NP05J `uefiplat.cfg`, live `/sys/firmware/fdt`, and `dtbo`; finalize `np05j-memory-map-template.md` (`FD_BASE`, `FD_SIZE`, `UEFI_Stack`, `DXE_Heap`, `Display_Reserved`, DRAM banks). | None (offline) | Zero `TBD` entries in critical DDR carveouts; no overlap with Gunyah/TZ/AOP/SMEM/PIL/framebuffer. |
| **Stage 1: Minimal `np05jPkg` Build** | Create `Platforms/ZTE/np05jPkg` on Mu-Silicium `PakalaPkg`, package `BootShim.bin` + `SILICIUM_UEFI.fd` into an Android boot v4 image (`Mu-np05j.img`) via `mkbootimg.py`. | None (host build) | Clean `AARCH64` EDK2 build (`DEBUG` and `RELEASE`) with verified `FD_BASE`/`FD_SIZE`. |
| **Stage 2: Temporary RAM Boot & Early Logs** | Boot UEFI once into RAM without touching storage: `fastboot boot Mu-np05j.img`. | **`fastboot boot`** (RAM-only, **never `fastboot flash`**) | Confirm UEFI execution via UART (`uart7` at `0xa9c000` if pads exist), on-screen SimpleFB splash, or USB UEFI Fastboot (`fastboot -s <uefi-serial> getvar product`, per SunUEFI pattern). |
| **Stage 3: Core UEFI Drivers** | Bring up SimpleFB geometry (2400×1504), volume/power keys, USB device mode / UEFI Fastboot log export, and **read-only** UFS GPT enumeration. | `fastboot boot` | Display renders cleanly without corruption; UEFI enumerates UFS partitions read-only; logs retrievable over USB. |
| **Stage 4: Chainload Mainline Linux** | Load mainline Linux `Image` (EFI stub via `systemd-boot` or UEFI shell/Fastboot) + `sm8750-nubia-np05j.dtb` (via `DtPlatformDxe` or EFI loader) and initramfs. | `fastboot boot` | Mainline Linux boots to initramfs/shell with `simpledrm` or USB gadget (`NCM`/`RNDIS`/`ACM`) networking; stock Android remains untouched on reboot. |
| **Stage 5: Optional Dual-Boot (`TBD`)** | Only after Stage 4 is stable and recovery is proven, evaluate a SunUEFI-style combined `BOOT` image with a boot selector keeping stock Android intact. | Explicitly gated (`TBD`) | Repeatable rollback to stock `boot.img` verified; OTA update handling documented. |

---

## 3. What to Reuse from `PakalaPkg`, `dodgePkg`, and `Project-SunUEFI`

Verified against `Project-Silicium/Mu-Silicium` (`afbb34fc538b`, 2026-12-24) and `slwyts/Project-SunUEFI` (`4da2f5f09df3`, 2026-12-27):

### 3.1 Directly Reusable from `Silicon/Qualcomm/PakalaPkg`

- `PakalaPkg/PakalaPkg.dsc.inc`:
  - `SOC_TYPE` selection (`0 = SM8750-AB`, 8 cores / 2 clusters; `1 = SM8750-3-AB`, 7 cores; `2 = SM8750-AC`).
  - GIC addresses: `PcdGicDistributorBase = 0x16000000`, `PcdGicRedistributorsBase = 0x16080000`.
  - `PlatformSecLib|PakalaPkg/Library/PlatformSecLib/PlatformSecLib.inf`.
  - `QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf` and `!include QcomPkg/QcomPkg.dsc.inc`.
  - Shared SM8750 register MMIO ranges (see `Register Regions` in [np05j-memory-map-template.md](np05j-memory-map-template.md) — cross-check against `sm8750.dtsi` and NP05J `uefiplat.cfg`).

### 3.2 Structural Templates from `Platforms/OnePlus/dodgePkg` (Must Be Adapted for NP05J)

> **Warning:** `dodgePkg` is for the **OnePlus 13 (`dodge`)**, not the RedMagic Astra (`NP05J`). Reuse its *file structure and build wiring*, **never** its OEM-specific addresses, framebuffer dimensions, or signed Qualcomm DXE binaries without verifying against NP05J firmware.

| `dodgePkg` Component | Reuse Strategy for `np05jPkg` |
| --- | --- |
| `DeviceBuild.py` | Reuse Stuart `UefiBuilder` / `SettingsManager` scaffolding; change platform name, `PackagesPath` (`Platforms/ZTE`), and DSC path to `np05jPkg/np05j.dsc`. |
| `dodge.dsc` | Reuse overall structure (`!include PakalaPkg/PakalaPkg.dsc.inc`, `PcdPlatformType|"LA"`). Replace `PLATFORM_GUID`, SMBIOS strings, `PcdFrameBufferWidth` / `PcdFrameBufferHeight` (NP05J is 2400×1504; exact portrait vs landscape framebuffer orientation `TBD`), and `PcdCPUCoresStackBase` / `PcdCPUCorePrimaryStackSize` (must match NP05J `uefiplat.cfg`, `TBD`). |
| `dodge.fdf` | Reuse `FD.SILICIUM_UEFI`, `FV.FvMain`, `FV.FVMAIN_COMPACT`, `RamManagerDxe`, `SmbiosDxe`, `IortDtDxe`, and `DtPlatformDxe` layout. Replace `dodgePkg/FdtBlob/sm8750-oneplus-dodge.dtb` with our compiled `sm8750-nubia-np05j.dtb`. |
| `Library/MemoryMapLib/` | **Do NOT copy blindly.** Regenerate from NP05J `uefiplat.cfg` and live `/sys/firmware/fdt` using [np05j-memory-map-template.md](np05j-memory-map-template.md). |
| `Library/ConfigurationMapLib/` | **Do NOT copy blindly.** Populate from NP05J's own `uefiplat.cfg` `ConfigParameters` section (`TBD`). |
| `Include/{APRIORI,DXE,RAW}.inc` | **Do NOT use OnePlus binary DXEs.** Extract DXE/RAW dependency lists and signed Qualcomm XBL DXE blobs strictly from the target NP05J unit's own firmware dump (keeping proprietary binaries outside git). |

### 3.3 Linux-First Patterns to Adopt from `slwyts/Project-SunUEFI` (`piano`)

- **UEFI Fastboot diagnostics:** Expose a USB Fastboot interface while UEFI runs so a host computer can fetch logs, screenshots, and issue boot requests even if the panel fails to initialize.
- **Same UEFI payload for temporary boot and later dual-boot:** Validate the standalone UEFI boot image via `fastboot boot` before ever designing a combined Android+UEFI boot selector.
- **Persistent UEFI variables without SPI flash:** SunUEFI stores UEFI variables as files on a partition (e.g., `persist` or ESP); for NP05J, keep early stages read-only and defer any persistent variable storage decision (`TBD` — prefer an isolated Linux ESP over touching stock `persist`).

### 3.4 Unverified Secondary Lead (`tanaiporserver/np05j-uefi-woa-research`)

The community WoA repository `https://github.com/tanaiporserver/np05j-uefi-woa-research` (commit `496dbc8809d2`, 2026-12-27) maintains an experimental `Platforms/ZTE/np05jPkg` overlay targeting Windows 11 ARM64 on Mu-Silicium and reports booting via `fastboot boot` with an Android boot v4 image + BootShim targeting UEFI FD at `0xA7100000`. Treat all addresses, panel/touch/fan claims, and binary patches from that repo as **unverified secondary leads** until independently verified against NP05J stock firmware dumps.

---

## 4. Obtaining the NP05J Memory Map from Stock FDT & XBL Config

Building a safe `MemoryMapLib.c` requires reconciling **two** sources extracted from the target tablet:

### Step 1 — Stock FDT `reserved-memory` + Runtime `/memory`

1. Start from the verified static `reserved-memory` baseline in `vendor_boot` SunP SoC DTB (`stock-fdt5.dts`, tabulated in [np05j-memory-map-template.md](np05j-memory-map-template.md)).
2. Capture the **live** `/sys/firmware/fdt` from a booted NP05J tablet (see [docs/np05j-hardware-and-boot.md](../docs/np05j-hardware-and-boot.md#4-non-destructive-extraction-runbook)) and decompile with `dtc -I dtb -O dts`.
3. Record the runtime-populated properties missing from the static SoC DTB:
   - `/memory` node `reg` tuples (exact physical DRAM banks for the 12 GB LPDDR5T configuration; static `stock-fdt5.dts` only has placeholder `reg = <0x00 0x00 0x00 0x00>;`).
   - Any board-specific `reserved-memory` additions from `dtbo` or ABL (especially the active continuous splash / framebuffer carveout `cont_splash` / `Display_Reserved` and demura carveout, if any).
   - Runtime `/chosen` properties (`linux,initrd-*`, `kaslr-seed`, `bootargs`).

### Step 2 — Stock XBL / UEFI Configuration (`uefiplat.cfg`)

1. From your own read-only EDL backup of the NP05J boot chain (`xbl_a`, `xbl_config_a`, and `uefi_a` if present on the live GPT — exact partition carrying the UEFI FV on NP05J is `TBD`), unpack the ELF/FV containers offline using standard EDK2 / Qualcomm XBL extraction tools (e.g., `UEFIExtract` / `edk2` tools).
2. Locate `uefiplat.cfg`, which defines:
   - `[MemoryMap]` — Exact DDR carveouts (`UEFI FD`, `UEFI Stack`, `SEC Heap`, `Sched Heap`, `FV Region`, `DXE Heap`, `Display Reserved`, `Display Demura`, `PIL Reserved`, `XBL_Ramdump`, `DBI_Dump`, `SMEM`, `AOP`, `XBL_DT`, `IMEM`, and MMIO register regions) with their cache/execute attributes.
   - `[ConfigParameters]` — Values required for `ConfigurationMapLib.c` (`SharedIMEMBaseAddr`, `DloadCookieAddr`, `NumCpus`, `ShmBridgememSize`, display/UFS flags, etc.).
3. Cross-check every `[MemoryMap]` entry in `uefiplat.cfg` against the live `/sys/firmware/fdt` `reserved-memory` table:
   - Every `no-map` firmware/hypervisor/TrustZone/PIL region in the stock FDT **must** remain protected (`Reserv` / excluded from `Conv` / `DXE_Heap`).
   - `FD_BASE` + `FD_SIZE` (used in `BootShim`, `np05j.fdf`, and `MemoryMapLib.c`) must match the verified NP05J `UEFI FD` slot without colliding with `adspslpi_region` (`end 0xA2880000`), `Kernel`, or `xbl_ramdump_region` (`0xB8000000`).

---

## 5. Open Questions (`TBD` / `TODO(np05j-stock-dtb)`)

- **DRAM bank map:** Exact base addresses and lengths of all physical RAM banks on the 12 GB (and any other) NP05J SKU (`TBD`, requires live `/sys/firmware/fdt`).
- **UEFI FD & stack placement:** Verified NP05J `FD_BASE`, `FD_SIZE`, `PcdCPUCoresStackBase`, `DXE_Heap`, and `DBI_Dump` boundaries (`TBD`, requires NP05J `uefiplat.cfg`).
- **Continuous splash / framebuffer:** Exact physical address, size, pixel format, stride, and native orientation (portrait `1504×2400` vs landscape `2400×1504`) left active by ABL (`TBD`).
- **XBL firmware partition layout & DXE set:** Exact GPT partition(s) holding NP05J's stock UEFI FV and `uefiplat.cfg`, plus minimal DXE list needed for UFS/USB/display (`TBD`).
- **BootShim & header v4 compatibility across OS versions:** Confirm whether NP05J ABL accepts `fastboot boot` with BootShim + header v4 across both RedMagicOS 10.5 (Android 15) and RedMagicOS 11 (Android 16) (`TBD`).
- **Early debug channel:** Whether `uart7` (`0xa9c000`) test pads are accessible on the motherboard (`TBD`) or whether early debugging must rely exclusively on SimpleFB + USB UEFI Fastboot + `ramoops` (`0xE4A00000`).
- **Persistent UEFI variable store:** Whether to use non-persistent volatile variables initially or file-backed storage on an isolated Linux ESP (`TBD`).
