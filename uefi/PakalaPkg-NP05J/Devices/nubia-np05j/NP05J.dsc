##
#  Copyright (c) 2011 - 2022, ARM Limited. All rights reserved.
#  Copyright (c) 2014, Linaro Limited. All rights reserved.
#  Copyright (c) 2015 - 2020, Intel Corporation. All rights reserved.
#  Copyright (c) 2018, Bingxing Wang. All rights reserved.
#  Copyright (c) Microsoft Corporation.
#
#  SPDX-License-Identifier: BSD-2-Clause-Patent
##

[Defines]
  PLATFORM_NAME                  = np05j
  PLATFORM_GUID                  = 1F30448B-C86D-4E1D-B579-2E5768B71604
  PLATFORM_VERSION               = 0.1
  DSC_SPECIFICATION              = 0x00010005
  OUTPUT_DIRECTORY               = Build/np05jPkg
  SUPPORTED_ARCHITECTURES        = AARCH64
  BUILD_TARGETS                  = RELEASE|DEBUG
  SKUID_IDENTIFIER               = DEFAULT
  FLASH_DEFINITION               = np05jPkg/NP05J.fdf
  USE_CUSTOM_DISPLAY_DRIVER      = 0

  # SM8750-AB
  SOC_TYPE                       = 0

!include PakalaPkg/PakalaPkg.dsc.inc

[PcdsFixedAtBuild]
  # TODO(np05j-live-fdt) Verify /memory banks and uefiplat.cfg [MemoryMap].
  # gArmTokenSpaceGuid.PcdSystemMemoryBase|<DRAM_BASE>
  # gArmPlatformTokenSpaceGuid.PcdCPUCoresStackBase|<UEFI_STACK_BASE>
  # gArmPlatformTokenSpaceGuid.PcdCPUCorePrimaryStackSize|<PRIMARY_STACK_SIZE>

  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemManufacturer|"nubia"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemModel|"RedMagic Astra"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemRetailModel|"NP05J"

  # TODO(np05j-live-fdt) Check the XBL framebuffer orientation and pixel format.
  # Panel modes are 2400x1504 landscape and 1504x2400 portrait.
  # gSiliciumPkgTokenSpaceGuid.PcdFrameBufferWidth|<XBL_WIDTH>
  # gSiliciumPkgTokenSpaceGuid.PcdFrameBufferHeight|<XBL_HEIGHT>
  # gSiliciumPkgTokenSpaceGuid.PcdFrameBufferColorDepth|<XBL_BITS_PER_PIXEL>

  gQcomPkgTokenSpaceGuid.PcdPlatformType|"LA"

[LibraryClasses]
  MemoryMapLib|np05jPkg/Library/DeviceMemoryMapLib/DeviceMemoryMapLib.inf
  ConfigurationMapLib|np05jPkg/Library/DeviceConfigurationMapLib/DeviceConfigurationMapLib.inf
