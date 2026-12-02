# Native engine findings (VPhoneOS 5.2.6)

This note is based on ELF symbol inspection and AArch64 disassembly of `libVPhoneGaGaLib.so` extracted from the valid `split_config.arm64_v8a.apk`. It is static analysis only; no device runtime test has been performed.

## Host ABI capability probes

The exported JNI functions in the arm64 library behave as follows:

| JNI method | Native behavior | Meaning |
|---|---|---|
| `VPhoneGaGaLibHelper.is64Bit()` | Returns constant `true` | This native library is built for a 64-bit process |
| `VPhoneGaGaLibHelper.is32BitSupported()` | Calls `access("/system/lib/libc.so", F_OK)` and returns whether the file exists | Checks for 32-bit system libc on the host Android environment |
| `VPhoneGaGaLibHelper.is64BitSupported()` | Calls `access("/system/lib64/libc.so", F_OK)` and returns whether the file exists | Checks for 64-bit system libc on the host Android environment |

These probes describe the host Android environment and this 64-bit app build. They are not per-guest-OS capability checks and must not be used as proof that an Android 15/16/17 guest can execute both ABIs.

The APK split also contains both ELF32/ARM and ELF64/AArch64 user-kernel components. This shows that both kinds of engine components are packaged, but the host-path probes and library presence do not prove that all guest images use or support them.

## Native ROM ABI inspection

The exported JNI functions `RomManager.checkIs64bit(String)` and `RomManager.checkBackupFileIs64bit(...)` call a shared native ROM/backup metadata parser.

The parser result is normalized by the JNI wrapper:

- `0`: recognized 32-bit ROM/backup.
- `1`: recognized 64-bit ROM/backup.
- `-1`: unknown or unrecognized architecture.

This is the native guest/backup architecture inspection path. It is distinct from `VPhoneGaGaLibHelper.is64Bit()`, which simply returns true in the arm64 build, and from the host filesystem probes above.

## ROM asset catalogue

The Java method `RomManager.getAssetRomVersion(Context)` enumerates the app's root assets and recognizes names following the `androidfs_...` archive naming convention, including architecture suffixes `_32.7z` and `_64.7z`. It parses the version identifier from the asset filename and constructs an architecture/version bitmask.

At app startup, `MyApp.onCreate()` calls `initAssetRomVersionMask()`, which obtains this mask from `RomManager.getAssetRomVersion()` and stores it in `sAssetRomVersionMask`.

`MyApp.isRomAssetExists(romId, is64Bit)` contains a switch over the eight identifiers:

`442, 712, 1000, 1200, 1400, 1500, 10015, 10016`

It checks the corresponding bit(s) in `sAssetRomVersionMask`. `MyApp.getDownloadRomURL(romId, is64Bit)` formats the server URL:

`https://user.vphoneos.com/get_android.php?rom=%d_%s`

with an architecture suffix of `32` or `64`.

The valid supplied base APK and ABI split do not contain any `androidfs_*.7z` guest image assets (the base APK contains `assets/locales.7z` only). The app also contains a ROM download service using the Google Play Asset Pack API. `RomDownloadService.getAssetPackName()` constructs pack IDs in the form `androidfs_<romId>_32` or `androidfs_<romId>_64`; `downloadRomChecked()` registers a listener and calls `AssetPackManager.fetch()`, while `getRomAssetPath()` resolves the installed pack location. This is direct evidence that the normal Android guest image path is asset-pack based. The complete remote asset-pack catalogue was not available for inspection.

### Consequence for Android 16/17

A working new guest release would require all of the following:

1. A compatible guest image archive for the new release and the required architecture(s).
2. Delivery through the asset-pack/server catalogue.
3. A version identifier recognized by the app's availability mapping and asset bitmask logic.
4. Native engine support for that image's kernel, partition, boot, and ABI contract.
5. Successful install, boot, and application execution tests.

Changing a UI label or adding an item to the DEX switch cannot provide the missing image or native engine support.

## Custom ROM boundary

The backup importer validates VPhoneOS backup archives using native parser methods. The generic `VPhoneInstance.importFile/importFiles/importApk` methods are IPC operations into an existing guest. Neither path is a general-purpose host-side Android ROM installer.

The JNI symbol table exposes `RomManager.registerInfo`, `extractRom`, and other engine methods that participate in unpacking/registering the bundled guest image. The exact native image contract still requires further analysis.

## Recommended next step

The remaining high-value work is to document the guest archive format and native registration/extraction contract, then compare those requirements with a real LineageOS 22.2 build. Until that contract is known, no custom ROM importer or Android 16/17 support patch should be written.
