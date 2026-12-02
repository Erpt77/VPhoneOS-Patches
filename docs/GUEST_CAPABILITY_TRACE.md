# Guest capability and ROM-selection trace (VPhoneOS 5.2.6)

This note records a static DEX call-graph investigation of the supplied split APK set. It is not runtime validation and does not establish that any guest image boots.

## 1. Host engine capability wrappers

`MyApp.is32BitSupported()`, `MyApp.is64Bit()`, and `MyApp.is64BitSupported()` are Java-side wrappers around native methods on `VPhoneGaGaLibHelper`. Each wrapper caches the result in a corresponding static `Boolean` field:

- `sAppIs32BitSupported`
- `sAppIs64Bit`
- `sAppIs64BitSupported`

The native helper methods have no DEX code body. Their behavior cannot be inferred from the wrapper alone. In particular, `is64Bit()` is a host/engine capability query used by app code; it is not proof that a particular guest ROM is 64-bit.

## 2. Per-ROM architecture and asset selection

`VPhoneConfig.checkIs64bit()` calls native `RomManager.checkIs64bit(String)` using the configured ROM name. The result is used to determine the config's `Is64bit` property. If the native result does not provide a definitive answer, the Java method falls back to `MyApp.is64Bit()`. `VPhoneConfig.loadConfigs()` reads or initializes the persisted `Is64bit` setting.

The new-instance ROM selection callback (`SettingRomActivity$21.onNoDoubleClick`) calls:

- `MyApp.is64Bit()`
- `MyApp.isRomAssetExists(romId, is64Bit)`
- `MyApp.getDownloadRomURL(romId, is64Bit)`

The URL method formats a request to:

`https://user.vphoneos.com/get_android.php?rom=%d_%s`

where the architecture suffix is `64` or `32`. This is a server-backed ROM asset catalogue, not a local mechanism that creates new guest images.

### Hard-coded ROM IDs in the 5.2.6 DEX

The `MyApp.isRomAssetExists(int, boolean)` switch contains these ROM identifiers:

`442, 712, 1000, 1200, 1400, 1500, 10015, 10016`

For each known identifier, it tests a bit in `sAssetRomVersionMask` to decide whether the corresponding asset/architecture is available. The bitmask is populated by `MyApp.initAssetRomVersionMask()`, which calls native `RomManager.getAssetRomVersion(Context)`.

Consequences:

- The list of ROM identifiers is embedded in this APK build. Asset-pack IDs are also constructed from the ROM identifier and architecture suffix.
- Actual availability is also supplied by the native engine's asset-version mask.
- The URL endpoint supplies a download/update URL, while `RomDownloadService.getAssetPackName()` builds Google Play asset-pack IDs `androidfs_<romId>_32` or `androidfs_<romId>_64`. The service calls `AssetPackManager.getPackLocation()` and `fetch()` to obtain the selected pack.
- Adding Android 16 or 17 to a display list alone would not create a valid image, add a bit to the engine mask, or make the server host a compatible image.
- The numeric identifiers have not been mapped to Android release names in this analysis; do not assume they are Android API levels.

## 3. Guest start and minimum-app-version gate

Both `HomePageSingleInstanceHolder.doStartInstance()` and `HomePageMultiInstanceHolder.doStartInstance(HomePageInstanceData)` call `RomVersionReqManager.isStartAllowed(instanceId)` before continuing with guest startup.

The manager:
1. Loads a list of `RomVersionReqBean` entries from runtime configuration.
2. Selects a required app version for the ROM version range containing the instance's ROM version.
3. Compares that requirement with `MyApp.getVersionCode()`.
4. Logs `isStartAllowed: blocked, rom=..., required=..., current=...` when the current app version is too old.

This is a compatibility/minimum-host-app-version policy supplied through runtime configuration. It is distinct from the engine's 32/64-bit capability checks and should not be bypassed.

The two home-page holders also contain login, VIP, multi-instance, and instance-state checks. Those are separate access/product rules and are not patch targets.

## 4. Backup import is not general custom-ROM import

`HomePageNewInstanceHolder.createInstanceFromBackupAsync(UriFile)` validates a VPhoneOS backup using native `RomManager.checkBackupFile(String)` and `RomManager.checkBackupFileIs64bit(...)`, then extracts the saved config and restores an instance.

That flow is for VPhoneOS backup files. It is not evidence that the app can import arbitrary LineageOS ZIPs, physical-device ROM packages, system images, or boot images.

The generic `VPhoneInstance.importFile/importFiles/importApk` methods are IPC calls into the guest instance for importing files/apps into an already-created virtual phone. They are not a host-side guest-ROM installer.

## 5. Engine boundary

The following operations are native and have no DEX method body:

- `RomManager.checkIs64bit`
- `RomManager.checkBackupFileIs64bit`
- `RomManager.getAssetRomVersion` (called by `initAssetRomVersionMask`)
- `VPhoneGaGaLibHelper.is32BitSupported`
- `VPhoneGaGaLibHelper.is64Bit`
- `VPhoneGaGaLibHelper.is64BitSupported`

The DEX layer can display/select among assets and configurations exposed by the engine/server. It cannot manufacture missing guest images or implement unsupported virtualization/kernel features.

## 6. Practical patch implications

| Goal | Finding | Patch feasibility |
|---|---|---|
| Confirm host engine has 32/64-bit paths | Native capability wrappers exist | Already evidenced statically; runtime tests still needed |
| Enable 32/64-bit for each guest OS | Depends on ROM asset + engine metadata and native checks | Not safely achievable by changing a UI toggle |
| Add Android 16/17 | Needs server asset, native mask support, and compatible guest engine/image | Not a DEX-only patch |
| Import LineageOS 22.2 | Existing backup restore is a different format/flow | No supported generic ROM importer found |
| Remove non-essential promos | Separate UI analysis needed | Potential app-layer patch, after separating required ads/access checks |

## 7. Next investigation

1. Inspect the native implementation of `getAssetRomVersion`, `checkIs64bit`, and the capability JNI methods in the valid native libraries.
2. Identify the server/runtime-config schema for ROM IDs and supported architecture bits without modifying or bypassing access controls.
3. Map the exact native guest image contract and boot requirements before evaluating custom ROM support.
4. Only then create an app-layer patch for non-gating UI improvements or supported catalogue presentation.
