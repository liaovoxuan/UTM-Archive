# Sources and third-party components

The OS X 10.8 configuration and icon come from adespoton/utmconfigs:
https://github.com/adespoton/utmconfigs (Unlicense, included as LICENSE.upstream).

The configuration’s original notes attribute OVMF.bin and EFI-LEGACY to:
https://github.com/khronokernel/khronokernel.github.io/tree/master/Binaries

OVMF/EDK II is UEFI firmware, not an Apple system ROM or installation image:
https://github.com/tianocore/edk2 (BSD / BSD+Patent and component notices).
The efi_vars.fd file is the exact variable-store template included in the upstream distribution ZIP,
not state taken from an installed personal VM.

The separate EFI bootloader volume retains the original 14 boot files byte for byte.
Logs, indexes and hidden filesystem metadata were removed; this is not an OS installation disk.
Its components retain their original upstream terms, rather than the configuration’s Unlicense:

- OpenCore, OpenRuntime, OpenPartitionDxe, OpenShell: https://github.com/acidanthera/OpenCorePkg
- Lilu 1.5.0: https://github.com/acidanthera/Lilu
- VirtualSMC 1.1.9: https://github.com/acidanthera/VirtualSMC
- FakeSMC-32: original bundle preserved from the cited upstream EFI distribution.
- HfsPlusLegacy: original binary preserved from the cited EFI distribution; upstream binary collection: https://github.com/acidanthera/OcBinaryData

No licensing claim is made that these firmware, drivers or extensions are MIT or Unlicense.
The exact published boot-file inventory and SHA-256 values are in docs/mountain-lion-audit.json
in the UTM Archive repository and in this package’s recipe-derived CONTENT-MANIFEST.json.

The 64 GiB installation target is freshly generated with all guest sectors zero.
No installer ISO/DMG, macOS kernel, recovery system, installed OS disk, account or saved VM state is included.
