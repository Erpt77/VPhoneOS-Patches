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

Android 16/17 are not listed as guest OS options in the official guide reviewed on 2026-11-29. Do not add fake selector entries or force capability flags.

## Important limitations

A Morphe patch changes an Android application package. It cannot create a missing guest OS image, add kernel/virtualization features that the app's engine does not implement, or convert an incompatible ROM into a bootable image. Android version and ABI options must only be exposed after validation.

Custom ROM import is an investigation target, not a claim of current support. ROM formats, partition layouts, boot images, device configuration, kernel interfaces, and licensing vary. The initial implementation must reject unsupported images safely and never flash or overwrite the host Android system.

## Development

The `dev` branch contains Morphe build configuration and the first patch source, `RemoveNonEssentialPromotions.kt`. It targets the soft-promotion feed in VPhoneOS 5.2.6 only. The patch is intended to suppress non-rewarded promotional content; it does not modify rewarded-ad, VIP, purchase, or guest-access checks. GitHub Actions successfully built the `.mpp` bundle (run [#46566294388](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46566294388)); device behavior is not yet tested.

See:
- [Latest APK re-analysis](docs/REANALYSIS_2026-11-30.md)
- [APK static findings](docs/DEX_STATIC_FINDINGS.md)
- [Technical status](docs/TECHNICAL_STATUS.md)
- [Morphe API and VPhoneOS patch targets](docs/MORPHE_API_NOTES.md)
- [Official guest OS support matrix](docs/OFFICIAL_GUEST_SUPPORT_MATRIX.md)
- [Guest capability and ROM-selection trace](docs/GUEST_CAPABILITY_TRACE.md)
- [Native engine findings](docs/NATIVE_ENGINE_FINDINGS.md)
- [Guest image registration and extraction](docs/GUEST_IMAGE_REGISTRATION.md)
- [Implementation blockers](docs/PATCH_IMPLEMENTATION_BLOCKERS.md)
- [Roadmap](docs/ROADMAP.md)

## Planned modules

| Module | Status |
|---|---|
| APK fingerprint and package/version identification | Initial 5.2.6 inventory done; signing certificate still needed |
| Android 16/17 guest OS integration | Not documented as supported by vendor; requires future image/engine support |
| Per-OS ARM32/ARM64 capability validation | Vendor documents Mixed mode for listed OS versions; device/app tests pending |
| External ROM import and validation | Research only; no generic importer found |
| LineageOS 22.2 / Android 15 compatibility evaluation | Research only |
| Non-essential ad/promo UI cleanup | Initial soft-promotion feed patch source committed; build/runtime verification pending |
| Morphe .mpp bundle and CI release | `.mpp` generated successfully in CI; no device-tested release yet |

## Safety and integrity

- No VIP/subscription unlocks or rewarded-ad bypasses.
- No bundled proprietary ROM images or VPhoneOS APKs.
- No unsupported OS/ABI options advertised as working.
- Back up virtual machine data before testing experimental changes.
- Every patch must be fingerprinted to known app versions and fail closed on unknown builds.

## Contributing

Please include the exact VPhoneOS version, APK fingerprint, guest OS image details, ABI, host architecture, and reproducible test results. Mark untested functionality as experimental.
