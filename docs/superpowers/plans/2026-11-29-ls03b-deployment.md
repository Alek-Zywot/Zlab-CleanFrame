# LS03B CleanFrame deployment implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Install an owner-signed, standalone CleanFrame launcher on a 2022 Samsung Frame without disrupting Samsung Home, Art Mode or existing apps.

**Architecture:** Prefer disposable Docker jobs on a trusted Zlab Linux amd64 runner for build, signing and deployment, with interactive official Samsung certificate provisioning. Retain the reviewed Mac SDK route as fallback; validate exact device capabilities before installation. Keep all credentials and addresses local; no cloud runner contacts the TV. Native Home changes are not part of this deployment.

**Tech stack:** CleanFrame 0.7.0, ES5 HTML/CSS/JS, Node 22.13+ or 24+, Python 3.10+, Samsung Tizen Studio TV Extension, Samsung Certificate Extension, SDB, GitHub Actions, Docker Compose, Ansible/Semaphore (after acceptance).

**Spec:** [LS03B profile](../../zlab/ls03b.md), [upstream review](../../zlab/upstream-review-2026-11-29.md), [upstream device guide](../../agent-tv-setup-guide.md).

## Confirmed target and readiness (2026-11-29)

- Owner's About This TV screen confirms QN55LS03BAFXZA, software T-PTMAKUC-1720.7, BT-S. This matches the model and firmware in [upstream issue #1 comment](https://github.com/nthnclrk/CleanFrame/issues/1#issuecomment-7165950971), which reports successful standalone installation. Tizen 6.5 and ARMv7/32-bit expected, not yet measured on owner's TV.
- PR #1 head 89695b39ff4c4cc0b007a23739a683ef1649610b: both [Zlab validation](https://github.com/Alek-Zywot/Zlab-CleanFrame/actions/runs/46332980131) and [upstream Check](https://github.com/Alek-Zywot/Zlab-CleanFrame/actions/runs/46332980215) passed. New commits need fresh checks. Draft PR remains unmerged.
- No owner certificate, DUID, LAN IP, SDB capabilities, signed widget or physical acceptance results yet. Do not publish serial, DUID, status code, images or addresses.

## Global constraints

- No native helper, service menu, firmware update/downgrade, root, debloat, startup or physical Home reassignment in initial install. Samsung's SDK docs generally recommend current firmware; this plan intentionally tests the known reported revision first and does not change automatic-update settings without owner approval.
- A CI artifact/checksum does not imply a signed package or hardware acceptance. Use local owner identity and certificate; keep .local/ and dist/ ignored; no keys or credentials in GitHub Actions. Preserve author certificate and app ID for updates.
- Use a supported local SDK environment. Prefer a trusted Linux amd64 Docker runner; use MacBook or supported Linux desktop for interactive certificate provisioning and as a fallback. Verify actual tools, not assumed Apple Silicon or container support.
- No open internet developer ports; restrict TCP 26101 to trusted deployment host as needed. Never bypass VLAN controls; use temporary narrow, reviewed access if needed.
- Stop on any failed gate. No reinstall/factory reset as automatic recovery; no unrelated package deletion.

## Review focus / stop conditions

Wrong target or duplicate capability values -> preflight refuses. Full UI firmware contains BT-S suffix -> record display string locally, pass only explicitly identified firmware token to current preflight. Different firmware -> review rather than treat as matched. Missing/mismatched certificate identity -> no install. SDK callback without visible UI -> not a pass. Art Mode or stock Home failure -> stop and remove only owner app if necessary. Standby and cold boot are distinct observations.

## Preferred execution route — Docker on Zlab

The original local Mac procedure below is the fallback and interactive certificate bootstrap, not the preferred recurring deployment mechanism. A CleanFrame web widget is architecture-neutral HTML/CSS/JS; ARMv7 is the TV target, not a requirement for the container CPU. Use a native Linux amd64 Docker host to avoid emulating the vendor SDK. Proposed placement: an existing trusted amd64 Linux VM on znode1 or znode2 if one is suitable, or a small dedicated Ubuntu VM on Proxmox (initial allocation 2 vCPU, 4 GiB RAM, 20 GiB disk; validate actual SDK/browser footprint). Prefer a single stable runner IP, not zmon1/zmon2 ARM Pis, not the Proxmox hypervisor itself, and not a privileged container. Host selection and live connectivity are not yet verified; do not provision a VM automatically.

### Evidence and decision

- [Samsung TV CLI](https://developer.samsung.com/smarttv/develop/getting-started/using-sdk/command-line-interface.html) documents Web CLI, named certificate profiles, package/sign/install/run/uninstall and explicit profiles.xml paths. [TV SDK installation](https://developer.samsung.com/smarttv/develop/getting-started/setting-up-sdk/installing-tv-sdk.html) and [requirements](https://developer.samsung.com/smarttv/develop/tools/prerequisites.html) document Ubuntu tooling. Docker itself is not an official Samsung-supported target established by these docs.
- [gardner/install-wgt-tizen](https://github.com/gardner/install-wgt-tizen) demonstrates generic Docker WGT deployment, including custom author/distributor P12 certificates. [eskogh/jellyfin-tizen](https://github.com/eskogh/jellyfin-tizen) demonstrates an SDK container with persistent signing state and SDB. These establish useful community precedent, not LS03B CleanFrame validation. Do not run their mutable latest images, default certificates, env passwords, auto-download or uninstall logic. Inspect source and licenses before reusing any code.
- [Docker bridge network](https://docs.docker.com/engine/network/drivers/bridge/) and [port publishing](https://docs.docker.com/engine/network/port-publishing/) explain default outbound masquerading. Developer Mode must use the LAN source IP actually seen by the TV, normally the deployment VM IP with Linux bridge NAT. [Host mode](https://docs.docker.com/engine/network/drivers/host/) removes network namespace isolation; use only as a reviewed fallback if bridge is inadequate.

### Build and trust separation

| Job | Image / network | Inputs and outputs |
| --- | --- | --- |
| Build/test/export | pinned Node 22 LTS (>=22.13) + Python >=3.10 + pinned matching Playwright browser, ordinary bridge for locked dependency install; offline tests/export where practical | reviewed source SHA; public-font unsigned WGT + manifest/checksum, no certs or LAN access |
| Sign | privately built pinned amd64 SDK image; no network after dependency provisioning | approved source SHA, exact owner IDs, locally provisioned cert/profile; signed WGT + private checksum |
| Inspect / install / launch / rollback | same SDK image or slim verified SDB tooling, restricted LAN egress | approved device ID and immutable signed package/checksum, private local preflight record; sanitized result |

Use disposable Compose jobs (`docker compose run --rm ...`), no long-running privileged service, no Docker socket mount and no published SDB ports. Neither GitHub Actions nor the ordinary build container may reach the TV. Store SDK installer only on the private build host if redistribution terms are not established; pin official download versions and verified publisher checksums, base image digests and extension versions. Do not publish the SDK image until license review.

### D1 — Containerized offline build and test (repo agent)

Files to create: `docker/Dockerfile.build`, `docker/.dockerignore` (or Dockerfile-specific ignore file at the applicable context root), `compose.yaml`, `scripts/zlab_build.sh`, `docs/zlab/docker.md`. Modify `.github/workflows/zlab-ls03b.yml` to add a Docker smoke job; keep current native CI as independent control.

- [ ] Write a smoke test that checks Node/Python versions, non-root UID, no signing material or native helper invocation, exact clean source revision, and package/metadata hash; test failure for missing output or invalid metadata.
- [ ] Build the pinned image from reviewed sources. Use npm ci, matching browser binaries and existing public-font checks. Keep source read-only if feasible; if npm/build needs writable files, use an ephemeral checkout/workspace, not the user's source tree. Full git history is necessary for upstream check:public.
- [ ] Compose build job invokes npm run check, npm run check:tools, python3 -m unittest discover -s scripts -p test_ls03b_preflight.py -v, browser checks with CLEANFRAME_PUBLIC_FONTS=1, npm run check:public, npm run export:public. Export only expected unsigned widget/metadata/notices to dedicated output. Do not promise byte-identical zip output across runs unless tested.
- [ ] Verify build can run without certificates, TV IP or network access to TV; check WGT manifest, archive, no private fonts, SHA-256 and provenance; test clean checkout and missing/failed dependency cases. Record exit codes and compare existing native CI.
- [ ] Commit independently reviewable build-container changes.

### D2 — SDK image and certificate bootstrap (repo agent + owner)

Files to create: `docker/Dockerfile.sdk`, `docker/sdk-install.sh`, `docker/SDK-LOCK.md`, `scripts/zlab_sign.sh`, `scripts/test_zlab_container.py`. Extend `compose.yaml` with sign and deployment profiles. Use official Web CLI + TV Extension and required runtime dependencies; no emulator/GUI in recurring image.

- [ ] Audit the official SDK installation workflow, identify compatible Linux amd64 installer and extensions, record URLs, versions and checksums; verify SDB and Tizen CLI run in image as unprivileged user, no missing libraries. Exact version selection and installation remain an implementation gate, not a claim of successful image build.
- [ ] Owner performs one-time Samsung account sign-in/MFA, device DUID selection, certificate profile creation, permit-install step if required, and SDK-generated application identity using official Certificate Manager (Mac or temporary supported Linux desktop VM). If TV Developer Mode is initially set to Mac IP, switch it to the final deployment VM IP and restart before runner testing. Using a temporary GUI VM on the same runner IP may avoid switching, but is optional.
- [ ] Transfer own author.p12, distributor.p12 and associated SDK profile/permit material securely to the deployment host; re-register/import the certificates with the SDK in its Linux environment rather than assuming a Mac profiles.xml with absolute paths or OS keychain entries is portable. Preserve original author certificate. Verify same app identity, DUID registration, profile and certificate validity. If different author/distributor passwords are required and upstream runner cannot handle both, use official SDK-supported saved profile access or fall back to local signing; do not print/pass passwords on command line.
- [ ] Use owner-only persistent directories, e.g. /opt/zlab/secrets/cleanframe/ (0700 parent, 0600 files; actual service UID owns them), with read-only mounts for P12/password input and separate writable SDK profile state. Passwords fetched from approved BWS workflow or local protected file; no .env plaintext, Docker image layers, build args, inspectable env vars, repo or CI logs. Use private encrypted backup and restrict BWS token access; confirm whether existing BWS supports required binary storage before choosing P12 representation. Avoid credential-bearing stdout.
- [ ] Generate ignored .local/signing.json with sdk_path, owner profile, package_id, app_id and password_file pointing to a protected mounted file if necessary. Existing package.py accepts POSIX pty and single optional password; it signs a freshly generated archive from source and validates identity. Use this exact reviewed source SHA rather than treating public export with upstream identity as the owner build. Force public-font overlay by excluding local private font assets from workspace. Require newly produced signed output, expected IDs and SHA-256; fail closed on absent config, stale output, signature/identity mismatch. Upstream default maintainer identity must never be used.
- [ ] Test using fake SDK for absent profile, wrong identity, wrong cert path/permissions, signer nonzero/timeout, stale widget, secret leakage. Test actual SDK signing with owner profile on trusted host, inspect package signatures and record checksum privately. No TV connection in signing container; use network none if confirmed compatible with saved-profile signing.
- [ ] Commit SDK recipe and tests only, not installer binaries or owner material.

### D3 — LAN deployment job (repo agent + owner/local agent)

Files to create: `scripts/zlab_deploy.py`, `scripts/test_zlab_deploy.py`; update `compose.yaml`, `docs/zlab/docker.md`. Do not change upstream native helpers. Prefer existing scripts/tv.py install/launch semantics wrapped by fail-closed preflight and explicit approvals. Deployment wrapper accepts only allowlisted action (info, install, launch, rollback), reviewed source SHA, local target config and expected widget checksum; target addresses and app IDs are not free-form remote commands.

- [ ] Owner reserves VM and TV addresses in UniFi, verifies route and Developer Mode host IP. Permit only runner-to-TV TCP 26101 plus stateful replies, not blanket IoT VLAN access. Normal Docker bridge with outbound NAT is preferred; do not publish 26099/26101 or mount Docker socket. Verify actual source address from packet metadata if needed; if bridge fails, use host network on dedicated VM only after reviewing host firewall and SDB listener bindings.
- [ ] On TV, owner enters Developer Mode and restarts; set runner LAN IP, not a 172.x container bridge IP. Verify SDB tools connect from disposable container, capture capability from explicit serial, compare physical model/firmware record and run ls03b_preflight.py. Unknown/changed firmware or any mismatch blocks installation. Read-only preflight may connect but must not stage native helpers.
- [ ] Before install, require fresh signed checksum and manifest app/package match, exact allowed target, no competing active device task, approved maintenance window, and preflight exit 0. Local lock prevents overlapping SDB operations. Run existing npm run tv:install and tv:launch equivalent Python calls with private device.json; provide a read-only signing config/identity without P12/password mounts for deployment. Inspect resulting app list; report command success separately from visible success. No automatic launch on every install/update unless explicitly requested.
- [ ] Test with fake SDB: unreachable/wrong serial, mismatch firmware/model, corrupt or stale WGT, missing authorization, simultaneous task, push/install failure and misleading success callback; no install/launch command after a failed gate. Rollback selects only configured owner app ID, never stock apps. Do not attempt unattended uninstall if certificate mismatch.
- [ ] On real TV perform Task 5 physical tests, record sanitized evidence and rollback. Retain prior signed approved widget privately; reinstall older version only if platform accepts it, otherwise supported removal/reinstall with owner consent (may lose preferences). No root or Home assignment changes.
- [ ] Commit only generic code and tests. No remote SDK exposure or persistent SDB listener after job.

### D4 — Zlab operational integration (after D1–D3 and initial physical acceptance)

In Zlab-CleanFrame: Dockerfiles, Compose, generic runner interface, pinned source and application validation. In zlab-infra: propose `ansible/roles/cleanframe_deployer` and a maintenance playbook following the actual repo layout/ownership conventions after inspection; do not create a new role or provision VM until that repo is reviewed. In zlab-inventory: sanitized device/firmware, host and version evidence per its privacy policy.

- [ ] Use Semaphore on the trusted Linux runner, not a cloud executor, to invoke an Ansible task for build/sign/install/rollback. Parameterize allowed operation and reviewed version/SHA; require explicit operator approval for install/launch/rollback and no unattended upgrade, reboot or developer-mode toggle. Store BWS secret references, not values; enforce no_log, owner-only mounts, no credential output; lock concurrent operations.
- [ ] Run image pin/secret and ACL checks, mock dry-run showing no mutation, wrong-target/hash fail-closed, backup restore and repeat-install test. Prove CI and unrelated VLAN devices cannot reach SDB. For routine updates, source review -> CI -> signed immutable artifact -> preflight -> manual approve -> install -> physical smoke test, retaining prior artifact.
- [ ] Report version/checksum and sanitized last run status via existing Zlab job/logging tooling. Do not poll/wake the TV or force it out of Art Mode. No always-on container or monitoring exporter required for an on-demand deployment job.

### Proposed operator interface (not implemented)

```sh
docker compose build build
docker compose run --rm build
docker compose --profile sdk build sdk
docker compose --profile sdk run --rm sign
docker compose --profile deploy run --rm deploy info
# Only after owner confirms the TV is idle and the exact signed artifact:
docker compose --profile deploy run --rm deploy install
docker compose --profile deploy run --rm deploy launch
```

The future Compose service names and commands are design contracts, not runnable until implemented. First implement D1 offline; D2 SDK smoke is separate; D3 requires local access and owner consent; D4 is a separate infra PR. If Linux SDK profile import or actual signing fails, use the official Mac signing route and transfer only the verified signed widget to the restricted installer container. If SDB in Docker fails after bridge/host diagnosis, use the original local SDK path; do not relax device firmware guards.

## Original local SDK procedure — fallback and interactive bootstrap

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
- [ ] Separate follow-up: implement D4 above on a dedicated trusted LAN runner with narrowly scoped TV access, immutable reviewed package, explicit install approval, checksum and owner identity checks, no autonomous restarts. GitHub Actions stays offline. Native Home/Art Mode service research is separate and requires exact firmware-specific recovery, owner approval and tests.
