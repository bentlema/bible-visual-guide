# Current handoff — Visual Bible Guide

## Production and owner review

**185 of 387 distinct people have approved likenesses.** Mark approved the nine Nebajoth–Tema v1 originals on December 14 at 17:23 MST. [Exact decisions](../production/portraits/keys/20261214-nebajoth-tema/owner-decisions.json) · [Publication](https://github.com/bentlema/bible-visual-guide/commit/d2984e3fc1a56f5637bb405986418c69f3b2158f). Simeon v2 is approved. His v1 remains historical.

## Current foreground production

On December 14, three foreground workers dispatched and saved nine first portraits in three rounds. The ledger contains 180 saved attempts. At 18:22 MST the nine new v1 likenesses awaited Mark’s review. [Full-resolution comparison and individual keys](../production/portraits/keys/20261214-jetur-hamor/README.md) · [Originals, receipts and recovery references](../production/portraits/keys/20261214-jetur-hamor/receipt.json).

| People | Published charge | Saved originals and receipts |
| --- | --- | --- |
| Jetur, Naphish, Kedemah | [bf9f70a](https://github.com/bentlema/bible-visual-guide/commit/bf9f70abe1cbbb8d5b82a065d457da051429c33d) | [0a6d10f](https://github.com/bentlema/bible-visual-guide/commit/0a6d10f1c993fb1ba7bd1abfea3d70445aba9353) |
| Beeri, Elon the Hittite, Jacob’s first drover | [41f4e70](https://github.com/bentlema/bible-visual-guide/commit/41f4e70993bf72abad18200b9fb36bd418067ff3) | [d606f75](https://github.com/bentlema/bible-visual-guide/commit/d606f75c7e9ea1bcb3d96da1920c1beaa7071f2c) |
| Jacob’s second drover, Jacob’s third drover, Hamor | [173f56d](https://github.com/bentlema/bible-visual-guide/commit/173f56d0566c33d593ab04a976e0fed880a60b81) | [f208da8](https://github.com/bentlema/bible-visual-guide/commit/f208da85fd732cf00a157eaabe2a1d107a5bfb18) |

The local executor disconnected during the final round. Each worker retained its returned original. The Coordinator verified each recovery blob against its worker’s SHA-256, byte count, dispatch and prompt, and published the final three originals and receipts in one expected-head transaction. [Exact save validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49437416348) passed. All nine dispatches have one original each. No calls were repeated.

Throughput at 18:22 MST was **146 versions across 145 people in 24 hours**, 54 in six hours, nine in one hour and 133 since Boise midnight. The 24-hour count was 46 above 100 and 154 below 300. The Python report ran on the full checkout at takeover. After the disconnect, the Coordinator reconciled unchanged baseline rows and the nine new original/receipt pairs at the [final save](https://github.com/bentlema/bible-visual-guide/commit/f208da85fd732cf00a157eaabe2a1d107a5bfb18), using the script’s time windows.

At takeover, occurrence `ce22c8ab-49e8-8328-859b-dd1fc7cf92dd` was in progress. The preceding completed occurrence `b9680699-28f8-8331-a05c-74a655a23af7` matched its result and nine Nebajoth–Tema receipts. The Coordinator remains enabled hourly.

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates at this save are **shechem, rachels-midwife, benjamin, eliphaz, reuel-son-of-esau, jeush, jaalam, korah-son-of-esau, teman**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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

December 14, 2026 · [Genesis 2–3 Eden studies and art direction](../art-direction/future-scenes/genesis-02-eden.md). Mark prefers relaxed scenes of Adam and Eve enjoying waterfalls, lakes and rivers. Give Eve a lean, athletic adult build and leave natural navels alone. Check limb placement on the finished paintings, especially bent knees and raised arms. The private review set covers all 12 reading-map scenes with 12 variations each. White-gold light represents the LORD. Review individual works by scene and variation number. These studies remain outside the production queue.

On December 14, 2026, Mark set aside [David and Bathsheba at dusk](../art-direction/future-scenes/2-samuel-11.md) for review when the guide reaches **2 Samuel 11:2–3**. Revisit the saved original with him, preserving Bathsheba’s form, color and lighting. This concept remains outside the active queue.

Preserve immutable KJV PCE `source/data/TEXT-PCE.txt`, SHA-256 `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`, the approved richer watercolor/engraved-pen style, natural anatomy, visibly distinct identities and realistic age stages. Distinguish Scripture from artistic choices. Keep exact prompts, profile versions, originals, checksums and review histories. Only Mark approves likenesses.

[Earlier full handoff](https://github.com/bentlema/bible-visual-guide/blob/6fda0b4968da91c476adbd9f2058cffc217bee75/docs/CURRENT-HANDOFF.md) retains all pilot history, previous decisions and evidence. Read current decisions first; do not restore historical ledgers or reopen finished pauses.

## Maintenance

The Coordinator owns this rolling snapshot and updates it after material production, authorization or scheduling changes, including partial/failure outcomes, and before handoff. Include the inspected source SHA, verified timestamp, actual evidence and next eligible work. Preserve history in Git and receipts instead of appending a transcript. Workers publish ordinary receipts without a per-image handoff gate. Use expected-head non-force publication and preserve newer work.

New conversation: “Resume the Visual Bible Guide at https://github.com/bentlema/bible-visual-guide. Read live docs/CURRENT-HANDOFF.md and AGENTS.md, reconcile existing tasks, and continue independent portraits while owner reviews accumulate.”
