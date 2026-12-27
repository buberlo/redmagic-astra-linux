# RedMagic Astra Linux (`NP05J` / `PQ84P01`)

Native Linux bringup and porting workspace for the 1st-generation **RedMagic Astra Gaming Tablet** (China: RedMagic Gaming Tablet 3 Pro, model `NP05J`, EEA variant).

## Target Hardware
- **SoC:** Qualcomm Snapdragon 8 Elite (`SM8750-AB`, Oryon V2 2+6, 3 nm)
- **GPU:** Adreno 830 (`freedreno` / Mesa A8xx)
- **RAM / Storage:** 12 GB LPDDR5T / 256 GB UFS 4.1 Pro
- **Display:** 9.06" OLED, 2400x1504, up to 165 Hz
- **Cooling:** Active internal fan + RedCore R3 Pro
- **Stock OS:** Android 16 / RedMagicOS 11 (EEA), GKI `6.6.92-android15`

## Structure
- `docs/` — Architecture notes, hardware inventory, bootloader/EDL notes, reference SM8750 ports
- `dts/` — Device Tree extraction, analysis, and mainline `sm8750-nubia-np05j.dts` work
- `uefi/` — EDK2 / Mu-Silicium / chainloaded UEFI bringup experiments
- `kernel/` — Mainline Linux kernel configs, patches, and build scripts
- `scripts/` — Reproducible extraction, inspection, and cross-compile tooling

## Safety
Never flash untested images to hardware without a verified full EDL backup (`devprg_NP05J.melf`) and explicit review.
