# VPhoneOS Patches

Independent experimental patches and compatibility research for VPhoneOS. This project is not affiliated with or endorsed by VPhoneOS or Morphe.

**Current status: the version-pinned soft-promotion patch now builds successfully into a `.mpp` bundle in GitHub Actions. Device/runtime verification is still pending.**

## Goals

- Investigate whether Android 16/17 could be supported by future VPhoneOS releases when compatible guest images and engine support exist.
- Verify ARM32 and ARM64 guest/application support independently for every guest OS. Host APK libraries are not proof of guest ABI support.
- Design a safe local custom-ROM import workflow, initially evaluating LineageOS 22.2 (Android 15).
- Improve the app experience by removing non-essential, non-rewarded promotional clutter where technically and legally appropriate. This project will not bypass VIP/subscription entitlements, rewarded-ad requirements, or other access controls.

## Official guest OS support found

The vendor's current guide lists Android 15, 12, 10, and 7. Android 15/12/10 offer 64-bit or Mixed app architecture; Android 7 offers 32-bit, Mixed, or 64-bit. Mixed is the documented option for compatible 32-bit and 64-bit apps. Premium requirements apply to several choices. See [the official support matrix](docs/OFFICIAL_GUEST_SUPPORT_MATRIX.md).

Android 16/17 are not listed as VPhoneOS guest OS options in the vendor guide updated 2026-11-16. Android 16 and 17 GSIs do exist for developer testing, but those are not VPhoneOS guest images and do not establish engine compatibility. Do not add fake selector entries or force capability flags.

## Important limitations

A Morphe patch changes an Android application package. It cannot create a missing guest OS image, add kernel/virtualization features that the app's engine does not implement, or convert an incompatible ROM into a bootable image. Android version and ABI options must only be exposed after validation.

Custom ROM import is an investigation target, not a claim of current support. ROM formats, partition layouts, boot images, device configuration, kernel interfaces, and licensing vary. The initial implementation must reject unsupported images safely and never flash or overwrite the host Android system.

## Development

A [draft pull request to main](https://github.com/Erpt77/VPhoneOS-Patches/pull/1) is open for review; it is intentionally not merged pending device testing.

Build the MPP with `./gradlew --no-daemon buildAndroid`. Run `python3 tools/verify_patch_source.py` for source invariants and `python3 tools/verify_vphoneos_apks.py /path/to/your-vphoneos.apks` against the exact 5.2.6 backup. See [the testing checklist](docs/TESTING.md).

The `dev` branch contains the official-template Gradle wrapper and a version-pinned Morphe patch for VPhoneOS 5.2.6. It filters known VIA/app-market promotions from both bundled XML assets and the DEX soft-rule fallback, and removes the VIP upsell only when its label is `VIP` or `会员`; it preserves the `我的` account/profile entry on other distribution channels. It also disables three fire-and-forget launch/splash ad display methods. Settings, import/export, camera, Play Store, help, the separate rewarded-ad callback path, VIP entitlements, purchases, and guest-access checks are not altered. A read-only Android ROM preflight tool has also been added to help inspect candidate archives without extracting or installing them. The expanded patch bundle builds successfully with the checked-in wrapper in [GitHub Actions run #46791413553](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46791413553). The generated development MPP passed ZIP integrity checks; SHA-256: `118e1f1383f0d7996be413b67c831e6cde9ec29d9d825e383952d925e75c66de`. On-device behavior is not yet tested.

See:
- [Android 16/17 and custom ROM feasibility](docs/ANDROID_16_17_AND_CUSTOM_ROM.md)
- [Testing checklist](docs/TESTING.md)
- [Latest APK re-analysis](docs/REANALYSIS_2026-11-30.md)
- [APK static findings](docs/DEX_STATIC_FINDINGS.md)
- [Technical status](docs/TECHNICAL_STATUS.md)
- [Morphe API and VPhoneOS patch targets](docs/MORPHE_API_NOTES.md)
- [External project references and implementation decisions](docs/REFERENCE_PROJECTS.md)
- [Official guest OS support matrix](docs/OFFICIAL_GUEST_SUPPORT_MATRIX.md)
- [Guest capability and ROM-selection trace](docs/GUEST_CAPABILITY_TRACE.md)
- [Native engine findings](docs/NATIVE_ENGINE_FINDINGS.md)
- [Guest image registration and extraction](docs/GUEST_IMAGE_REGISTRATION.md)
- [Guest-image and backup-format research](docs/GUEST_IMAGE_FORMAT_RESEARCH.md)
- [Implementation blockers](docs/PATCH_IMPLEMENTATION_BLOCKERS.md)
- [Roadmap](docs/ROADMAP.md)

## Planned modules

| Module | Status |
|---|---|
| APK fingerprint and package/version identification | 5.2.6 package/version, split hashes, and signer certificate recorded |
| Android 16/17 guest OS integration | Not documented as supported by vendor; requires future image/engine support |
| Per-OS ARM32/ARM64 capability validation | Vendor documents Mixed mode for listed OS versions; device/app tests pending |
| External ROM import and validation | Read-only ROM/OTA inspection tools added; asset naming and backup/restore flow mapped from a decompiled client snapshot; native image contract still incomplete |
| LineageOS 22.2 / Android 15 compatibility evaluation | Research only |
| Non-essential ad/promo UI cleanup | Bundled XML + DEX promo filters implemented; build/device verification pending |
| Morphe .mpp bundle and CI release | Expanded development `.mpp` generated in CI; no device-tested release yet |

## Safety and integrity

- No VIP/subscription unlocks or rewarded-ad bypasses.
- No bundled proprietary ROM images or VPhoneOS APKs.
- No unsupported OS/ABI options advertised as working.
- Back up virtual machine data before testing experimental changes.
- Every patch must be fingerprinted to known app versions and fail closed on unknown builds.

## Contributing

Please include the exact VPhoneOS version, APK fingerprint, guest OS image details, ABI, host architecture, and reproducible test results. Mark untested functionality as experimental.
