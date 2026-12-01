# Technical status

## Baseline supplied for this project

- Application package: `com.yoyo.snake.rush`.
- Application version: `5.2.6` (version code 6956).
- Backup format: split APK set (.apks).
- Base package file: `base.apk`, containing nine DEX files.
- Valid ABI split: `split_config.arm64_v8a.apk`, containing 33 arm64-v8a native libraries.
- The base APK contains no native libraries; inspect it together with its ABI split.

## Official guest OS support (current vendor guide)

The vendor's guide reviewed on 2026-11-29 lists Android 15, 12, 10, and 7:
- Android 15, 12, and 10: 64-bit or Mixed app architecture.
- Android 7: 32-bit, Mixed, or 64-bit app architecture.
- Mixed is the vendor's option for compatible 32-bit and 64-bit apps.
- Premium is required for Android 15/12/10 and Android 7 64-bit-only, according to the guide.

Android 16 and Android 17 are not listed as guest-system choices in that guide. This is vendor documentation, not an independent runtime test. See [OFFICIAL_GUEST_SUPPORT_MATRIX.md](OFFICIAL_GUEST_SUPPORT_MATRIX.md).

## What the APK inventory does and does not establish

The valid supplied split set is the host-side arm64-v8a split, but its 33 native libraries include both ELF32/ARM and ELF64/AArch64 binaries. In particular, `libuserkernel.so` is ELF32/ARM and `libuserkernel64.so` is ELF64/AArch64. The split also contains separate 32-bit/64-bit loader, translator, and emulation library names.

The native `libVPhoneGaGaLib.so` exports JNI methods named `VPhoneGaGaLibHelper.is32BitSupported`, `is64Bit`, and `is64BitSupported`, as well as `RomManager.checkIs64bit` and `checkBackupFileIs64bit`. The arm64 native library's `is64Bit()` JNI method returns true because this build is 64-bit. Its `is32BitSupported()` and `is64BitSupported()` methods check for `/system/lib/libc.so` and `/system/lib64/libc.so` on the **host Android environment**. These are not per-guest capability checks.

Separately, native `RomManager.checkIs64bit` inspects the selected ROM and returns 0 for recognized 32-bit, 1 for recognized 64-bit, or -1 when unknown. The app's ROM asset catalogue is assembled from `androidfs_..._32.7z` / `_64.7z` assets and a native-provided availability mask. See `docs/GUEST_CAPABILITY_TRACE.md` and `docs/NATIVE_ENGINE_FINDINGS.md`.

The packaged user-kernel components show that both ELF32/ARM and ELF64/AArch64 code are present, but guest support still must be validated for each image/version/device combination.

## Guest image registration and extraction

The DEX call-graph investigation traced the high-level bundled-image flow through asset-pack resolution, `RomManager.extractRom(ExtractRomCallback)`, native `registerInfo(...)`, extraction work, and completion notification. This is documented in [Guest image registration](GUEST_IMAGE_REGISTRATION.md).

The native function bodies and exact archive contract are not currently re-verified. The earlier analysis recorded candidate symbol addresses for `registerInfo` and `notifyExtractRom`, but those addresses are build-specific navigation hints, not stable patch offsets. The reattached split APK set has now been re-opened and inspected; the separate `com.vphoneos.titan_arm64_5.2.6.apk` file is not a readable APK/ZIP in this session. No responsible claim can yet be made about archive headers, partition names, boot images, or native argument semantics. Those details remain blockers for a custom-ROM importer.

## Initial DEX reconnaissance

The readable base APK's DEX files have now been inspected at class-data and instruction level for the soft-promotion subsystem. `AdsModule.startWork()V` starts the `VPhoneInstance.requestAdsData(IAdsDataCallback)` feed and schedules the async task that calls `AdsModule.update()V`. A version-pinned Morphe patch source now short-circuits this feed. It is intended to remove soft promotions only; runtime behavior and the absence of collateral UI effects still require testing. See [the re-analysis report](REANALYSIS_2026-11-30.md).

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

A future importer should inspect archives safely, reject path traversal and oversized/malformed entries, detect API level/architecture/partition/boot requirements, preserve the original file, use app-private storage, and refuse installation unless the engine's actual image contract is met. It must never touch host-device boot/system partitions.

LineageOS 22.2 (Android 15) is an evaluation target only. A normal device-targeted LineageOS package is not automatically compatible with VPhoneOS's virtual hardware.

## Patch status

The repository contains initial Morphe Gradle configuration and static research on the `dev` branch. An initial DEX patch source has been committed on `dev` to short-circuit the soft-promotion feed in VPhoneOS 5.2.6 (package `com.yoyo.snake.rush`, version code 6956). The Morphe `buildAndroid` task completed successfully on the patch commit and produced `patches-0.1.0.mpp` (GitHub Actions run [#46566294388](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46566294388)). The bundle passed ZIP integrity checks and contains the compiled patch classes. It has not yet been applied to a VPhoneOS installation or runtime-tested. No native method, VIP entitlement, rewarded-ad requirement, guest OS, or ROM has been modified or tested.
