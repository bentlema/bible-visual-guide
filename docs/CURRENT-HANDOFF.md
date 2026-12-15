# Current handoff — Visual Bible Guide

## Production and owner review

**266 of 387 distinct people have approved likenesses.** At 04:23 MST December 15 Mark approved [Tamar’s midwife through Asenath, nine exact v1 originals](../production/portraits/keys/20261215-tamars-midwife-asenath/owner-decisions.json). At 03:46 MST December 15, Mark approved Potiphar through Tamar’s father. [Nine exact v1 decisions](../production/portraits/keys/20261215-potiphar-tamars-father/owner-decisions.json). At 02:24 MST December 15, Mark approved the nine Mezahab–man at Shechem v1 originals. [Exact decisions](../production/portraits/keys/20261215-mezahab-man-at-shechem/owner-decisions.json). Mark approved the nine displayed Bilhan–Husham v1 originals at 23:24 MST December 14. [Exact decisions](../production/portraits/keys/20261214-bilhan-husham/owner-decisions.json). At 22:38 MST on December 14, Mark approved 45 v1 originals in five packets. [jetur-hamor](../production/portraits/keys/20261214-jetur-hamor/owner-decisions.json) · [shechem-teman](../production/portraits/keys/20261214-shechem-teman/owner-decisions.json) · [omar-mizzah](../production/portraits/keys/20261214-omar-mizzah/owner-decisions.json) · [seir-alvan](../production/portraits/keys/20261214-seir-alvan/owner-decisions.json) · [manahath-cheran](../production/portraits/keys/20261214-manahath-cheran/owner-decisions.json). Simeon v2 is approved. His v1 remains historical.

## Current foreground production

Three directly addressed workers saved 9 exact v1 originals from 9 dispatches. Each has an individual recovery ref. Mark approved all nine. Independent visual review found Pharez and Zerah distinguishable. The chief butler and baker share a pose and linen styling but have distinct faces. [Full-resolution individual keys and comparison](../production/portraits/keys/20261215-tamars-midwife-asenath/README.md) · [Original and receipt fingerprints](../production/portraits/keys/20261215-tamars-midwife-asenath/receipt.json).

| People | Charge | Originals and receipts |
| --- | --- | --- |
| tamars-midwife, pharez, zerah-son-of-judah | [b024eb63](https://github.com/bentlema/bible-visual-guide/commit/b024eb63257a7cb04042ba0e5595baf92b1beb90) | [be083b71](https://github.com/bentlema/bible-visual-guide/commit/be083b71aab4e0ef4db3c9ca50897df9ebcca231) |
| pharaoh-joseph, potiphars-wife, keeper-of-josephs-prison | [13990293](https://github.com/bentlema/bible-visual-guide/commit/139902939aec991acfa6c400f716baaa00d37343) | [389120ec](https://github.com/bentlema/bible-visual-guide/commit/389120ece86dfd69e1ec2fac96d944edfeb8c2a3) |
| chief-butler, chief-baker, asenath | [e7632a23](https://github.com/bentlema/bible-visual-guide/commit/e7632a23f8ccd1d3de15b58ccd3092f874783fa1) | [33dec10f](https://github.com/bentlema/bible-visual-guide/commit/33dec10f92cb57ff83e25c58b14526e924f53afe) |

At 04:12 MST December 15, the full-checkout throughput script verified 196 distinct people in the last 24 hours (96 above 100 and 104 below 300), 45 originals in six hours, 9 in one hour and 36 since Boise midnight. All rounds completed without interruption. Numerical provider capacity was unknown.

Occurrence `c896dfa8-84e4-8320-b751-b43791287339` completed with the nine Tamar’s midwife–Asenath originals at 390d5bd1. The latest completed result matched `55e8c60e-6550-8329-a112-e7c707246bcc` and the [nine Potiphar–Tamar’s father receipts](../production/portraits/keys/20261215-potiphar-tamars-father/receipt.json). The nine earlier [Hadad–Matred portraits](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/README.md) also await review. Matred v1 depicts a bearded man. Both Genesis 36:39 and 1 Chronicles 1:50 call Mehetabel “the daughter of Matred, the daughter of Mezahab.” Keep Matred v1 flagged for owner review before dependent use.

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates are **potipherah, manasseh, ephraim, josephs-steward, hanoch-son-of-reuben, phallu, hezron-son-of-reuben, carmi, jemuel**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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
