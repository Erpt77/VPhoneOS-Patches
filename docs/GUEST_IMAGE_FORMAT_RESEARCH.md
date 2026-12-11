# VPhoneOS guest-image and backup-format research

Date: 2026-12-06

## Evidence source

This analysis cross-checks the supplied VPhoneOS 5.2.6 APK findings with an independently decompiled public VPhoneOS client snapshot:

- Repository: https://github.com/msmt2018/LightSpeed-Virtual-Machine
- Snapshot: `b81063c5ad7c008df1a1cacf0751f1b244515c3a`
- Relevant decompiled files:
  - [RomManager.java](https://github.com/msmt2018/LightSpeed-Virtual-Machine/blob/b81063c5ad7c008df1a1cacf0751f1b244515c3a/classes(1)_java/com/vphonegaga/titan/module/RomManager.java)
  - [VPhoneConfig.java](https://github.com/msmt2018/LightSpeed-Virtual-Machine/blob/b81063c5ad7c008df1a1cacf0751f1b244515c3a/classes(1)_java/com/vphonegaga/titan/VPhoneConfig.java)
  - [VPhoneGaGaLibHelper.java](https://github.com/msmt2018/LightSpeed-Virtual-Machine/blob/b81063c5ad7c008df1a1cacf0751f1b244515c3a/classes(1)_java/com/vphonegaga/titan/VPhoneGaGaLibHelper.java)
  - [HomePageNewInstanceHolder.java](https://github.com/msmt2018/LightSpeed-Virtual-Machine/blob/b81063c5ad7c008df1a1cacf0751f1b244515c3a/classes(1)_java/com/vphonegaga/titan/homepage/HomePageNewInstanceHolder.java)

This is a decompiled application snapshot, not vendor source or a complete native-engine specification. Treat it as corroborating implementation evidence, not a license to redistribute proprietary ROM images or native libraries.

## Confirmed guest asset naming and lookup

The Java asset scanner enumerates the application's root assets and recognizes Android guest archives whose names match:

- `androidfs_<major>.<minor>.<patch>_32.7z`
- `androidfs_<major>.<minor>.<patch>_64.7z`

The scanner converts the three numeric components to a ROM version integer and sets a bitmask for versions explicitly known to that client build. In the inspected snapshot, explicit Android cases include 4.4, 7.1, 10, 12, and 14. A filename alone is not sufficient: the version must also be recognized by the scanner and accepted by the native engine.

The same scanner has separate asset families for iOS and Linux/Windows guests. This confirms that the engine has multiple guest families, but does not establish that arbitrary Linux, Android GSI, or device-specific ROM packages are interchangeable.

## Extraction is an asset-resolution protocol

`RomManager.extractRom()` first calls native `registerInfo(...)` with:

- ROM version and 32/64-bit mode flags;
- Android AssetManager;
- host app resource path, package name, version code, and version name;
- internal and external disk directories;
- native-library directory;
- instance ID and snapshot instance ID;
- optional backup-file path.

It then calls native `notifyExtractRom(false, callback)`. The callback contract is not a simple "pass a ROM file path" API. It exposes:

- `getRomAssetPath(int, boolean, long, long)`;
- `deleteRomAsset(int, boolean, long, long)`;
- `onRomNotExists(int, boolean, long, long)`.

The four arguments and callback semantics are consumed by native code. Their precise meanings and archive chunking rules cannot be recovered from the Java declarations alone. The extraction engine appears to request version/ABI-specific assets through this callback protocol.

## A separate, documented application-level backup format

The same client has a distinct backup/restore path:

- Backup output is a `.7z` file, with support for split `.7z.001` files.
- `nativeBackupRom(instanceId, romVersion, storagePath, outputDir, baseName, callback)` is the native backup entry point.
- `checkBackupFile(path)` asks native code to identify the ROM version.
- `checkBackupFileIs64bit(internalDiskDir, path, romVersion)` asks native code to determine the backup's ABI.
- `extractConfigFromBackupFile(internalDiskDir, backupPath, configOutputPath)` extracts the per-instance configuration.
- The restore flow assigns the selected backup path to `VPhoneConfig.mBackupFilePath`, extracts and loads config, obtains ROM version/ABI metadata, creates a new instance, then starts it.

This is important: the backup archive is a vendor-defined *instance backup*, not necessarily the same thing as the distributable `androidfs_*.7z` guest asset. The public Java wrapper does not disclose the archive's internal member list, compression settings, partition layout, or native restore semantics.

## Additional native engine capabilities discovered

The decompiled `VPhoneGaGaLibHelper` declares native operations for:

- `flashBootImage(instanceId, path)`;
- `is32BitSupported()`, `is64BitSupported()`, and `is64Bit()`;
- `importFile`, `importFiles`, and typed file-import operations;
- guest instance start/stop and native file access.

These are not equivalent to an arbitrary guest-OS installer. In particular, the app's file import API handles files inside an existing guest, and `flashBootImage` only exposes a boot-image operation; neither declaration proves that the engine can initialize a fresh guest from an arbitrary GSI or LineageOS package.

## Consequences for the patch

1. **Do not treat Android GSIs or LineageOS OTA ZIPs as VPhoneOS guest images.** They target device/Treble partition and kernel contracts. VPhoneOS expects a specific asset/engine contract.
2. **Do not add a version selector for Android 16/17 yet.** The asset scanner, ROM-version masks, native engine and actual image availability must all agree.
3. **A viable research path now exists:** obtain a user-created backup from a disposable VPhoneOS guest, inventory its 7z archive members and metadata, and compare it with the actual distributable `androidfs_*.7z` asset for the same version/ABI. This can reveal whether backup archives contain reusable guest filesystem components or only a running-instance snapshot.
4. **A genuine importer still needs native-engine validation.** Even if a custom image can be transformed into a matching archive layout, the engine may require proprietary metadata, filesystem features, boot configuration, kernel modules, and a compatible guest kernel.

## Required evidence to move from research to implementation

- A legally obtained, user-created VPhoneOS backup archive from a disposable test instance.
- The matching `androidfs_*.7z` guest asset for that same ROM version and ABI, if available.
- Hashes and file inventories for both archives.
- A disposable VPhoneOS installation and a verified restore/rollback procedure.
- Confirmation that the test engine build exposes the relevant native import/restore operations.

Until these exist, the custom-ROM feature remains blocked at the native compatibility boundary. The current patch must not overwrite guest disks, forge a backup archive, or attempt to boot an unvalidated image.
