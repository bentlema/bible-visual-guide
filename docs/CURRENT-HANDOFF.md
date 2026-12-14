# Current handoff — Visual Bible Guide

Verified December 13, 2026 at 23:31 MST at published production head `97dfdc96310f82df63d2eaf0b7c0f5dc038efc1b`. GitHub main is authoritative.

## Current production

Five independent first candidates were charged individually, rendered once each and saved with exact originals and receipts. Each charge and save passed push validation before advancement. [Admission and independent review](../production/portraits/incidents/batches/20261214-levi-gad/admission.json) · [Final save CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49227234046) · [Full-resolution individual keys](../production/portraits/keys/20261214-levi-gad/) · [Comparison sheet](../production/portraits/keys/20261214-levi-gad/comparison-key.jpg) · [Independent visual review](../production/portraits/keys/20261214-levi-gad/visual-review.md).

| Pending likeness | Original SHA-256 | Saved receipt |
| --- | --- | --- |
| [Levi v1](../production/portraits/originals/levi.png) | `f472142b11c58a9ec398bad93a7a539af2ebe5f5b4573b179b5c7a8a8a58cecd` | [Receipt](../production/portraits/receipts/levi-2e3c9e0a94025bc4bfdc633fd752fe03.json) |
| [Judah v1](../production/portraits/originals/judah.png) | `c38699c57dcb5a19b3edee835890e694cc1fd1fddf1ce605833dd5ad9b3b2ccb` | [Receipt](../production/portraits/receipts/judah-8d6464f204059081cb7db0b4365174ea.json) |
| [Dan v1](../production/portraits/originals/dan.png) | `346c3ed9e15a3fe5dabb023d83c4aa049686b2011fc7af09a28a1ff83073e0ce` | [Receipt](../production/portraits/receipts/dan-0f80191616bfff6b2afdd848cd34b5c5.json) |
| [Naphtali v1](../production/portraits/originals/naphtali.png) | `c032be1cd35eccd7cf933a7d5d41df910b4cf80a801e8dbf5abcfbd38c5c928b` | [Receipt](../production/portraits/receipts/naphtali-a8e36989279fa6cd3f9551e37814f1e0.json) |
| [Gad v1](../production/portraits/originals/gad.png) | `3ac8955da21f7b5316c27f111e7276729712109673dfe3cfe8063479652cb307` | [Receipt](../production/portraits/receipts/gad-15579810ceda831844f9de8f895bddb1.json) |

The ledger contains 43 saved attempts, one spent Isaac attempt and one unresolved Tubalcain dispatch. The 45 assignments represent 44 of 373 manifest identities. 329 identities remain unassigned. There was no new isolated failure in this batch.

## Next eligible work

The live selector returned **Asher, Issachar, Zebulun, Dinah, Joseph** after Gad's save. Refresh the selector before charging. Compare Asher against Gad when his first portrait is available, then assemble the ten-person comparison group. Pending owner reviews and correction requests hold only dependent artwork. [Owner direction](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119) · [Reviewed serialized procedure](CONTINUOUS-PORTRAIT-PRODUCTION.md).

## Decisions and worker status

52 distinct identities have recorded owner approval at this checkpoint. Bilhah is finished. [Zilpah v1](../production/portraits/keys/jacob-household-trial/owner-decisions.json), [Reuben v1 and Simeon v2](../production/portraits/keys/simeon-v2-review/owner-decisions.json) have exact-version approvals. Preserve the historical unapproved Simeon v1.

000003 was verified active on its hourly schedule during this batch. Actual worker readbacks showed A and B finished with the historical Tubalcain/Lamech holds, Reviewer finished, C and Watchdog paused. The independent batch reviewer worked in the foreground session. Actual production is evidenced by the five saved receipts above. Narrative release remains disabled.

## Limits and isolated recovery

Use native image generation only. Numerical capacity is recorded as **unknown** when not exposed and is not a prerequisite; respect real reported restrictions. Stay within the existing finite Genesis/Exodus first-candidate authorization. No storage, provider or billing change.

The narrative queue remains disabled with its existing finite-100 cast-approval gate. Only dependent artwork waits for each character's approved exact version.

Tubalcain stays charged and recover-only. Never retry an uncertain call or erase a charge to clear a worker. A failed invocation retains saved progress and the affected charge; its unused suffix stays unassigned. When actual service/ownership conditions allow, a fresh invocation can take other identities. Provide Mark's approved manual-recovery packet when needed: exact pinned prompt, identity/version, Scripture reference, required original filename, upload instructions and concrete Git commands. Recover an existing returned original instead of requesting another generation.

PR #26 is a separate optional concurrency improvement. PR #22's Watchdog design remains deferred. Neither is a prerequisite for serial portrait production.

## Artistic continuity and durable history

Preserve immutable KJV PCE `source/data/TEXT-PCE.txt`, SHA-256 `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`, the approved richer watercolor/engraved-pen style, natural anatomy, visibly distinct identities and realistic age stages. Distinguish Scripture from artistic choices. Keep exact prompts, profile versions, originals, checksums and review histories. Only Mark approves likenesses.

[Earlier full handoff](https://github.com/bentlema/bible-visual-guide/blob/6fda0b4968da91c476adbd9f2058cffc217bee75/docs/CURRENT-HANDOFF.md) retains all pilot history, previous decisions and evidence. Read current decisions first; do not restore historical ledgers or reopen finished pauses.

## Maintenance

The Coordinator owns this rolling snapshot and updates it after material production, authorization or scheduling changes, including partial/failure outcomes, and before handoff. Include the inspected source SHA, verified timestamp, actual evidence and next eligible work. Preserve history in Git and receipts instead of appending a transcript. Workers publish ordinary receipts without a per-image handoff gate. Use expected-head non-force publication and preserve newer work.

New conversation: “Resume the Visual Bible Guide at https://github.com/bentlema/bible-visual-guide. Read live docs/CURRENT-HANDOFF.md and AGENTS.md, reconcile existing tasks, and continue independent portraits while owner reviews accumulate.”
