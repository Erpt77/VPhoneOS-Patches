# Patch implementation blockers

This repository now contains a version-pinned soft-promotion patch source, a static APK fingerprint verifier, and a CI-generated MPP. The bundle is not yet device-tested or ready to claim as a stable release.

## Newly confirmed vendor behavior

The current official VPhoneOS guide lists Android 15, 12, 10, and 7 guest systems. Android 15/12/10 offer 64-bit or Mixed app architecture; Android 7 offers 32-bit, Mixed, or 64-bit. Mixed is the documented 32-bit + 64-bit app mode. Android 16/17 are not listed in the guide reviewed on 2026-11-29. Premium requirements apply to several configurations and must not be bypassed.

See [OFFICIAL_GUEST_SUPPORT_MATRIX.md](OFFICIAL_GUEST_SUPPORT_MATRIX.md).

## Current target and fallback

- Primary analyzed target: VPhoneOS 5.2.6, package `com.yoyo.snake.rush`, version code 6956. Its supplied .apks hashes are in `DEX_STATIC_FINDINGS.md`.
- Older candidate: VPhoneOS 4.13.2 (version code 5672), listed by a third-party archive as both arm64-v8a and armeabi-v7a variants. This is a lead only; the XAPK has not been downloaded or verified in this environment. Do not create a patch fingerprint for it from listing metadata alone.
- The valid 5.2.6 split APK set is available and has been re-opened. Base APK and ARM64 split hashes and the main signing-certificate digest are recorded in `DEX_STATIC_FINDINGS.md` and `TECHNICAL_STATUS.md`. The separate `com.vphoneos.titan_arm64_5.2.6.apk` upload is not a readable APK/ZIP and is not used.

## What must be resolved before bytecode edits

1. Obtain a reliable, fully decompilable copy of a complete installed VPhoneOS split APK set (5.2.6 preferred; 4.13.2 is a fallback candidate).
2. Re-run APK certificate and SHA-256 verification against the actual bytes.
3. Finish DEX decompilation and inspect method bodies/signatures for `RomManager.extractRom`, `cloneRom`, `SettingRomActivity.popSelectRomDialog`, ad placement methods, and instance start/import paths.
4. The exact native library has been re-opened and the `registerInfo` / `notifyExtractRom` argument roles disassembled. The image container and boot contract remain unknown; the observed path is app/asset-context registration, not a generic ROM importer.
5. Determine which features are app UI/configuration versus native guest-engine functionality.
6. A narrowly scoped Morphe fingerprint is implemented for the 5.2.6 soft-promotion rule method; a static verifier checks uniqueness and register layout.
7. GitHub Actions has successfully compiled an MPP for the patch source. The latest narrower promo-filter revision is under CI validation.
8. Apply the resulting MPP to a disposable VPhoneOS installation and test install, launch, guest creation, boot, and rollback on-device. This remains blocked on access to a test device/runtime.

## Feature feasibility

| Requested feature | Current evidence | Feasibility |
|---|---|---|
| Android 16/17 guest OS | Not listed in current vendor guest OS guide; no verified images or engine support | Not a DEX-only patch |
| ARM32 + ARM64 guest apps | Vendor documents Mixed mode for supported systems; host split contents alone do not prove per-guest support | Must test per OS/device |
| External custom ROM import | No general-purpose ROM importer found; backup restore is VPhoneOS-specific | Requires native image contract and likely engine work |
| LineageOS 22.2 / Android 15 | No proof that standard device-targeted builds match VPhoneOS virtual hardware | Evaluation only |
| Remove non-essential promotional clutter | Exact soft-promotion rule selection method and bundled rule IDs inspected; narrow filter builds in CI | Source implemented; device verification pending |
| Remove rewarded-ad or Premium gates | These are access/entitlement checks | Explicitly out of scope |

## Explicit non-goals

- No fake Android 16/17 version selector.
- No forcing architecture flags or bypassing engine checks.
- No VIP/subscription unlocks or rewarded-ad bypasses.
- No generic flash of physical-device ROM ZIPs into a virtual guest.
- No patch release until a reproducible MPP build and test report exist.

## Morphe integration

The repository uses the official Morphe Gradle plugin and the upstream template's Gradle wrapper. GitHub Actions runs `./gradlew --no-daemon buildAndroid` and successfully generated an MPP containing the compiled patch classes. This validates compilation and packaging, not application to a target APK or runtime behavior.
