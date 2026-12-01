# Guest image registration and extraction contract

## Scope

This is the next-stage analysis of the VPhoneOS 5.2.6 image installation path. It separates what is known from the DEX call graph from what would require native disassembly or a real image test.

The supplied `.apks` set has been re-opened. The ARM64 split contains `libVPhoneGaGaLib.so` (SHA-256 `04ae57b3f4cff463a90fc705a74eafcd5d9022b433e4d7dc67c4e405fb33f9ef`). Its JNI entry points were disassembled. The native registration flow can now be described at the argument level, but the actual image/archive format is still not decoded.

## App-side flow already established

The 5.2.6 DEX reconnaissance established the following high-level flow:

1. `MyApp.onCreate()` initializes the asset ROM version mask through `RomManager.getAssetRomVersion(Context)`.
2. The ROM selection UI checks the app-side ROM-ID/architecture availability mapping.
3. The download service obtains the corresponding Play Asset Pack (or server URL) and resolves the installed asset-pack path.
4. `RomManager.extractRom(ExtractRomCallback)` is the built-in guest-image extraction entry point.
5. The extraction implementation calls native `RomManager.registerInfo(...)` to register app/asset/package context with the native engine, then proceeds through native extraction work and reports completion through its callback.
6. The guest instance startup path later relies on the engine and the per-ROM metadata/architecture checks described in `GUEST_CAPABILITY_TRACE.md`.

This is the normal bundled-image path. It is not the backup restore path and is not a general-purpose importer for arbitrary Android ROM packages.

## Native boundary

The native library exposes `RomManager.registerInfo` at `0x6a4230` (720 bytes) and `RomManager.notifyExtractRom` at `0x6a4500` (224 bytes) in this exact library build, in addition to the native ROM metadata and engine functions documented in `NATIVE_ENGINE_FINDINGS.md`. These addresses are build-specific navigation details, not patch offsets.

The earlier symbol inspection identified candidate code locations in the ARM64 `libVPhoneGaGaLib.so`:

| JNI entry point | Previously observed address | What can be concluded |
|---|---:|---|
| `RomManager.registerInfo` | `0x6a4230` | Native registration hook exists; its argument semantics and side effects are not established here |
| `RomManager.notifyExtractRom` | `0x6a4500` | Native extraction notification hook exists; its full behavior is not established here |

Addresses are build-specific and must not be reused as patch offsets. They are only useful navigation hints when examining the exact same library build.

Although the JNI argument flow is now visible, it is still not possible to responsibly infer:
- The exact archive header, compression, or filesystem format.
- Whether the archive is a full disk image, a filesystem tree, or a proprietary container.
- Required partition names, mount layout, sparse-image conventions, or metadata files.
- Kernel, ramdisk, boot image, init, and fstab requirements.
- Whether the engine performs signature/hash validation or trusts the asset-pack source.
- Which parts of the registration structure are required versus optional.
- Whether the native extractor can accept a caller-supplied path, or only app-owned asset-pack paths.

No custom ROM ZIP should be fed into this path based on method names alone.

## Why LineageOS 22.2 is not yet importable

A standard LineageOS build is assembled for a particular physical device target and may depend on device-specific kernel, vendor, firmware, partition, and boot assumptions. VPhoneOS instead supplies a virtual hardware and boot environment. Even if the Android API level is compatible, the image must match the virtual machine's expected storage and boot contract.

The exact DEX call to `registerInfo` is from `RomManager.extractRom(ExtractRomCallback)`. Its JNI descriptor is `registerInfo(IZZLandroid/content/res/AssetManager;Ljava/lang/String;Ljava/lang/String;JLjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;IILjava/lang/String;)V`. The arguments are the current config's ROM version and ABI flags, Android AssetManager, app resource/package paths, app version code/name, internal/external app directories, `ApplicationInfo.nativeLibraryDir`, instance/snapshot IDs, and the current config's backup-file path. The method does not receive a caller-selected ROM URI or arbitrary archive path.

`notifyExtractRom(Z, ExtractRomCallback)Z` receives an extraction-success flag and callback; it is a completion-notification bridge, not a ROM importer. Backup restore remains VPhoneOS-specific, and guest-side file import operates only after an instance exists. The built-in extraction path is tied to VPhoneOS-managed assets and native registration.

Therefore the project must not claim LineageOS 22.2 support until a supported conversion/import path exists and a test image boots successfully.

## Required evidence before implementation

The next reverse-engineering pass should:

1. The exact library has been extracted and hashed; repeat this for any newer app version before comparing native changes.
2. The JNI symbol addresses have been confirmed from the exact binary.
3. The two JNI functions have been disassembled. Their internal helper routines still need full semantic analysis.
4. The DEX implementation of `RomManager.extractRom` has been traced far enough to recover the JNI argument order and app/config values; the callback/error behavior needs deeper tracing.
5. Cross-reference native string references for archive extensions, metadata filenames, partition labels, boot image names, and error codes.
6. Compare a legally obtained VPhoneOS guest image's archive listing and metadata against the extracted path contract.
7. Only after the contract is known, evaluate whether a separate importer can safely transform a compatible custom ROM into that format.

All conclusions must be tied to the binary and image hashes. If the exact input image or library is unavailable, mark the result as unresolved rather than guessing.

## Patch decision

**No bytecode or native patch should be written for custom ROM import yet.** The native registration entry point is explicitly supplied with VPhoneOS app assets and instance configuration, not a user-selected ROM file. A UI-only file picker would create a misleading feature that cannot safely install a ROM. The correct next milestone is recovering a VPhoneOS guest image under a compatible license, decoding its format and boot contract, and proving a test image can boot before designing an importer.

This work does not alter guest startup restrictions, VIP/subscription checks, rewarded-ad requirements, or host-device partitions.
