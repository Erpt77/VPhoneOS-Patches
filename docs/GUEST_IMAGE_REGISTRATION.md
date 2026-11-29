# Guest image registration and extraction contract

## Scope

This is the next-stage analysis of the VPhoneOS 5.2.6 image installation path. It separates what is known from the DEX call graph from what would require native disassembly or a real image test.

The current working environment does not contain the original APK/split files or the previously extracted `libVPhoneGaGaLib.so`. The earlier static-analysis notes remain available in this repository, but the native function bodies cannot be re-opened and independently re-verified in this session. For that reason, this document does **not** claim to have decoded the binary image format.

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

The native library exposes JNI entry points for `RomManager.registerInfo` and `RomManager.notifyExtractRom`, in addition to the native ROM metadata and engine functions documented in `NATIVE_ENGINE_FINDINGS.md`.

The earlier symbol inspection identified candidate code locations in the ARM64 `libVPhoneGaGaLib.so`:

| JNI entry point | Previously observed address | What can be concluded |
|---|---:|---|
| `RomManager.registerInfo` | `0x6a4230` | Native registration hook exists; its argument semantics and side effects are not established here |
| `RomManager.notifyExtractRom` | `0x6a4500` | Native extraction notification hook exists; its full behavior is not established here |

Addresses are build-specific and must not be reused as patch offsets. They are only useful navigation hints when examining the exact same library build.

Without the binary in hand, it is not possible to responsibly infer:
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

The current app evidence shows no general ROM import API. Backup restore accepts VPhoneOS backups; guest-side file import operates only after an instance exists. The built-in extraction path is tied to VPhoneOS-managed assets and native registration.

Therefore the project must not claim LineageOS 22.2 support until a supported conversion/import path exists and a test image boots successfully.

## Required evidence before implementation

The next reverse-engineering pass must use the exact 5.2.6 ARM64 split and should:

1. Re-extract `libVPhoneGaGaLib.so` from the validated `split_config.arm64_v8a.apk` and record its SHA-256.
2. Confirm JNI symbol addresses from that exact binary rather than relying on the addresses above.
3. Disassemble `registerInfo` and `notifyExtractRom` with their full function boundaries and inspect all called helpers.
4. Trace the DEX implementation of `RomManager.extractRom` and its extraction callback class to recover the JNI argument order, string/path values, and callback/error behavior.
5. Cross-reference native string references for archive extensions, metadata filenames, partition labels, boot image names, and error codes.
6. Compare a legally obtained VPhoneOS guest image's archive listing and metadata against the extracted path contract.
7. Only after the contract is known, evaluate whether a separate importer can safely transform a compatible custom ROM into that format.

All conclusions must be tied to the binary and image hashes. If the exact input image or library is unavailable, mark the result as unresolved rather than guessing.

## Patch decision

**No bytecode or native patch should be written for custom ROM import yet.** A UI-only file picker would create a misleading feature that cannot safely install a ROM. The correct next milestone is format discovery and a validated proof-of-boot, followed by a narrowly scoped importer design.

This work does not alter guest startup restrictions, VIP/subscription checks, rewarded-ad requirements, or host-device partitions.
