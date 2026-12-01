# Patch implementation blockers

This repository now contains a version-pinned soft-promotion patch source, a static APK fingerprint verifier, and a CI-generated MPP. The bundle is not yet device-tested or ready to claim as a stable release.

## Newly confirmed vendor behavior

The current official VPhoneOS guide lists Android 15, 12, 10, and 7 guest systems. Android 15/12/10 offer 64-bit or Mixed app architecture; Android 7 offers 32-bit, Mixed, or 64-bit. Mixed is the documented 32-bit + 64-bit app mode. Android 16/17 are not listed in the guide reviewed on 2026-11-29. Premium requirements apply to several configurations and must not be bypassed.

See [OFFICIAL_GUEST_SUPPORT_MATRIX.md](OFFICIAL_GUEST_SUPPORT_MATRIX.md).

## Current target and fallback

- Primary analyzed target: VPhoneOS 5.2.6, package `com.yoyo.snake.rush`, version code 6956. Its supplied .apks hashes are in `DEX_STATIC_FINDINGS.md`.
- Older candidate: VPhoneOS 4.13.2 (version code 5672), listed by a third-party archive as both arm64-v8a and armeabi-v7a variants. This is a lead only; the XAPK has not been downloaded or verified in this environment. Do not create a patch fingerprint for it from listing metadata alone.
- The valid 5.2.6 split APK set is available and has been re-opened. Base APK and ARM64 split hashes and the main signing-certificate digest are recorded in `DEX_STATIC_FINDINGS.md` and `TECHNICAL_STATUS.md`. The separate `com.vphoneos.titan_arm64_5.2.6.apk` upload is not a readable APK/ZIP and is not used.

## Remaining work after the first patch

[x] Re-open the complete 5.2.6 split APK set and verify package/version, hashes, and signer certificate.
[x] Re-open and disassemble the native `registerInfo` / `notifyExtractRom` boundaries; record the app/config argument flow.
[x] Inspect the soft-promotion rule method, its three return paths, and channel-specific rule IDs.
[x] Implement a version-pinned Morphe fingerprint and a static verifier for uniqueness, register layout, and bundled ad-rule labels.
[x] Build the `.mpp` using the checked-in Gradle wrapper in GitHub Actions.
[ ] Finish DEX analysis for ROM selection, clone, instance startup, and import paths.
[ ] Recover a legally usable VPhoneOS guest image and decode the complete archive/boot contract.
[ ] Apply the `.mpp` to a disposable VPhoneOS installation and test install, launch, guest creation, boot, promo visibility, and rollback. This requires an Android runtime/device, which is not available in this workspace.

## Feature feasibility

| Requested feature | Current evidence | Feasibility |
|---|---|---|
| Android 16/17 guest OS | Not listed in current vendor guest OS guide; no verified images or engine support | Not a DEX-only patch |
| ARM32 + ARM64 guest apps | Vendor documents Mixed mode for supported systems; host split contents alone do not prove per-guest support | Must test per OS/device |
| External custom ROM import | No general-purpose ROM importer found; backup restore is VPhoneOS-specific | Requires native image contract and likely engine work |
| LineageOS 22.2 / Android 15 | No proof that standard device-targeted builds match VPhoneOS virtual hardware | Evaluation only |
| Remove non-essential promotional clutter | Soft-promotion rule selection and three fire-and-forget launch/splash ad display methods inspected; narrow filters build in CI | Source implemented; device verification pending |
| Remove rewarded-ad or Premium gates | These are access/entitlement checks | Explicitly out of scope |

## Explicit non-goals

- No fake Android 16/17 version selector.
- No forcing architecture flags or bypassing engine checks.
- No VIP/subscription unlocks or rewarded-ad bypasses.
- No generic flash of physical-device ROM ZIPs into a virtual guest.
- No patch release until a reproducible MPP build and test report exist.

## Morphe integration

The repository uses the official Morphe Gradle plugin and the upstream template's Gradle wrapper. GitHub Actions run [#46570962276](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46570962276) ran `./gradlew --no-daemon buildAndroid` successfully and generated an MPP containing the compiled patch classes. Source safety checks and Python syntax checks passed in [run #46571023246](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46571023246). The MPP ZIP integrity check passed. This validates compilation and packaging, not application to a target APK or runtime behavior.
