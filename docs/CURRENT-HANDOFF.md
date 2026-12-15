# Current handoff — Visual Bible Guide

## Production and owner review

**283 of 387 distinct people have approved likenesses.** On December 15 Mark approved [eight Hadad–Matred packet members](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/owner-decisions.json) at 05:18 MST and [all nine Potipherah–Jemuel members](../production/portraits/keys/20261215-potipherah-jemuel/owner-decisions.json) at 05:50 MST. Matred v1 remains pending. At 04:23 MST December 15 Mark approved [Tamar’s midwife through Asenath, nine exact v1 originals](../production/portraits/keys/20261215-tamars-midwife-asenath/owner-decisions.json). At 03:46 MST December 15, Mark approved Potiphar through Tamar’s father. [Nine exact v1 decisions](../production/portraits/keys/20261215-potiphar-tamars-father/owner-decisions.json). At 02:24 MST December 15, Mark approved the nine Mezahab–man at Shechem v1 originals. [Exact decisions](../production/portraits/keys/20261215-mezahab-man-at-shechem/owner-decisions.json). Mark approved the nine displayed Bilhan–Husham v1 originals at 23:24 MST December 14. [Exact decisions](../production/portraits/keys/20261214-bilhan-husham/owner-decisions.json). At 22:38 MST on December 14, Mark approved 45 v1 originals in five packets. [jetur-hamor](../production/portraits/keys/20261214-jetur-hamor/owner-decisions.json) · [shechem-teman](../production/portraits/keys/20261214-shechem-teman/owner-decisions.json) · [omar-mizzah](../production/portraits/keys/20261214-omar-mizzah/owner-decisions.json) · [seir-alvan](../production/portraits/keys/20261214-seir-alvan/owner-decisions.json) · [manahath-cheran](../production/portraits/keys/20261214-manahath-cheran/owner-decisions.json). Simeon v2 is approved. His v1 remains historical.

## Current foreground production

Three foreground workers saved 9 v1 originals from 9 dispatches. Each has a separate recovery ref. Mark’s likeness review is pending for these portraits and separately for Matred v1. [Comparison and individual labeled keys](../production/portraits/keys/20261215-jamin-merari/README.md) · [Original and receipt fingerprints](../production/portraits/keys/20261215-jamin-merari/receipt.json).

| People | Charge | Originals and receipts |
| --- | --- | --- |
| jamin, ohad, jachin | [2354691c](https://github.com/bentlema/bible-visual-guide/commit/2354691c979447a541d25a0c39e00770383ea1e4) | [8f16d3e1](https://github.com/bentlema/bible-visual-guide/commit/8f16d3e1b39018a5ddd52909e05d0dea0c589c7a) |
| zohar-son-of-simeon, shaul, shaul-mother | [41c06a64](https://github.com/bentlema/bible-visual-guide/commit/41c06a644fcfebf94b8f8ca26fbec9e86b71ba3b) | [dd0e1520](https://github.com/bentlema/bible-visual-guide/commit/dd0e15208713bd45ebde5b227bc76d1fb809fc43) |
| gershon, kohath, merari | [1d960d33](https://github.com/bentlema/bible-visual-guide/commit/1d960d333ad41559eff01dbc2a5cd4fc02bb2b58) | [6f5efda0](https://github.com/bentlema/bible-visual-guide/commit/6f5efda0208de57f05de4c72f4c89976ed32df78) |

At 06:17 MST on December 15, the full-checkout throughput script verified 205 distinct people in the preceding 24 hours, 105 above 100 and 95 below 300. It verified 9 originals in one hour, 54 in six hours and 54 since Boise midnight. Provider capacity was unknown.

Completed occurrence `95e8be82-d4d0-832b-9096-2b8be4087830` matches the [nine Potipherah–Jemuel receipts](../production/portraits/keys/20261215-potipherah-jemuel/receipt.json). Current occurrence `eb707bdf-5db8-8322-b8a3-8734ed088201` was in progress at inspection. Matred v1 depicts a bearded man. Genesis 36:39 and 1 Chronicles 1:50 call Mehetabel “the daughter of Matred, the daughter of Mezahab.” Keep Matred pending separate confirmation before dependent use.
The roster reviewer noted Jamin’s square jaw and deeper cheek dimple and Jachin’s longer face. Both have short curls, beards and similar smiles. Ohad has swept waves and a narrower jaw. Zohar has a broader jaw and pronounced cheek dimple, while Shaul has a narrower chin and longer face. Jachin’s first Git recovery upload encountered a credential error. The worker published the same bytes through the GitHub connector and verified the recovery ref.
Among Levi’s sons, Kohath has the broadest jaw, Gershon has higher temples and darker curls, and Merari has a narrower chin and lighter curls. All nine image calls returned exactly once.


## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates are **hezron-son-of-pharez, hamul, tola, phuvah, job-son-of-issachar, shimron, sered, elon-son-of-zebulun, jahleel**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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
