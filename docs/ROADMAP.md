# Roadmap

## Phase 0 — reproducible baseline
- [x] Record package ID, version code/name, and base/ABI split SHA-256 hashes.
- [ ] Record signing-certificate digest.
- [x] Add initial Morphe Gradle plugin, version catalog, and patch module build configuration on `dev`.
- [ ] Add the Gradle wrapper launcher/JAR and verify `buildAndroid`.
- [ ] Create and test a VPhoneOS 5.2.6 patch fingerprint with fail-closed compatibility.

## Phase 1 — guest OS capability map
- [x] Trace app-side ROM asset lookup, architecture flags, and guest-start version gate.
- [x] Document the high-level bundled-image registration/extraction call path.
- [ ] Re-open the exact native library and verify `registerInfo` / `notifyExtractRom` behavior.
- [ ] Map the full guest image manifest and asset-pack download/install flow.
- [ ] Identify the virtualization engine's complete guest image contract.
- [ ] Verify Android 15 guest boot and ARM32/ARM64 application execution on-device.
- [ ] Investigate Android 16 guest image and engine compatibility.
- [ ] Investigate Android 17 guest image and engine compatibility.
- [ ] Add future versions only when image + engine + ABI tests pass.

## Phase 2 — custom ROM import
- [ ] Define supported ROM container and image formats from actual engine requirements.
- [ ] Implement safe archive inspection and metadata validation.
- [ ] Evaluate LineageOS 22.2 / Android 15 against virtual hardware requirements.
- [ ] Add import UI only after a compatible test image boots.
- [ ] Add cancellation, storage checks, backups, and rollback.

## Phase 3 — app UX
- [ ] Map ad and promotional components.
- [ ] Identify non-essential promotional UI separately from rewarded-ad and paid-access gates.
- [ ] Implement only permitted non-gating UI cleanup.

## Phase 4 — release
- [ ] Add patch tests and APK fingerprint tests.
- [ ] Build `.mpp` with the official Morphe template Gradle task.
- [ ] Test patched APK installation, launch, guest boot, both ABIs, and rollback.
- [ ] Publish a clearly marked experimental release only after successful validation.
