# Current handoff — Visual Bible Guide

## Production and owner review

**185 of 387 distinct people have approved likenesses.** Mark approved the nine Nebajoth–Tema v1 originals on December 14 at 17:23 MST. [Exact decisions](../production/portraits/keys/20261214-nebajoth-tema/owner-decisions.json) · [Publication](https://github.com/bentlema/bible-visual-guide/commit/d2984e3fc1a56f5637bb405986418c69f3b2158f). Simeon v2 is approved. His v1 remains historical.

## Current foreground production

Three foreground workers saved 9 first portraits from 9 published dispatches without interruption. Each original was checkpointed under its own recovery reference before publication on main. The ledger now contains 216 saved attempts.

Mark has 45 portraits to review across five packets. [Manahath through Cheran](../production/portraits/keys/20261214-manahath-cheran/README.md), [Seir through Alvan](../production/portraits/keys/20261214-seir-alvan/README.md), [Omar through Mizzah](../production/portraits/keys/20261214-omar-mizzah/README.md), [Shechem through Teman](../production/portraits/keys/20261214-shechem-teman/README.md), and [Jetur through Hamor](../production/portraits/keys/20261214-jetur-hamor/README.md). [New originals, receipts and recovery references](../production/portraits/keys/20261214-manahath-cheran/receipt.json).

| People | Published charge | Saved originals and receipts |
| --- | --- | --- |
| Manahath, Ebal, Shepho | [7c8b1f8](https://github.com/bentlema/bible-visual-guide/commit/7c8b1f8a4039fabfbc449d98fdd4e942256053cf) | [daddc9f](https://github.com/bentlema/bible-visual-guide/commit/daddc9f7c835a174c9e682a34c5ce634c394891d) |
| Onam, Ajah, Hemdan | [cfb50da](https://github.com/bentlema/bible-visual-guide/commit/cfb50da1e96a63db0117cef9ac8bd52b7789beab) | [f29cb57](https://github.com/bentlema/bible-visual-guide/commit/f29cb57707699def469021ec914405b7e076af06) |
| Eshban, Ithran, Cheran | [a453441](https://github.com/bentlema/bible-visual-guide/commit/a4534417117d4c1a7b97075be4d43b377d1b7012) | [10f4749](https://github.com/bentlema/bible-visual-guide/commit/10f4749372eab70f7c64b3771fc6a443d0735e24) |

At December 14 at 22:13 MST, the full-checkout throughput script verified **178 versions across 178 people in 24 hours**, 54 in six hours, 9 in one hour and 169 since Boise midnight. The 24-hour count is 78 above 100 and 122 below 300.

The roster was admitted from [8f505ebe](https://github.com/bentlema/bible-visual-guide/commit/8f505ebe7985ce7af35ff116b0446283d55e7594). At takeover, occurrence `e18350ca-f3d8-832c-a8f3-ae3397c93da0` was in progress. Preceding completed occurrence `092590b1-dbb8-8321-8d92-eb4ab7ef9790` matched its result and nine Seir–Alvan receipts. The hourly schedule is active.

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates at this save are **bilhan, zaavan, akan, uz-son-of-dishan, aran, bela-king-of-edom, beor-father-of-bela, jobab-king-of-edom, husham**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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
