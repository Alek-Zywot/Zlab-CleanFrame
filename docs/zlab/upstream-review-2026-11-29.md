# LS03B upstream and fork review — 2026-11-29

Baseline: upstream 0.7.0, commit [845f332](https://github.com/nthnclrk/CleanFrame/commit/845f332d083502fab39be49869052966103b564a). Reviewed GitHub search results (31 issues, 31 PRs, first 100 name/fork search results, which include unrelated repositories); inspected targeted PR descriptions/diffs, contributor branches and device reports. Search is not an exhaustive fork-network audit. No dedicated GitHub Discussions result was located for this upstream; issue/PR threads are the principal evidence. Related community discussion: [CleanYourTV #2223](https://github.com/Gathin23/cleanyourtv/discussions/2223).

## Findings and dispositions

| Source | Evidence and relevance | Decision |
| --- | --- | --- |
| [Issue #1, exact US model](https://github.com/nthnclrk/CleanFrame/issues/1#issuecomment-7165950971) | rein1985 reports self-signed standalone launcher on QN55LS03BAFXZA, T-PTMAKUC-1720.7, Tizen 6.5/ARMv7; native Home untouched. The 43-inch LS03B in the same issue has an unverified getter/setter and potentially empty original Home value. | Primary target evidence; actual owner firmware must be recorded. Do not alter native guard. |
| [Issue #27](https://github.com/nthnclrk/CleanFrame/issues/27) | alexrdzs confirms QN55LS03BAFXZX, Tizen 6.5/ARMv7: signed install, Dock/List, remote Back and preferences; firmware unknown. | Use these as mandatory physical checks; not proof of Home takeover. |
| [PR #10](https://github.com/nthnclrk/CleanFrame/pull/10) | QA75LS03BASXNZ on Chromium 85: explicit CSS edges prevent invisible labels; rounded focus compositor issue. | Rendering fixes incorporated in [#12](https://github.com/nthnclrk/CleanFrame/pull/12); preserve existing implementation, check physical labels and utility focus. |
| [PR #2](https://github.com/nthnclrk/CleanFrame/pull/2), [charlesanim branch](https://github.com/charlesanim/CleanFrame/tree/fix/tizen65-compat-and-native-controls) | QN43Q60B, Chromium 85: CSS, US streaming IDs, slow catalogue, Samsung screens. | #12 incorporates CSS, app IDs and catalogue timeout. Alternative native screen routes were deliberately deferred by upstream. Test visible Samsung Home/settings first; don't blindly import region-specific ATSC menu paths or callbacks that only prove background launch. |
| [PR #11](https://github.com/nthnclrk/CleanFrame/pull/11), [#12](https://github.com/nthnclrk/CleanFrame/pull/12), [#25](https://github.com/nthnclrk/CleanFrame/pull/25) | Older engine spacing, SDK symlink, owner signing, ES5 checks, Tizen 5 floor, HDMI chooser and packaging hygiene. | Already in baseline; no backport needed. Upstream check.py guards against inset and flex gap. |
| [PR #5](https://github.com/nthnclrk/CleanFrame/pull/5), [charlesanim native branch](https://github.com/charlesanim/CleanFrame/tree/fix/native-home-q60b-tizen65) | Q60B owner reports .NET 3.1 helper, Home and cold boot, exact restore on their TV; exact production firmware not established. | Research only; different model/firmware, never reuse helper or widen guard. |
| [PR #59](https://github.com/nthnclrk/CleanFrame/pull/59), [kmmouch/cleanframe-contrib](https://github.com/kmmouch/cleanframe-contrib/tree/qn85b-2022-compat) | QN85B T-PTMDEUC-1720.7: launcher and apps work; Home assignment reported, restore/reapply untested, cold boot resumes aerial. Certificate Manager held local SDB port; network remote key events needed for Developer Mode on this TV. | Incorporate troubleshooting and separate Home vs cold-boot tests; do not import native code. |
| [PR #45](https://github.com/nthnclrk/CleanFrame/pull/45), yoshi5534/CleanFrame | 2020 LS03T default app-control declaration plus separate router/startup experiment; not tested on 6+. | Do not change manifest for LS03B before standalone test; separate experiment if startup becomes necessary. |
| [PR #44](https://github.com/nthnclrk/CleanFrame/pull/44) | Visible settings target for pre-Tizen 6 only. | No benefit on 6.5; monitor upstream. |
| [PR #43](https://github.com/nthnclrk/CleanFrame/pull/43), nathantsmith/CleanFrame | Pin HDMI inputs and name device types; new preferences/assets. | Useful optional feature, not compatibility fix; defer to a separate PR after baseline. |
| [PR #52](https://github.com/nthnclrk/CleanFrame/pull/52), lennartschoch/CleanFrame | USB slideshow; adds filesystem privileges, tested on Tizen 9, larger memory use. | Optional later; do not add privileges to baseline. |
| [Issue #39](https://github.com/nthnclrk/CleanFrame/issues/39), [#37](https://github.com/nthnclrk/CleanFrame/issues/37), [#60](https://github.com/nthnclrk/CleanFrame/issues/60) | Screensaver, personal wallpapers/icons, USB media ideas. | Feature backlog only; native Art Mode already provides artwork display. |

## Adjacent project

[CleanYourTizen LS03B profile](https://github.com/ductu3590/cleanyourtizen/blob/main/profiles/qa55ls03b.json) records a Vietnamese QA55LS03BAKXXV on T-PTMUABC-1720.7: signed standalone launch, D-pad/OK/Back, HDMI selection, failed native settings launches, Home/Power absent from supported keys. Its optional web service has owner-reported return-to-launcher and Art Mode avoidance, with cold-boot limitations and app-visibility quirks. This is not an upstream CleanFrame fork and is not evidence for the US firmware. Consider only as a separate opt-in experiment after stock Art Mode and app transitions are measured. Do not copy its guard service, uninstall tooling, or permissions into the baseline.

## Incorporated build/validation decisions

- Keep upstream web source and identity guards unchanged. Existing baseline already contains useful compatibility code; no legacy fork wholesale merge.
- Add an offline owner-side preflight that checks exact target model and captured SDB platform/architecture, distinguishes the reported firmware from unknown revisions, and never connects to the TV. It does not certify native Home.
- Add fixtures for same model, wrong model, wrong platform/architecture and malformed/duplicate capabilities. Run them in CI.
- Physical checklist: labels at both layouts, rounded focus on all utility buttons, Samsung Home and Settings actually become visible, installed US apps, HDMI, preferences, Art Mode transitions, standby and genuine cold boot separately. Report a successful API callback only as a callback, not visible behavior.
- SDB troubleshooting: if developer mode does not activate, verify remote numeric input, LAN and TV restart. If Mac reconnect fails, close Certificate Manager and inspect the local SDB listener with `lsof -iTCP:26099`; do not kill unrelated processes or open router ports.
- If supported, try stock Autorun Last App settings only as a reversible owner-approved preference; record original values and compare standby with cold boot, Home and Art Mode. An alternative is a manually triggered Home Assistant launch shortcut, not aggressive polling or automatic interruption of streaming/Art Mode.

## Open questions

Owner firmware, actual platform/capabilities, signed installation, observed Samsung destinations, and reliable native Home/startup plus independent exact-value recovery remain unverified. No native changes authorized. The first PR #1 CI run passed both Check and Zlab LS03B validation on f00d528; subsequent changes require new CI.
