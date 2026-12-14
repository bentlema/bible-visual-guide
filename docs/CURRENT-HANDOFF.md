# Current handoff — Visual Bible Guide

Owner decisions verified December 14, 2026 at 11:55 MST against [the reviewed main commit](https://github.com/bentlema/bible-visual-guide/commit/e25b007f50efb639586cf8b1ffe19dc8d1fd4a52) and [successful validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49359654101). Continue independent first portraits on the hourly Coordinator.

## Production and owner review

Mark approved all 24 pending v1 likenesses in the three linked groups on December 14. Coverage is **131 of 387** distinct people. All portraits on these sheets have decisions. The ledger at the reviewed commit holds 117 saved attempts. The approval covers only the listed originals. Keep Simeon v2 approved and historical v1 unapproved.

- [Hazarmaveth through Diklah](../production/portraits/keys/20261214-eber-diklah/owner-decisions.json) adds five. [Eber through Sheleph](../production/portraits/keys/20261214-eber-sheleph/owner-decisions.json) were already counted.
- [Obal through both Nahors](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/owner-decisions.json) adds ten.
- [Haran through Shinab](../production/portraits/keys/20261214-haran-shinab/owner-decisions.json) adds nine.

## Current foreground production

Verified December 14 at 13:11 MST on [main](https://github.com/bentlema/bible-visual-guide/commit/a84bba0a3ea3a8505b960149bba3e9e8579064b4). Three directly addressed workers saved 9 of 9 dispatches with dispatch-specific recovery checkpoints. All three calls overlapped in each round, by 7.1, 5.2 and 11.3 seconds respectively. No interruptions or repeat calls. The ledger contains 135 saved attempts.

The [new full-resolution keys and comparison](../production/portraits/keys/20261214-benammi-kemuel/README.md) and [exact fingerprints](../production/portraits/keys/20261214-benammi-kemuel/receipt.json) cover benammi, sarahs-mother, abrahams-mother, abimelechs-wife, ishmaels-wife, phichol-abraham, huz, buz, kemuel. These and the [nine Shemeber through Moab](../production/portraits/keys/20261214-shemeber-moab/README.md) await Mark's decisions (18 total). Approved coverage remains 131 of 387.

- benammi, sarahs-mother, abrahams-mother · [charge](https://github.com/bentlema/bible-visual-guide/commit/5d147c5901dae065b854c52d4cbb905833793c04) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/941c30e516b1d0477a51f86e7b00da49c852c0ba)
- abimelechs-wife, ishmaels-wife, phichol-abraham · [charge](https://github.com/bentlema/bible-visual-guide/commit/3356a2b8f24243d4c1ed76ec0fb9f005d10bca84) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/1842525e56fdb09ed78bee6cd469f809b1d635b6)
- huz, buz, kemuel · [charge](https://github.com/bentlema/bible-visual-guide/commit/2a24ffa760b1555bb0198cd4855b42bac4b1ec4c) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/a84bba0a3ea3a8505b960149bba3e9e8579064b4)

The throughput script verified 102 original versions across 101 people in the past 24 hours, 56 in six hours, 9 in one hour and 88 since Boise midnight. The 24-hour total is 2 above 100 and 198 below 300.

Occurrence 0057ee9c-2a48-832f-b7b5-b98547025f5a was in progress at takeover. The preceding completed result matches 3ad1a30e-7050-8322-81a8-4392f3ee00fa and its nine published receipts through Moab. The hourly Coordinator remains active.

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates at this save are **aram-son-of-kemuel, chesed, hazo, pildash, jidlaph, bethuel, reumah, tebah, gaham**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

## Decisions and worker status

Mark authorized optimization, scheduler diagnosis, the live two-worker trial and expansion to three on December 14. [PR #30](https://github.com/bentlema/bible-visual-guide/pull/30) and [PR #31](https://github.com/bentlema/bible-visual-guide/pull/31) merged at 96a24581. [PR #32](https://github.com/bentlema/bible-visual-guide/pull/32) adds verified production counts. No provider, billing or schedule change.

000003 remains active hourly. Two earlier failures after roughly 30 minutes were followed by actual GitHub saves. The scheduler supplied no matching failure explanation. Inspect exact result IDs and publication evidence before any restart. [Measurements and operating guidance](PORTRAIT-CI.md). A/B and the scheduled reviewer finished. C and Watchdog remain paused. This occurrence used directly addressed foreground workers.

## Limits and isolated recovery

Sabtah’s [published charge](https://github.com/bentlema/bible-visual-guide/commit/05d2bf40ef85c0458e2c910c9f224aff56efc672) precedes a receiving-process failure during CI exchange. No native call was made. Its charge stays isolated. [Exact manual recovery packet](../production/portraits/incidents/batches/20261214-sabtah-dedan-son-of-raamah/manual-recovery.md).

Aram son of Shem’s published charge is isolated. The receiver read an extra empty response during charge CI and exited before native generation. [Charge, exact prompt and manual recovery](../production/portraits/incidents/batches/20261214-aram-mash/manual-recovery.md). The corrected receiver emits exactly one JSON line per exchange.

Use native image generation only. Numerical capacity is recorded as **unknown** when not exposed and is not a prerequisite; respect real reported restrictions. Stay within the existing finite Genesis/Exodus first-candidate authorization. No storage, provider or billing change.

The narrative queue remains disabled with its existing finite-100 cast-approval gate. Only dependent artwork waits for each character's approved exact version.

Tubalcain stays charged and recover-only. Never retry an uncertain call or erase a charge to clear a worker. A failed invocation retains saved progress and the affected charge; its unused suffix stays unassigned. When actual service/ownership conditions allow, a fresh invocation can take other identities. Provide Mark's approved manual-recovery packet when needed: exact pinned prompt, identity/version, Scripture reference, required original filename, upload instructions and concrete Git commands. Recover an existing returned original instead of requesting another generation.

PR #31 supersedes the overlapping publication design in draft PR #26. PR #22's Watchdog design remains deferred. Neither is a prerequisite for serial portrait production.

## Artistic continuity and durable history

Preserve immutable KJV PCE `source/data/TEXT-PCE.txt`, SHA-256 `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`, the approved richer watercolor/engraved-pen style, natural anatomy, visibly distinct identities and realistic age stages. Distinguish Scripture from artistic choices. Keep exact prompts, profile versions, originals, checksums and review histories. Only Mark approves likenesses.

[Earlier full handoff](https://github.com/bentlema/bible-visual-guide/blob/6fda0b4968da91c476adbd9f2058cffc217bee75/docs/CURRENT-HANDOFF.md) retains all pilot history, previous decisions and evidence. Read current decisions first; do not restore historical ledgers or reopen finished pauses.

## Maintenance

The Coordinator owns this rolling snapshot and updates it after material production, authorization or scheduling changes, including partial/failure outcomes, and before handoff. Include the inspected source SHA, verified timestamp, actual evidence and next eligible work. Preserve history in Git and receipts instead of appending a transcript. Workers publish ordinary receipts without a per-image handoff gate. Use expected-head non-force publication and preserve newer work.

New conversation: “Resume the Visual Bible Guide at https://github.com/bentlema/bible-visual-guide. Read live docs/CURRENT-HANDOFF.md and AGENTS.md, reconcile existing tasks, and continue independent portraits while owner reviews accumulate.”
