# Zlab CleanFrame: 2022 LS03B target

## Scope and evidence

Target: Samsung The Frame QN55LS03BAFXZA (2022), Tizen 6.5, ARMv7/32-bit, Chromium 85. Actual installed firmware is not yet confirmed. Baseline upstream: CleanFrame 0.7.0 at `845f332d083502fab39be49869052966103b564a`. [Exact-model owner report](https://github.com/nthnclrk/CleanFrame/issues/1#issuecomment-7165950971) confirms a signed standalone installation on T-PTMAKUC-1720.7, not native Home reassignment. [Related LS03B report](https://github.com/nthnclrk/CleanFrame/issues/27).

Keep the upstream app and manifest installation floor (Tizen 5.0) intact; this is a device-specific validation/build profile, not a new operating system. Keep upstream ES5, remote navigation, identity assertions and native helper guards. No firmware changes, root, Home/startup reassignment, or automatic TV access.

## Offline build (macOS/Linux)

Use Node 22.13+ (22 LTS) or 24+, Python 3.10+, Git and npm.

```sh
npm ci
npm run check
npm run check:tools
npx playwright install chromium
CLEANFRAME_PUBLIC_FONTS=1 npm run check:browser
npm run check:public
npm run export:public
```

On Linux, install Playwright system dependencies if needed. The export is `dist/CleanFrame-public-unsigned.wgt` with public fonts, notices and `dist/public-export.json` recording SHA-256. An unsigned widget is not ready to install. No personal SDK, certificate or TV is needed for this export. Review third-party notices before redistribution; do not publish a signed personal build.

## Local signing and installation (separate device task)

1. Confirm the exact model, complete firmware and platform via Settings → Support → About This TV and SDK capability output. Keep IP, DUID and credentials private.
2. Follow [upstream device guide](../agent-tv-setup-guide.md) to enable Developer Mode on a trusted LAN and obtain official Samsung SDK/Certificate Extension.
3. Create an owner-specific Samsung author/distributor certificate and SDK-generated package/application identity. Copy `signing.example.json` to ignored `.local/signing.json`; populate the actual SDK path, profile and both identity fields. Do not use the upstream maintainer identity or commit any private configuration.
4. Run `npm run package` locally; ensure it succeeds and verify the signed widget identity. Use the upstream documented installation workflow after checking its device assumptions. Keep the same author certificate and identity for subsequent updates.
5. Launch CleanFrame manually. Keep Samsung Home and Art Mode available; do not run native helpers.

## Acceptance checklist

- [ ] CI source/ES5, synthetic-device, signing-tool, browser and public checks pass; unsigned export and checksum are available.
- [ ] Physical target firmware and capabilities recorded privately.
- [ ] Owner-signed widget installs and launches without any native Home changes.
- [ ] Dock/List, focus, Back, app launch, HDMI selection and preferences after relaunch work.
- [ ] Samsung Home escape, native Art Mode entry/exit, remote Power and reboot verified.
- [ ] Rollback: remove only the owner's CleanFrame app through supported app-management tools; verify stock Home, Art Mode and viewing behavior.

Browser and synthetic-device tests do not prove physical TV compatibility. If any behavior fails, stop and document model/firmware and reproducible steps; do not bypass firmware guards. Native Home/startup experiments require a separate reviewed plan, exact original values and recovery verification.

## Maintenance

Sync upstream changes into a review branch, rerun all checks and repeat affected device acceptance tests. Keep personal deployment and Home Assistant secrets out of the public fork. Do not add network calls or device deployment to CI.
