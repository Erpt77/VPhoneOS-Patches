# Reference projects and implementation decisions

This note records what was learned from other open-source projects and which ideas are safe to reuse in this VPhoneOS patch project. No third-party VM implementation has been copied into the VPhoneOS patch.

## Morphe patcher: raw APK asset editing

The upstream Morphe patcher supports a patch that combines bytecode changes with raw APK-entry edits. Its resourceFile(...) API can read and write an APK entry, while deleteResource(...) removes an entry. The upstream tests demonstrate that raw entry edits can be made without decoding the full Android resource table.

Reference:
- [Morphe patch anatomy](https://github.com/MorpheApp/morphe-patcher/blob/main/docs/2_2_patch_anatomy.md)
- [Morphe raw-entry behavior tests](https://github.com/MorpheApp/morphe-patcher/blob/main/src/test/kotlin/app/morphe/patcher/SinglePatchTypeTest.kt)

### Applied here

The VPhoneOS patch now edits the two bundled promotion assets in addition to its existing narrow DEX hooks:

- assets/ads/ads.xml: remove VIA rule 9 and app-market rule 11; remove rule 14 only if its label is exactly VIP or 会员.
- assets/show_ads_application_list.xml: remove the mark.via display-promotion entry.
- Preserve settings, import/export, camera, Play Store, help, and the alternate-channel 我的 account/profile entry.

The XML parser rejects DTDs and external entities, and the transformation fails closed if no matching rules are found. The DEX-level rule filter remains in place because VPhoneOS can obtain ad data remotely; editing bundled fallback assets alone cannot guarantee that remote data will be filtered.

This is still an experimental patch. The modified APK has not been installed or tested on a device.

## Vectras VM: portable package and disk-image import

Vectras VM is a QEMU-based Android VM application. Its documentation describes importing its own .cvbi packages as well as using disk images and installation media.

Reference:
- [Vectras VM repository](https://github.com/xoureldeen/Vectras-VM-Android)
- [Vectras VM README](https://github.com/xoureldeen/Vectras-VM-Android/blob/master/README.md)

### What transfers

Useful design ideas include treating import as a package-validation workflow, inspecting the image set before making a VM, preserving the original archive, and keeping import metadata separate from the virtual disk files.

### What does not transfer

A .cvbi package is a Vectras/QEMU workflow, not a VPhoneOS image. VPhoneOS's current RomManager.registerInfo(...) path receives app-owned AssetManager and VPhoneConfig context, not a caller-selected file URI. Renaming a .cvbi, GSI, OTA ZIP, or LineageOS package cannot make it compatible with VPhoneOS.

## DroidVM: multiple VM backends

DroidVM documents crosvm and QEMU backends, UEFI boot, raw/qcow2 disk operations, and hardware-specific hypervisor support.

Reference:
- [DroidVM repository](https://github.com/Droid-VM/DroidVM)

### What transfers

Its architecture reinforces that a genuine importer needs an explicit VM backend contract: disk format, boot mode, kernel, firmware, device model, and storage attachment must agree. A file picker by itself is not an importer.

### What does not transfer

DroidVM's backend requirements and hardware virtualization paths are not VPhoneOS's proprietary engine. Reusing its disk/boot code inside a Morphe patch would not connect to VPhoneOS's native guest manager.

## New read-only tool: Android ROM preflight

tools/inspect_android_rom.py is a small, dependency-free, read-only archive inspector inspired by the validation-first approach used by VM importers. It:

- Lists Android partition-image candidates in a ZIP without extracting them.
- Recognizes Android sparse-image headers, Android boot-image magic, and raw ext4/EROFS candidate signatures.
- Detects OTA payload.bin and selected metadata files.
- Flags absolute paths, traversal components, and Windows drive paths.
- Never installs, flashes, extracts, or modifies an image.

Run it with:

    python3 tools/inspect_android_rom.py /path/to/rom.zip
    python3 tools/inspect_android_rom.py /path/to/rom.zip --json

This tool is a preflight report, not an importer. It cannot prove that a ROM boots in VPhoneOS, validate the vendor's native archive format, or replace device testing.

## Next engineering gate

Before writing an actual custom-ROM import patch, the project still needs a legally usable VPhoneOS guest image and the complete archive/boot contract: manifest, partitions, filesystem formats, kernel/ramdisk expectations, device tree, integrity checks, and the exact native entry point that accepts a caller-supplied image. Until those are known, the correct behavior is to report incompatibility rather than create a fake import option.

## Android OTA payload metadata

A second read-only utility, `tools/inspect_ota_payload.py`, parses the standard `CrAU` payload header and the protobuf manifest in a standalone Android `payload.bin`. It reports partition names, declared target sizes, and operation-type counts, including legacy and newer manifest field layouts.

Run it with:

    python3 tools/inspect_ota_payload.py /path/to/payload.bin
    python3 tools/inspect_ota_payload.py /path/to/payload.bin --json

The parser is intentionally metadata-only. It does not apply delta operations or reconstruct images, and it cannot validate the VPhoneOS guest boot contract. A partition manifest helps identify what a ROM package contains, but it does not turn a physical-device OTA into a virtual-machine guest image.
