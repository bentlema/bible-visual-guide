# Current handoff — Visual Bible Guide

## Production and owner review

**176 of 387 distinct people have approved likenesses.** Mark approved the nine [Ishbak through Eldaah v1 likenesses](../production/portraits/keys/20261214-ishbak-eldaah/owner-decisions.json) on December 14 at 16:21 MST. Mark approved all nine [Thahash through Midian v1 portraits](../production/portraits/keys/20261214-thahash-midian/owner-decisions.json) on December 14 at 15:41 MST. On December 14 at 14:21 MST Mark approved the nine exact [Genesis 22 v1 originals](../production/portraits/keys/20261214-aram-son-of-kemuel-gaham/owner-decisions.json). Aram in this packet is Kemuel’s son. The Shemeber–Moab and Ben-ammi–Kemuel decisions were published at 0393327. Simeon v2 remains approved and v1 remains historical.

## Current foreground production

Verified December 14 at 17:11 MST on [main](https://github.com/bentlema/bible-visual-guide/commit/41bac318a93002398b5d128b9e94e461383d827f). Three foreground workers saved 9 of 9 dispatches. Each return has its own recovery ref. No interruptions or repeat calls. The ledger contains 171 saved attempts.

[Full-resolution comparison and individual keys](../production/portraits/keys/20261214-nebajoth-tema/README.md) and [originals, receipts and recovery refs](../production/portraits/keys/20261214-nebajoth-tema/receipt.json) cover nebajoth, kedar, adbeel, mibsam, mishma, dumah, massa, hadar-son-of-ishmael, tema. All 9 are pending owner review.

The nine Ishbak through Eldaah approvals were recorded in [the approval and admission commit](https://github.com/bentlema/bible-visual-guide/commit/f9122c56e56e84663631327c36124599f4334de3). Coverage remains 176 of 387 distinct people.

nebajoth, kedar, adbeel · [charge](https://github.com/bentlema/bible-visual-guide/commit/6e32f4bc0fa65814ad851c77e2d561ed30affc27) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/e2f2e5bec0ba497862823e9a80dcf7637288a634)

mibsam, mishma, dumah · [charge](https://github.com/bentlema/bible-visual-guide/commit/522c7e4c3dbf5f03323c2940871de9cddd31d91a) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/fb494f4a4967b1f3cf0dbca65e85d5bfdf06a4b0)

massa, hadar-son-of-ishmael, tema · [charge](https://github.com/bentlema/bible-visual-guide/commit/df5a9757f0b60455cda3a35a568b96008a35ad49) · [originals and receipts](https://github.com/bentlema/bible-visual-guide/commit/41bac318a93002398b5d128b9e94e461383d827f)

The throughput script verified 137 versions across 136 people in 24 hours, 63 versions in six hours, 12 in one hour and 124 since Boise midnight. The 24-hour count is 37 above 100 and 163 below 300.

At takeover, occurrence b9680699-28f8-8331-a05c-74a655a23af7 was in progress. Prior occurrence 9dcd8336-d2b0-8328-950c-2e7dbfd62fa6 matched its completed result and all nine Ishbak through Eldaah originals and receipts. The hourly Coordinator remains active.

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates at this save are **jetur, naphish, kedemah, beeri, elon-hittite, jacobs-first-drover, jacobs-second-drover, jacobs-third-drover, hamor**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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
