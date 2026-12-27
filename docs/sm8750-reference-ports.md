# Qualcomm SM8750 Reference Ports & Upstream Matrix

This document tracks verified upstream Linux, Mesa, postmarketOS, and UEFI support for Qualcomm Snapdragon 8 Elite (`SM8750` / `Pakala` / `Sun`) and identifies the board-specific bringup gaps for the **RedMagic Astra Gaming Tablet (`NP05J` / `PQ84P01`)**.

All upstream versions, commits, and repository paths below were verified directly against local checkouts and project metadata as of **2026-12-27**. Unverified community claims are explicitly marked as **unverified secondary leads** and board-specific items pending stock hardware extraction are marked `TODO(np05j-stock-dtb)` or `TBD`.

---

## 1. Reference Project Matrix

| Project | Repository / Reference | Verified Commit / Snapshot | Date | SM8750 Scope & Notes |
| --- | --- | --- | --- | --- |
| **Mainline Linux** | `https://github.com/torvalds/linux` (`master`, `VERSION 7.4.0`) | `a79543c10b20` | 2026-12-24 | `sm8750.dtsi`, `sm8750-mtp.dts`, `sm8750-qrd.dts`, `sm8750-pmics.dtsi`, `sm8750-lenovo-elden.dts`; core SoC clocks, pinctrl, interconnect, UFS, USB, MDSS/DPU/DSI, Adreno 830 (`a8xx`). No Nubia/RedMagic/OnePlus/Xiaomi SM8750 DTS in `master`. |
| **Mesa (`freedreno` / `turnip`)** | `https://gitlab.freedesktop.org/mesa/mesa` (`main`) | `6bdce2d3e53f` | 2026-12-27 | `src/freedreno/common/freedreno_devices.py` registers `Adreno (TM) 830` (`chip_id=0x44050001`, `0xffff44050000`, `0xffff44050001`; `CHIP.A8XX`, `a8xx_gen1`, 12 MiB GMEM, 6 CCUs, 3 slices). |
| **postmarketOS (`pmaports`)** | `https://gitlab.postmarketos.org/postmarketOS/pmaports` (`master`) | `86fd37f5fdd1` | 2026-12-26 | **No SM8750 device package** and none for NP05J across all `deviceinfo` files. Some kernel configs enable `CONFIG_PINCTRL_SM8750` and `CONFIG_INTERCONNECT_QCOM_SM8750`. |
| **postmarketOS Wiki** | Wiki page: *Qualcomm Snapdragon 8 Elite (SM8750)* | Checked 2026-12-27 | 2026-12-27 | Marks mainline = Yes; lists KONKR Pocket Fit Elite, OnePlus 13 (`oneplus-dodge`), OnePlus 13s (`oneplus-pagani`), OnePlus Ace 6, Samsung Galaxy S25, Xiaomi Pad 8 Pro (`xiaomi-piano`), ZTE nubia RedMagic 10 Pro (`nubia-slogan`). **NP05J is not listed.** |
| **Mu-Silicium (EDK2 UEFI)** | `https://github.com/Project-Silicium/Mu-Silicium` (`master`) | `afbb34fc538b` | 2026-12-24 | `Silicon/Qualcomm/PakalaPkg` (SM8750 silicon package); platforms `OnePlus/dodgePkg` (OnePlus 13; Linux boot OK) and `Xiaomi/annibalePkg` (Redmi K90). `ZTE/nx729jPkg` uses `KailuaPkg` (SM8550), not SM8750. No NP05J package upstream. |
| **Project-SunUEFI (`piano`)** | `https://github.com/slwyts/Project-SunUEFI` | `4da2f5f09df3` | 2026-12-27 | Xiaomi Pad 8 Pro (`piano`, SM8750P) EDK2 UEFI (pinned to Mu-Silicium `afbb34fc538b`) + mainline-based Linux `7.3.11`; combined `BOOT` image keeps stock Android kernel and adds a boot selector + UEFI; supports UEFI Fastboot for logs and temporary boot. |
| **SunUEFI-miro (`miro`)** | `https://github.com/PhorusYu/SunUEFI-miro` | `69ac860edb85` | 2026-12-10 | Redmi K80 Pro (`miro`, SM8750) standalone UEFI + Debian sid GNOME on Linux `7.3.3`; reports Adreno 830 with zap/GMU firmware, Mesa freedreno/turnip, and `ath12k` Wi-Fi 7. |
| **NP05J WoA Research** *(Unverified secondary lead)* | `https://github.com/tanaiporserver/np05j-uefi-woa-research` | `496dbc8809d2` | 2026-12-27 | Community Windows-on-ARM overlay (`Platforms/ZTE/np05jPkg`) targeting Mu-Silicium. **Unverified secondary source** — claims are leads only until independently verified against real NP05J firmware/DTBO. |

---

## 2. Mainline Linux SM8750 Details (`torvalds/linux`, `a79543c10b20`)

### 2.1 Upstream Device Trees (`arch/arm64/boot/dts/qcom/`)

- `sm8750.dtsi` — SoC base device tree.
- `sm8750-pmics.dtsi` — Shared SM8750 SPMI PMIC glue.
- `sm8750-mtp.dts` — Qualcomm SM8750 MTP (`compatible = "qcom,sm8750-mtp", "qcom,sm8750"`).
  - Includes: `sm8750.dtsi`, `pm8010.dtsi`, `pm8550.dtsi`, `pm8550ve.dtsi` (with `#define PMK8550VE_SID 8`), `pmd8028.dtsi`, `pmih0108.dtsi`, `pmk8550.dtsi`, `pmr735d_a.dtsi`, `sm8750-pmics.dtsi`.
  - Serial console: `aliases { serial0 = &uart7; }`, `chosen { stdout-path = "serial0:115200n8"; }`.
  - Enabled reference blocks: `&gpu` (zap `qcom/sm8750/gen80000_zap.mbn`), `&mdss`, `&mdss_dsi0` (panel `novatek,nt37801`), `&mdss_dsi0_phy`, `&mdss_dp0`, `&ufs_mem_hc` / `&ufs_mem_phy`, `&usb`, `&usb_hsphy` (`phys = <&pmih0108_eusb2_repeater>`), `&usb_dp_qmpphy`, `&uart7`, `&uart14` (`qcom,wcn7850-bt`), remoteprocs (`adsp`, `cdsp`, `mpss`), `&sdhc_2`.
- `sm8750-qrd.dts` — Qualcomm SM8750 QRD (`compatible = "qcom,sm8750-qrd", "qcom,sm8750"`).
- `sm8750-lenovo-elden.dts` — Lenovo Legion Y700 Gen4 (`compatible = "lenovo,elden", "qcom,sm8750"`, `chassis-type = "tablet"`), added in commit `ca0eb21c2777` (2026-12-04). Currently minimal (clocks, `gpi_dma2`, `qupv3_2`, `i2c10` camera PMIC `willsemi,wl2868c`, TLMM reserved ranges), useful as a clean minimal tablet DTS skeleton reference.
- `Documentation/devicetree/bindings/arm/qcom.yaml` lists `qcom,sm8750-mtp`, `qcom,sm8750-qrd`, and `qcom,sm8750`.
- **Not in mainline `master`:** `sm8750-hdk.dts` does not exist; no Nubia, RedMagic, OnePlus, or Xiaomi SM8750 board DTS is upstream (`kaanapali-xiaomi-nezha` targets a different SoC).

### 2.2 Verified SM8750 Driver Coverage

| Subsystem | Mainline Driver / Compatible | Verified Kconfig Symbol(s) |
| --- | --- | --- |
| Clock controllers | `gcc-sm8750`, `dispcc-sm8750`, `gpucc-sm8750`, `videocc-sm8750`, `camcc-sm8750`, `tcsrcc-sm8750`, `cambistmclkcc-sm8750`, `clk-rpmh` (`qcom,sm8750-rpmh-clk`), `gxclkctl-kaanapali` (`qcom,sm8750-gxclkctl`) | `SM_GCC_8750`, `SM_DISPCC_8750`, `SM_GPUCC_8750`, `SM_VIDEOCC_8750`, `SM_TCSRCC_8750`, `SM_CAMCC_8750`, `QCOM_CLK_RPMH` |
| Pin control (TLMM) | `pinctrl-sm8750` (`qcom,sm8750-tlmm`) | `PINCTRL_SM8750` |
| Interconnect (NoC) | `drivers/interconnect/qcom/sm8750.c` (14 SM8750 RPMh NoC compatibles) | `INTERCONNECT_QCOM_SM8750` |
| Core SoC / Power | `rpmhpd`, `llcc`, `qcom_pd_mapper`, `ubwc`, `cmd-db`, `smem`, `qcom-tsens`, `qcom-cpufreq-hw`, `qcom_aoss` | `QCOM_RPMHPD`, `QCOM_LLCC`, `QCOM_PD_MAPPER`, `QCOM_COMMAND_DB`, `QCOM_TSENS`, `ARM_QCOM_CPUFREQ_HW`, `QCOM_AOSS_QMP`, `REGULATOR_QCOM_RPMH` |
| SPMI & PMICs | SPMI PMIC arbiter + MFD PMIC drivers + PMIC GLINK | `SPMI_MSM_PMIC_ARB`, `MFD_SPMI_PMIC`, `QCOM_PMIC_GLINK`, `INPUT_PM8941_PWRKEY`, `LEDS_QCOM_LPG` |
| Storage (UFS) | `qcom,sm8750-ufshc` (`ufs-qcom`), `phy-qcom-qmp-ufs` (`qcom,sm8750-qmp-ufs-phy`) | `SCSI_UFS_QCOM`, `PHY_QCOM_QMP_UFS` |
| USB & Type-C | `qcom,sm8750-dwc3` (`dwc3-qcom`), `phy-qcom-m31-eusb2` (`qcom,sm8750-m31-eusb2-phy`), `phy-qcom-qmp-combo` (`qcom,sm8750-qmp-usb3-dp-phy`) | `USB_DWC3_QCOM`, `PHY_QCOM_M31_EUSB`, `PHY_QCOM_QMP_COMBO`, `TYPEC`, `TYPEC_UCSI`, `USB_CONFIGFS`, `USB_CONFIGFS_RNDIS`, `USB_CONFIGFS_NCM`, `USB_CONFIGFS_ACM` |
| Serial / QUP | GENI SE (`QCOM_GENI_SE`), UART, I2C, SPI, GPI DMA | `SERIAL_QCOM_GENI`, `SERIAL_QCOM_GENI_CONSOLE`, `QCOM_GENI_SE`, `QCOM_GPI_DMA`, `I2C_QCOM_GENI`, `SPI_QCOM_GENI` |
| Display (MDSS/DPU/DSI) | `msm_mdss` (`qcom,sm8750-mdss`), `dpu_kms` (`qcom,sm8750-dpu`), `qcom,sm8750-dsi-ctrl`, `dsi_phy` (`qcom,sm8750-dsi-phy-3nm`) | `DRM_MSM`, `DRM_SIMPLEDRM`, `FB_SIMPLE` |
| GPU (Adreno 830 / a8xx) | `drivers/gpu/drm/msm/adreno/a8xx_catalog.c`: `chip_ids 0x44050001`, `ADRENO_8XX_GEN1` (`a830` family, 12 MiB GMEM); introduced by commit `288a93200892` (2025-11-18). Firmware: `gen80000_sqe.fw`, `gen80000_gmu.bin`, `gen80000_aqe.fw` (+ `gen80000_zap.mbn`). | `DRM_MSM` |
| Remoteprocs / Debug | Qualcomm PAS remoteprocs, `ramoops` pstore, PWM fan, GPIO keys | `QCOM_Q6V5_PAS`, `PSTORE_RAM`, `SENSORS_PWM_FAN`, `KEYBOARD_GPIO` |

> **Kconfig naming caveat:** In mainline `7.4.0`, the symbols `CLK_SM8750_GCC`, `UFS_QCOM`, `SPMI_PMIC_ARB`, `PHY_QCOM_M31_EUSB2`, and `SYSFB_SIMPLEFB` do **not** exist; use the verified names in the table above (`SM_GCC_8750`, `SCSI_UFS_QCOM`, `SPMI_MSM_PMIC_ARB`, `PHY_QCOM_M31_EUSB`, `DRM_SIMPLEDRM` / `FB_SIMPLE`).

---

## 3. postmarketOS & Community UEFI Port Findings

### 3.1 postmarketOS

- **`pmaports` (`86fd37f5fdd1`, 2026-12-26):** No SM8750 device package exists yet, and no package exists for NP05J.
- **postmarketOS Wiki (*Qualcomm Snapdragon 8 Elite (SM8750)*):**
  - Lists mainline support as **Yes**.
  - Component matrix reported for SM8750 overall:
    - **Works:** CPU, UART, UFS, USB, Display, GPU, pinctrl, I2C, SPI, audio, video, thermal, suspend.
    - **Partial:** Modem, GPS.
    - **Untested:** Wi-Fi, Bluetooth, camera.
  - Listed SM8750 devices: KONKR Pocket Fit Elite, OnePlus 13 (`oneplus-dodge`), OnePlus 13s (`oneplus-pagani`), OnePlus Ace 6, Samsung Galaxy S25, Xiaomi Pad 8 Pro (`xiaomi-piano`), ZTE nubia RedMagic 10 Pro (`nubia-slogan`). NP05J is not listed.

### 3.2 UEFI Reference Ports

- **Mu-Silicium (`afbb34fc538b`, 2026-12-24):**
  - `Silicon/Qualcomm/PakalaPkg` provides shared SM8750 silicon configuration (`SOC_TYPE` 0 = `SM8750-AB`, 8 cores / 2 clusters, GIC Distributor `0x16000000`, GIC Redistributors `0x16080000`, `PlatformSecLib`, `IortDtDxe`).
  - `Platforms/OnePlus/dodgePkg` (OnePlus 13): `Status.md` reports UEFI Display, Internal Storage, Side Buttons, USB Device Mode, Mass Storage, and Linux Boot working (via mainline-based kernel); USB Host, USB PD, and Windows Boot not working.
  - `Platforms/Xiaomi/annibalePkg` (Redmi K90): `Status.md` reports UEFI Display, Internal Storage, Side Buttons, USB Device Mode, and Mass Storage working; Linux and Windows Boot not yet marked working.
  - `Platforms/ZTE/nx729jPkg` targets SM8550 (`KailuaPkg`), not SM8750.
- **Project-SunUEFI (`4da2f5f09df3`, 2026-12-27, Xiaomi Pad 8 Pro `piano`):**
  - Demonstrates a complete Linux-first SM8750 tablet architecture: EDK2 UEFI (based on Mu-Silicium `afbb34fc538b`) + mainline-based Linux `7.3.11`, temporary boot via `fastboot boot`, UEFI Fastboot service for retrieving logs/screenshots over USB, file-backed UEFI variable storage, and a combined `BOOT` image that keeps stock Android intact alongside a 3-second boot selector.
- **SunUEFI-miro (`69ac860edb85`, 2026-12-10, Redmi K80 Pro `miro`):**
  - Adapts the SunUEFI pattern to `miro` on Linux `7.3.3` with Debian sid GNOME; reports working Adreno 830 acceleration (zap + GMU firmware with Mesa Freedreno/Turnip) and `ath12k` Wi-Fi 7.
- **`tanaiporserver/np05j-uefi-woa-research` (`496dbc8809d2`, 2026-12-27) — Unverified Secondary Lead:**
  - Community Windows-on-ARM overlay (`Platforms/ZTE/np05jPkg`) targeting Mu-Silicium.
  - **Claims NOT independently verified by this project (treat as leads only):**
    - Board DTBO index 35 `"SunP QRD HDK"` (`qcom,sunp-hdk`), `board-id <0x1001f 0x0>`.
    - Display panel `dsi_himax_hx8874_9p06_dsc_cmd`.
    - Touchscreen `synaptics_tcm` on SPI (`qupv3_se4_spi`).
    - Active fan driven via PM8550 LPG PWM.
    - EDL firehose programmer `devprg_NP05J.melf`.
    - Temporary boot via `fastboot boot` using Android boot header v4 + BootShim loading UEFI FD at `0xA7100000`.

---

## 4. Subsystem Readiness & NP05J Gap Analysis

| Subsystem | Upstream SM8750 Status | NP05J Stock Firmware Evidence | NP05J Bringup Status & Gaps |
| --- | --- | --- | --- |
| **CPU / GIC / Timers / Clocks / TLMM / Interconnect** | Mainline (`sm8750.dtsi`, `7.4.0`) | Stock `vendor_boot` contains SunP (`0x27f`) SoC base DTBs | Ready at SoC level; board TLMM reserved ranges & thermal profile `TODO(np05j-stock-dtb)`. |
| **Debug UART** | Mainline (`SERIAL_QCOM_GENI`, `uart7`) | Stock SunP DTB `stdout-path`: `/soc/qcom,qupv3_1_geni_se@ac0000/qcom,qup_uart@a9c000:115200n8` (= `uart7`) | Physical test pads / accessibility on tablet PCB `TBD`. |
| **Memory Map & `reserved-memory`** | Mainline `sm8750.dtsi` has baseline static carveouts | 45 static + 14 dynamic regions verified in `stock-fdt5.dts` (identical in `stock-fdt7.dts`) | Live `/memory` banks, framebuffer carveout, and `uefiplat.cfg` layout `TBD` (require live `/sys/firmware/fdt` + stock XBL inspection). |
| **PMICs & Regulators** | Mainline (`sm8750-pmics.dtsi`, `pm8550*`, `pmk8550`, etc.) | Stock SunP SoC DTB `spmi-debug` node lists `pmk8550@0`, `pm8550@1`, `pm8550ve@3`, `pmd802x@4`, `pm8550vs@5`, `pm8550ve@6`, `pmih010x@7`, `pm8550ve@8`, `pm8550vs@9`, `pmr735d@a`, `pm8010@c`, `pm8010@d` (debug listing; board regulator configuration lives in `dtbo`) | Exact PMIC SIDs, regulator rails, voltages, and battery/charging IC `TODO(np05j-stock-dtb)`. |
| **UFS 4.1 Storage** | Mainline (`SCSI_UFS_QCOM`, `PHY_QCOM_QMP_UFS`) | `1d84000.ufshc` confirmed in recovery `fstab` | Board regulator supplies (`vcc`, `vccq`) and GPIO/PHY tuning `TODO(np05j-stock-dtb)`. |
| **USB Type-C & Gadget / Host** | Mainline (`USB_DWC3_QCOM`, `PHY_QCOM_M31_EUSB`, `PHY_QCOM_QMP_COMBO`) | `androidboot.usbcontroller=a600000.dwc3`, `dwc3-msm.ko` | Type-C controller / eUSB2 repeater / PD / DP Alt-Mode wiring `TODO(np05j-stock-dtb)`. |
| **Display (9.06" 2400×1504 165 Hz OLED)** | Mainline MDSS/DPU/DSI (`DRM_MSM`) + SimpleFB (`DRM_SIMPLEDRM`) | Calibration/firmware files reference `HX8874_9p06_cmd_mode_panel_with_DSC` & `Himax_firmware.bin`; backlight `/sys/class/backlight/panel0-backlight` max `4095`; `TW_FRAMERATE 165`. Secondary WoA lead names `dsi_himax_hx8874_9p06_dsc_cmd`. | **Major gap:** No mainline Himax HX8874 DSC command-mode panel driver; DSI init commands, timings, DSC params, reset/TE GPIOs, and supplies `TODO(np05j-stock-dtb)`. Early bringup relies on `simple-framebuffer`. |
| **GPU (Adreno 830)** | Mainline `a8xx_catalog.c` (`0x44050001`) + Mesa `freedreno`/`turnip` | Stock vendor firmware includes `gen80000_zap.mbn`, `gen80000_gmu.bin`, `gen80000_sqe.fw`, `gen80000_aqe.fw` | Strong upstream alignment; requires verified board-signed zap shader and GPU opp/power-domain validation. |
| **Touchscreen** | Mainline SPI GENI (`SPI_QCOM_GENI`) | `zte_tpd.ko` (`synaptics_tcm_touch` / `spi:synaptics_tcm_spi`) in stock/recovery; secondary WoA lead points to `qupv3_se4_spi` | **Major gap:** SPI bus, CS/IRQ/reset GPIOs, supplies `TODO(np05j-stock-dtb)`; mainline Synaptics TCM SPI driver alignment `TBD`. |
| **Active Cooling Fan** | Mainline `SENSORS_PWM_FAN`, `LEDS_QCOM_LPG` | Stock vendor has `max31760_fan.ko`, `soc_fan.ko`, `vendor/bin/fan_service`, `aw_fan*_1.bin`; secondary WoA lead claims PM8550 LPG PWM | **Gap:** Conflicting/incomplete hardware leads (I2C MAX31760 vs PM8550 LPG PWM vs Awinic fan MCU firmware) — exact bus, address, and GPIO/PWM wiring `TODO(np05j-stock-dtb)`. |
| **Wi-Fi / Bluetooth** | Mainline `ath12k` / `qcom,wcn7850-bt` (on MTP) | Stock vendor has `qca_cld3_peach.ko` and `qca_cld3_peach_v2.ko` | Exact WLAN PCIe slot/BDF/calibration (`board-2.bin`) and BT UART wiring `TODO(np05j-stock-dtb)`. |
| **Audio / Haptics / Buttons / Hall** | Mainline Q6/AudioReach, `KEYBOARD_GPIO` | Stock `vendor_dlkm` contains `tfa98xx_dlkm.ko` (`tfa98xx.cnt`), `haptic_86938.ko`, `gpio_keys_nubia.ko`, `ah1898_hall.ko`, `ah1898_hall2.ko` | Speaker amp I2C bus/topology, AudioReach DSP firmware/UCM, haptic IC, Hall sensor and key GPIOs `TODO(np05j-stock-dtb)`. |
| **RedCore R3 Pro Co-processor** | No upstream driver | No public DT/source | Interface, power control, and Linux relevance `TBD`. |
| **Bootloader / UEFI Chainload** | Mu-Silicium `PakalaPkg` + SunUEFI patterns | Boot header v4, A/B slots; stock ABL lacks `fastboot flashing unlock` (per XDA reports) | Requires verified full EDL backup first; NP05J `dtbo.img`, live `/sys/firmware/fdt`, and XBL `uefiplat.cfg` not publicly available. |

### Key Blockers Summary

1. **No public NP05J `dtbo.img` or Nubia GPL kernel source:** GitHub account `ztemt` lists 75 repositories with the newest being `NX729J` (2023); no `NP05J`, `PQ84P01`, or SM8750 kernel source has been published. All public `vendor_boot` mirrors contain only Qualcomm's 10 base SoC FDTs (`qcom,board-id = <0x00 0x00>`).
2. **Board hardware description (`TODO(np05j-stock-dtb)`):** Panel init/DSC sequence, PMIC regulator rails, touchscreen SPI/GPIOs, fan control interface, audio amps, Wi-Fi/BT PCIe/UART wiring, and button/Hall GPIOs must be extracted from a real NP05J unit's `dtbo` partition and live `/sys/firmware/fdt` (see [docs/np05j-hardware-and-boot.md](np05j-hardware-and-boot.md)).
3. **Custom Linux drivers required after early boot:** Himax HX8874 9.06" OLED DSC command-mode panel driver, Synaptics TCM SPI touch integration, active fan driver/thermal policy, and AudioReach/TFA98xx audio routing.
