# RedMagic Astra (`NP05J` / `PQ84P01`) Live Hardware Inventory & Official EEA DTBO Analysis

This document records the sanitized hardware and software inventory of the 1st-generation **RedMagic Astra Gaming Tablet** (`NP05J` / `PQ84P01`, Qualcomm `SM8750`, EEA variant) obtained from a live unrooted tablet and from Nubia's official EEA OTA `dtbo.img`.

To keep evidence provenance strict and auditable, every claim in this document is attributed to one of four evidence tiers:

| Evidence Tag | Meaning |
| --- | --- |
| **Live dump** | Observed directly via read-only unprivileged `adb shell` (`uid=2000`) on a stock, locked, unrooted EEA tablet running `REDMAGICOS11.0.8_NP05J_EU`. |
| **DTBO (10.5.14, idx 35)** | Extracted from Nubia's official public `REDMAGICOS10.5.14_NP05J_EU` OTA `dtbo.img`, overlay index `35` (matching live `ro.boot.dtbo_idx=35`). |
| **Property flag** | Android system/vendor property (`getprop`) indicating OS/OEM build configuration; treated as a hint unless corroborated by DTBO or live hardware state. |
| **Unverified inference** | Technical hypothesis not yet confirmed by driver source, schematic, or live bus probing. |

> **Privacy note:** This inventory is sanitized for a public repository. It omits all device-unique identifiers (serial numbers, MAC addresses, IMEI/MEID, Android IDs, SSIDs, and input descriptor hashes) and contains no raw dump files.

---

## 1. Sources and Method

1. **Live Read-Only ADB Inspection (`REDMAGICOS11.0.8_NP05J_EU`):**
   - Conducted strictly read-only over `adb shell` as unprivileged user `shell` (`uid=2000`) on a locked, unrooted production `user` build (`ro.boot.flash.locked=1`, `verifiedbootstate=green`).
   - Collected non-unique software properties (`getprop`), kernel version (`uname`), CPU/memory summaries, `/proc/modules` (474 loaded modules), `dumpsys` outputs (display, battery, input, sensors, USB), readable `sysfs` and `/proc/device-tree` metadata, and `/dev/block/bootdevice/by-name` symlinks.
   - No bootloader unlocking, rooting, or partition modification was performed.
2. **Official EEA OTA DTBO Extraction (`REDMAGICOS10.5.14_NP05J_EU`):**
   - Obtained from Nubia's public EEA full OTA (`update.zip`, linked from `help.redmagic.gg`, no login required).
   - Because `payload.bin` is stored uncompressed inside the ZIP archive, the `dtbo` partition was extracted selectively using HTTP `Range` requests (~0.4 MB transferred out of the 7.14 GB archive) and verified byte-for-byte against the OTA payload manifest SHA-256.
   - Overlay index `35` was selected because it matches the live tablet's `ro.boot.dtbo_idx=35` and hardware nodes observed in live `sysfs`.
3. **Mainline Linux Cross-Check (`7.4`):**
   - Upstream driver availability and `sm8750.dtsi` node addresses were verified directly against mainline `torvalds/linux` (`v7.4-19472-ga79543c10b20`).

---

## 2. Software Identity

All values below are from the **Live dump** unless noted otherwise.

| Field | Value | Evidence / Notes |
| --- | --- | --- |
| **OS Build** | `REDMAGICOS11.0.8_NP05J_EU` | Live dump |
| **Android Version / SDK** | Android `16` / SDK `36` | Live dump; security patch `2026-10-01` |
| **System Build Fingerprint** | `nubia/PQ84P01-EEA/PQ84P01:16/BQ2A.250705.001-BP2A.250605.031.A3/20261014.231338:user/release-keys` | Live dump (non-unique release image fingerprint) |
| **Vendor / ODM / Bootimage Base** | Android `15` (`AQ3A.240812.002`), same build timestamp (`20261014.231338`) | Live dump (Android 16 system over Android 15 vendor/GRF split) |
| **Hardware Revision** | `ro.boot.hardware.revision=NP05JHW1.0` | Live dump |
| **Platform / SoC** | `ro.board.platform=sun`, `ro.soc.model=SM8750` | Live dump |
| **Boot Storage Device** | `ro.boot.boot_devices=soc/1d84000.ufshc` | Live dump (matches mainline `&ufs_mem_hc`) |
| **Kernel String** | `Linux 6.6.92-android15-8-g3637f4904cf5-ab13944661-4k #1 SMP PREEMPT Sat Aug 16 00:04:49 UTC 2025` | Live dump; built with `clang 18` (`r510928`), 4 KiB page size |
| **Active A/B Slot** | `_a` | Live dump |
| **Bootloader Lock / AVB** | `ro.boot.flash.locked=1`, `verifiedbootstate=green` | Live dump (locked, verified stock) |
| **Selected Base DTB Index** | `ro.boot.dtb_idx=5` | Live dump; corresponds to `stock-fdt5` (`SunP v2 Alt. Thermal Profile SoC`) in `vendor_boot` |
| **Selected Board DTBO Index** | `ro.boot.dtbo_idx=35` | Live dump; corresponds to overlay `35` (`SunP QRD HDK`, `qcom,board-id <0x1001f 0x0>`) in EEA `dtbo.img` |
| **SKU Connectivity Profile** | `pad_wifi_only=true`, `zte_feature_wifi_only=true`, modem `qspa` disabled | Property flag + live dump (Wi-Fi-only tablet) |

---

## 3. CPU and Memory

### 3.1 CPU Topology (Live Dump)

| Cores | Count | Implementer | Part | Variant | Revision | Interpretation |
| --- | ---: | --- | --- | --- | --- | --- |
| `cpu0`–`cpu5` | 6 | `0x51` (Qualcomm) | `0x001` | `0x4` | `4` | SM8750 Oryon V2 performance cluster (6 cores) |
| `cpu6`–`cpu7` | 2 | `0x51` (Qualcomm) | `0x001` | `0x3` | `4` | SM8750 Oryon V2 prime cluster (2 cores) |

Total active CPUs: **8**.

### 3.2 Memory Summary (Live Dump)

| Metric | Value | Notes |
| --- | ---: | --- |
| **`MemTotal`** | `11,429,484 kB` (~`10.90 GiB`) | Kernel-visible RAM out of advertised 12 GB LPDDR5T; remainder is held by firmware/hypervisor carveouts. |
| **`SwapTotal`** | `12,582,908 kB` (~`12.00 GiB`) | Backed by `zram`. |
| **`CmaTotal`** | `667,648 kB` (~`652 MiB`) | Contiguous Memory Allocator pool. |

### 3.3 Observed `reserved-memory` Nodes (Live Dump)

While unprivileged `shell` cannot read `/sys/firmware/fdt` or property contents inside `/proc/device-tree/memory`, node names under `/proc/device-tree/reserved-memory` are readable and include:

- Display-related carveouts: `demura_region_0`, `demura_region_1`, `splash_region`
- Core firmware / hypervisor / crash carveouts: `gunyah_hyp_region@80000000`, `xbl_ramdump_region@b8000000`, `tz_merged_region@d8000000`, `ramoops@E4A00000`, `trust_ui_vm_region@f3800000`, `oem_vm_region@f7c00000` (and other SunP base regions)

> **Important distinction:** These addresses are **firmware carveouts** (consistent with `stock-fdt5` in `vendor_boot` plus ABL/display regions), **not** the physical `/memory` DRAM bank descriptors. Exact physical DRAM bank base/size tuples and `splash_region` / `demura_region_*` addresses remain unreadable without `/sys/firmware/fdt`.

---

## 4. Loaded Board Modules

The live kernel reports **474** loaded modules in `/proc/modules` (**Live dump**). The table below catalogs the board-relevant modules, separating modules corroborated by active DTBO/sysfs hardware from generic vendor modules loaded without a matching overlay 35 node.

| Module | Subsystem / Role | Evidence & Correlation |
| --- | --- | --- |
| `msm_drm` | Display (MDSS / DPU / DSI / DP DRM driver) | **Live dump** (`card0-DSI-1`, `card0-DP-1`, `mdss_dsi_ctrl0/1`) + **DTBO** (HX8874 dual DSI) |
| `msm_kgsl` | GPU (Adreno 830 downstream KGSL driver) | **Live dump** (`/proc/modules`) |
| `qcom_amoled_regulator` | Display AMOLED power regulator | **Live dump** (`/proc/modules`) |
| `qti_amoled_ecm` | Display AMOLED ECM helper | **Live dump** (`/proc/modules`) |
| `zte_tpd` | Touchscreen umbrella driver (provides `synaptics_tcm`) | **Live dump** (`synaptics_tcm_touch` on `spi0.0`; no separate `synaptics*` module loaded) + **DTBO** (`synaptics,tcm-spi`, alt `himax,hxcommon`) |
| `soc_fan` | Active cooling fan control (`"soc,fan"`) | **Live dump** (`/sys/kernel/fan`, `pm8550@1:qcom,fan@ef00`) + **DTBO** (PM8550 PWM ch 3 + tach GPIO 183) |
| `max31760_fan` | Maxim MAX31760 I2C fan controller driver | **Live dump** (`/proc/modules`); **no node in DTBO idx 35** (likely unused generic vendor module; see Section 10) |
| `zte_pump` | OEM `zte_pump` driver; exact function not identified | **Live dump** (`/proc/modules`); **no node in DTBO idx 35** (likely shared across sibling Nubia devices; see Section 10) |
| `tfa98xx_dlkm` | Smart speaker amplifier driver (NXP/Goodix TFA98xx) | **Live dump** (`/proc/modules`) + **DTBO** (`tfa98xx@34`, `tfa98xx@35` on `i2c_hub_3`) + **Property flag** (`zte_feature_tfa98xx_enable=true`) |
| `smartpa_stat_dlkm` | Smart PA telemetry / status helper | **Live dump** (`/proc/modules`) + **Property flag** (`zte_feature_smartpa_supported=true`) |
| `wcd939x_dlkm` | Qualcomm WCD939x audio codec | **Live dump** (`sun-qrd-snd-card`) + **DTBO** (WCD939x codec) |
| `wcd939x_slave_dlkm` | Qualcomm WCD939x SoundWire slave | **Live dump** (`/proc/modules`) + **DTBO** (WCD939x codec) |
| `wcd938x*` | Qualcomm WCD938x codec module family | **Live dump** (`/proc/modules`); no active WCD938x noted in overlay 35 (likely shared platform `vendor_dlkm`) |
| `wsa884x_dlkm` | Qualcomm WSA884x speaker amplifier | **Live dump** (`/proc/modules`) + **DTBO** (WSA884x speakers in overlay 35) |
| `wsa883x_dlkm` | Qualcomm WSA883x speaker amplifier | **Live dump** (`/proc/modules`); overlay 35 lists WSA884x (likely shared platform `vendor_dlkm`) |
| `wcd_usbss_i2c` | WCD USB-C analog audio switch (I2C) | **Live dump** (`/proc/modules`) |
| `radio_i2c_rtc6226_qca` | FM radio I2C tuner (`RTC6226`) | **Live dump** (`/proc/modules`); no DTBO node noted in overlay 35 (likely generic QRD module) |
| `haptic_86938` | Awinic AW8693x LRA haptic driver | **Live dump** (`/proc/modules`) + **DTBO** (`haptic_hv_l@5A`, `haptic_hv_r@5B` on `i2c_hub_4`) + **Property flag** (`zte_feature_dual_haptic=true`) |
| `swr_haptics_dlkm` | Qualcomm SoundWire haptics driver | **Live dump** (`/proc/modules`) + **DTBO** (`swr_haptics` present in overlay 35; `qti-haptics`/`qcom-hv-haptics` excluded in Android input) |
| `zte_led` | ZTE/Nubia LED driver (association with the AW22xxx LED is an inference) | **Live dump** (`/proc/modules`) + **DTBO** (`aw22xxx_led@6a` on `i2c_hub_3`) + **Property flag** (`aw22xxx_enable=true`) |
| `leds_qcom_lpg` | Qualcomm PMIC Light Pulse Generator / PWM | **Live dump** (`/proc/modules`) + **DTBO** (`pm8550` `pwms@eb00` `"qcom,pm8350c-pwm"` driving the fan) |
| `zte_fingerprint` | ZTE/Nubia fingerprint platform driver | **Live dump** (`/proc/modules`, input `goodix_fp`; no standalone `goodix*` module loaded) + **DTBO** (`goodix_fp`) |
| `fp_silead` | Silead fingerprint sensor driver | **Live dump** (`/proc/modules`); **no node in DTBO idx 35** (likely alternate-source or shared vendor module) |
| `qbt_handler` | Qualcomm ultrasonic fingerprint handler | **Live dump** (`/proc/modules`); **Property flag** `sysui_fingerprint_under_lcd=false` and **DTBO** `goodix_fp` indicate side-mounted capacitive sensor |
| `ah1898_hall` | Primary Hall-effect magnetic sensor (`AH1898`) | **Live dump** (`/proc/modules`) + **DTBO** (`hall_sensor`, IRQ GPIO 65) + **Property flag** (`zte_hall_ko_enable=true`) |
| `ah1898_hall2` | Secondary Hall-effect magnetic sensor (`AH1898`) | **Live dump** (`/proc/modules`) + **DTBO** (`hall2_sensor`, IRQ GPIO 66) + **Property flag** (`zte_feature_enable_dual_hall=true`) |
| `gpio_keys_nubia` | Nubia GPIO switch/key driver (game switch) | **Live dump** (`soc:gpio_keys_nubia`, input `gpio-keys_nubia`) + **DTBO** (`game_sw` GPIOs 198/199) |
| `nubia_hw_version` | Nubia board hardware-version GPIO reader | **Live dump** (`/proc/modules`, `soc:nubia_hw_gpio_ctrl`) |
| `zte_sensor` | ZTE sensor helper module | **Live dump** (`/proc/modules`; physical sensors operate via ADSP sensor core) |
| `aw9620x` | Awinic AW9620x capacitive SAR sensor driver | **Live dump** (`/proc/modules`); live sensor list reports Sensortek `stk5x15x` SAR (possible second source or shared vendor module) |
| `qca_cld3_peach_v2` | Qualcomm Wi-Fi 7 (`Peach` / WCN7861) WLAN driver | **Live dump** (`/proc/modules`) + **DTBO** (`qcom,cnss-peach`) + **Property flag** (`board_wlan_bt_chip=WCN7861`) |
| `cnss2` | Qualcomm Connectivity Subsystem platform driver | **Live dump** (`/proc/modules`) + **DTBO** (`qcom,cnss-peach`) |
| `btpower` | Qualcomm Bluetooth power-sequencing driver | **Live dump** (`/proc/modules`) + **DTBO** (`qcom,peach-bt`) |
| `btqca` | Qualcomm Bluetooth HCI driver | **Live dump** (`/proc/modules`) + **DTBO** (`qcom,peach-bt`) |
| `nfc` | Generic NFC driver | **Live dump** (`/proc/modules`); **Property flag** `board_uses_nfc=NONE`, `ro.nfc.port=I2C` |
| `fmtag` | Fudan Micro NFC tag driver (`FM19511`) | **Live dump** (`/proc/modules`) + **DTBO** (`fmtag@57` on `i2c_hub_8`) + **Property flag** (`nfc_feature_tag_fm19511=true`) |
| `dwc3_msm` | Qualcomm DWC3 USB controller glue | **Live dump** (`/proc/modules`; USB `port0` dual-role) |
| `phy_msm_m31_eusb2` | SM8750 M31 eUSB2 HS PHY | **Live dump** (`/proc/modules`) |
| `repeater_qti_pmic_eusb2` | PMIC eUSB2 repeater | **Live dump** (`/proc/modules`) |
| `nb7vpq904m` | onsemi NB7VPQ904M USB-C SuperSpeed / DP redriver/mux | **Live dump** (`/proc/modules`; DRM `card0-DP-1` present) |
| `ucsi_qti_glink` | USB Type-C UCSI over PMIC GLINK | **Live dump** (`/proc/modules`, UCSI HAL `2.0`, `ucsi-source-psy-...`) |
| `qti_battery_charger` | Qualcomm PMIC GLINK / ADSP battery charger | **Live dump** (`/proc/modules`, `battery`/`usb`/`wireless` power supplies) + **DTBO** (`battery_charger`) |
| `zte_power_supply` | ZTE/Nubia battery & charging extensions | **Live dump** (`/proc/modules`, `policy` power supply) |
| `charger_policy_service` | OEM charging policy kernel module | **Live dump** (`/proc/modules`, `policy` power supply) |
| `ufs_qcom` | Qualcomm UFS host controller (`1d84000.ufshc`) | **Live dump** (`/proc/modules`, `ro.boot.boot_devices=soc/1d84000.ufshc`, LUNs `sda`–`sdf`) |

---

## 5. Per-Subsystem Hardware Inventory

### 5.1 Display

- **Live dump (`dumpsys display`, `sysfs`, `getprop`):**
  - Native Android logical resolution: **`1504 × 2400`** (portrait native; `2400 × 1504` landscape), density `360` (`ro.sf.lcd_density=360`; `vendor.display.lcd_density=640`), physical DPI **`310.582 × 312.615` dpi**.
  - Technology property: `ro.vendor.feature.lcd_type=oled` (**Property flag**).
  - Active refresh rates: **`60`, `90`, `120`, `144`, `165 Hz`** (default mode: **`165 Hz`**).
  - HDR & luminance: HDR types `2` (**HDR10**) and `3` (**HLG**); max luminance **`668` nits**, max average **`334` nits**, min **`0.002` nits**; HBM enabled (minimum ambient threshold **`14,000` lux**); color modes `0`, `7`, `9`; `DeviceProductInfo` `manufacturerPnpId = QCM`.
  - Sysfs / DRM topology: `soc:qcom,dsi-display-primary`, `soc:qcom,dsi-display-secondary`, `ae94000.qcom,mdss_dsi_ctrl0` (mainline `&mdss_dsi0`), `ae96000.qcom,mdss_dsi_ctrl1` (mainline `&mdss_dsi1`), `ae95000.qcom,mdss_dsi_phy0` (`&mdss_dsi0_phy`), `ae97000.qcom,mdss_dsi_phy1` (`&mdss_dsi1_phy`), `soc:display_panel_vddios`, `soc:display_panel_vdddgpio`; DRM connectors **`card0-DSI-1`** (internal panel) and **`card0-DP-1`** (USB-C DisplayPort Alt-Mode).
  - Reserved-memory nodes: `demura_region_0`, `demura_region_1`, `splash_region`.
  - Loaded modules: `msm_drm`, `msm_kgsl`, `qcom_amoled_regulator`, `qti_amoled_ecm`.
- **DTBO (10.5.14, idx 35):**
  - Panel node: `qcom,mdss_dsi_himax_hx8874_9p06_dsc_cmd`, panel name `"HX8874_9p06_cmd_mode_panel_with_DSC"`.
  - Architecture: OLED, **MIPI DSI command mode**, **bonded dual-DSI** (`ctrl0 + ctrl1`, `phy0 + phy1`), topology **`<2 2 2>`** (2 Layer Mixers, 2 DSC encoders, 2 DSI interfaces).
  - Compression: VESA **DSC 1.1**, **8 bpp**.
  - Per-controller active dimensions: **`1200` (`0x4b0`) × `1504` (`0x5e0`)** per DSI link → **`2400 × 1504`** combined panel active area.
  - Physical panel dimensions: **`195 mm × 123 mm`** (~9.06" diagonal; `2400 / (195 / 25.4) = 312.615` dpi and `1504 / (123 / 25.4) = 310.582` dpi — exact match to live `dumpsys display`).
  - Control pins & backlight: Reset **GPIO 98**, TE pin wired, DCS backlight control (backlight `sysfs` is blocked for `shell`; prior firmware audit identified `/sys/class/backlight/panel0-backlight`, max `4095`).
  - Associated board I2C regulator (**DTBO + Unverified inference**): `sgm62110s@75` (`compatible = "sgm,sgm62110s"`) on `qupv3_se5_i2c` (`i2c@a94000`, mainline `&i2c5`) — likely a display bias / charge-pump regulator, not yet independently confirmed.

#### Display Modes & Dual-DSI Timings Table (Per Refresh Rate)

Values are taken from `qcom,mdss_dsi_himax_hx8874_9p06_dsc_cmd/qcom,mdss-dsi-display-timings` in overlay 35. Horizontal values are per DSI controller (1200 active pixels per link). All five timings use vertical pulse/front/back porch `8/56/8`, DSC 1.1, DSC slice width `1200`, slice height `4`.

| Refresh Rate | DTBO Timing | Live Mode (`dumpsys display`) | H Active | V Active | H Front Porch | H Back Porch | H Pulse | V Front Porch | V Back Porch | V Pulse |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 Hz | `timing@0` | Supported | 1200 | 1504 | 312 | 320 | 8 | 56 | 8 | 8 |
| 90 Hz | `timing@1` | Supported | 1200 | 1504 | 152 | 12 | 160 | 56 | 8 | 8 |
| 120 Hz | `timing@2` | Supported | 1200 | 1504 | 72 | 80 | 8 | 56 | 8 | 8 |
| 144 Hz | `timing@3` | Supported | 1200 | 1504 | 32 | 40 | 8 | 56 | 8 | 8 |
| 165 Hz | `timing@4` | Supported, default mode | 1200 | 1504 | 10 | 12 | 8 | 56 | 8 | 8 |

Panel init command sequences are intentionally not reproduced here; take them from overlay 35 when writing a mainline panel driver.

### 5.2 Touchscreen

- **Live dump:** Input device `synaptics_tcm_touch` attached at `/sys/devices/platform/soc/ac0000.qcom,qupv3_1_geni_se/a90000.spi/spi_master/spi0/spi0.0`, coordinate range **X `0..1503.9`**, **Y `0..2399.9`** (matches `1504 × 2400` portrait native). Loaded module: `zte_tpd` (provides `synaptics_tcm`; no standalone `synaptics*` kernel module exists).
- **Property flag:** `zte_touch_rate_gear_configuration=120,240`.
- **DTBO (10.5.14, idx 35):**
  - Primary touch controller: `synaptics_tcm@0`, compatible `"synaptics,tcm-spi"`, on `qupv3_se4_spi` (`/soc/qcom,qupv3_1_geni_se@ac0000/spi@a90000`, mainline `&spi4`, matching live `spi0.0`), SPI max clock **`10 MHz`**.
  - Pins & supplies: reset **GPIO 161**, IRQ **GPIO 162**, supplies **`avdd = L14B`**, **`vdd = L4B`**.
  - Second-source controller: `himax_tp@1`, compatible `"himax,hxcommon"`, sharing the same SPI bus and reset/IRQ pins.
  - OEM wrapper node: `zte_tp` (`compatible = "zte_tp"`).
- **Unit conclusion:** The inspected EEA unit uses the **Synaptics TCM** touch IC (`synaptics_tcm_touch` on `spi0.0`); second-source units may ship with Himax touch silicon on the same wiring.

### 5.3 Active Cooling Fan & Thermal Subsystem

- **Live dump:**
  - `/sys/kernel/fan` exists; active pinctrl consumer confirmed as **`c42d000.qcom,spmi:qcom,pm8550@1:qcom,fan@ef00`**.
  - Loaded modules: `soc_fan` (matches DTBO), plus `max31760_fan` and `zte_pump` (neither has a node in overlay 35).
  - Cooling devices reported by the thermal HAL (`dumpsys thermalservice`): `cpufreq-cpu0`, `cpufreq-cpu6`, `thermal-pause-*`, `cdsp`, `cdsp_hw`, `gpu`, `battery`, `display-fps`. No fan cooling device is listed there; `/sys/kernel/fan` exists, and fan control appears to go through the OEM fan driver/service (inference).
  - Readable thermal zone types (`/sys/class/thermal/thermal_zone*/type`): `pm8550-bcl-lvl0..2`, `pmih010x-bcl-lvl0..2`, `pmih010x-ibat-lvl0..1`, `pm8010m_tz`, `pm8550_tz`, `pm8550ve_d/f/g/i_tz`, `pm8550vs_j_tz`, `pmih010x_tz`, `pmih010x_lite_tz`, `skin-msm-therm`, `wlan-therm`, `usb-therm`, `wls-therm`, `alps-therm`, `battery`.
- **Property flags:** `zte_feature_game_fan=true`, `zte_feature_fan_colorful_light=true`.
- **DTBO (10.5.14, idx 35):**
  - Fan node: `qcom,pm8550@1/qcom,fan@ef00`, compatible **`"soc,fan"`**.
  - PWM source: `pm8550` `pwms@eb00` (`compatible = "qcom,pm8350c-pwm"`), `pwms = <&pwm 3 40000>` (**LPG channel 3**, period `40 µs` = **`25 kHz`**).
  - Tachometer (speed feedback): **GPIO 183**.
  - Power supply: `avdd = pm8010m_l7`, `fan,voltage = 3.012096 V`.
- **Confirmation:** This resolves earlier ambiguity between MAX31760 and PM8550 PWM — the NP05J fan is wired to **PM8550 LPG PWM channel 3 (25 kHz)** with tach feedback on **GPIO 183** and `pm8010m_l7` power.

### 5.4 Audio

- **Live dump:**
  - Sound card: **`sun-qrd-snd-card`** (input jack devices: `sun-qrd-snd-card Button Jack`, `sun-qrd-snd-card Headset Jack`).
  - Loaded modules: `tfa98xx_dlkm`, `smartpa_stat_dlkm`, `wcd939x_dlkm`, `wcd939x_slave_dlkm`, `wcd938x*`, `wsa883x_dlkm`, `wsa884x_dlkm`, `wcd_usbss_i2c`, `radio_i2c_rtc6226_qca`.
- **Property flags:** `zte_feature_tfa98xx_enable=true`, `zte_feature_audio_goodix_tfa=true`, `zte_feature_smartpa_supported=true`.
- **DTBO (10.5.14, idx 35):**
  - Dual external smart speaker amplifiers: **`tfa98xx@34`** and **`tfa98xx@35`** (`compatible = "tfa,tfa98xx"`) on `qupv3_hub_i2c3` (`i2c@98c000`, mainline `&i2c_hub_3`).
  - Qualcomm audio stack in overlay: **`WCD939x`** codec, **`WSA884x`** speaker amps, sound card **`sun-qrd-snd-card`**.
- **Bringup note:** `wcd938x*`, `wsa883x_dlkm`, and `radio_i2c_rtc6226_qca` appear to be generic platform modules; confirming the exact TFA98xx IC part number and whether WSA884x is physically populated alongside TFA98xx (e.g., quad-speaker vs QRD leftover nodes) requires inspecting the full overlay 35 sound-card DAI links and `tfa98xx.cnt`.

### 5.5 Haptics

- **Live dump:**
  - Loaded modules: `haptic_86938`, `swr_haptics_dlkm`.
  - Input subsystem excludes `qti-haptics` and `qcom-hv-haptics`, indicating stock Android routes haptic feedback through the external Awinic drivers rather than the PMIC haptic block.
- **Property flag:** `zte_feature_dual_haptic=true`.
- **DTBO (10.5.14, idx 35):**
  - Dual Awinic LRA drivers on `qupv3_hub_i2c4` (`i2c@990000`, mainline `&i2c_hub_4`): **`haptic_hv_l@5A`** (`compatible = "awinic,haptic_hv_l"`) and **`haptic_hv_r@5B`** (`compatible = "awinic,haptic_hv_r"`), carrying **AW8693x** register properties.
  - Qualcomm reference nodes also present in overlay 35: `pmih010x` `hv-haptics` and `swr_haptics`.

### 5.6 LEDs

- **Live dump:** Loaded modules `zte_led` and `leds_qcom_lpg`. (`/sys/class/leds` is blocked for `shell`.)
- **Property flags:** `aw22xxx_enable=true`, `zte_feature_fan_colorful_light=true`.
- **DTBO (10.5.14, idx 35):** **`aw22xxx_led@6a`** (`compatible = "awinic,aw22xxx_led"`) on `qupv3_hub_i2c3` (`i2c@98c000`, mainline `&i2c_hub_3`), driving the fan RGB illumination.

### 5.7 Fingerprint

- **Live dump:**
  - Virtual input device: **`goodix_fp`**.
  - Loaded modules: `zte_fingerprint`, `fp_silead`, `qbt_handler` (no standalone `goodix*` kernel module name is loaded; Goodix handling appears integrated into `zte_fingerprint` or userspace SPI HAL).
- **Property flag:** `sysui_fingerprint_under_lcd=false` (side-mounted capacitive power-button sensor, not under-display).
- **DTBO (10.5.14, idx 35):** **`goodix_fp`** (`compatible = "goodix,fingerprint"`), SPI platform device under `/soc` with `qcom,qup-id = <3>`, power **GPIO 214**, IRQ **GPIO 99**, reset **GPIO 78**.

### 5.8 Hall Sensors & Keys

- **Live dump:**
  - Input devices: `gpio-keys_nubia` (switch class), `pmic_pwrkey`, `pmic_resin`, `gpio-keys`.
  - Sysfs platform devices: `soc:gpio_keys_nubia`, `soc:nubia_hw_gpio_ctrl`.
  - Loaded modules: `ah1898_hall`, `ah1898_hall2`, `gpio_keys_nubia`, `nubia_hw_version`.
- **Property flags:** `zte_feature_enable_dual_hall=true`, `zte_hall_ko_enable=true`, `persist.sys.hall=1`.
- **DTBO (10.5.14, idx 35):**
  - Dual Hall sensors (magnetic folio/cover detection): **`hall_sensor`** (`"ah,hall_ic"`, IRQ **GPIO 65**) and **`hall2_sensor`** (`"ah2,hall_ic2"`, IRQ **GPIO 66**).
  - Game-space hardware switch: **`gpio_keys_nubia`** (`"gpio-keys_nubia"`), `game_sw` using **GPIOs 198 and 199** (`EV_SW`).

### 5.9 Sensors

- **Live dump (ADSP sensor core, 29 reported sensors):**
  - Accelerometer + Gyroscope: **STMicroelectronics `lsm6dso`**
  - Magnetometer: **AKM `ak0991x`**
  - Ambient light: **Sensortek `stk_stk3a8x`**
  - SAR (grip/proximity): **Sensortek `stk5x15x`** (note: `aw9620x` is also present in `/proc/modules`, though live sensor enumeration reports Sensortek `stk5x15x`)
  - Virtual / fused sensors: QTI and ZTE virtual sensors
  - **Absent:** No dedicated optical proximity sensor is listed.
  - Loaded sensor modules: `zte_sensor`, `aw9620x`.
- **Linux bringup note:** On stock Android these physical sensors are owned by the Qualcomm **ADSP sensor core (SSC/SEE)** rather than bound directly to Linux IIO drivers on the application processor.

### 5.10 Wi-Fi and Bluetooth

- **Live dump:** Loaded modules `qca_cld3_peach_v2`, `cnss2`, `btpower`, `btqca`. Modem `qspa` is disabled.
- **Property flags:** `ro.vendor.feature.board_wlan_bt_chip=WCN7861`, `pad_wifi_only=true`, `zte_feature_wifi_only=true`.
- **DTBO (10.5.14, idx 35):** **`qcom,cnss-peach`** (WLAN) and **`qcom,peach-bt`** (Bluetooth).
- **Bringup note:** `WCN7861` belongs to Qualcomm's `Peach` (Wi-Fi 7 / BT) family alongside `WCN7850`; PCIe slot, PCI device ID, UART routing, and `board-2.bin` calibration must be verified during bringup.

### 5.11 NFC & Auxiliary I2C Devices

- **Live dump:** Loaded modules `nfc` and `fmtag`.
- **Property flags:** `ro.nfc.port=I2C`, `ro.vendor.feature.board_uses_nfc=NONE`, `nfc_feature_tag_fm19511=true`, `ro.hardware.consumerir=zte`.
- **DTBO (10.5.14, idx 35):**
  - **`fmtag@57`** (`compatible = "fm,fmtag"`) on `qupv3_hub_i2c8` (`i2c@9a0000`, mainline `&i2c_hub_8`) — aligns with `nfc_feature_tag_fm19511=true` (Fudan Micro FM19511 NFC tag chip rather than a full NCI NFC reader, consistent with `board_uses_nfc=NONE`).
  - **`bos1921@44`** (`compatible = "zte,bos1921"`, `"awinic,aw86320"`) on `qupv3_hub_i2c8` (`i2c@9a0000`) — function is **not stated in DT**; possibly the IR blaster given `ro.hardware.consumerir=zte` (**Unverified inference**; see Section 10).
  - **`sgm62110s@75`** (`compatible = "sgm,sgm62110s"`) on `qupv3_se5_i2c` (`i2c@a94000`, mainline `&i2c5`) — likely a display bias / charge-pump regulator (**Unverified inference**).

### 5.12 USB & Type-C

- **Live dump:**
  - Type-C `port0`: dual-role (`DRP`), observed state `UFP`, `sink`, `device`; **UCSI HAL 2.0**.
  - Sysfs & DRM: `soc:nubia_usb_switch_dp_gpio_ctrl` (GPIO-controlled USB/DP switch), `card0-DP-1` (DP Alt-Mode connector), power supply `ucsi-source-psy-soc:qcom,pmic_glink:qcom,ucsi1`.
  - Loaded modules: `dwc3_msm`, `phy_msm_m31_eusb2`, `repeater_qti_pmic_eusb2`, `nb7vpq904m` (USB-C SuperSpeed/DP redriver/mux), `ucsi_qti_glink`, `wcd_usbss_i2c`.
- **Cross-check:** `androidboot.usbcontroller=a600000.dwc3` (from prior `vendor_boot` inspection; mainline `&usb`).

### 5.13 Charging, Battery & PMICs

- **Live dump:**
  - Power supplies (`/sys/class/power_supply/`): `battery`, `policy`, `usb`, `wireless`, `ucsi-source-psy-soc:qcom,pmic_glink:qcom,ucsi1`.
  - Live battery snapshot (on external charger): `Li-ion`, status `5` (`Full`), `AC powered = true` (external adapter reported as AC), voltage **`4417 mV`**, temperature **`25.7 °C`**, charge counter **`8,128,000 µAh`** (~`8,128 mAh`).
  - Loaded modules: `qti_battery_charger`, `zte_power_supply`, `charger_policy_service`.
  - Live thermal zones corroborating PMIC families: `pm8550_tz` / `pm8550-bcl-lvl0..2`, `pm8010m_tz`, `pm8550ve_d/f/g/i_tz`, `pm8550vs_j_tz`, `pmih010x_tz` / `pmih010x_lite_tz` / `pmih010x-bcl-lvl0..2` / `pmih010x-ibat-lvl0..1`, `wls-therm`, `usb-therm`, `battery`. *(Note: `wireless` power supply and `wls-therm` may reflect standard Qualcomm charger platform scaffolding rather than a populated wireless charging coil — unverified.)*
- **DTBO (10.5.14, idx 35):**
  - PMICs referenced in overlay 35:
    - `pmk8550` (`@0`)
    - `pm8550` (`@1`)
    - `pm8550vs` (`@2`, `@3`, `@4`, `@5`, `@6`, `@9`)
    - `pm8550ve` (`@3`, `@5`, `@6`, `@8`)
    - `pmih010x` (`@7`)
    - `pm8010` (`@0xc`, `@0xd`)
    - `pmr735d` GPIO
    - `smb1396` (charger IC, `@0x34`/`@0x35` — exact bus/SID requires direct overlay/FDT check) and `smb1510` on SPMI
  - Battery charging is orchestrated via `battery_charger` over **PMIC GLINK / ADSP**.
  - **Disambiguation needed:** Overlapping SID numbers (`@3`, `@5`, `@6`) between `pm8550ve` and `pm8550vs` reflect dual SPMI buses or overlay fragments; confirm exact active PMIC instances and SPMI bus/SID mappings in the live FDT before finalizing mainline PMIC DTS includes.

### 5.14 Storage

- **Live dump:**
  - Boot UFS host controller: `ro.boot.boot_devices=soc/1d84000.ufshc` (mainline `&ufs_mem_hc`).
  - Loaded module: `ufs_qcom`.
  - Physical UFS logical units present: **`sda` through `sdf`** (6 LUNs: LUN 0–5).

---

## 6. Partition Map from Live `by-name` Listing

`/dev/block/bootdevice/by-name` symlinks are readable by unprivileged `shell` (**Live dump**). They confirm partition names, A/B slots and UFS LUNs `sda` through `sdf`. `/proc/partitions` and block device sizes are blocked for `shell`, so sizes are not listed here; see section 2.3 of `docs/np05j-hardware-and-boot.md` for offline size references.

| LUN / Block Nodes | Partitions |
| --- | --- |
| `sda` | `ssd`, `persist`, `misc`, `parameter`, `keystore`, `frp`, `super`, `vbmeta_system_a`, `vbmeta_system_b`, `metadata`, `rawdump`, `userdata` |
| `sdb` (slot A boot LUN) | `xbl_a`, `xbl_config_a`, `multiimgqti_a`, `multiimgoem_a`, `apdp` |
| `sdc` (slot B boot LUN) | `xbl_b`, `xbl_config_b`, `multiimgqti_b`, `multiimgoem_b`, `apdpb` |
| `sdd` | `ALIGN_TO_128K_1`, `cdt`, `ddr` |
| `sde` | `uefi_a` (`sde1`), `uefi_b` (`sde36`), `aop_{a,b}`, `aop_config_{a,b}`, `tz_{a,b}`, `hyp_{a,b}`, `modem_{a,b}`, `bluetooth_{a,b}`, `abl_{a,b}`, `dsp_{a,b}`, `keymaster_{a,b}`, `spuservice_{a,b}`, `boot_a` (`sde12`), `boot_b` (`sde47`), `devcfg_{a,b}`, `qupfw_{a,b}`, `vbmeta_{a,b}`, `dtbo_a` (`sde16`), `dtbo_b` (`sde51`), `uefisecapp_{a,b}`, `imagefv_{a,b}`, `shrm_{a,b}`, `vm-bootsys_{a,b}`, `cpucp_{a,b}`, `featenabler_{a,b}`, `vendor_boot_a` (`sde23`), `vendor_boot_b` (`sde58`), `qmcs`, `qweslicstore_{a,b}`, `recovery_{a,b}`, `xbl_ramdump_{a,b}`, `init_boot_a` (`sde28`), `init_boot_b` (`sde62`), `cpucp_dtb_{a,b}`, `pvmfw_{a,b}`, `soccp_debug_{a,b}`, `soccp_dcd_{a,b}`, `pdp_{a,b}`, `pdp_cdb_{a,b}`, `splash_{a,b}`, `devinfo`, `toolsfv`, `logfs`, `logdump`, `storsec`, `uefivarstore`, `secdata`, `vm-persist`, `mdcompress`, `connsec`, `tzsc`, `spunvm`, `xbl_sc_test_mode`, `xbl_sc_logs`, `dpm` |
| `sdf` | `ALIGN_TO_128K_2`, `modemst1`, `modemst2`, `fsg`, `fsc`, `ztecfg` (`sdf6`) |

Confirmed on the live EEA Android 16 unit:
- A/B slots for `boot`, `init_boot`, `vendor_boot`, `dtbo`, `recovery`, `vbmeta`, `vbmeta_system`, `uefi`, `uefisecapp`, `abl`, `xbl` and the other firmware partitions.
- `uefi_a`/`uefi_b` exist (`sde1`/`sde36`).
- The Nubia config partition is named `ztecfg` (`sdf6`).
- Device-unique partitions (`persist`, `devinfo`, `ztecfg`, `modemst1`, `modemst2`, `fsg`, `fsc`, `frp`) must be backed up from this unit only and never restored from another unit.

## 7. Access Boundaries (Locked Bootloader / Enforcing SELinux for `shell`)

On stock locked `REDMAGICOS11.0.8_NP05J_EU` (`user` build, enforcing SELinux, `uid=2000`), unprivileged `adb shell` faces strict kernel and SELinux boundaries:

| Category | Readable by Unprivileged `shell` | Blocked for Unprivileged `shell` |
| --- | --- | --- |
| **Kernel & Boot State** | `uname`, `getprop`, `/proc/modules`, `/proc/cpuinfo`, `/proc/meminfo` | `/proc/cmdline`, `/proc/partitions`, `/proc/iomem`, `dmesg` |
| **Device Tree** | `/proc/device-tree` root directory listing, `/proc/device-tree/reserved-memory` node names, `/proc/device-tree/memory` property names | `/sys/firmware/fdt`, `/proc/device-tree/soc`, `/proc/device-tree/memory/reg` values |
| **Sysfs & Hardware Buses** | Thermal zone types, cooling device types, `power_supply` names, DRM connector names, `/sys/kernel/fan` existence & pinctrl consumers | Input/I2C/SPI sysfs `name` attributes, `/sys/class/backlight`, `/sys/class/hwmon`, `/sys/class/leds` |
| **Android Services** | `dumpsys` (display, battery, input, sensors, USB) | Privileged hardware HAL diagnostics |
| **Firmware, Modules & Storage** | `vendor_dlkm` module filenames, `/dev/block/bootdevice/by-name` symlinks | `/vendor/firmware` contents, `.ko` module files, raw `/dev/block/*` reads & partition sizes |

**Implication for remaining bringup data:**
- Obtaining static firmware partitions (`dtbo_a/b`, `vendor_boot_a/b`, `xbl`, `uefi_a/b`, GPT) without unlocking is possible via **read-only Qualcomm EDL (`devprg_NP05J.melf`)** or official OTA `payload.bin`.
- Obtaining the live **`/sys/firmware/fdt`** (which contains runtime-populated `/memory` DRAM banks and ABL framebuffer parameters) **cannot** be done via unprivileged `shell` or EDL — it requires **root access** or **booting a custom kernel** (e.g., temporary `fastboot boot` or recovery after unlocking).

---

## 8. Official EEA DTBO Provenance & Index Mapping

### 8.1 Provenance

| Attribute | Verified Value |
| --- | --- |
| **Official Download URL** | `https://rom.download.nubia.com/Europe/PQ84P01%28NP05J%29/REDMAGICOS10.5.14_NP05J_EU/update.zip` |
| **Discovery Source** | Publicly linked from `help.redmagic.gg` Astra page (Europe V10.5.14 EEA; no login required) |
| **OTA Archive Size** | `7,136,334,816` bytes (~`6.65 GiB`), A/B full OTA |
| **OTA Post-Build Fingerprint** | `nubia/PQ84P01-EEA/PQ84P01:15/AQ3A.240812.002/20251205.092946` |
| **Extraction Method** | `payload.bin` is stored uncompressed (`STORE`) inside `update.zip`; `dtbo` reconstructed via HTTP `Range` requests (~`0.4 MB` of payload data transferred) |
| **Reconstructed `dtbo.img` Size** | `18,874,368` bytes (`18.0 MiB`) |
| **Reconstructed `dtbo.img` SHA-256** | `f8c60a62721dc198ba73b806a18361f1f7000cc84e4b7acfe8ec1387901230b4` (matches `payload.bin` manifest hash) |
| **Cross-Verification** | `boot`, `vendor_boot`, and `init_boot` hashes from this official OTA match the `ygecesefa/Astroid` `10.5.14` mirror |
| **`11.0.8` Public OTA Status** | No public `REDMAGICOS11.0.8_NP05J_EU` URL found (HTTP 404 on the analogous Nubia download path) |

### 8.2 DTB / DTBO Index Mapping

| Boot Index (Live `getprop`) | Image & Table Size | Matched Entry |
| --- | --- | --- |
| `ro.boot.dtb_idx = 5` | `vendor_boot.img` (10 concatenated SoC base FDTs, indices `0..9`) | Index `5` (`stock-fdt5`): `"Qualcomm Technologies, Inc. SunP v2 Alt. Thermal Profile SoC"`, `compatible = "qcom,sunp"`, `qcom,msm-id = <0x100027f 0x20000>` |
| `ro.boot.dtbo_idx = 35` | `dtbo.img` (**37 DTBO entries**, indices `0..36`) | Index **`35`**: `model = "Qualcomm Technologies, Inc. SunP QRD HDK"`, `compatible = "qcom,sunp-hdk"`, `qcom,board-id = <0x1001f 0x0>` — contains all Nubia/ZTE board-specific overlay nodes |

*(Overlays `0..34` and `36` in `dtbo.img` are other Qualcomm/platform board overlays and are not active on `NP05J`.)*

---

## 9. Mainline Linux 7.4 Driver Availability

Verified against `torvalds/linux` **`v7.4-19472-ga79543c10b20`**:

| Subsystem / Component | NP05J Hardware / DTBO Compatible | Mainline `7.4` Status | Mainline Driver / Kconfig | Bringup Notes & Gaps |
| --- | --- | --- | --- | --- |
| **SoC Core / Clocks / TLMM / Interconnect / UFS / GPU** | `SM8750` (`sm8750.dtsi`), `1d84000.ufshc`, Adreno 830 (`a8xx`) | **Supported** | `SM_GCC_8750`, `PINCTRL_SM8750`, `INTERCONNECT_QCOM_SM8750`, `SCSI_UFS_QCOM`, `PHY_QCOM_QMP_UFS`, `DRM_MSM` | Core silicon supported; board rails, reserved-memory, and zap firmware validation still required. |
| **Display Engine (MDSS / Bonded Dual-DSI / DSC)** | `ae94000` (`&mdss_dsi0`), `ae96000` (`&mdss_dsi1`), DSC 1.1 | **Supported** | `DRM_MSM` (`drm/msm/dsi` supports bonded dual-DSI + DSC); `DRM_SIMPLEDRM` for early bringup | Early SimpleFB requires runtime framebuffer address from live `/sys/firmware/fdt`. |
| **Display Panel (9.06" OLED)** | `qcom,mdss_dsi_himax_hx8874_9p06_dsc_cmd` (`HX8874`) | **Missing** | None (`drivers/gpu/drm/panel/` has only `hx8279`, `hx83102`, `hx83112a/b`, `hx83121a`, `hx8394`) | Custom DRM dual-DSI command-mode DSC panel driver must be written using overlay 35 init commands & timings. |
| **Touchscreen** | `"synaptics,tcm-spi"` (alt `"himax,hxcommon"`) on `&spi4` | **Missing** | None (out-of-tree / downstream only; mainline Himax touch covers only `hx852x` and `hx83112b`) | Requires porting or writing a mainline Synaptics TCM SPI touchscreen driver (and optionally Himax second-source). |
| **Active Cooling Fan** | `"soc,fan"` on PM8550 `pwms@eb00` (`"qcom,pm8350c-pwm"`) ch 3 + tach GPIO 183 | **Adaptable** | `LEDS_QCOM_LPG` (exposes `pwm_chip` for `"qcom,pm8350c-pwm"`), `SENSORS_PWM_FAN` (`"pwm-fan"` with tach); `SENSORS_MAX31760` also exists but is unused in overlay 35 | Can be represented with generic `pwm-fan` + `pm8010m_l7` supply once tach pulses/rev and thermal trip points are validated. |
| **Audio — Qualcomm Codecs & DSP** | `WCD939x`, `WSA884x`, AudioReach | **Supported** | `SND_SOC_WCD939X`, `SND_SOC_WCD939X_SDW`, `SND_SOC_WSA884X`, `SND_SOC_QDSP6` (`SND_SOC_SC8280XP`) | Requires ADSP firmware, SoundWire/DAI topology from overlay 35, and ALSA UCM profiles. |
| **Audio — Smart Speaker Amps** | `tfa98xx@34`, `tfa98xx@35` (`"tfa,tfa98xx"`) on `&i2c_hub_3` | **Partial / Missing** | `SND_SOC_TFA9865` (`nxp,tfa9865`), `SND_SOC_TFA9879` (`nxp,tfa9879`), `SND_SOC_TFA989X` (`nxp,tfa9890/95/97`) | **No** generic `"tfa,tfa98xx"` / Goodix `.cnt`-container driver in mainline 7.4; must identify exact TFA98xx chip silicon on NP05J. |
| **Haptics** | `"awinic,haptic_hv_l/r"` (AW8693x) on `&i2c_hub_4`; `pmih010x` `hv-haptics` | **Missing** | `INPUT_AW86927` supports only `"awinic,aw86927"`; no mainline Qualcomm SPMI `hv-haptics` driver | Requires new AW8693x driver (or extending `aw86927` if register-compatible). |
| **Fan RGB LEDs** | `"awinic,aw22xxx_led"` on `&i2c_hub_3` | **Missing** | `LEDS_AW200XX` supports `aw20036/54/72/108`, not `aw22xxx` | Needs a dedicated `aw22xxx` LED driver. |
| **Fingerprint** | `"goodix,fingerprint"` (SPI, `qup-id 3`, side-mounted) | **Missing** | None (mainline `goodix*` drivers are touchscreens only) | Typically requires userspace `libfprint` driver over `spidev` + GPIO control if protocol is documented. |
| **Hall Sensors & Hardware Switches / Keys** | `"ah,hall_ic"` (GPIO 65), `"ah2,hall_ic2"` (GPIO 66), `game_sw` (GPIOs 198/199), PMIC power/resin | **Supported** | `KEYBOARD_GPIO` (`gpio-keys` `EV_SW`/`EV_KEY`), `INPUT_PM8941_PWRKEY` | Straightforward once active-low/high polarities and debouncing are verified from overlay 35. |
| **Sensors (IMU / Mag / ALS / SAR)** | `lsm6dso`, `ak0991x`, `stk3a8x`, `stk5x15x` (behind ADSP) | **Partial** | `IIO_ST_LSM6DSX` (`st,lsm6dso`), `AK8975` (`asahi-kasei,ak09911/12/16/18`); `STK3310` lacks `stk3a8x`; no `stk5x15x` driver | Blocked by stock ADSP sensor core (SSC/SEE) ownership unless accessed via QRTR/SSC or wired to AP buses. |
| **Wi-Fi / Bluetooth** | `WCN7861` (`qcom,cnss-peach`, `qcom,peach-bt`) | **Partial / Verify** | `ATH12K` (`WCN7850`, PCI `0x1107`), `BT_QCA` / `BT_HCIUART_QCA` (`"qcom,wcn7850-bt"`) | `WCN7861` is not explicitly listed in 7.4; verify PCI device ID, `board-2.bin`, and BT compatibility with `WCN7850` code paths. |
| **USB Type-C / eUSB2 / Mux / UCSI** | `a600000.dwc3`, M31 eUSB2, PMIC repeater, `nb7vpq904m`, `wcd_usbss_i2c`, UCSI GLINK | **Supported** | `USB_DWC3_QCOM`, `PHY_QCOM_M31_EUSB`, `PHY_QCOM_QMP_COMBO`, `PHY_QCOM_EUSB2_REPEATER`, `TYPEC_MUX_NB7VPQ904M`, `TYPEC_MUX_WCD939X_USBSS`, `UCSI_PMIC_GLINK`, `QCOM_PMIC_GLINK` | Strong upstream alignment; verify DP switch GPIO (`soc:nubia_usb_switch_dp_gpio_ctrl`) and repeater compatible. |
| **Charging & PMICs** | `pmk8550`, `pm8550*`, `pm8010`, `pmih010x`, `pmr735d`, `smb1396`, `smb1510`, PMIC GLINK charger | **Partial** | `SPMI_MSM_PMIC_ARB`, `MFD_SPMI_PMIC`, `REGULATOR_QCOM_RPMH`, `BATTERY_QCOM_BATTMGR` (`qcom_battmgr`); no standalone `smb1396`/`smb1510` drivers | `pmih0108.dtsi` and `pm8550*.dtsi` exist upstream; charging runs via ADSP `qcom_battmgr`; exact active PMIC SIDs need live FDT confirmation. |
| **NFC Tag & Unknown I2C ICs** | `fmtag@57` (`FM19511`), `bos1921@44`, `sgm62110s@75` | **Missing** | None | Non-critical for early boot (except `sgm62110s@75` if it supplies panel bias power). |
| **RedCore R3 Pro** | Unidentified | **Missing** | None | Hardware interface and Linux relevance unknown. |

---

## 10. Open Questions

1. **RedCore R3 Pro co-processor remains unidentified:** No node in DTBO overlay `35`, no sysfs device, and no loaded kernel module name explicitly identifies the RedCore R3 Pro. It may be managed transparently by display/touch firmware, attached to a non-AP bus (e.g., ADSP/SPI/I2C under an opaque node name), or absent as a standalone Linux device.
2. **`max31760_fan` and `zte_pump` loaded without DTBO nodes:** Both modules appear in live `/proc/modules`, yet overlay `35` defines only `qcom,pm8550@1/qcom,fan@ef00` (`"soc,fan"` on PM8550 LPG PWM) and contains no `max31760` or pump node. Similarly, `fp_silead`, `wcd938x*`, `wsa883x_dlkm`, `aw9620x`, and `radio_i2c_rtc6226_qca` are loaded without corresponding active overlay `35` nodes. These are likely generic modules autoloaded from shared Nubia/Qualcomm `vendor_dlkm` images, but confirming zero bound devices requires root `sysfs` inspection.
3. **Unverified role of `bos1921@44` (and `sgm62110s@75`):** `bos1921@44` (`"zte,bos1921"`, `"awinic,aw86320"`) on `qupv3_hub_i2c8` has no role documented in the DTBO — it may be the IR blaster suggested by `ro.hardware.consumerir=zte`, or an unrelated piezo/haptic/trigger controller (**unverified inference**). Likewise, `sgm62110s@75` (`"sgm,sgm62110s"`) on `qupv3_se5_i2c` is inferred to be a display bias/charge-pump regulator and needs confirmation before panel power-up sequencing.
4. **Live `/sys/firmware/fdt` DRAM banks and framebuffer carveout:** Locked bootloader + production SELinux block `/sys/firmware/fdt`, `/proc/iomem`, and `/proc/device-tree/memory/reg`. Neither offline OTA `dtbo.img` nor a read-only EDL dump can supply runtime-injected `/memory` banks or the ABL framebuffer (`splash_region` / `Display_Reserved`) base, size, and stride — extracting them requires root or booting a custom kernel, alongside `uefiplat.cfg` from EDL-dumped `xbl`/`uefi`.
5. **DTBO version skew (`10.5.14` Android 15 OTA vs. running `11.0.8` Android 16):** Overlay `35` was extracted from the official `REDMAGICOS10.5.14_NP05J_EU` OTA because no public `REDMAGICOS11.0.8_NP05J_EU` download URL was found (HTTP 404). Although `ro.boot.dtbo_idx=35`, hardware revision `NP05JHW1.0`, the Android 15 vendor base (`AQ3A.240812.002`), and all observed live sysfs paths match overlay `35`, any minor regulator, panel-timing, or GPIO changes introduced in `11.0.8` must be verified against a live `dtbo_a` dump (via read-only EDL or root) or an official `11.0.8` OTA when available.
6. **Remaining board-DTS details:** Exact TFA98xx IC part revision (and whether WSA884x is physically wired), WCN7861 PCI ID / `ath12k` compatibility, SPMI bus/SID disambiguation for `pm8550ve`/`pm8550vs`/`smb1396`/`smb1510`, GPIO active polarities for panel/touch/fingerprint/Hall/game switch, and complete per-LUN GPT partition offsets/sizes via read-only EDL `printgpt`.


---

## 11. Read-only `/vendor/etc` Findings (REDMAGICOS11.0.8_NP05J_EU)

Source: read-only ADB collection of `/vendor/etc` listings and selected configuration files from the live tablet. No device state was changed. The collection contains directory listings plus the contents of selected init scripts, `fstab.qcom`, `audio_policy_configuration.xml`, a SurfaceFlinger dump and a HardwarePropertiesManager dump. Files that are only listed, not dumped, are marked as such.

### 11.1 RedCore R3 Pro

No file, service, sysfs path or configuration in the collection names RedCore, "R3 Pro" or a related co-processor. The only occurrence of the string is the collector's own heading in the file listing. RedCore R3 Pro therefore remains unidentified; it is not described by `/vendor/etc` under that name.

### 11.2 Fan control

- `/vendor/etc/init/init_fan_service.rc` defines two disabled, oneshot services: `fan_control_turn_on` runs `/vendor/bin/fan_service 1`, and `fan_control_turn_off` runs `/vendor/bin/fan_service 0`. No property trigger that starts them is present in the dumped scripts.
- `init.qcom.rc` (`on boot`) gives `system` ownership and mode 0664 to:
  - `/sys/class/leds/fan/{fan_current,fan_enable,fan_speed_count,fan_speed_level,fan_temp,fan_thermal_engine_level}`
  - `/sys/kernel/fan/{fan_enable,fan_speed_count,fan_speed_level}`
- `on property:sys.fan.ready=*` restores SELinux labels on `/sys/class/leds/fan` and `/sys/kernel/fan`.
- The HardwarePropertiesManager dump reports `Fan speed` as 15 entries, all `0.0` (fan idle at dump time).
- These sysfs interfaces belong to the stock `soc_fan` driver for `qcom,pm8550@1/qcom,fan@ef00`. The board DTS models the same hardware as `pwm-fan` on `&pm8550_pwm` channel 3 at 40000 ns. Fan speed levels and the thermal policy are not in this dump (`TODO(np05j-fan-levels)`).

### 11.3 fstab and storage

- Logical partitions mounted read-only as `erofs`, `slotselect`, `logical`, `first_stage_mount`: `system`, `system_ext`, `product` (AVB `vbmeta_system`; `system` also has an `ext4` fallback entry) and `vendor`, `vendor_dlkm`, `system_dlkm`, `odm` (AVB `vbmeta`).
- `/dev/block/by-name/{boot,init_boot,vendor_boot,dtbo,recovery}` are first-stage AVB mounts; `metadata` is `f2fs`.
- `/dev/block/bootdevice/by-name/`: `persist` -> `/mnt/vendor/persist` (ext4), `userdata` -> `/data` (f2fs, inlinecrypt, file-based encryption, `sysfs_path=/sys/devices/platform/soc/1d84000.ufshc`, confirming UFS), `misc`, `modem` -> `/vendor/firmware_mnt`, `dsp` -> `/vendor/dsp`, `bluetooth` -> `/vendor/bt_firmware`, `qmcs`, `spunvm`, `logdump`. `vm-bootsys` and `vm-persist` entries are commented out.
- `8804000.sdhci` is listed as `/storage/sdcard1` and USB mass storage as `/storage/usbotg`. The SDHCI entry may come from the generic Qualcomm template and does not by itself prove a microSD slot.
- 60 `fstab.enableswap_wb_<zram>_<wb>` variants configure zram swap (`zramsize` 4/8/12 GiB, 50% or 100%).

### 11.4 Audio

- `audio_policy_configuration.xml` (truncated in the dump) uses the `primary` module with `Speaker` as default output and `speaker_drc_enabled="true"`. Attached devices include Speaker, Speaker Safe, Earpiece, built-in mic and back mic.
- Mix ports: primary output, raw, hifi_playback, deep_buffer, compressed_offload, voice_tx, mmap_no_irq_out, voip_rx, incall_music_uplink; inputs primary, fast, hifi_input, voice_rx, mmap_no_irq_in, voip_tx. USB and Bluetooth (A2DP/SCO) device ports are present.
- The policy file does not name amplifier ICs. The listing shows `init.audio.tfa9873.rc`, `init.audio.awinic.rc` and `audio/sku_sun/mixer_paths_sun_*.xml` (including `mixer_paths_sun_mtp_wsa883x_qmp.xml`), but their contents were not dumped. `init.audio.tfa9873.rc` suggests a TFA9873-family amplifier (inference from the file name only).

### 11.5 Thermal

- HardwarePropertiesManager thresholds: CPU and GPU throttling 105.0 °C, shutdown 125.0 °C; battery throttling 80.0 °C, shutdown 90.0 °C; skin throttling 50.0 °C, shutdown 90.0 °C.
- Listed but not dumped: `/vendor/etc/thermal-engine.conf`, `zte_thermal_broadcast.xml`, `display/thermallevel_to_fps.xml`, thermal service init and VINTF files.
- `init.target.rc` maps `sys.temp.level=1` to cooling-device states for CPU4, CPU7 and GPU cooling devices.

### 11.6 SurfaceFlinger display

- Active mode at dump time: `2400x1504`, 60 Hz, dpi `312.62 x 310.58`.
- Display modes: 60, 165, 144, 120 and 90 Hz, all `2400x1504`, `defaultModeId=0` (60 Hz) in this dump.
- Wide color supported; color modes `NATIVE (0)`, `SRGB (7)` (current) and `DISPLAY_P3 (9)`; `pnpId=QCM`.
- HX8874-specific calibration files are listed but not dumped: `display/qdcm_calib_data_HX8874_9p06_cmd_mode_panel_with_DSC.json` and `ltm_config_HX8874_9p06_cmd_mode_panel_with_DSC.xml`.

### 11.7 Touch and haptics hints

- `touchscreen_zte.rc` sets permissions on `dev/tcm0` (Synaptics TCM device node), `dev/input_agent`, Goodix THP log paths and `/sys/class/leds/vibrator_l/*` (dual-haptic attributes such as `dual_activate`, `f0`, `gain`).
