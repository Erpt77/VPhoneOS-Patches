# VPhoneOS Patches

Independent experimental patches and compatibility research for VPhoneOS. This project is not affiliated with or endorsed by VPhoneOS or Morphe.

**Current status: research scaffold only — no installable .mpp bundle has been built or device-tested.**

## Goals

- Investigate support for Android 16, Android 17, and later guest OS releases when compatible system images and virtualization support exist.
- Verify ARM32 and ARM64 guest/application support independently for every guest OS. A library being present in the host APK is not proof that a guest image supports that ABI.
- Design a safe local custom-ROM import workflow, initially evaluating LineageOS 22.2 (Android 15).
- Improve the app experience by removing non-essential, non-rewarded promotional clutter where technically and legally appropriate. This project will not bypass VIP/subscription entitlements, rewarded-ad requirements, or other access controls.

## Important limitations

A Morphe patch changes an Android application package. It cannot create a missing guest OS image, add kernel/virtualization features that the app's engine does not implement, or convert an incompatible ROM into a bootable image. Android version and ABI options must only be exposed after validation.

Custom ROM import is an investigation target, not a claim of current support. ROM formats, partition layouts, boot images, device configuration, kernel interfaces, and licensing vary. The initial implementation must reject unsupported images safely and never flash or overwrite the host Android system.

## Development

This repository is being aligned with the official [Morphe patches template](https://github.com/MorpheApp/morphe-patches-template). A distributable bundle is produced by that template's Gradle `buildAndroid` task after patch source and metadata are implemented.

## Planned modules

| Module | Status |
|---|---|
| APK fingerprint and package/version identification | In progress |
| Android 16/17 guest OS integration | Research only |
| Per-OS ARM32/ARM64 capability validation | Research only |
| External ROM import and validation | Research only |
| LineageOS 22.2 / Android 15 compatibility evaluation | Research only |
| Non-essential ad/promo UI cleanup | Not implemented |
| Morphe .mpp bundle and CI release | Not implemented |

## Safety and integrity

- No VIP/subscription unlocks or rewarded-ad bypasses.
- No bundled proprietary ROM images or VPhoneOS APKs.
- No unsupported OS/ABI options advertised as working.
- Back up virtual machine data before testing experimental changes.
- Every patch must be fingerprinted to known app versions and fail closed on unknown builds.

## Contributing

Please include the exact VPhoneOS version, APK fingerprint, guest OS image details, ABI, device/host architecture, and reproducible test results. Mark untested functionality as experimental.
