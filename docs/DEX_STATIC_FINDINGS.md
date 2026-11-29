# VPhoneOS 5.2.6 APK static findings

## Supplied artifact fingerprints

| Artifact | SHA-256 | Size |
|---|---|---:|
| `vphoneos_apks/base.apk` | `a0b2cf5e7014bc487e932a13c71613fbac07a484f89480b95dca1d88af2d81e3` | 151,792,110 bytes |
| `com.vphoneos.titan_arm64_5.2.6.apk` | `a1161a08f0b1f583fa96e2930829594f74441707a97454332cda709e79100548` | 63,021,440 bytes |
| `VPhoneOS_com,yoyo,snake,rush_5,2,6.apks` | `d1a3595663bbb4ecc48a279c2975076990de90d8b23787a79ff4321b28018d75` | 194,687,403 bytes |

The valid split backup contains five ZIP entries, including a base APK and ABI split. The 151 MB base APK was readable as a ZIP and contains nine DEX files. The 63 MB standalone APK has ZIP central-directory/read errors in this environment and is not used as the patch target.

## Manifest facts

The base APK manifest reports:

- Package: `com.yoyo.snake.rush`
- Version name: `5.2.6`
- Version code: `0x1b2c` (6956 decimal)
- Required split type: `base__abi`

## Native library facts

The standalone 5.2.6 APK archive lists both `lib/arm64-v8a/` and `lib/armeabi-v7a/` native-library directories. The arm64 directory includes:

- `libloader32.so` and `libloader64.so`
- `libtranslator_x32.so`, `libtranslator_x32_fex.so`
- `libtranslator_x64.so`, `libtranslator_x64_fex.so`
- `libuserkernel32.so`, `libuserkernel32emu.so`, `libuserkernel32emu_x86.so`
- `libuserkernel64.so`, `libuserkernel64emu_x64.so`

This is evidence that the **host app package** ships components named for multiple execution paths. It does not establish that every Android guest image/version supports both ARM32 and ARM64, or that Android 16/17 images can boot.

The split backup's `base.apk` contains no `lib/` entries itself; the ABI split must be inspected together with the base APK when fingerprinting the installed package.

## Confirmed app-side class and symbol names

DEX string-pool inspection found VPhoneOS app classes including:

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

Other observed strings include `popVipRequiredDialog`, `DO_REQUEST_VIP_FEATURES`, `ENGINE_ERROR_DOWNLOAD_ROM_FAIL`, `ENGINE_ERROR_EXTRACT_ROM_FAIL`, and `ENGINE_ERROR_LOAD_KERNEL_FAIL`.

These are reconnaissance leads, not yet verified patch fingerprints. A real patch still requires full DEX decompilation, method bodies/register analysis, and exact fingerprint tests against the target APK. No rewarded-ad, VIP, or paid entitlement gates are to be bypassed.

## Current conclusion

- The supplied artifacts identify a concrete VPhoneOS 5.2.6 target and app-side ROM-management entry points.
- Both ARM32 and ARM64-related native components appear in the app package, but guest OS support remains unproven.
- No Android 16/17 guest support, custom-ROM boot support, or LineageOS 22.2 compatibility can be claimed from these static strings alone.
- Do not write bytecode modifications until the exact target methods and their semantics are verified.
