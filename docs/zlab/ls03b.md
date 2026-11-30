# Zlab CleanFrame: 2022 LS03B target

## Scope and evidence

Target: Samsung The Frame QN55LS03BAFXZA (2022), Tizen 6.5, ARMv7/32-bit, Chromium 85. Owner screen confirmed model QN55LS03BAFXZA and software T-PTMAKUC-1720.7, BT-S on 2026-11-29; Tizen version and architecture still require SDB capture. See [deployment plan](../superpowers/plans/2026-11-29-ls03b-deployment.md). Baseline upstream: CleanFrame 0.7.0 at `845f332d083502fab39be49869052966103b564a`. [Exact-model owner report](https://github.com/nthnclrk/CleanFrame/issues/1#issuecomment-7165950971) confirms a signed standalone installation on T-PTMAKUC-1720.7, not native Home reassignment. [Related LS03B report](https://github.com/nthnclrk/CleanFrame/issues/27).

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

## Offline LS03B preflight

See [upstream/fork review](upstream-review-2026-11-29.md). Run `python3 -m unittest discover -s scripts -p test_ls03b_preflight.py -v` as an additional offline check.

After an authorized local device information capture, save only the SDB capability text in ignored `.local/` (not in Git). Run:

```sh
python3 scripts/ls03b_preflight.py --model QN55LS03BAFXZA --firmware T-PTMAKUC-1720.7 --capabilities .local/capabilities.txt
```

Use the firmware token (T-PTMAKUC-1720.7), excluding the separate BT-S suffix displayed by the TV; keep the full display string in the private record. Do not substitute this token for a different observed revision. Exit 0 means the reported revision and platform match; exit 1 means firmware review is required; exit 2 means wrong target or insufficient/conflicting facts. Even exit 0 is not a hardware test or native Home authorization. The tool never runs SDB or contacts the TV.

## Local signing and installation (separate device task)

1. Confirm the exact model, complete firmware and platform via Settings → Support → About This TV and SDK capability output. Keep IP, DUID and credentials private.
2. Follow [upstream device guide](../agent-tv-setup-guide.md) to enable Developer Mode on a trusted LAN and obtain official Samsung SDK/Certificate Extension.
3. Create an owner-specific Samsung author/distributor certificate and SDK-generated package/application identity. Copy `signing.example.json` to ignored `.local/signing.json`; populate the actual SDK path, profile and both identity fields. Do not use the upstream maintainer identity or commit any private configuration.
4. Run `npm run package` locally; ensure it succeeds and verify the signed widget identity. Use the upstream documented installation workflow after checking its device assumptions. Keep the same author certificate and identity for subsequent updates.
5. Launch CleanFrame manually. Keep Samsung Home and Art Mode available; do not run native helpers.

## Same-generation troubleshooting

See upstream [PR #59](https://github.com/nthnclrk/CleanFrame/pull/59). If SDB reconnect fails, close Samsung Certificate Manager and inspect the local listener using `lsof -iTCP:26099` on macOS. Verify the TV actually accepts Developer Mode numeric input and is on the trusted LAN; do not open router ports. A launch success callback does not prove that Samsung Home or TV Settings appeared. Observe the screen.

## Acceptance checklist

- [ ] CI source/ES5, synthetic-device, signing-tool, browser and public checks pass; unsigned export and checksum are available.
- [ ] Physical target firmware and capabilities recorded privately.
- [ ] Owner-signed widget installs and launches without any native Home changes.
- [ ] Dock/List labels render, all utility focus lenses have rounded corners, Back, installed US streaming apps, HDMI selection and preferences after relaunch work.
- [ ] Samsung Home escape and TV Settings actually appear; native Art Mode entry/exit, remote Power, standby resume and true cold boot verified separately.
- [ ] Rollback: remove only the owner's CleanFrame app through supported app-management tools; verify stock Home, Art Mode and viewing behavior.

Browser and synthetic-device tests do not prove physical TV compatibility. If any behavior fails, stop and document model/firmware and reproducible steps; do not bypass firmware guards. Native Home/startup experiments require a separate reviewed plan, exact original values and recovery verification.

## Maintenance

Sync upstream changes into a review branch, rerun all checks and repeat affected device acceptance tests. Keep personal deployment and Home Assistant secrets out of the public fork. Do not add network calls or device deployment to CI.
