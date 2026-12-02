# VPhoneOS 5.2.6 re-analysis — 2026-11-30

This report records the second inspection of the user-supplied artifacts after they were reattached to the active work session. It supersedes the earlier note that the split APK bytes could not be reopened.

## Artifacts actually inspected

| Artifact | Size | SHA-256 | Result |
|---|---:|---|---|
| `VPhoneOS_com,yoyo,snake,rush_5,2,6.apks` | 194,687,403 bytes | `2fc9623dd96501151bb165345869e9e06e8bd8cbc3fe711b901f71693d41d26b` | Valid ZIP/APKS container |
| Embedded `base.apk` | 151,792,110 bytes | `a0b2cf5e7014bc487e932a13c71613fbac07a484f89480b95dca1d88af2d81e3` | Valid APK ZIP; nine DEX files |
| Embedded `split_config.arm64_v8a.apk` | 42,887,837 bytes | `e2858ebe33ddf97fcee1fa7c512498791972f57a90c80ce7ac767b4c59e4c014` | Valid APK ZIP; 33 native libraries |
| Separate `com.vphoneos.titan_arm64_5.2.6.apk` | 63,021,440 bytes | `a1161a08f0b1f583fa96e2930829594f74441707a97454332cda709e79100548` | Not a readable APK/ZIP in this session |

The APKS metadata reports package `com.yoyo.snake.rush`, version name `5.2.6`, version code `6956`, min SDK `32`, target SDK `36`, and an ARM64 split. The standalone `com.vphoneos.titan_arm64_5.2.6.apk` begins with high-entropy bytes rather than an APK/ZIP header; ZIP validation reports an invalid archive with overlapping components. Its contents are therefore not used as evidence. The complete split set is sufficient for the app-side DEX and ARM64-native reconnaissance below.

## Native architecture inventory

The 33 libraries in `split_config.arm64_v8a.apk` were read and their ELF headers checked. Most are ELF64/AArch64. The following are ELF32/ARM:

- `libloader.so`
- `libloader32.so`
- `libuserkernel.so`
- `libuserkernel32.so`

The split also contains ELF64/AArch64 libraries named `libuserkernel32emu.so`, `libuserkernel32emu_x86.so`, `libuserkernel64.so`, `libuserkernel64emu_x64.so`, `libuserkernelemu.so`, and translator variants for x32/x64. This confirms that both ARM32 and ARM64 engine components are packaged in the ARM64 host split, but does not prove that every downloadable guest image boots or runs every app ABI. Per-guest image metadata and runtime tests remain necessary.

The exported JNI table in `libVPhoneGaGaLib.so` includes native entry points for:

- `VPhoneGaGaLibHelper.is32BitSupported`
- `VPhoneGaGaLibHelper.is64Bit`
- `VPhoneGaGaLibHelper.is64BitSupported`
- `RomManager.checkIs64bit`
- `RomManager.checkBackupFileIs64bit`
- `RomManager.checkBackupFile`
- `RomManager.registerInfo`
- `RomManager.notifyExtractRom`
- `RomManager.nativeBackupRom`
- `RomManager.nativeCloneRom`
- `RomManager.nativeCleanupFileSystem`

These are native boundaries, not safe DEX-only feature additions. No native code has been modified.

## Ad and promotion subsystem findings

The base APK contains `assets/ads/ads.xml` (49,494 bytes) and `assets/show_ads_application_list.xml` (228 bytes).

The bundled ad XML includes non-rewarded promotional entries for the membership/VIP page, VIA browser, quick help, settings, import/export, app market, and Play Store. The separate show-ads application list contains a rule for package `mark.via`. These are candidate presentation/promotion surfaces; the presence of a VIP tile is not permission to bypass VIP entitlements or purchase checks.

DEX class-data inspection located `com.vphonegaga.titan.module.ads.AdsModule` in `classes4.dex`. Relevant methods and verified descriptors include:

| Method | Descriptor | Observation |
|---|---|---|
| `startWork` | `()V` | Calls `VPhoneInstance.getInstance().requestAdsData(IAdsDataCallback)` and schedules an async task |
| `update` | `()V` | Checks network availability and starts a download of the remote `ads.xml` configuration |
| `dealWithNewAdsXml` | `()V` | Parses downloaded ad XML, compares versions/hashes, and downloads soft-ad images |
| `notifyAdsDataLoaded` | `(Ljava/lang/String;Landroid/util/SparseArray;)V` | Iterates registered `IAdsDataCallback` listeners and calls `onAdsDataReady(String)` |
| `onAdsDataLoaded` | `(Landroid/util/SparseArray;)V` | Declared native at the DEX boundary |
| `registerListener` | `(LIAdsDataCallback;)V` | Registers callback listeners |

The `startWork` and `update` method bodies were inspected at the DEX instruction level. A cross-DEX call-site scan found `startWork` invoked by `StartActivity.onStartActivityEvent` and `VPhoneInstance.start`; `update` is invoked by `AdsModule$3.run`, which is scheduled by `startWork`. This supports a narrow candidate hook at `startWork`, but callback consumers and on-device side effects still need testing. The patch source now returns immediately from this method. It does not modify rewarded-ad helpers, VIP checks, purchase state, or guest-start/download entitlements. It does not fake ad-completion callbacks.

## Android version profile versus guest OS support

`assets/vpgg_phone_model_data.xml` includes device profiles whose spoofed build fingerprints mention Android 16. These are virtual device/model profiles, not proof that an Android 16 guest OS image is available. The inspected base APK does not contain guest filesystem archives such as `androidfs_*_32.7z` or `androidfs_*_64.7z`; it only contains `assets/locales.7z` among the small packaged archives. Guest OS payloads appear to be delivered separately through the app's asset-pack/download mechanisms.

Therefore, the Android 16 profile entries must not be interpreted as Android 16 guest-image support. Android 16/17 guest support still requires a real image, recognized version metadata, compatible native engine/kernel behavior, and successful boot/app tests.

## Custom-ROM import

The inspected app-side/native method inventory still shows backup/clone/extract paths, but no verified generic external-ROM importer. The backup-checking and registration paths cross native JNI boundaries. A standard LineageOS device ZIP or OTA package cannot be assumed to match VPhoneOS's virtual hardware, filesystem format, partition layout, kernel, or boot contract. Do not implement a generic import by renaming files or bypassing image validation. LineageOS 22.2 remains a compatibility investigation target, not a supported import format.

## Additional launch-ad call-flow analysis

The base DEX also contains a separate ad-SDK wrapper, `ADHelper`. Three methods are display-only entry points:

- `showLauncherAd(Activity)` calls the MobileAds interstitial, AppLovin native, GDT interstitial, and device-specific TT full-screen display methods.
- `showSplashAd(Activity, ViewGroup)` invokes the corresponding splash/interstitial/native display methods.
- `showStartAd(Activity, ViewGroup)` invokes MobileAds, AppLovin, GDT, and TT splash display methods.

The first two are called from `MyNativeActivity.onMyNativeActivityEvent` without an ad-close callback. `StartActivity$15.onADLoadResult` calls `showStartAd` and then posts the next `StartActivityEvent`; it does not wait for an ad-close callback before continuing. The patch therefore short-circuits only these three presentation methods. It does not change the ad SDK initialization/preload methods or the separate `HomePageActivity.onHomePageEvent` → `TTADHelper.showFullScreenVideoAD` / `IAdCallback` path, which is left untouched.

## Next safe implementation work

1. Test the new Morphe fingerprint against the full nine-DEX APK and verify it matches exactly one method.
2. Build the `.mpp` in CI, then apply it to a disposable copy of the original APKS bundle.
3. Test app launch, home UI, guest creation/start/stop, and confirm that rewarded-ad and VIP flows are unchanged.
4. If the UI remains stable, expand promo removal only to separately fingerprinted non-essential placements.
5. Keep Android 16/17 guest-image support and generic custom-ROM import blocked until image and native engine contracts are independently verified.

No VPhoneOS APK, guest ROM image, VIP entitlement, or rewarded-ad gate has been modified or bypassed by this analysis.
