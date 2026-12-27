# NP05J Memory Map Template & Stock `reserved-memory` Audit

> **Status: TEMPLATE — NOT READY FOR HARDWARE USE.**
> The stock `reserved-memory` regions in Section 1 are verified directly from the NP05J `vendor_boot` **SoC base DTB** (`stock-fdt5.dts`, identical in `stock-fdt7.dts`). However, **DRAM size/banks, framebuffer carveout (`Display_Reserved`), `UEFI_FD` placement, `UEFI_Stack`, `DXE_Heap`, and `DBI_Dump` are still `TBD`** until verified against a live NP05J `/sys/firmware/fdt` and NP05J `uefiplat.cfg` extracted from stock XBL firmware.

---

## 1. Verified Stock NP05J `reserved-memory` (SunP SoC Base DTB)

- **Source file:** `/tmp/sm8750-refs/np05j-stock/stock-fdt5.dts` (decompiled from `ygecesefa/Astroid` `a2269707029f`, `stock/kernel/NP05J_3.0.0.0.0A16/vendor_boot.img`, FDT index 5: `"Qualcomm Technologies, Inc. SunP v2 Alt. Thermal Profile SoC"`, `compatible = "qcom,sunp"`, `qcom,msm-id = <0x100027f 0x20000>`).
- **Cross-check:** `stock-fdt7.dts` (`"SunP v2 SoC"`, `qcom,msm-id = <0x27f 0x20000>`) contains the **exact same 59 `reserved-memory` nodes** (45 static `reg` entries + 14 dynamic `size`/`alloc-ranges` entries).
- **DRAM placeholder in static DTB:** Top-level `/memory` in `stock-fdt5.dts` is `reg = <0x00 0x00 0x00 0x00>;` — physical DRAM banks are injected at boot time by XBL/ABL (**`TBD`**).

### 1.1 Static `reserved-memory` Regions (45 Entries, Sorted by Base Address)

| Node Name | Base | Size | End (excl.) | `no-map` | Source | UEFI `MemoryMapLib` Mapping (NP05J) |
| --- | --- | --- | --- | --- | --- | --- |
| `gunyah_hyp_region@80000000` | `0x80000000` | `0x00E00000` | `0x80E00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded from UEFI usable RAM (`TBD`: verify in `uefiplat.cfg`) |
| `cpusys_vm_region@80e00000` | `0x80E00000` | `0x00400000` | `0x81200000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (note: mainline `sm8750.dtsi` lists `0x40000` vs stock `0x400000`; keep `0x400000` safe until verified) |
| `cpucp_pdp_region@81200000` | `0x81200000` | `0x00200000` | `0x81400000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`: verify in `uefiplat.cfg`) |
| `xbl_dtlog_region@81a00000` | `0x81A00000` | `0x00040000` | `0x81A40000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (aligns with `XBL_DT` `MEM_RES` / `Reserv` in `dodge` ref) |
| `aop_image_region@81c00000` | `0x81C00000` | `0x00060000` | `0x81C60000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (part of `AOP` `MEM_RES` / `UNCACHEABLE` / `Reserv` in `dodge` ref) |
| `aop_cmd_db_region@81c60000` | `0x81C60000` | `0x00020000` | `0x81C80000` | `yes` | `stock-fdt5.dts` (`compatible = "qcom,cmd-db"`) | `TBD` (part of `AOP` `MEM_RES` / `UNCACHEABLE` / `Reserv`; preserve for Linux `cmd-db`) |
| `aop_tme_uefi_merged_region@81c80000` | `0x81C80000` | `0x00074000` | `0x81CF4000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (covers `AOP` tail + `UEFI_Log` `0x81CE4000+0x10000` in `dodge` ref) |
| `smem_region@81d00000` | `0x81D00000` | `0x00200000` | `0x81F00000` | `yes` | `stock-fdt5.dts` (`compatible = "qcom,smem"`) | `TBD` (aligns with `SMEM` `MEM_RES` / `UNCACHEABLE` / `Reserv` in `dodge` ref) |
| `pdp_ns_shared_region@81f00000` | `0x81F00000` | `0x00100000` | `0x82000000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (aligns with `PDP_NS` `MEM_RES` / `NS_DEVICE` in `dodge` ref) |
| `cpucp_scandump_region@82000000` | `0x82000000` | `0x00380000` | `0x82380000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `adsp_mhi_region@82380000` | `0x82380000` | `0x00020000` | `0x823A0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `soccp_sdi_region@823a0000` | `0x823A0000` | `0x00040000` | `0x823E0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `pmic_minii_dump_region@823e0000` | `0x823E0000` | `0x00080000` | `0x82460000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `pvm_fw_region@824a0000` | `0x824A0000` | `0x00100000` | `0x825A0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (aligns with `PvmFw` `SYS_MEM` / `Reserv` in `dodge` ref) |
| `global_sync_region@82600000` | `0x82600000` | `0x00100000` | `0x82700000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (present as `Global_SYNC` `MEM_RES` / `Reserv` in `annibale` ref) |
| `tz_stat_region@82700000` | `0x82700000` | `0x00100000` | `0x82800000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `qdss_apps_region@82800000` | `0x82800000` | `0x02000000` | `0x84800000` | `no` (`reusable`) | `stock-fdt5.dts` (`shared-dma-pool`) | Linux CMA/DMA pool (`TBD` if reserved in UEFI) |
| `dsm_partition_1_region@84a00000` | `0x84A00000` | `0x04900000` | `0x89300000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `dsm_partition_2_region@89300000` | `0x89300000` | `0x00A80000` | `0x89D80000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |
| `mpss_region@8ba00000` | `0x8BA00000` | `0x0F600000` | `0x9B000000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside aggregate `PIL_Reserved` range in `dodge` ref) |
| `q6_mpss_dtb_region@9b000000` | `0x9B000000` | `0x00080000` | `0x9B080000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `ipa_fw_region@9b080000` | `0x9B080000` | `0x00010000` | `0x9B090000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `ipa_gsi_region@9b090000` | `0x9B090000` | `0x0000A000` | `0x9B09A000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `gpu_microcode_region@9b09a000` | `0x9B09A000` | `0x00002000` | `0x9B09C000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `lost_reg_mem` | `0x9B09C000` | `0x00004000` | `0x9B0A0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `spss_region_region@9b0a0000` | `0x9B0A0000` | `0x001E0000` | `0x9B280000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `spu_secure_shared_memory_region@9b280000` | `0x9B280000` | `0x00040000` | `0x9B2C0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `spu_secure_shared_memory_region@9b2c0000` | `0x9B2C0000` | `0x00040000` | `0x9B300000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `camera_region@9b300000` | `0x9B300000` | `0x00800000` | `0x9BB00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `camera_2_region@9bb00000` | `0x9BB00000` | `0x00800000` | `0x9C300000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `video_region@9c300000` | `0x9C300000` | `0x00800000` | `0x9CB00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `cvp_region@9cb00000` | `0x9CB00000` | `0x00700000` | `0x9D200000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `cdsp_region@9d200000` | `0x9D200000` | `0x01900000` | `0x9EB00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `q6_cdsp_dtb_region@9eb00000` | `0x9EB00000` | `0x00080000` | `0x9EB80000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `lost_reg_mem2` | `0x9EB80000` | `0x00080000` | `0x9EC00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `soccp_region@9ec00000` | `0x9EC00000` | `0x00180000` | `0x9ED80000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `q6_adsp_dtb_region@9ed80000` | `0x9ED80000` | `0x00080000` | `0x9EE00000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `adspslpi_region@9ee00000` | `0x9EE00000` | `0x03A80000` | `0xA2880000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (inside `PIL_Reserved` range in `dodge` ref) |
| `xbl_ramdump_region@b8000000` | `0xB8000000` | `0x001C0000` | `0xB81C0000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | `TBD` (aligns with `XBL_Ramdump` `MEM_RES` / `UNCACHEABLE` / `Reserv` in `dodge` ref) |
| `hwfence-shmem` | `0xD4E23000` | `0x002DD000` | `0xD5100000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded from `DXE_Heap` (`TBD` — note `dodge` `DXE_Heap` ends at `0xD65C0000` while `annibale` ends at `0xD8000000`; verify NP05J `DXE_Heap` carefully) |
| `tz_merged_region@d8000000` | `0xD8000000` | `0x00600000` | `0xD8600000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (TrustZone / XBL_SC / QTEE) |
| `ramoops@E4A00000` | `0xE4A00000` | `0x00200000` | `0xE4C00000` | `no` | `stock-fdt5.dts` (`compatible = "ramoops"`, `console-size = 0x200000`) | Reserve or leave untouched if using `pstore` (`ramoops`) for early Linux crash logs (`TBD`) |
| `trust_ui_vm_region@f3800000` | `0xF3800000` | `0x04400000` | `0xF7C00000` | `no` (`reusable`) | `stock-fdt5.dts` (`shared-dma-pool`) | Linux reusable pool (note mainline `sm8750.dtsi` marks `no-map`; `TBD`) |
| `oem_vm_region@f7c00000` | `0xF7C00000` | `0x04C00000` | `0xFC800000` | `no` (`reusable`) | `stock-fdt5.dts` (`shared-dma-pool`) | Linux reusable pool (note mainline `sm8750.dtsi` marks `no-map`; `TBD`) |
| `llcc_lpi_region@ff800000` | `0xFF800000` | `0x00800000` | `0x100000000` | `yes` | `stock-fdt5.dts` (`vendor_boot` SunP SoC DTB) | Protected / excluded (`TBD`) |

### 1.2 Dynamic `reserved-memory` Regions (14 Entries, Allocated by Linux)

These regions have no fixed `reg` address in `stock-fdt5.dts`; Linux allocates them dynamically within `alloc-ranges` at boot and they are **not** fixed UEFI `MemoryMapLib` descriptors (unless an OEM `uefiplat.cfg` defines a corresponding fixed carveout):

| Node Name | Base (`alloc-ranges`) | Size | `no-map` | Properties / Notes | Source | UEFI `MemoryMapLib` Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| `sp_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x01000000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `qseecom_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x02400000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `qseecom_ta_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x01C00000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `vm_comm_mem_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x00800000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `linux,cma` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x02400000` | `no` | `shared-dma-pool`, `reusable`, `linux,cma-default`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `cdsp_eva_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x00400000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `adsp_heap_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x00C00000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `non_secure_display_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x0C800000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic; separate from static ABL framebuffer `TBD`) |
| `debug_kinfo_region` | dynamic (`<0x0 0x0 0xffffffff 0xffffffff>`) | `0x00001000` | `yes` | — | `stock-fdt5.dts` | None (Linux dynamic) |
| `va_md_mem_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x01000000` | `no` | `shared-dma-pool`, `reusable` | `stock-fdt5.dts` | None (Linux dynamic) |
| `ramoops-region` | dynamic (`<0x1 0x0 0xfffffffe 0xffffffff>`) | `0x00200000` | `yes` | Upper-4 GiB+ dynamic `ramoops` reservation | `stock-fdt5.dts` | None (Linux dynamic) |
| `qmc_dma_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x01000000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `secure_cdsp_region` | dynamic (`<0x0 0x0 0x0 0xffffffff>`) | `0x04800000` | `no` | `shared-dma-pool`, `reusable`, align `0x400000` | `stock-fdt5.dts` | None (Linux dynamic) |
| `dump_mem_region` | dynamic (`<0x1 0x0 0xfffffffe 0xffffffff>`) | `0x05A00000` | `no` | Upper-4 GiB+ reservation | `stock-fdt5.dts` | None (Linux dynamic) |

---

## 2. NP05J Unverified UEFI Parameters (`TBD`)

| Parameter | NP05J Value | Notes |
| --- | --- | --- |
| Physical DRAM total & banks | **`TBD`** | Advertised 12 GB LPDDR5T; static `stock-fdt5.dts` has `memory { reg = <0 0 0 0>; }`. Extract from live `/sys/firmware/fdt`. |
| `PcdSystemMemoryBase` | **`TBD`** | `0x80000000` in OnePlus 13 `dodge` reference (matches SM8750 DDR base in `stock-fdt5.dts` `gunyah_hyp_region@80000000`). Confirm against live `/memory`. |
| `UEFI_FD` (`FD_BASE` / `FD_SIZE`) | **`TBD`** | **Reference only:** OnePlus 13 `dodge` uses `0xA7100000` size `0x00300000`. *(Unverified secondary lead `tanaiporserver/np05j-uefi-woa-research` also reports `0xA7100000`; must be verified from NP05J `uefiplat.cfg`.)* |
| `UEFI_Stack` (`PcdCPUCoresStackBase` / Size) | **`TBD`** | **Reference only:** `dodge` uses `0xA760D000` size `0x00040000`. Verify from NP05J `uefiplat.cfg`. |
| `DXE_Heap` & `DBI_Dump` | **`TBD`** | Varies across SM8750 OEMs (e.g., `dodge` vs Xiaomi `annibale` differ here). Verify from NP05J `uefiplat.cfg`. |
| `Display_Reserved` (framebuffer) & `Display_Demura` | **`TBD`** | **Reference only:** `dodge` uses `0xFC800000` (`0x02B00000`) and `0xA3500000` (`0x02C80000`). Must be read from NP05J live `/sys/firmware/fdt` and `uefiplat.cfg`. |

---

## 3. Reference Comparison: Mu-Silicium OnePlus 13 (`dodge`) `MemoryMapLib`

> **REFERENCE ONLY — ONEPLUS 13 (`dodge`), NOT NP05J.**
> Copied for structural comparison from `Project-Silicium/Mu-Silicium` (`afbb34fc538b`, 2026-12-24), `Platforms/OnePlus/dodgePkg/Library/MemoryMapLib/MemoryMapLib.c`. Do **not** boot an NP05J device with this table unmodified.

### 3.1 `dodge` DDR Regions (OnePlus 13 Reference Only)

| `dodge` Name | Base | Length | End (excl.) | Hob / Resource / Memory / Arm Attr | Comparison with NP05J `stock-fdt5.dts` |
| --- | --- | --- | --- | --- | --- |
| `RSRV0` | `0x81960000` | `0x000A0000` | `0x81A00000` | `AddMem, SYS_MEM, SYS_MEM_CAP, Reserv, WRITE_BACK_XN` | Gap before `xbl_dtlog` — verify NP05J `uefiplat.cfg` (`TBD`) |
| `XBL_DT` | `0x81A00000` | `0x00040000` | `0x81A40000` | `AddMem, MEM_RES, SYS_MEM_CAP, Reserv, WRITE_BACK_XN` | Matches `xbl_dtlog_region@81a00000` (`0x81A00000+0x40000`) |
| `AOP` | `0x81C00000` | `0x000A0000` | `0x81CA0000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, UNCACHED_UNBUFFERED_XN` | Covers `aop_image` (`0x60000`) + `aop_cmd_db` (`0x20000`) + first `0x20000` of `aop_tme_uefi_merged` |
| `UEFI_Log` | `0x81CE4000` | `0x00010000` | `0x81CF4000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, UNCACHED_UNBUFFERED_XN` | Lies at tail of `aop_tme_uefi_merged_region@81c80000` (`end 0x81CF4000`) |
| `SMEM` | `0x81D00000` | `0x00200000` | `0x81F00000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, UNCACHED_UNBUFFERED_XN` | Matches `smem_region@81d00000` (`0x81D00000+0x200000`) |
| `PDP_NS` | `0x81F00000` | `0x00100000` | `0x82000000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, NS_DEVICE` | Matches `pdp_ns_shared_region@81f00000` (`0x81F00000+0x100000`) |
| `PvmFw` | `0x824A0000` | `0x00100000` | `0x825A0000` | `AddMem, SYS_MEM, SYS_MEM_CAP, Reserv, WRITE_BACK_XN` | Matches `pvm_fw_region@824a0000` (`0x824A0000+0x100000`) |
| `PIL_Reserved` | `0x89E00000` | `0x19700000` | `0xA3500000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, UNCACHED_UNBUFFERED_XN` | Aggregate envelope spanning NP05J PIL nodes (`0x8BA00000..0xA2880000`); verify exact NP05J bounds (`TBD`) |
| `Display_Demura` | `0xA3500000` | `0x02C80000` | `0xA6180000` | `AddMem, MEM_RES, SYS_MEM_CAP, Reserv, WRITE_THROUGH_XN` | **OnePlus 13 OEM-specific** — NP05J `TBD` |
| `FD_Reserved` | `0xA7000000` | `0x00100000` | `0xA7100000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK` | **Reference only** — NP05J `TBD` |
| `UEFI_FD` | `0xA7100000` | `0x00300000` | `0xA7400000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK` | **Reference only** — NP05J `TBD` |
| `UEFI_FD_Reserved` | `0xA7400000` | `0x00200000` | `0xA7600000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK` | **Reference only** — NP05J `TBD` |
| `Info_Blk` | `0xA7601000` | `0x00001000` | `0xA7602000` | `AddMem, SYS_MEM, SYS_MEM_CAP, RtData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `MMU_PageTables` | `0xA7602000` | `0x00003000` | `0xA7605000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `Log_Buffer` | `0xA7605000` | `0x00008000` | `0xA760D000` | `AddMem, SYS_MEM, SYS_MEM_CAP, RtData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `UEFI_Stack` | `0xA760D000` | `0x00040000` | `0xA764D000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `SEC_Heap` | `0xA764D000` | `0x0008C000` | `0xA76D9000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `Sched_Heap` | `0xA76D9000` | `0x00400000` | `0xA7AD9000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `FV_Region` | `0xA7AD9000` | `0x00400000` | `0xA7ED9000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `UEFI_RESV` | `0xA7ED9000` | `0x00127000` | `0xA8000000` | `AddMem, SYS_MEM, SYS_MEM_CAP, BsData, WRITE_BACK_XN` | **Reference only** — NP05J `TBD` |
| `Kernel` | `0xA8000000` | `0x10000000` | `0xB8000000` | `AddMem, SYS_MEM, SYS_MEM_CAP, Reserv, WRITE_BACK_XN` | **Reference only** (fills gap up to `xbl_ramdump` at `0xB8000000`) — NP05J `TBD` |
| `XBL_Ramdump` | `0xB8000000` | `0x001C0000` | `0xB81C0000` | `AddMem, MEM_RES, UNCACHEABLE, Reserv, UNCACHED_UNBUFFERED_XN` | Matches `xbl_ramdump_region@b8000000` (`0xB8000000+0x1C0000`) |
| `DBI_Dump` | `0xB81C0000` | `0x00F00000` | `0xB90C0000` | `NoHob, MMAP_IO, INITIALIZED, Conv, UNCACHED_UNBUFFERED_XN` | **OEM-specific** (Xiaomi `annibale` uses size `0x05770000`) — NP05J `TBD` |
| `DXE_Heap` | `0xB90C0000` | `0x1D500000` | `0xD65C0000` | `AddMem, SYS_MEM, SYS_MEM_CAP, Conv, WRITE_BACK_XN` | **OEM-specific** (`annibale` uses `0xBD930000+0x1A6D0000`); note NP05J `hwfence-shmem` sits at `0xD4E23000` — verify NP05J `uefiplat.cfg` (`TBD`) |
| `Display_Reserved` | `0xFC800000` | `0x02B00000` | `0xFF300000` | `AddMem, MEM_RES, SYS_MEM_CAP, Reserv, WRITE_THROUGH_XN` | **OnePlus 13 OEM-specific** — NP05J framebuffer address/size `TBD` |

> **OEM divergence note:** Comparing `dodgePkg` against `Platforms/Xiaomi/annibalePkg/Library/MemoryMapLib/MemoryMapLib.c` (also SM8750 / `PakalaPkg`) shows that Xiaomi adds `Global_SYNC` (`0x82600000`, `0x100000`) and shifts `DBI_Dump` (`0xB81C0000`, `0x05770000`) and `DXE_Heap` (`0xBD930000`, `0x1A6D0000`). This confirms that NP05J **must** use its own `uefiplat.cfg` rather than inheriting another OEM's DDR carveouts.

### 3.2 `dodge` IMEM & Register Regions (SM8750 Reference Only)

These IMEM and SoC register ranges from `dodgePkg` (`MemoryMapLib.c`) are silicon-level SM8750 mappings (identical in `annibalePkg`), though every entry should still be cross-checked against NP05J `uefiplat.cfg` before use:

| Region | Base | Length | Type / Attributes |
| --- | --- | --- | --- |
| `IMEM_Base` | `0x14680000` | `0x0002A000` | `NoHob, MMAP_IO, INITIALIZED, Conv, NS_DEVICE` |
| `IMEM_Cookie_Base` | `0x146AA000` | `0x00016000` | `AddDev, MMAP_IO, INITIALIZED, Conv, NS_DEVICE` |
| `IPC_ROUTER_TOP` | `0x00400000` | `0x00100000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `SECURITY_CONTROL` | `0x00780000` | `0x00007000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `QUP` | `0x00800000` | `0x00300000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `PRNG_CFG_PRNG` | `0x010C0000` | `0x0000C000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `CRYPTO0_CRYPTO` | `0x01DC0000` | `0x00040000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `CLK_TCSR_TCSR_REGS` | `0x01F00000` | `0x00100000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `PERIPH_SS` | `0x08800000` | `0x00100000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `USB` | `0x0A600000` | `0x00200000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `AOSS` | `0x0B000000` | `0x04000000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `TLMM` | `0x0F000000` | `0x01000000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `SMMU` | `0x15000000` | `0x00200000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
| `APSS_HM` | `0x16000000` | `0x06000000` | `AddDev, MMAP_IO, UNCACHEABLE, MmIO, NS_DEVICE` |
