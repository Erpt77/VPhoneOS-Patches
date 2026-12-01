# Roadmap

## Phase 0 — reproducible baseline
- [x] Record package ID, version code/name, and base/ABI split SHA-256 hashes for VPhoneOS 5.2.6.
- [x] Record signing-certificate SHA-256 digest for base and ARM64 split.
- [x] Add initial Morphe Gradle plugin, version catalog, and patch module build configuration on `dev`.
- [x] Add the Gradle wrapper launcher/JAR and verify `./gradlew buildAndroid` in GitHub Actions.
- [x] Create a VPhoneOS 5.2.6 patch fingerprint with fail-closed compatibility and static uniqueness/register-layout verifier.
- [x] Build an MPP in GitHub Actions; on-device application and behavior testing remain open.
- [ ] Recover a clean complete APK set for an older release if a specific UI patch target proves easier to validate there.

## Phase 1 — guest OS capability map
- [x] Trace app-side ROM asset lookup, architecture flags, and guest-start version gate.
- [x] Document the high-level bundled-image registration/extraction call path.
- [x] Record the vendor-published Android 15/12/10/7 and Mixed-mode matrix.
- [x] Re-open and disassemble the exact native library; verify the high-level `registerInfo`/`notifyExtractRom` argument roles.
- [ ] Map the full guest image manifest and asset-pack download/install flow.
- [ ] Identify the virtualization engine's complete guest image contract.
- [ ] Verify Android 15 guest boot and ARM32/ARM64 application execution on-device.
- [x] Confirm Android 16/17 GSIs exist for developer testing; vendor VPhoneOS guide still does not list them as guest systems.
- [ ] Obtain VPhoneOS-managed Android 16/17 images and verify engine support if the vendor exposes them.
- [ ] Add future versions only when image + engine + ABI tests pass.

## Phase 2 — custom ROM import
- [ ] Define supported ROM container and image formats from actual engine requirements (blocked: native path only registers VPhoneOS-managed assets; no generic image import entry point found).
- [ ] Implement safe archive inspection and metadata validation.
- [ ] Evaluate LineageOS 22.2 / Android 15 against virtual hardware requirements.
- [ ] Add import UI only after a compatible test image boots.
- [ ] Add cancellation, storage checks, backups, and rollback.

## Phase 3 — app UX
- [x] Map the soft-promotion rule list and its channel-specific IDs.
- [x] Identify VIA, app-market, and VIP upsell rule IDs separately from retained shortcuts and entitlement checks.
- [x] Trace three fire-and-forget launch/splash ad display methods separately from the HomePageActivity ad callback path.
- [x] Implement narrow promo-rule filtering and non-rewarded launch/splash display suppression; on-device behavior verification remains open.

## Phase 4 — release
- [x] Add a local static APK fingerprint/register-layout verifier; runtime patch tests remain open.
- [x] Build `.mpp` with the Morphe `buildAndroid` task in GitHub Actions.
- [ ] Test patched APK installation, launch, guest boot, both ABIs, and rollback.
- [ ] Publish a clearly marked experimental release only after successful validation.
