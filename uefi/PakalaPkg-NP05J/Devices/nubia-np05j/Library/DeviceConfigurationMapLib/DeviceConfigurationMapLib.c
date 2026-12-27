/**
  NP05J configuration parameters.
  SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#include <Base.h>
#include <Library/ConfigurationMapLib.h>

VOID
GetConfigurationMap (
  OUT EFI_CONFIGURATION_ENTRY_DESCRIPTOR **ConfigurationDescriptor,
  OUT UINT8                               *ConfigurationDescriptorCount)
{
  // TODO(np05j-live-fdt) Populate a static table from the NP05J uefiplat.cfg
  // [ConfigParameters] section and return its address and ARRAY_SIZE.
  *ConfigurationDescriptor      = NULL;
  *ConfigurationDescriptorCount = 0;
}
