# Technical status

## Baseline supplied for this project

- Application package: `com.yoyo.snake.rush`.
- Application version: `5.2.6` (version code 6956).
- Backup format: split APK set (.apks).
- Base package file: `base.apk`, containing nine DEX files.
- Valid ABI split: `split_config.arm64_v8a.apk`, containing 33 arm64-v8a native libraries.
- The base APK contains no native libraries; inspect it together with its ABI split.
- Main VPhoneOS signer certificate SHA-256: `2ee11941991d1978cbfb27be9cb5d50fd88c37ca229219c5830f52ccb56a5ddd` (same certificate in the base and ARM64 split).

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

The native registration and extraction-notification functions have now been re-opened and disassembled from the supplied ARM64 split. `libVPhoneGaGaLib.so` SHA-256 is `04ae57b3f4cff463a90fc705a74eafcd5d9022b433e4d7dc67c4e405fb33f9ef`. `RomManager.extractRom(ExtractRomCallback)` calls `registerInfo` with the app's AssetManager, package/resource paths, app version, internal/external directories, native library directory, and the current VPhoneConfig fields (`mRomVersion`, `mIs64bit`, `mIs64bitOnly`, `mInstanceId`, `mSnapshotInstanceId`, `mBackupFilePath`). `notifyExtractRom` receives a success flag and callback, not a caller-supplied ROM path. This confirms the observed native path is app/asset-context registration for VPhoneOS-managed images, not a generic custom-ROM import API. The separate `com.vphoneos.titan_arm64_5.2.6.apk` file is not a readable APK/ZIP and is not used as evidence.

## Initial DEX reconnaissance

The readable base APK's DEX files have been inspected at class-data and instruction level for the soft-promotion subsystem. The patch now targets `AdsModule$AdsXmlData.getSoftAdsRuleInfoArrayOrDefault()SparseArray`, not the broader loader. It also edits the two bundled promotion XML assets with Morphe's raw `resourceFile` API: it removes VIA rule 9 and app-market rule 11, and removes ID 14 only when its title is `VIP` or `会员`; the alternate-channel `我的` profile shortcut is retained. The separate application-promotion list's `mark.via` entry is removed too. XML parsing rejects DTDs/external entities and fails closed if expected promo rules are absent. It leaves Settings, Import&Export, Camera, Play Store, Help, rewarded-ad callbacks, and entitlement logic untouched. It also short-circuits only `ADHelper.showLauncherAd`, `showSplashAd`, and `showStartAd`, which are display-only methods called without waiting for ad-close callbacks; `StartActivity$15.onADLoadResult` posts the next start event after `showStartAd` returns. The separate `HomePageActivity` / `TTADHelper` / `IAdCallback` full-screen ad callback path is not patched. The static verifier checks all four fingerprints and their expected call references. Device behavior remains untested. See [the re-analysis report](REANALYSIS_2026-11-30.md).

String-pool hits do not reveal complete method bodies or prove what a particular code path does. The soft-promotion fingerprint is now based on the inspected method body and has a static uniqueness/register-layout check. Other patch targets still require full analysis before fingerprints are written.

## Remaining reverse-engineering work

- [x] Re-open the supplied APK/split and record package/version, split hashes, and main signing-certificate digest.
- [x] Disassemble the native `registerInfo` and `notifyExtractRom` JNI boundaries from the exact library hash.
- [x] Inspect the soft-promotion rule-selection method and distinguish its promotional entries from retained shortcuts and entitlement logic.
- [x] Build a version-specific Morphe patch and static fingerprint/rule verifier.
- [ ] Finish DEX control-flow analysis for ROM selection, clone, instance startup, backup restore, and guest-side import.
- [ ] Identify the guest-image manifest, asset-pack delivery, integrity checks, and full native archive/boot contract.
- [ ] Verify Android 15 Mixed mode and ARM32/ARM64 app execution in an actual guest on a test device.
- [ ] Apply the MPP to a disposable installation and test launch, guest boot, promo visibility, and rollback.

## Custom ROM import requirements

A future importer should inspect archives safely, reject path traversal and oversized/malformed entries, detect API level/architecture/partition/boot requirements, preserve the original file, use app-private storage, and refuse installation unless the engine's actual image contract is met. It must never touch host-device boot/system partitions.

LineageOS 22.2 (Android 15) is an evaluation target only. A normal device-targeted LineageOS package is not automatically compatible with VPhoneOS's virtual hardware.

## Patch status

The repository contains the Morphe patch, upstream Gradle wrapper, static APK fingerprint/rule verifier, patch-source safety checks, and read-only ROM archive inspector on `dev`. The expanded source, Python unit tests, and Morphe build passed in [run #46791413553](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46791413553). The generated development MPP SHA-256 is `118e1f1383f0d7996be413b67c831e6cde9ec29d9d825e383952d925e75c66de`. The new ROM inspector only reads archive metadata and image signatures; it does not extract or install images. No native method, VIP entitlement, rewarded-ad requirement, guest OS, or ROM has been modified. The bundle still requires on-device installation and behavior testing. A draft [PR #1](https://github.com/Erpt77/VPhoneOS-Patches/pull/1) proposes the `dev` branch for `main`.
