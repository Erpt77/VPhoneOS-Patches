# Technical status

## Baseline supplied for this project

- Application package: `com.yoyo.snake.rush`.
- Application version: `5.2.6` (version code 6956).
- Backup format: split APK set (.apks).
- Base package file: `base.apk`, containing nine DEX files.
- Valid ABI split: `split_config.arm64_v8a.apk`, containing 33 arm64-v8a native libraries.
- The base APK contains no native libraries; inspect it together with its ABI split.

## What the inventory does and does not establish

The valid supplied split set is the host-side arm64-v8a split, but its 33 native libraries include both ELF32/ARM and ELF64/AArch64 binaries. In particular, `libuserkernel.so` is ELF32/ARM and `libuserkernel64.so` is ELF64/AArch64. The split also contains separate 32-bit/64-bit loader, translator, and emulation library names.

The native `libVPhoneGaGaLib.so` exports JNI methods named `VPhoneGaGaLibHelper.is32BitSupported`, `is64Bit`, and `is64BitSupported`, as well as `RomManager.checkIs64bit` and `checkBackupFileIs64bit`. The arm64 native library's `is64Bit()` JNI method returns true because this build is 64-bit. Its `is32BitSupported()` and `is64BitSupported()` methods check for `/system/lib/libc.so` and `/system/lib64/libc.so` on the **host Android environment**. These are not per-guest capability checks.

Separately, native `RomManager.checkIs64bit` inspects the selected ROM and returns 0 for recognized 32-bit, 1 for recognized 64-bit, or -1 when unknown. The app's ROM asset catalogue is assembled from `androidfs_..._32.7z` / `_64.7z` assets and a native-provided availability mask. See `docs/GUEST_CAPABILITY_TRACE.md` and `docs/NATIVE_ENGINE_FINDINGS.md`.

The packaged user-kernel components show that both ELF32/ARM and ELF64/AArch64 code are present, but guest support must still be validated for each image/version.

## Guest image registration and extraction

The DEX call-graph investigation traced the high-level bundled-image flow through asset-pack resolution, `RomManager.extractRom(ExtractRomCallback)`, native `registerInfo(...)`, extraction work, and completion notification. This is documented in [Guest image registration](GUEST_IMAGE_REGISTRATION.md).

The native function bodies and exact archive contract are not currently re-verified. The earlier analysis recorded candidate symbol addresses for `registerInfo` and `notifyExtractRom`, but those addresses are build-specific navigation hints, not stable patch offsets. The original APK/split files are not present in the current working container, so no responsible claim can be made here about archive headers, partition names, boot images, or native argument semantics. Those details remain blockers for a custom-ROM importer.

## Initial DEX reconnaissance

The readable base APK's DEX string pools include app-side classes and symbols for:

- ROM management: `RomManager`, `RomVersionReqManager`, `RomDownloadService`, and `SettingRomActivity`.
- Instance/engine management: `VPhoneManager`, `VPhoneInstance`, and their callbacks/binders.
- Advertising and access UI: `ADHelper`, `TTADHelper`, `GDTAdHelper`, `IAdCallback`, and `popVipRequiredDialog`.
- ROM/engine error symbols including download, extraction, kernel-load, and ARM64-not-supported messages.

String-pool hits do not reveal complete method bodies or prove what a particular code path does. No patch fingerprint should be written until those methods are decompiled and analyzed.

## Required reverse-engineering work

1. Re-open the exact supplied APK/split and record signing-certificate digest and hashes for every installed split.
2. Verify the native `registerInfo` and `notifyExtractRom` function bodies against the exact library hash.
3. Fully decompile all nine DEX files and map guest image discovery, download, import, install, boot, and ABI selection.
4. Determine whether guest images are downloaded separately and identify their manifests and integrity checks.
5. Trace guest kernel/userspace ABI configuration for every offered OS version.
6. Locate ad-related UI entry points and distinguish ordinary promotional placements from rewarded-ad gates and subscription entitlements.
7. Build a version-specific Morphe patch only after stable fingerprints and safe hook points are verified.

## Custom ROM import requirements

A future importer should:

- Use Android's document picker and accept only explicitly supported archive/image formats.
- Inspect archive contents without extracting untrusted paths (reject path traversal, symlinks, oversized entries, malformed metadata, and decompression bombs).
- Verify checksums when supplied and show the source and detected ROM build.
- Detect architecture, Android API level, partition scheme, boot image/kernel requirements, and required vendor components where possible.
- Keep imported files in app-private storage and preserve the original.
- Refuse installation unless the VPhoneOS engine's documented image contract is satisfied.
- Provide a rollback/backup path and never touch the host device's boot/system partitions.

LineageOS 22.2 (Android 15) is an evaluation target only. A normal device-targeted LineageOS package is not automatically compatible with VPhoneOS's virtual hardware.

## Patch status

The repository contains initial Morphe Gradle configuration and static research on the `dev` branch. No DEX/native method has been modified. No .mpp has been generated. No guest OS or ROM has been boot-tested.
