##
# Copyright (c) Microsoft Corporation.
# SPDX-License-Identifier: BSD-2-Clause-Patent
##

"""Stuart entry point for Platforms/ZTE/np05jPkg in Mu-Silicium."""

import logging
import os
from pathlib import Path

from edk2toolext.environment import shell_environment
from edk2toolext.environment.uefi_build import UefiBuilder
from edk2toolext.invocables.edk2_parse import ParseSettingsManager
from edk2toolext.invocables.edk2_platform_build import BuildSettingsManager
from edk2toolext.invocables.edk2_pr_eval import PrEvalSettingsManager
from edk2toolext.invocables.edk2_setup import RequiredSubmodule, SetupSettingsManager
from edk2toolext.invocables.edk2_update import UpdateSettingsManager


class CommonPlatform:
    PackagesSupported = ("np05jPkg",)
    ArchSupported = ("AARCH64",)
    TargetsSupported = ("DEBUG", "RELEASE")
    Scopes = ("np05j", "gcc_aarch64_linux", "edk2-build")
    WorkspaceRoot = str(Path(__file__).resolve().parents[3])
    PlatformDsc = "np05jPkg/NP05J.dsc"
    PackagesPath = (
        "Platforms/ZTE",
        "Common/Mu",
        "Common/Mu_OEM_Sample",
        "Mu_Basecore",
        "Silicon/Qualcomm",
        "Silicon/Silicium",
        "Silicium-ACPI",
        "Silicium-ACPI/Silicon/Qualcomm",
    )


class SettingsManager(
    UpdateSettingsManager, SetupSettingsManager, PrEvalSettingsManager, ParseSettingsManager
):
    def GetPackagesSupported(self):
        return CommonPlatform.PackagesSupported

    def GetArchitecturesSupported(self):
        return CommonPlatform.ArchSupported

    def GetTargetsSupported(self):
        return CommonPlatform.TargetsSupported

    def GetRequiredSubmodules(self):
        return [
            RequiredSubmodule("Binaries", True),
            RequiredSubmodule("Common/Mu", True),
            RequiredSubmodule("Common/Mu_OEM_Sample", True),
            RequiredSubmodule("Mu_Basecore", True),
            RequiredSubmodule("Silicium-ACPI", True),
            RequiredSubmodule("Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl", True),
        ]

    def SetArchitectures(self, list_of_requested_architectures):
        unsupported = set(list_of_requested_architectures) - set(self.GetArchitecturesSupported())
        if unsupported:
            raise ValueError("Unsupported architecture: " + ", ".join(sorted(unsupported)))
        self.ActualArchitectures = list_of_requested_architectures

    def GetWorkspaceRoot(self):
        return CommonPlatform.WorkspaceRoot

    def GetActiveScopes(self):
        return CommonPlatform.Scopes

    def FilterPackagesToTest(self, changedFilesList, potentialPackagesList):
        for path in changedFilesList:
            if "BaseTools" in path and Path(path).suffix not in (".txt", ".md"):
                return potentialPackagesList.copy()
            if "platform-build-run-steps.yml" in path:
                return potentialPackagesList.copy()
        return []

    def GetPlatformDscAndConfig(self):
        return (CommonPlatform.PlatformDsc, {})

    def GetName(self):
        return "np05j"

    def GetPackagesPath(self):
        return CommonPlatform.PackagesPath


class PlatformBuilder(UefiBuilder, BuildSettingsManager):
    def AddCommandLineOptions(self, parserObj):
        parserObj.add_argument("-a", "--arch", dest="build_arch", default="AARCH64",
                               type=str.upper, choices=CommonPlatform.ArchSupported)

    def RetrieveCommandLineOptions(self, args):
        if args.build_arch != "AARCH64":
            raise ValueError("NP05J requires AARCH64")

    def GetWorkspaceRoot(self):
        return CommonPlatform.WorkspaceRoot

    def GetPackagesPath(self):
        feature_path = shell_environment.GetBuildVars().GetValue("FEATURE_CONFIG_PATH", "")
        return ([feature_path] if feature_path else []) + list(CommonPlatform.PackagesPath)

    def GetActiveScopes(self):
        return CommonPlatform.Scopes

    def GetName(self):
        return "np05jPkg"

    def GetLoggingLevel(self, loggerType):
        return logging.INFO

    def SetPlatformEnv(self):
        # No fallback addresses. build_uefi.py passes hex values from [uefi_fd].
        try:
            base = int(self.env.GetValue("FD_BASE"), 0)
            size = int(self.env.GetValue("FD_SIZE"), 0)
            blocks = int(self.env.GetValue("FD_BLOCKS"), 0)
        except (TypeError, ValueError):
            logging.error("Supply verified NP05J FD_BASE, FD_SIZE and FD_BLOCKS")
            return 1
        if base <= 0 or base % 0x1000 or size <= 0 or size != blocks * 0x1000:
            logging.error("Invalid NP05J FD geometry for 4 KiB blocks")
            return 1

        settings = {
            "PRODUCT_NAME": "np05j",
            "ACTIVE_PLATFORM": CommonPlatform.PlatformDsc,
            "TARGET_ARCH": "AARCH64",
            "TOOL_CHAIN_TAG": "CLANGPDB",
            "EMPTY_DRIVE": "FALSE",
            "RUN_TESTS": "FALSE",
            "SHUTDOWN_AFTER_RUN": "FALSE",
            "BLD_*_BUILDID_STRING": "Unknown",
            "BUILDREPORTING": "TRUE",
            "BUILDREPORT_TYPES": "PCD DEPEX FLASH BUILD_FLAGS LIBRARY FIXED_ADDRESS HASH",
            "BLD_*_MEMORY_PROTECTION": "TRUE",
            "BLD_*_SHIP_MODE": "FALSE",
            "BLD_*_ENABLE_SECUREBOOT": self.env.GetValue("ENABLE_SECUREBOOT"),
            "BLD_*_FD_BASE": hex(base),
            "BLD_*_FD_SIZE": hex(size),
            "BLD_*_FD_BLOCKS": hex(blocks),
        }
        for key, value in settings.items():
            self.env.SetValue(key, value, "NP05J platform")
        return 0

    def PlatformPreBuild(self):
        return 0

    def PlatformPostBuild(self):
        return 0

    def FlashRomImage(self):
        logging.error("Flashing is disabled for NP05J. Temporary RAM boot only.")
        return 1


if __name__ == "__main__":
    import argparse
    import sys

    from edk2toolext.invocables.edk2_platform_build import Edk2PlatformBuild
    from edk2toolext.invocables.edk2_setup import Edk2PlatformSetup
    from edk2toolext.invocables.edk2_update import Edk2Update

    parser = argparse.ArgumentParser(add_help=False)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--setup", "--SETUP", action="store_true")
    actions.add_argument("--update", "--UPDATE", action="store_true")
    args, remaining = parser.parse_known_args()
    sys.argv = ["stuart", "-c", os.path.relpath(__file__), *remaining]

    if args.setup:
        Edk2PlatformSetup().Invoke()
    elif args.update:
        Edk2Update().Invoke()
    else:
        Edk2PlatformBuild().Invoke()
