# RedMagic Astra (`NP05J` / `PQ84P01`) Hardware Inventory, Boot Chain & Non-Destructive Extraction Runbook

This document separates advertised specifications, facts directly verified from public NP05J firmware/recovery mirrors, unverified community leads, and items still marked `TODO(np05j-stock-dtb)` or `TBD`. It also defines the **fail-closed EDL backup protocol** and **non-destructive extraction runbook** required before any kernel or UEFI bringup.

---

## 1. Hardware Inventory

### 1.1 Known / Advertised Hardware Specifications

*(Product-level specifications for the 1st-generation RedMagic Astra Gaming Tablet, China: RedMagic Gaming Tablet 3 Pro; model `NP05J`, codename `PQ84P01`, EEA variant; not all board-level wiring details are verified from DTB yet.)*

- **SoC:** Qualcomm Snapdragon 8 Elite (`SM8750-AB`, Oryon V2 2+6, 3 nm)
- **GPU:** Qualcomm Adreno 830
- **RAM / Storage:** 12 GB LPDDR5T / 256 GB UFS 4.1 Pro (exact DRAM bank layout `TBD`)
- **Display:** 9.06" OLED, 2400×1504, up to 165 Hz
- **Cooling / Co-processor:** Active internal cooling fan + RedCore R3 Pro
- **Target Device Stock OS:** Android 16 / RedMagicOS 11 (EEA), GKI `6.6.92-android15`

### 1.2 Verified-from-Firmware Facts

Verified directly from public NP05J mirrors, a live read-only ADB dump, and Nubia's official EEA OTA `dtbo.img`:
- `ygecesefa/Astroid` (`https://github.com/ygecesefa/Astroid`, commit `a2269707029f`, 2026-08-23; EU stock base `REDMAGICOS 10.5.14`, build `NP05J_3.0.0.0.0A16`, containing `boot.img`, `init_boot.img`, `vendor_boot.img`, and stock vendor file trees)
- `ruwaid-7/orangefox_device_nubia_PQ84P01` (`https://github.com/ruwaid-7/orangefox_device_nubia_PQ84P01`, commit `bd9e0ae0bdb1`, 2026-10-27) and `jawadaboumehsen/twrp_device_nubia_PQ84P01` (`https://github.com/jawadaboumehsen/twrp_device_nubia_PQ84P01`, commit `5687bd243460`, 2026-07-22)
- Live read-only unprivileged ADB dump (`REDMAGICOS11.0.8_NP05J_EU`, locked bootloader) + official EEA OTA `REDMAGICOS10.5.14_NP05J_EU` `dtbo.img` overlay index `35` (see `docs/np05j-live-hardware-inventory.md` for full per-subsystem breakdown)

| Component / Property | Verified Value / Evidence | Source |
| --- | --- | --- |
| **Platform / Board Name** | `TARGET_BOARD_PLATFORM := sun`, `TARGET_BOOTLOADER_BOARD_NAME := sun`, `androidboot.hardware=qcom`; live `ro.boot.hardware.revision=NP05JHW1.0`, `ro.boot.dtb_idx=5`, `ro.boot.dtbo_idx=35` | `BoardConfig.mk`, `vendor_boot` bootconfig; live ADB dump |
| **Board DTBO Overlay (Index `35`)** | **Confirmed:** DTBO index `35` (of 37 entries) `"Qualcomm Technologies, Inc. SunP QRD HDK"`, `compatible = "qcom,sunp-hdk"`, `qcom,board-id = <0x1001f 0x0>`; matches live `ro.boot.dtbo_idx=35` | Live ADB dump + official EEA `10.5.14` `dtbo.img` (`sha256 f8c60a62721dc198...`) |
| **SoC Base FDTs in `vendor_boot`** | 10 concatenated SoC base DTBs (zero board data, `qcom,board-id = <0x00 0x00>`): Kera (`0x293`), Sun (`0x26a`, 4 variants), SunP (`0x27f`, 4 variants including `SunP v2 Alt. Thermal Profile SoC` `<0x100027f 0x20000>` and `SunP v2 SoC` `<0x27f 0x20000>`), Tuna (`0x28f`) | `Astroid` `vendor_boot.img` DTB section; same 10-FDT structure in OrangeFox/TWRP `prebuilt/dtb` |
| **Debug UART (SoC DTB)** | `chosen/stdout-path = "/soc/qcom,qupv3_1_geni_se@ac0000/qcom,qup_uart@a9c000:115200n8"` (maps to mainline `uart7`); stock `vendor_boot` disables console (`console=ttynull qcom_geni_serial.con_enabled=0`, `androidboot.serialconsole=0`) | `stock-fdt5.dts`, `vendor_boot.img` header |
| **UFS Host Controller** | `/sys/devices/platform/soc/1d84000.ufshc` (`1d84000.ufshc`) | `recovery.fstab` (`userdata` `sysfs_path`); live `ro.boot.boot_devices` |
| **USB Controller** | `androidboot.usbcontroller=a600000.dwc3`; stock vendor module `dwc3-msm.ko` | `vendor_boot` bootconfig; `Astroid` `vendor_dlkm` |
| **Display & Backlight** | **Confirmed:** DTBO node `qcom,mdss_dsi_himax_hx8874_9p06_dsc_cmd` (`HX8874_9p06_cmd_mode_panel_with_DSC`), OLED, dual-DSI cmd mode (`ctrl0+ctrl1`, `phy0+phy1`), topology `<2 2 2>`, DSC 1.1 8 bpp, `1200×1504` per controller (`2400×1504` total), `60/90/120/144/165 Hz` (live default `165 Hz`, `TW_FRAMERATE := 165`), reset GPIO 98, TE pin, DCS backlight (`/sys/class/backlight/panel0-backlight/brightness`, max `4095`); stock vendor files include `qdcm_calib_data_HX8874_9p06_cmd_mode_panel_with_DSC.json`, `ltm_config_HX8874_9p06_cmd_mode_panel_with_DSC.xml`, `Himax_firmware.bin`, `Himax_mpfw.bin` | Live ADB dump + official EEA `10.5.14` `dtbo.img` (idx 35); `BoardConfig.mk`; `Astroid` `stock/vendor/` file list |
| **GPU Firmware Files** | `gen80000_zap.mbn`, `gen80000_gmu.bin`, `gen80000_sqe.fw`, `gen80000_aqe.fw` | `Astroid` `stock/vendor/firmware/` |
| **Touchscreen** | **Confirmed:** `synaptics_tcm@0` (`"synaptics,tcm-spi"`) on `qupv3_se4_spi` (`a90000.spi`, live `spi0.0`), max 10 MHz, reset GPIO 161, IRQ GPIO 162, `avdd=L14B`, `vdd=L4B` (alt second source `himax_tp@1` `"himax,hxcommon"` on same bus/pins); driver `zte_tpd.ko` (alias `spi:synaptics_tcm_spi`), input device `synaptics_tcm_touch`; landscape recovery sets `SWAP_XY` and `FLIP_Y` | Live ADB dump + official EEA `10.5.14` `dtbo.img` (idx 35); `BoardConfig.mk`; `Astroid` `vendor_dlkm` |
| **Thermal Zone (CPU)** | `/sys/class/thermal/thermal_zone9/temp` (`cpu-0-0-0`) | `BoardConfig.mk` |
| **Cooling Fan** | **Confirmed:** `qcom,pm8550@1/qcom,fan@ef00` (`"soc,fan"`), PWM via PM8550 `pwms@eb00` (`"qcom,pm8350c-pwm"`) ch 3 @ 25 kHz (`40 µs`), tach GPIO 183, `avdd=pm8010m_l7` (`3.012096 V`), live `/sys/kernel/fan` & pinctrl consumer active; `max31760_fan.ko` and `zte_pump.ko` load without overlay 35 nodes (`vendor/bin/fan_service`, `aw_fan*_1.bin` also present) | Live ADB dump + official EEA `10.5.14` `dtbo.img` (idx 35); `Astroid` `stock/vendor/` & `vendor_dlkm/` |
| **Wi-Fi / Bluetooth** | `qca_cld3_peach.ko`, `qca_cld3_peach_v2.ko`; live `ro.vendor.feature.board_wlan_bt_chip=WCN7861`, DTBO `qcom,cnss-peach` / `qcom,peach-bt` | Live ADB dump + official EEA `10.5.14` `dtbo.img` (idx 35); `Astroid` `vendor_dlkm/` file list |
| **Audio / Haptics / Keys / Hall** | `tfa98xx_dlkm.ko` (`tfa98xx.cnt`; `tfa98xx@34/35` on `i2c_hub_3`), `haptic_86938.ko` (`haptic_hv_l@5A`/`r@5B` on `i2c_hub_4`), `gpio_keys_nubia.ko` (`game_sw` GPIOs 198/199), `ah1898_hall.ko`/`ah1898_hall2.ko` (IRQ GPIOs 65/66) | Live ADB dump + official EEA `10.5.14` `dtbo.img` (idx 35); `Astroid` `stock/vendor/` & `vendor_dlkm/` file list |
| **Example Global Fingerprint** | `nubia/PQ84P01-UN/PQ84P01:15/...` (Android 15, RedMagicOS 10.5.14) | XDA return-to-stock guide (2026-10-17) |

### 1.3 Community Leads Verification Status & Remaining Missing Board Data

- **Community leads (`tanaiporserver/np05j-uefi-woa-research`, commit `496dbc8809d2`, 2026-12-27) — status after live ADB dump + official EEA `10.5.14` `dtbo.img` verification:**
  - **Confirmed:** Board DTBO index `35` `"SunP QRD HDK"` (`qcom,sunp-hdk`), `board-id <0x1001f 0x0>` — matches live `ro.boot.dtbo_idx=35` and official EEA `10.5.14` `dtbo.img` overlay `35`.
  - **Confirmed:** Panel node `qcom,mdss_dsi_himax_hx8874_9p06_dsc_cmd` (`HX8874_9p06_cmd_mode_panel_with_DSC`, dual-DSI command mode, DSC 1.1 8 bpp, `1200×1504` per controller).
  - **Confirmed:** Touchscreen `synaptics_tcm` (`synaptics_tcm@0`, `"synaptics,tcm-spi"`) attached to `qupv3_se4_spi` (`a90000.spi`, live `spi0.0`).
  - **Confirmed:** Active fan driven via PM8550 LPG PWM (`qcom,pm8550@1/qcom,fan@ef00` `"soc,fan"`, `pwms@eb00` `"qcom,pm8350c-pwm"` ch 3 @ 25 kHz, tach GPIO 183, `pm8010m_l7`; note `max31760_fan.ko` and `zte_pump.ko` load in live `/proc/modules` without overlay `35` nodes).
  - **Unverified:** Firehose loader filename `devprg_NP05J.melf` (also cited in XDA 9008 unbrick documentation; not yet independently verified against a trusted 9008 package).
- **Pending board-specific verification (`TODO(np05j-stock-dtb)` / `TBD`):**
  - Verification of `dtbo_a` on running `REDMAGICOS11.0.8_NP05J_EU` against the extracted `10.5.14` EEA `dtbo.img` (no public `11.0.8` OTA URL found)
  - Active SPMI PMIC bus/SID assignments (overlay `35` lists `pmk8550`, `pm8550`, `pm8550ve`, `pm8550vs`, `pm8010`, `pmih010x`, `pmr735d`, `smb1396`, `smb1510`), exact regulator rails/limits, and power-sequencing polarities (`TODO(np05j-stock-dtb)`)
  - Physical DRAM bank map and runtime framebuffer address/stride (`TBD`, requires live `/sys/firmware/fdt`)
  - GPIO active polarities and remaining board wiring details not yet audited from full overlay `35` / live FDT (`TODO(np05j-stock-dtb)`)
  - Exact `WCN7861` WLAN PCIe slot/BDF/calibration (`board-2.bin`) and Bluetooth UART wiring (`TODO(np05j-stock-dtb)`)
  - RedCore R3 Pro co-processor bus and power interface (`TBD`, no node or module name identified in live dump or overlay `35`)
  - Full physical UFS LUN table and exact partition sizes on EEA RedMagicOS 11 units (live `by-name` confirms `sda`–`sdf`, `uefi_a/b`, and `ztecfg`, but sizes are blocked for shell; verify via live read-only GPT dump)

---

## 2. Stock Boot Chain & Partition Layout

### 2.1 Boot Architecture

- **Boot Image Format:** Android Boot Image **header v4**, page size **4096 bytes**, **A/B slots** (`_a` / `_b`), **AVB** (`vbmeta`, `vbmeta_system`), **UEFI-based Qualcomm XBL/ABL** (`TARGET_USES_UEFI := true`).
- **Split Boot Images:**
  - `boot_{a,b}` — GKI kernel (`Image`) only (`ramdisk_size = 0`).
  - `init_boot_{a,b}` — Generic Android ramdisk.
  - `vendor_boot_{a,b}` — `VNDRBOOT` header v4 containing the vendor ramdisk (LZ4, vendor kernel modules), the concatenated SoC base DTBs, kernel command line, and `bootconfig`.
  - `dtbo_{a,b}` — Board-specific Device Tree Overlay table applied by ABL onto the selected SoC base DTB before booting Linux.
- **Dynamic Partitions:** Single `super` partition (`qti_dynamic_partitions` group with `_a`/`_b` slot suffix) holding EROFS logical partitions: `system`, `system_ext`, `product`, `vendor`, `vendor_dlkm`, `odm`, `system_dlkm`. `userdata` and `metadata` use F2FS with inline hardware-wrapped encryption (`wrappedkey_v0`).

### 2.2 Verified Stock Boot Image Inspection (`Astroid` `NP05J_3.0.0.0.0A16`, EU)

| Image | Header / Format | Verified Fields | SHA-256 (mirror copy) |
| --- | --- | --- | --- |
| `boot.img` | `ANDROID!` header v4 | `kernel_size = 36243968`, `ramdisk_size = 0`; kernel banner: `Linux version 6.6.56-android15-8-g38447e018c92-ab12829524-4k ... Thu Dec 19 17:58:46 UTC 2024` | `6e1885b8a4e3be24dc0e47c031447ff1f84cb2f694dbc258af82644c68dd437a` |
| `init_boot.img` | `ANDROID!` header v4 | `ramdisk_size = 2460696` | `450672735f5f7c683cbbcd8a4de5a15b6c2de81ec08591ffc235c9a55487dfba` |
| `vendor_boot.img` | `VNDRBOOT` header v4 | `page_size = 4096`, `vendor_ramdisk_size = 8792254`, `dtb_size = 4480875`, `dtb_addr = 0x1f00000`, `bootconfig_size = 232`; 10 concatenated SoC FDTs (`dtb` sha256 `38d14048d3dbb5cb...`) | `a297386f29a77887bfca8eef1394ee70588d7aca9a3aab5e6c3f0339b88af591` |

Verified `vendor_boot.img` command line and bootconfig (`NP05J_3.0.0.0.0A16`):

```text
cmdline:
video=vfb:640x400,bpp=32,memsize=3072000 nosoftlockup console=ttynull qcom_geni_serial.con_enabled=0 bootconfig

bootconfig:
androidboot.hardware=qcom
androidboot.memcg=1
androidboot.usbcontroller=a600000.dwc3
androidboot.load_modules_parallel=true
androidboot.hypervisor.protected_vm.supported=true
androidboot.vendor.qspa=true
androidboot.serialconsole=0
```

### 2.3 Observed Partition Sizes (from GPT `rawprogram4.xml` via `BoardConfig.mk`)

*(4096-byte UFS sectors; verify against your own unit's live GPT dump before relying on these values.)*

| Partition | Size (bytes) | Sectors (4096 B) | Size (MiB / GiB) | Notes |
| --- | ---: | ---: | ---: | --- |
| `boot` (`_a`/`_b`) | `100663296` | `24576` | `96 MiB` | GKI kernel (`ANDROID!` v4) |
| `vendor_boot` (`_a`/`_b`) | `100663296` | `24576` | `96 MiB` | Vendor ramdisk + SoC DTBs (`VNDRBOOT` v4) |
| `init_boot` (`_a`/`_b`) | `8388608` | `2048` | `8 MiB` | Generic Android ramdisk |
| `dtbo` (`_a`/`_b`) | `25165824` | `6144` | `24 MiB` | Board DT overlays (`TODO(np05j-stock-dtb)`) |
| `recovery` | `104857600` | `25600` | `100 MiB` | Recovery partition size in `BoardConfig.mk` |
| `super` | `17179869184` | `4194304` | `16 GiB` | Dynamic partitions (`qti_dynamic_partitions`, usable `17175674880` B) |

### 2.4 Observed Stock Kernel Versions & GPL Source Status

| Version String | Observed Context |
| --- | --- |
| `6.6.30-android15-8` | Prebuilt recovery kernel in `orangefox_device_nubia_PQ84P01` (`bd9e0ae0bdb1`) and `twrp_device_nubia_PQ84P01` (`5687bd243460`); their `prebuilt/dtb` files are byte-identical (`sha256 af8c4eb32b3d9c77...`) and hold the same 10 SoC FDT families. |
| `6.6.56-android15-8-g38447e018c92-ab12829524-4k` | Stock `Astroid` mirror (`NP05J_3.0.0.0.0A16`, RedMagicOS 10.5.14 EU, built `Thu Dec 19 17:58:46 UTC 2024`). |
| `6.6.92-android15-8-g3637f4904cf5-ab13944661-4k` | Live target device stock OS (`REDMAGICOS11.0.8_NP05J_EU`, Android 16 / SDK 36; `#1 SMP PREEMPT Sat Aug 16 00:04:49 UTC 2025`, `clang 18` `r510928`, 4K pages). |

- **GPL kernel source:** The Nubia open-source GitHub account (`ztemt`) lists 75 repositories, with the newest being `NX729J` (2023). No public `NP05J`, `PQ84P01`, or SM8750 Nubia kernel source repository has been found.

### 2.5 Bootloader Lock & `11.0.8` EDL Notes (Community Reports — Do Not Unlock or Flash Blindly)

Per XDA community documentation for NP05J (May 2026 unlock thread `#4787673`, full unlock guide `#4791395` including the 2026-12-22 report on `REDMAGICOS11.0.8_NP05J_EU`, and 2026-10-17 return-to-stock guide `#4805318`):
- The **stock ABL** does **not** expose `fastboot flashing unlock` or `fastboot flashing lock`.
- Bootloader lock state is stored in `devinfo`. Community unlock procedures operate locally over Qualcomm EDL (9008) using the NP05J firehose programmer (`devprg_NP05J.melf` / `firehose.melf`, no paid server auth or paid `signed ztecfg` required) with an engineering/unlock ABL (`abl_unlock.elf`) and a temporary `gpt_main4` rename (`vbmeta_a/b` -> `xbmeta_a/b`, `pvmfw_a/b` -> `xvmfw_a/b`), followed by restoring the backup and factory resetting (wipes user data).
- **`REDMAGICOS11.0.8_NP05J_EU` (Android 16) verification (2026-12-22 XDA report, `#4791395` post `#49`):**
  - Confirmed working on exact build `REDMAGICOS11.0.8_NP05J_EU`.
  - No anti-rollback (ARB) block observed when booting the mid-2025 `abl_unlock.elf` on `11.0.8`.
  - Live `gpt_main4` partition offsets and sizes on `11.0.8` match `10.5.15`.
  - **EDL entry caveat on `11.0.8`:** `fastboot reboot edl` / `fastboot oem edl` do not work from `fastbootd`, and the 3-button combo can loop back to `fastbootd`. Reliable EDL entry: unplug USB, select **Power off** in the red bootloader menu (Vol +/- and Power), wait until the display is completely off, then hold **Vol+ and Vol-** while plugging in USB to enter Qualcomm 9008.
- **Side effects & relock warning:** Unlocking breaks Play Integrity / TEE key attestation (Widevine L1 remains intact while stock vendor/`persist` stay untouched). **Never relock the bootloader while any modified partition is present** — return-to-stock relocking requires full stock firmware first, locking via engineering ABL, then writing stock `abl` back over EDL. Never flash device-unique partitions from another unit's dump.

---

## 3. Fail-Closed EDL Backup Protocol (`devprg_NP05J.melf`)

Before **any** future experimental boot or bootloader work is ever attempted, a complete, verified, **read-only** Qualcomm EDL (9008 / Firehose) backup of the target tablet is mandatory.

### 3.1 Fail-Closed Rules

1. **Read-only only:** Never run write, erase, or format commands (`edl w`, `edl wl`, `edl wf`, `edl e`, `edl erase`, `edl setbootablestoragedrive`) during backup. If any step fails, errors out, or produces a truncated file, **stop immediately**.
2. **Verify the firehose programmer first:** Obtain `devprg_NP05J.melf` from a trusted NP05J 9008 package, record its SHA-256 locally, and never substitute a programmer for a different SoC or OEM.
3. **Never cross-flash unique partitions:** Do **not** restore `persist`, `modemst1`, `modemst2`, `fsg`, `devinfo`, `ztecfg` (also referred to as `zteconfig` in XDA notes), or `frp` from another tablet's dump — doing so can permanently corrupt calibration, Widevine/keybox/DRM, serial/IMEI/MAC identity, or bootloader lock state.
4. **Verify every read with sizes + SHA-256 (and double-read critical partitions):** Compare byte sizes against the live GPT (`sectors * 4096`) and verify critical partitions across two independent reads (`sha256sum` must match byte-for-byte).
5. **Two-copy archival:** Keep verified copies of the backup and `SHA256SUMS` on two separate physical storage devices (marked read-only / immutable).

### 3.2 Critical Device-Unique Partitions

Confirm exact partition names and LUN numbers from your live `edl printgpt` output (LUN assignments are `TBD` until read from the device):

- `persist` — OEM sensor/display/Wi-Fi/BT calibration and persistent device state
- `modemst1`, `modemst2`, `fsg` — Modem/RF/NV EFS storage (and `modem` if present on the GPT)
- `devinfo` — Bootloader lock state and device flags
- `ztecfg` / `zteconfig` — Nubia/ZTE device configuration partition (exact spelling varies in community notes; back up whichever name(s) appear in live GPT)
- `frp` — Factory Reset Protection state
- Plus all boot-chain partitions across both slots: `xbl_a/b`, `xbl_config_a/b`, `abl_a/b`, `uefi_a/b` (if present), `boot_a/b`, `init_boot_a/b`, `vendor_boot_a/b`, `dtbo_a/b`, `vbmeta_a/b`, `vbmeta_system_a/b`, `recovery` (if present), `misc`, `metadata`.

### 3.3 Read-Only EDL Backup Sequence (`bkerler/edl`)

```bash
# Run on the host while the device is in Qualcomm 9008 (EDL) mode.
# Adjust LOADER path to your verified devprg_NP05J.melf.
LOADER="./devprg_NP05J.melf"
OUT="./np05j-edl-backup-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT/gpt" "$OUT/critical-pass1" "$OUT/critical-pass2" "$OUT/bootchain"

sha256sum "$LOADER" | tee "$OUT/loader.sha256"

# 1. Read GPT layout across all UFS LUNs (strictly read-only)
edl printgpt --memory=ufs --loader="$LOADER" | tee "$OUT/gpt/printgpt.txt"
for lun in 0 1 2 3 4 5; do
  edl rg "$OUT/gpt/gpt_main${lun}.bin" "$OUT/gpt/gpt_backup${lun}.bin" \
    --lun="$lun" --memory=ufs --loader="$LOADER" || true
done

# 2. Dump critical unique partitions TWICE and compare hashes (pass 1 vs pass 2)
#    Adjust names to match printgpt.txt (e.g. ztecfg vs zteconfig, modem if present).
CRITICAL_PARTS=(persist modemst1 modemst2 fsg devinfo frp ztecfg)
for part in "${CRITICAL_PARTS[@]}"; do
  edl r "$part" "$OUT/critical-pass1/${part}.img" --memory=ufs --loader="$LOADER"
done
for part in "${CRITICAL_PARTS[@]}"; do
  edl r "$part" "$OUT/critical-pass2/${part}.img" --memory=ufs --loader="$LOADER"
done

(cd "$OUT/critical-pass1" && sha256sum *.img | sort) > "$OUT/critical-pass1.sha256"
(cd "$OUT/critical-pass2" && sha256sum *.img | sort) > "$OUT/critical-pass2.sha256"
diff -u "$OUT/critical-pass1.sha256" "$OUT/critical-pass2.sha256"
# FAIL CLOSED: if diff is non-empty, STOP and investigate USB/cable stability.

# 3. Dump boot chain (both A and B slots)
BOOT_PARTS=(
  boot_a boot_b init_boot_a init_boot_b vendor_boot_a vendor_boot_b
  dtbo_a dtbo_b vbmeta_a vbmeta_b vbmeta_system_a vbmeta_system_b
  abl_a abl_b xbl_a xbl_b xbl_config_a xbl_config_b
)
for part in "${BOOT_PARTS[@]}"; do
  edl r "$part" "$OUT/bootchain/${part}.img" --memory=ufs --loader="$LOADER"
done

# 4. Optional full read-only dump of all partitions except userdata (check free disk space first!)
# edl rl "$OUT/all-partitions" --skip=userdata --memory=ufs --loader="$LOADER"

# 5. Record master SHA-256 manifest
(cd "$OUT" && find gpt critical-pass1 bootchain -type f | sort | xargs sha256sum) > "$OUT/SHA256SUMS"
(cd "$OUT" && sha256sum -c SHA256SUMS)
```

---

## 4. Non-Destructive Extraction Runbook

### 4.1 Honest Privilege & Bootloader Requirements

*(Updated from live read-only testing on unrooted `REDMAGICOS11.0.8_NP05J_EU`, locked bootloader, `uid=2000` `shell`.)*

| Target Artifact | Unprivileged `adb shell` (Locked Bootloader) | Rooted `adb shell` / Recovery | Read-Only EDL (`devprg_NP05J.melf`) | Offline OTA (`payload.bin`) |
| --- | --- | --- | --- | --- |
| `getprop`, `uname -a`, `/proc/modules`, `dumpsys` | **Readable** (confirmed on live `11.0.8`) | Readable | N/A | N/A |
| `/proc/cmdline`, `/proc/partitions`, `/proc/iomem` | **Blocked** (confirmed denied under production SELinux on live `11.0.8`) | Readable | N/A | N/A |
| `/sys/firmware/fdt`, `/proc/device-tree` | **Mostly blocked** (`/sys/firmware/fdt` and `/proc/device-tree/soc` denied; only DT root dirs, `reserved-memory` node names, and `/memory` property names readable) | Readable | N/A (live FDT is runtime-only) | N/A (static `vendor_boot` + `dtbo` only) |
| `dmesg` | **Blocked** (confirmed denied on live `11.0.8`) | Readable | N/A | N/A |
| Panel / backlight / input / thermal / fan / LEDs `sysfs` | **Partially readable** (readable: thermal zone types, cooling device types, `power_supply` names, DRM connector names, `/sys/kernel/fan` & pinctrl consumers; **blocked**: backlight, `hwmon`, `/sys/class/leds`, input/I2C/SPI names, `/vendor/firmware`, `.ko` module files) | Readable | N/A | N/A |
| Raw partitions (`boot`, `init_boot`, `vendor_boot`, `dtbo`) | **Not readable** (`by-name` symlinks and `vendor_dlkm` filenames readable, but block reads and partition sizes blocked) | Readable via `dd` | Readable via `edl r` | Extractable offline via `payload-dumper-go` or HTTP `Range` requests |

> **Safety reminder:** None of the commands below unlock the bootloader, modify partitions, or flash images. Do **not** unlock the bootloader solely to extract stock DTBs when offline OTA extraction or read-only inspection suffices.

### 4.2 Method A — Unprivileged ADB Read-Only Inspection (Locked Bootloader OK)

```bash
OUT="./np05j-adb-dump-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"

adb devices -l | tee "$OUT/adb-device.txt"

# Basic identity, active slot, kernel version, cmdline, bootconfig
adb shell 'uname -a' > "$OUT/uname.txt"
adb shell 'getprop' > "$OUT/getprop.txt"
adb shell 'getprop ro.boot.slot_suffix' > "$OUT/slot_suffix.txt"
adb shell 'cat /proc/cmdline' > "$OUT/proc-cmdline.txt" 2>&1 || true
adb shell 'cat /proc/bootconfig' > "$OUT/proc-bootconfig.txt" 2>&1 || true
adb shell 'cat /proc/version' > "$OUT/proc-version.txt" 2>&1 || true
adb shell 'cat /proc/modules' > "$OUT/proc-modules.txt" 2>&1 || true

# Best-effort live Device Tree (may require root depending on SELinux/permissions)
adb shell 'ls -la /sys/firmware/fdt /proc/device-tree' > "$OUT/fdt-perms.txt" 2>&1 || true
adb exec-out 'cat /sys/firmware/fdt' > "$OUT/live-fdt.dtb" 2>"$OUT/live-fdt.err" || true
if [ -s "$OUT/live-fdt.dtb" ]; then
  file "$OUT/live-fdt.dtb" | tee "$OUT/live-fdt.file.txt"
fi
adb exec-out 'tar -cf - /proc/device-tree 2>/dev/null' > "$OUT/proc-device-tree.tar" || true

# Best-effort dmesg (often restricted without root)
adb shell 'dmesg' > "$OUT/dmesg.txt" 2>&1 || true

# Display / backlight / DRM info
adb shell '
  echo "=== backlight ==="
  for d in /sys/class/backlight/*; do
    echo "--- $d ---"
    ls -la "$d"
    for f in brightness max_brightness actual_brightness bl_power type; do
      [ -r "$d/$f" ] && echo "$f=$(cat "$d/$f")"
    done
  done
  echo "=== drm ==="
  ls -la /sys/class/drm/ 2>&1
  for d in /sys/class/drm/card*-*; do
    echo "--- $d ---"
    for f in status modes enabled dpms; do
      [ -r "$d/$f" ] && echo "$f: $(cat "$d/$f")"
    done
  done
  echo "=== dumpsys display (trimmed) ==="
  dumpsys display | grep -iE "DisplayDeviceInfo|DisplayMode|width|height|fps|panel|hdr|brightness" | head -n 120
' > "$OUT/display-info.txt" 2>&1 || true

# Touchscreen / input devices
adb shell '
  echo "=== /proc/bus/input/devices ==="
  cat /proc/bus/input/devices 2>&1
  echo "=== /sys/class/input ==="
  for d in /sys/class/input/event*; do
    [ -r "$d/device/name" ] && echo "$d: $(cat "$d/device/name")"
  done
  echo "=== SPI & I2C devices ==="
  ls -la /sys/bus/spi/devices/ /sys/bus/i2c/devices/ 2>&1
' > "$OUT/input-bus-info.txt" 2>&1 || true

# Fan, PWM, thermal zones, and power supplies
adb shell '
  echo "=== thermal zones ==="
  for z in /sys/class/thermal/thermal_zone*; do
    [ -r "$z/type" ] && echo "$z: type=$(cat "$z/type") temp=$(cat "$z/temp" 2>/dev/null)"
  done
  echo "=== cooling devices ==="
  for c in /sys/class/thermal/cooling_device*; do
    [ -r "$c/type" ] && echo "$c: type=$(cat "$c/type") cur=$(cat "$c/cur_state" 2>/dev/null) max=$(cat "$c/max_state" 2>/dev/null)"
  done
  echo "=== hwmon / fan / pwm ==="
  ls -la /sys/class/hwmon/ /sys/class/pwm/ 2>&1
  find /sys/devices -maxdepth 4 -iname "*fan*" 2>/dev/null
  echo "=== power_supply ==="
  for p in /sys/class/power_supply/*; do
    [ -r "$p/type" ] && echo "$p: type=$(cat "$p/type")"
  done
' > "$OUT/thermal-fan-power.txt" 2>&1 || true
```

### 4.3 Method B — Fastboot Read-Only Queries (`getvar` Only)

If you boot into fastboot mode (`adb reboot bootloader` or hardware key combination), run **only** read-only `getvar` queries:

```bash
OUT="./np05j-fastboot-info-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"

fastboot devices -l | tee "$OUT/fastboot-device.txt"
fastboot getvar product 2>&1 | tee "$OUT/getvar-product.txt"
fastboot getvar current-slot 2>&1 | tee "$OUT/getvar-slot.txt"
fastboot getvar unlocked 2>&1 | tee "$OUT/getvar-unlocked.txt"
fastboot getvar version-bootloader 2>&1 | tee "$OUT/getvar-bl.txt"
# NOTE: getvar all includes serial numbers; redact before sharing publicly.
fastboot getvar all 2>&1 | tee "$OUT/getvar-all.txt"

# Return cleanly to stock Android without modifying anything
fastboot reboot
```

### 4.4 Method C — Rooted ADB / Custom Recovery Read-Only Partition & FDT Dump

Only applicable if you already have root (`su`) or a read-only recovery shell. Never modify `/dev/block/*`.

```bash
OUT="./np05j-root-dump-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"

# Check active slot
SLOT=$(adb shell 'getprop ro.boot.slot_suffix' | tr -d '\r')
echo "Active slot: ${SLOT:-unknown}"

# Dump live FDT, /proc/device-tree, and dmesg with root
adb exec-out 'su -c "cat /sys/firmware/fdt"' > "$OUT/live-fdt.dtb"
adb exec-out 'su -c "tar -cf - /proc/device-tree 2>/dev/null"' > "$OUT/proc-device-tree.tar"
adb shell 'su -c "dmesg"' > "$OUT/dmesg.txt"
adb shell 'su -c "ls -la /dev/block/bootdevice/by-name/"' > "$OUT/by-name.txt"

# Read-only dd of boot chain partitions for BOTH slots (adjust _a/_b if needed)
for part in boot_a boot_b init_boot_a init_boot_b vendor_boot_a vendor_boot_b dtbo_a dtbo_b; do
  adb exec-out "su -c \"dd if=/dev/block/bootdevice/by-name/${part} bs=1048576 status=none\"" \
    > "$OUT/${part}.img"
done
```

### 4.5 Method D — Offline OTA `payload.bin` Extraction (`payload-dumper-go`)

If you have an official RedMagicOS full OTA `.zip` (containing `payload.bin`), you can extract `boot`, `init_boot`, `vendor_boot`, and `dtbo` **completely offline** without root, EDL, or even connecting the tablet:

```bash
OTA_ZIP="./RedMagicOS-NP05J-OTA.zip"
OUT="./np05j-ota-extract-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"

sha256sum "$OTA_ZIP" | tee "$OUT/ota-zip.sha256"

# Extract payload.bin from the OTA archive (if not already extracted)
unzip -j "$OTA_ZIP" payload.bin -d "$OUT"
sha256sum "$OUT/payload.bin" | tee "$OUT/payload.sha256"

# List available partitions inside payload.bin
payload-dumper-go -l "$OUT/payload.bin" | tee "$OUT/payload-partitions.txt"

# Extract boot-chain partitions offline
payload-dumper-go \
  -p boot,init_boot,vendor_boot,dtbo \
  -o "$OUT/images" \
  "$OUT/payload.bin"

# Optional: also extract vendor/vendor_dlkm for firmware/module inventory
# payload-dumper-go -p vendor,vendor_dlkm -o "$OUT/images" "$OUT/payload.bin"
```

> **Note:** Offline OTA extraction yields `vendor_boot.img` and `dtbo.img` (which is enough to resolve almost all `TODO(np05j-stock-dtb)` board overlay entries), whereas runtime-populated `/memory` banks and ABL-injected framebuffer nodes require a live `/sys/firmware/fdt` dump from the tablet.

### 4.6 Live ADB Dump Results, Range-Request EEA DTBO Extraction & Remaining Path to `/sys/firmware/fdt`

- **Live read-only ADB dump (`REDMAGICOS11.0.8_NP05J_EU`):** Running Method A as unprivileged `shell` (`uid=2000`, locked bootloader, `verifiedbootstate=green`, slot `_a`) succeeded in collecting full build/kernel identity (`6.6.92-android15-8-g3637f4904cf5-ab13944661-4k`), `ro.boot.dtb_idx=5`, `ro.boot.dtbo_idx=35`, 474 loaded modules, `dumpsys` display/input/sensor/battery/USB state, readable `sysfs` consumers (dual DSI, `spi0.0` touch, `pm8550@1:qcom,fan@ef00`), and `/dev/block/bootdevice/by-name` symlinks (`sda`–`sdf`, including `uefi_a/b` and `ztecfg`). Production SELinux blocked `/sys/firmware/fdt`, `/proc/cmdline`, `/proc/partitions`, `/proc/iomem`, `dmesg`, `/proc/device-tree/soc`, backlight/hwmon/LEDs, and raw block reads. See `docs/np05j-live-hardware-inventory.md` for the full sanitized inventory.
- **Official EEA OTA `dtbo.img` via HTTP range requests:** Nubia's public EEA full OTA (`https://rom.download.nubia.com/Europe/PQ84P01%28NP05J%29/REDMAGICOS10.5.14_NP05J_EU/update.zip`, `7,136,334,816` bytes, linked from `help.redmagic.gg`) stores `payload.bin` uncompressed inside the ZIP archive. Reading the ZIP central directory and `payload.bin` manifest via HTTP `Range` requests reconstructed the complete `18,874,368`-byte `dtbo.img` (`sha256 f8c60a62721dc198ba73b806a18361f1f7000cc84e4b7acfe8ec1387901230b4`, verified against the payload manifest; 37 overlays, with index `35` matching live `ro.boot.dtbo_idx=35`) while transferring only ~0.4 MB of payload data. No public `REDMAGICOS11.0.8_NP05J_EU` OTA URL was found (HTTP 404 on the analogous path), so confirming whether `dtbo_a` changed between `10.5.14` and `11.0.8` remains pending.
- **Remaining path to `/sys/firmware/fdt`:** Because `/sys/firmware/fdt` (which holds runtime-injected `/memory` DRAM banks and the ABL framebuffer carveout) is assembled in RAM at boot and denied to unprivileged `shell` under enforcing SELinux, capturing it requires **root access** or **booting a custom kernel** (e.g., temporary `fastboot boot` or a recovery kernel on an unlocked unit). A **read-only EDL dump** provides raw static partitions (`dtbo_a/b`, `vendor_boot_a/b`, `xbl`, `uefi_a/b`, and the live GPT — useful for `11.0.8` `dtbo` verification and `uefiplat.cfg`), but **does not** yield the live runtime FDT.

---

## 5. SHA-256 Verification & Post-Extraction Validation

Always generate and check a `SHA256SUMS` manifest immediately after extraction, and validate extracted FDT/DTBO files offline using this repository's tooling:

```bash
# 1. Create and verify SHA-256 manifest for all extracted artifacts
(cd "$OUT" && find . -maxdepth 3 -type f ! -name SHA256SUMS | sort | xargs sha256sum) > "$OUT/SHA256SUMS"
(cd "$OUT" && sha256sum -c SHA256SUMS)

# 2. Verify extracted live-fdt.dtb (if present) has valid FDT magic (d0 0d fe ed) and decompiles cleanly
if [ -s "$OUT/live-fdt.dtb" ]; then
  xxd -l 4 "$OUT/live-fdt.dtb"
  dtc -I dtb -O dts -o "$OUT/live-fdt.dts" "$OUT/live-fdt.dtb"
fi

# 3. Inspect vendor_boot.img DTBs using the repo extractor
scripts/extract-stock-dtb.py --help
# Example: extract SoC FDTs from vendor_boot.img into a working directory
# scripts/extract-stock-dtb.py "$OUT/images/vendor_boot.img" -o "$OUT/extracted-dtb"

# 4. If dtbo.img was extracted, unpack and decompile every overlay with the repo extractor
#    to identify the exact NP05J board-id, panel, touch, PMIC, and fan nodes.
# scripts/extract-stock-dtb.py "$OUT/images/dtbo.img" --out "$OUT/extracted-dtbo" --report-prefix dtbo
```

Verify that:
- `boot.img`, `init_boot.img`, `vendor_boot.img`, and `dtbo.img` sizes match the expected GPT partition sizes (for `dd`/EDL dumps) or `payload-dumper-go` verified hashes (for OTA extracts).
- Every `sha256sum -c SHA256SUMS` check exits `0`.
- Keep raw firmware dumps and proprietary vendor binaries **outside** this git repository (never commit proprietary blobs or device-unique partitions).
