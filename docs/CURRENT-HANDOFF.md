# Current handoff — Visual Bible Guide

## Production and owner review

**248 of 387 distinct people have approved likenesses.** At 02:24 MST December 15, Mark approved the nine Mezahab–man at Shechem v1 originals. [Exact decisions](../production/portraits/keys/20261215-mezahab-man-at-shechem/owner-decisions.json). Mark approved the nine displayed Bilhan–Husham v1 originals at 23:24 MST December 14. [Exact decisions](../production/portraits/keys/20261214-bilhan-husham/owner-decisions.json). At 22:38 MST on December 14, Mark approved 45 v1 originals in five packets. [jetur-hamor](../production/portraits/keys/20261214-jetur-hamor/owner-decisions.json) · [shechem-teman](../production/portraits/keys/20261214-shechem-teman/owner-decisions.json) · [omar-mizzah](../production/portraits/keys/20261214-omar-mizzah/owner-decisions.json) · [seir-alvan](../production/portraits/keys/20261214-seir-alvan/owner-decisions.json) · [manahath-cheran](../production/portraits/keys/20261214-manahath-cheran/owner-decisions.json). Simeon v2 is approved. His v1 remains historical.

## Current foreground production

At 02:10 MST December 15, three directly addressed workers had saved 9 exact v1 originals from 9 dispatches. All three rounds completed without interruption. Each original has a separate recovery ref. Mark approved all nine at 02:24 MST. [Full-resolution comparison and individual keys](../production/portraits/keys/20261215-mezahab-man-at-shechem/README.md) · [Original, receipt and recovery fingerprints](../production/portraits/keys/20261215-mezahab-man-at-shechem/receipt.json).

| People | Charge | Originals and receipts |
| --- | --- | --- |
| mezahab, alvah, jetheth | [8c6be8e4](https://github.com/bentlema/bible-visual-guide/commit/8c6be8e418c24c29c113f670f127701916380072) | [7fc6b0f6](https://github.com/bentlema/bible-visual-guide/commit/7fc6b0f631aa2e31df7a4220d7e11c1d1fb49180) |
| elah, pinon, mibzar | [5980f273](https://github.com/bentlema/bible-visual-guide/commit/5980f273fad00dfe6f2ed36436149973c56878b6) | [15db98cb](https://github.com/bentlema/bible-visual-guide/commit/15db98cb116a86ead98f679c00164533a23086f5) |
| magdiel, iram, man-at-shechem | [08b33a06](https://github.com/bentlema/bible-visual-guide/commit/08b33a0661051974f10258fdd937a84d94741a0a) | [24b5e45c](https://github.com/bentlema/bible-visual-guide/commit/24b5e45cb9453dff6841e3d1db6dae21f52d1d48) |

The full-checkout throughput script verified 189 distinct people in the last 24 hours (89 above 100 and 111 below 300), 48 originals in six hours, 12 in one hour and 18 since Boise midnight. Measurement at 02:10 MST December 15 on [24b5e45c](https://github.com/bentlema/bible-visual-guide/commit/24b5e45cb9453dff6841e3d1db6dae21f52d1d48). Actual numerical provider capacity was unknown.

Occurrence `e7e1baac-52ac-8330-ab26-c5414b0f1676` completed and its result matched the [nine published Mezahab–Shechem receipts](../production/portraits/keys/20261215-mezahab-man-at-shechem/receipt.json). The preceding completed occurrence `ce5b8c68-f880-8325-8577-8ab799622cfc` matched [057faf92](https://github.com/bentlema/bible-visual-guide/commit/057faf92bcbcddf73147aa500c420db1c4aea7ac). That occurrence saved nine of nine Hadad–Matred originals. Those nine await review. Matred v1 depicts a bearded man. Check the reading of Genesis 36:39 and 1 Chronicles 1:50 before using that likeness in dependent work. [Prior review packet](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/README.md).

## Earlier worker trials

| Foreground workers | Saved | Rounds with every call overlapping | First charge to last save | Mean generation |
| --- | ---: | ---: | ---: | ---: |
| Two | 10 of 10 | 5 of 5 | 10m 43s | 19.6 s |
| Three | 9 of 9 | 3 of 3 | 7m 04s | 19.6 s |

All 19 original fingerprints are distinct. Each return was checkpointed on its own recovery ref before the shared save. Neither trial needed a repeat call. [Pair evidence](../production/portraits/keys/20261214-obal-nahor-brother-of-abraham/trial.json) · [Combined timing and receipt evidence](../production/portraits/keys/20261214-haran-shinab/trial.json). Trial duration excludes admission, key publication and idle time. The 16 charge and save CI jobs took 156.2 seconds in total, or 8.2 seconds per saved original, versus 430.4 in the earlier serial sample. This metric is runner time, excluding queuing and the full checks on admissions and code changes.

## Next eligible work

The next eligible first candidates are **potiphar, hirah, shuah-father-of-judahs-wife, judahs-wife, er, onan, shelah, tamar, tamars-father**. Recheck live main before claiming. Keep [continuous first portraits](CONTINUOUS-PORTRAIT-PRODUCTION.md) moving while reviews accumulate. Prefer the [reviewed foreground workers](FOREGROUND-WAVES.md) with fresh disjoint admissions, verified holds, direct worker delivery and one publisher. Use the serial driver if the runtime cannot support parallel returns. Do not rearm old scheduled workers or reuse the trial admissions. Process owner decisions between transactions. Preserve the full-size labeled keys and comparison sheets.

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
