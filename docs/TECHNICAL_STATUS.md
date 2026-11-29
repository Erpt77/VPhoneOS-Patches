# Technical status

## Baseline supplied for this project

- Application package: `com.yoyo.snake.rush`.
- Application version: `5.2.6` (version code 6956).
- Backup format: split APK set (.apks).
- Base package file: `base.apk`, containing nine DEX files.
- Valid ABI split: `split_config.arm64_v8a.apk`, containing 33 arm64-v8a native libraries.
- The base APK contains no native libraries; inspect it together with its ABI split.

## What the inventory does and does not establish

The valid supplied split set contains only the host-side arm64-v8a native split. This does not prove that virtual guest Android systems can run either ARM32 or ARM64 applications.

A separate uploaded APK advertises ARM32 and ARM64 native-library paths, including translator/user-kernel library names, but its ZIP entries cannot be reliably read in this environment. Those paths are unverified leads, not confirmed binaries.

## Initial DEX reconnaissance

The readable base APK's DEX string pools include app-side classes and symbols for:

- ROM management: `RomManager`, `RomVersionReqManager`, `RomDownloadService`, and `SettingRomActivity`.
- Instance/engine management: `VPhoneManager`, `VPhoneInstance`, and their callbacks/binders.
- Advertising and access UI: `ADHelper`, `TTADHelper`, `GDTAdHelper`, `IAdCallback`, and `popVipRequiredDialog`.
- ROM/engine error symbols including download, extraction, kernel-load, and ARM64-not-supported messages.

String-pool hits do not reveal complete method bodies or prove what a particular code path does. No patch fingerprint should be written until those methods are decompiled and analyzed.

## Required reverse-engineering work

1. Record signing-certificate digest and hashes for every installed split.
2. Fully decompile all nine DEX files and map guest image discovery, download, import, install, boot, and ABI selection.
3. Determine whether guest images are downloaded separately and identify their manifests and integrity checks.
4. Trace guest kernel/userspace ABI configuration for every offered OS version.
5. Locate ad-related UI entry points and distinguish ordinary promotional placements from rewarded-ad gates and subscription entitlements.
6. Build a version-specific Morphe patch only after stable fingerprints and safe hook points are verified.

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

The repository now contains initial Morphe Gradle configuration on the `dev` branch. No DEX/native method has been modified. No .mpp has been generated. No guest OS or ROM has been boot-tested.
