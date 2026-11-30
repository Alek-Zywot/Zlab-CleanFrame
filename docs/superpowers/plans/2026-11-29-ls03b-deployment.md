# LS03B CleanFrame deployment implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Install an owner-signed, standalone CleanFrame launcher on a 2022 Samsung Frame without disrupting Samsung Home, Art Mode or existing apps.

**Architecture:** Build from the reviewed fork on an owner-controlled Mac on the trusted LAN; use official Samsung TV SDK and device-bound developer signing; validate exact device capabilities before installation. Keep all credentials and addresses local; no cloud runner contacts the TV. Native Home changes are not part of this deployment.

**Tech stack:** CleanFrame 0.7.0, ES5 HTML/CSS/JS, Node 22.13+ or 24+, Python 3.10+, Samsung Tizen Studio TV Extension, Samsung Certificate Extension, SDB, GitHub Actions.

**Spec:** [LS03B profile](../../zlab/ls03b.md), [upstream review](../../zlab/upstream-review-2026-11-29.md), [upstream device guide](../../agent-tv-setup-guide.md).

## Confirmed target and readiness (2026-11-29)

- Owner's About This TV screen confirms QN55LS03BAFXZA, software T-PTMAKUC-1720.7, BT-S. This matches the model and firmware in [upstream issue #1 comment](https://github.com/nthnclrk/CleanFrame/issues/1#issuecomment-7165950971), which reports successful standalone installation. Tizen 6.5 and ARMv7/32-bit expected, not yet measured on owner's TV.
- PR #1 head 89695b39ff4c4cc0b007a23739a683ef1649610b: both [Zlab validation](https://github.com/Alek-Zywot/Zlab-CleanFrame/actions/runs/46332980131) and [upstream Check](https://github.com/Alek-Zywot/Zlab-CleanFrame/actions/runs/46332980215) passed. New commits need fresh checks. Draft PR remains unmerged.
- No owner certificate, DUID, LAN IP, SDB capabilities, signed widget or physical acceptance results yet. Do not publish serial, DUID, status code, images or addresses.

## Global constraints

- No native helper, service menu, firmware update/downgrade, root, debloat, startup or physical Home reassignment in initial install. Samsung's SDK docs generally recommend current firmware; this plan intentionally tests the known reported revision first and does not change automatic-update settings without owner approval.
- A CI artifact/checksum does not imply a signed package or hardware acceptance. Use local owner identity and certificate; keep .local/ and dist/ ignored; no keys or credentials in GitHub Actions. Preserve author certificate and app ID for updates.
- Use a supported local SDK host. Prefer MacBook with direct LAN access and owner present, falling back to a supported Linux/x86 host if the Mac SDK or SDB is incompatible. Verify actual tools, not assumed Apple Silicon support.
- No open internet developer ports; restrict TCP 26101 to trusted deployment host as needed. Never bypass VLAN controls; use temporary narrow, reviewed access if needed.
- Stop on any failed gate. No reinstall/factory reset as automatic recovery; no unrelated package deletion.

## Review focus / stop conditions

Wrong target or duplicate capability values -> preflight refuses. Full UI firmware contains BT-S suffix -> record display string locally, pass only explicitly identified firmware token to current preflight. Different firmware -> review rather than treat as matched. Missing/mismatched certificate identity -> no install. SDK callback without visible UI -> not a pass. Art Mode or stock Home failure -> stop and remove only owner app if necessary. Standby and cold boot are distinct observations.

## Task 1 — Freeze a reproducible build (repository agent + local operator)

Files: .github/workflows/zlab-ls03b.yml, scripts/ls03b_preflight.py, scripts/test_ls03b_preflight.py, docs/zlab/ls03b.md.

- [ ] Agent: review latest PR diff and both CI results on exact head; resolve any failure and record SHA. Keep PR draft until review; merge only when authorized. Local pilot can use an approved checked branch commit without merging.
- [ ] Local operator/agent: clone fork, check out the reviewed commit in detached HEAD or a local pilot branch; verify git status and git rev-parse HEAD. Use Node 22.13+ or 24+, Python 3.10+ and npm ci.
- [ ] Run npm run check, npm run check:tools, python3 -m unittest discover -s scripts -p test_ls03b_preflight.py -v, npm run check:public, npm run export:public. Run Chromium browser checks with CLEANFRAME_PUBLIC_FONTS=1 npm run check:browser after installing Playwright Chromium. Require exit 0 for every check.
- [ ] Record commit and export SHA-256 from dist/public-export.json; inspect public-font preview with npm run dev:public (localhost:4795/home/). No device operations yet.

## Task 2 — SDK, LAN and read-only device preflight (owner + local agent)

Files: ignored .local/device.json, .local/capabilities.txt and .local/deployment-record.md.

- [ ] Owner: install [official TV SDK](https://developer.samsung.com/smarttv/develop/getting-started/setting-up-sdk/installing-tv-sdk.html), TV Extension and Samsung Certificate Extension on local Mac; local agent can guide/verify installed SDK path and SDB/CLI versions.
- [ ] Owner: determine Mac LAN IPv4 and TV LAN IPv4 from Network Settings/UniFi. Confirm route and narrowly permitted connectivity. Do not guess IPs.
- [ ] Owner: on TV open Home -> Apps -> App Settings, use remote numeric pad 12345, enable Developer Mode and enter the **Mac's LAN IP**, not the TV IP. Restart per Samsung; if needed after verifying no update is in progress, arrange full power restart. Verify Developer Mode indication. [Official instructions](https://developer.samsung.com/smarttv/develop/getting-started/using-sdk/tv-device.html).
- [ ] Local agent with explicit device authorization: use SDK tools/sdb, connect to TV_IP:26101, verify devices, then capture capability output for that serial:
```sh
mkdir -p .local
chmod 700 .local
SDB="$HOME/tizen-studio/tools/sdb" # replace with verified SDK path
"$SDB" connect "$TV_IP:26101"
"$SDB" devices
"$SDB" -s "$TV_IP:26101" capability > .local/capabilities.txt
python3 scripts/ls03b_preflight.py --model QN55LS03BAFXZA --firmware T-PTMAKUC-1720.7 --capabilities .local/capabilities.txt
```
- [ ] Expected exit 0 and status reported_revision; platform_version 6.5, cpu_arch armv7, architecture 32 (or equivalent core_abi). The screen suffix BT-S is preserved in the local record but not the firmware token passed to preflight. Exit 1 or 2 -> stop and review. If SDB reconnect fails, close Certificate Manager and inspect port 26099 on Mac; verify LAN and TV developer state, never expose WAN ports.

## Task 3 — Owner-specific signing (owner + local agent)

Files: signing.example.json, ignored .local/signing.json, .local/device.json, dist/CleanFrame.wgt.

- [ ] Owner: create Samsung TV certificate profile in Certificate Manager, Public privilege, own author and distributor certificates; sign in and complete MFA personally. Include the target DUID privately. Use [Samsung certificate guide](https://developer.samsung.com/smarttv/develop/getting-started/setting-up-sdk/creating-certificates.html). If required by SDK, permit app installation on the connected TV in Device Manager.
- [ ] Create a Samsung TV Web project with SDK wizard; record generated ten-character package ID and full application ID. Never reuse upstream identity. Copy signing.example.json to .local/signing.json and replace SDK path, profile and both IDs; password_file null for SDK-managed access. Save .local/device.json as {"host":"ACTUAL_TV_LAN_IP"} locally, not this placeholder. Verify ignored paths with git check-ignore; restrict local files to owner.
- [ ] Local agent: npm run package; require exit 0, new signed dist/CleanFrame.wgt and validated owner-specific identity. Record SHA-256 using shasum -a 256 dist/CleanFrame.wgt, source SHA and certificate profile name (no secrets). Back up owner author certificate securely; do not upload to Git.
- [ ] If signing fails, do not install stale dist output; inspect profile, DUID, clock and SDK permission. No credentials in logs.

## Task 4 — Install and launch (owner present + authorized local agent)

- [ ] Record existing stock Home, Art Mode, viewing behavior and app inventory locally. Owner confirms TV idle and approves installation.
- [ ] Run npm run tv:install; require install completed and exact owner app ID present. The upstream wrapper uses vd_appinstall and checks package identity, matching the reported LS03B installation path.
- [ ] Run npm run tv:launch; observe actual launcher on screen. If wrapper fails, inspect logs and use official SDK Device Manager installation only after understanding result. No retry loop, no native helper.
- [ ] Owner: pin the launcher to Samsung Home if supported; otherwise launch manually from Apps. Keep stock Home available.

## Task 5 — Physical acceptance and rollback (owner + local agent)

Record each result pass/fail/not tested locally, with reproduction steps. Test both Dock and List labels, rounded focus, D-pad/OK/Back, Settings, reorder/persistence, launch Netflix/YouTube/Apple TV if installed, HDMI inputs, actual visible Samsung Home and Settings (not only SDK callback), Art Mode entry/exit from launcher and streaming, short Power/standby resume, full cold boot separately. Stock Home button should still go to Samsung Home; this is expected, not a failure. Test rollback through supported SDK/device app removal for only the exact owner package; preserve unrelated apps/settings and verify stock Home, Art Mode and playback. Reinstall reviewed signed package only after owner approves if rollback test removed it. If anything fails, stop, record and open scoped fix; do not bypass guards.

## Task 6 — Operationalize only after physical acceptance

- [ ] Agent: document sanitized acceptance in PR, review and merge if authorized; version/tag accepted commit only after review. No public release of personal signed package.
- [ ] Owner: decide whether to disable developer mode after pilot; confirm launcher still works and record steps to re-enable when updating. Keep SDK, signing identity and local device record backed up securely.
- [ ] Separate follow-up: design Ansible/Semaphore maintenance on a dedicated trusted LAN runner with narrowly scoped TV access, immutable reviewed package, explicit install approval, checksum and owner identity checks, no autonomous restarts. GitHub Actions stays offline. Native Home/Art Mode service research is separate and requires exact firmware-specific recovery, owner approval and tests.
