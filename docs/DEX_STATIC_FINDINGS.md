# VPhoneOS 5.2.6 APK static findings

## Supplied artifact fingerprints

| Artifact | SHA-256 | Size |
|---|---|---:|
| `VPhoneOS_com,yoyo,snake,rush_5,2,6.apks` | `d1a3595663bbb4ecc48a279c2975076990de90d8b23787a79ff4321b28018d75` | 194,687,403 bytes |
| `base.apk` (inside the .apks set) | `a0b2cf5e7014bc487e932a13c71613fbac07a484f89480b95dca1d88af2d81e3` | 151,792,110 bytes |
| `split_config.arm64_v8a.apk` (inside the .apks set) | `e2858ebe33ddf97fcee1fa7c512498791972f57a90c80ce7ac767b4c59e4c014` | 42,887,837 bytes |
| Separate `com.vphoneos.titan_arm64_5.2.6.apk` upload | `a1161a08f0b1f583fa96e2930829594f74441707a97454332cda709e79100548` | 63,021,440 bytes |

The .apks container is readable and contains the base APK and an arm64 ABI split. The base APK is readable as a ZIP and contains nine DEX files. The separate 63 MB APK has ZIP central-directory/local-header read errors in this environment; its advertised entries are not treated as verified payloads.

## Manifest facts

The base APK manifest reports:

- Package: `com.yoyo.snake.rush`
- Version name: `5.2.6`
- Version code: `0x1b2c` (6956 decimal)
- Required split type: `base__abi`

## Verified native library facts

The valid `split_config.arm64_v8a.apk` contains 33 native libraries, all under `lib/arm64-v8a/`. The base APK itself contains no native libraries.

The separate APK's ZIP directory advertises both `arm64-v8a` and `armeabi-v7a` paths and names including `libtranslator_x32.so`, `libtranslator_x64.so`, `libuserkernel32.so`, and `libuserkernel64.so`, but because its payload entries cannot be reliably read, those paths are **unverified leads only** and are not evidence used for compatibility claims.

Even a valid host-side arm64 split does not prove that virtual guest Android systems can run both 32-bit and 64-bit applications. Guest image ABI support, engine translation paths, and per-OS behavior remain to be tested.

## Confirmed app-side class and symbol names

DEX string-pool inspection of the nine DEX files found VPhoneOS app classes including:

- `com.vphonegaga.titan.module.RomManager`
- `com.vphonegaga.titan.module.RomVersionReqManager`
- `com.vphonegaga.titan.RomDownloadService`
- `com.vphonegaga.titan.VPhoneManager`
- `com.vphonegaga.titan.VPhoneInstance`
- `com.vphonegaga.titan.setting.SettingRomActivity`
- `com.vphonegaga.titan.ads.ADHelper`
- `com.vphonegaga.titan.ads.TTADHelper`
- `com.vphonegaga.titan.ads.GDTAdHelper`
- `com.vphonegaga.titan.IAdCallback`

Other observed strings include `popVipRequiredDialog`, `DO_REQUEST_VIP_FEATURES`, `ENGINE_ERROR_DOWNLOAD_ROM_FAIL`, `ENGINE_ERROR_EXTRACT_ROM_FAIL`, `ENGINE_ERROR_LOAD_KERNEL_FAIL`, `ENGINE_ERROR_NOT_SUPPORT_ARM64`, and ROM download/import callback names.

### Method names confirmed in DEX method tables

The DEX method-id tables also expose these method names:

- `RomManager`: `backupRom`, `backupRomInternal`, `checkBackupFile`, `checkBackupFileIs64bit`, `checkIs64bit`, `cloneRom`, `extractRom`, `nativeBackupRom`, `nativeCloneRom`, `upgradeToSharedPartition`.
- `RomVersionReqManager`: `applyAndPersist`, `applyFromNative`, `getRequiredVersionCode`, `getStoredVersion`, `isStartAllowed`, `update`.
- `RomDownloadHelper` / `RomDownloadService`: `checkRomUpdates`, `downloadRom`, `downloadRomChecked`, `getRomAssetPath`, `showConfirmationDialog`.
- `VPhoneManager`: `createInstance`, `startInstance`, `stopInstance`, `getInstanceConfig`, `importFile`, `importFiles`, `importApk`, `flushBootImage`.
- `SettingRomActivity`: `popSelectRomDialog`, `popMissingAndroidRomDialog`, `popRequireVIPDialog`, `createInstance`, `createSnapshotInstance`.

Method signatures recovered from the DEX method-id tables include:

- `RomManager.checkIs64bit(String): int`
- `RomManager.checkBackupFileIs64bit(String, String, int): int`
- `RomManager.checkBackupFile(String): int`
- `RomManager.cloneRom(int, long, boolean, CloneRomCallback): void`
- `RomManager.extractRom(ExtractRomCallback): void`
- `RomVersionReqManager.isStartAllowed(int): boolean`

Class-data inspection shows `checkIs64bit`, `checkBackupFileIs64bit`, `checkBackupFile`, and the `nativeBackupRom`, `nativeCleanupFileSystem`, and `nativeCloneRom` entry points are declared native (no DEX code body). This is an important boundary: the core backup/clone/ABI-checking work crosses into native code, so a Kotlin/DEX-only Morphe patch cannot add missing engine functionality. It may be possible to adjust app-side selection or validation logic, but only after callers and the native contract are understood.

These method names make the ROM-management and guest-instance paths concrete reverse-engineering targets. They do not establish the methods' full behavior or safe modification points.

These are reconnaissance leads, not verified patch fingerprints. The DEX files have not yet been fully decompiled into method bodies, and overload signatures, register layouts, and control flow still need inspection. A real patch requires exact method fingerprints and tests against the target APK. No rewarded-ad, VIP, or paid entitlement gates are to be bypassed.

## Current conclusion

- The supplied split backup identifies a concrete VPhoneOS 5.2.6 target.
- The validated split set is host-ARM64 only; the separate APK's advertised ARM32 paths are not validated.
- Android 16/17 guest support, guest ARM32/ARM64 support, custom-ROM boot support, and LineageOS 22.2 compatibility are unproven.
- No bytecode modifications have been made.
