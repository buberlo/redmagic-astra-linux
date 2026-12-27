/**
  Fixed NP05J DDR reservations from vendor_boot SunP stock-fdt5.dts.
  SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#include <Library/MemoryMapLib.h>

// See uefi/np05j-memory-map-template.md section 1.1. Preserve all fixed
// reservations, including the three reusable pools and ramoops. Section 1.2
// describes dynamic allocations and supplies no fixed physical addresses.
//
// HobOnlyNoCacheSetting emits a reserved resource HOB without adding an
// early MMU mapping. Claim no resource attributes. The ARM field is unused.
// TODO(np05j-live-fdt) Reconcile names, access and attributes with uefiplat.cfg.
STATIC
EFI_MEMORY_REGION_DESCRIPTOR
gMemoryDescriptor[] = {
  // Name, Address, Length, HobOption, ResourceType, ResourceAttribute, MemoryType, ArmAttributes
  {"gunyah_hyp_region",           0x80000000, 0x00E00000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"cpusys_vm_region",            0x80E00000, 0x00400000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"cpucp_pdp_region",            0x81200000, 0x00200000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"xbl_dtlog_region",            0x81A00000, 0x00040000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"aop_image_region",            0x81C00000, 0x00060000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"aop_cmd_db_region",           0x81C60000, 0x00020000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"aop_tme_uefi_merged_region",  0x81C80000, 0x00074000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"SMEM",                        0x81D00000, 0x00200000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"pdp_ns_shared_region",        0x81F00000, 0x00100000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"cpucp_scandump_region",       0x82000000, 0x00380000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"adsp_mhi_region",             0x82380000, 0x00020000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"soccp_sdi_region",            0x823A0000, 0x00040000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"pmic_minii_dump_region",      0x823E0000, 0x00080000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"pvm_fw_region",               0x824A0000, 0x00100000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"global_sync_region",          0x82600000, 0x00100000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"tz_stat_region",              0x82700000, 0x00100000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"qdss_apps_region",            0x82800000, 0x02000000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0}, // reusable
  {"dsm_partition_1_region",      0x84A00000, 0x04900000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"dsm_partition_2_region",      0x89300000, 0x00A80000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"mpss_region",                 0x8BA00000, 0x0F600000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"q6_mpss_dtb_region",          0x9B000000, 0x00080000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"ipa_fw_region",               0x9B080000, 0x00010000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"ipa_gsi_region",              0x9B090000, 0x0000A000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"gpu_microcode_region",        0x9B09A000, 0x00002000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"lost_reg_mem",                0x9B09C000, 0x00004000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"spss_region_region",          0x9B0A0000, 0x001E0000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"spu_shared@9b280000",         0x9B280000, 0x00040000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"spu_shared@9b2c0000",         0x9B2C0000, 0x00040000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"camera_region",               0x9B300000, 0x00800000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"camera_2_region",             0x9BB00000, 0x00800000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"video_region",                0x9C300000, 0x00800000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"cvp_region",                  0x9CB00000, 0x00700000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"cdsp_region",                 0x9D200000, 0x01900000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"q6_cdsp_dtb_region",          0x9EB00000, 0x00080000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"lost_reg_mem2",               0x9EB80000, 0x00080000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"soccp_region",                0x9EC00000, 0x00180000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"q6_adsp_dtb_region",          0x9ED80000, 0x00080000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"adspslpi_region",             0x9EE00000, 0x03A80000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"xbl_ramdump_region",          0xB8000000, 0x001C0000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"hwfence-shmem",               0xD4E23000, 0x002DD000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"tz_merged_region",            0xD8000000, 0x00600000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},
  {"ramoops",                     0xE4A00000, 0x00200000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0}, // pstore
  {"trust_ui_vm_region",          0xF3800000, 0x04400000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0}, // reusable
  {"oem_vm_region",               0xF7C00000, 0x04C00000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0}, // reusable
  {"llcc_lpi_region",             0xFF800000, 0x00800000, HobOnlyNoCacheSetting, MEM_RES, 0, Reserv, 0},

  // TODO(np05j-live-fdt) DRAM banks: <base>, <size> for each live /memory tuple.
  // Split usable ranges around every reservation before adding descriptors.
  // TODO(np05j-live-fdt) {"UEFI_FD", <FD_BASE>, <FD_SIZE>, ...},
  // TODO(np05j-live-fdt) {"UEFI_Stack", <stack_base>, <stack_size>, ...},
  // TODO(np05j-live-fdt) {"DXE_Heap", <heap_base>, <heap_size>, ...},
  // TODO(np05j-live-fdt) {"Display_Reserved", <XBL_framebuffer_base>, <XBL_framebuffer_size>, ...},
};

VOID
GetMemoryMap (
  OUT EFI_MEMORY_REGION_DESCRIPTOR **MemoryDescriptor,
  OUT UINT8                         *MemoryDescriptorCount)
{
  *MemoryDescriptor      = gMemoryDescriptor;
  *MemoryDescriptorCount = ARRAY_SIZE (gMemoryDescriptor);
}
