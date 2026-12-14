# Current handoff — Visual Bible Guide

Verified December 14, 2026 at 05:21 MST against the [latest portrait save](https://github.com/bentlema/bible-visual-guide/commit/665b4badfe112134db3218dd85fdc9358bd32b2a) and [successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49284304930).

## Current production and owner review

Five newly saved first portraits await Mark’s review. Each has a hash-verified original and a receipt tied to its published attempt. The [admission](../production/portraits/incidents/batches/20261214-cush-havilah-son-of-cush/admission.json) is consumed.

Open the [comparison sheet](../production/portraits/keys/20261214-cush-havilah-son-of-cush/comparison-key.jpg), [individual labeled keys](../production/portraits/keys/20261214-cush-havilah-son-of-cush/README.md), [visual review](../production/portraits/keys/20261214-cush-havilah-son-of-cush/visual-review.md), or [checksum index](../production/portraits/keys/20261214-cush-havilah-son-of-cush/receipt.json).

| Identity | Original SHA-256 | Receipt |
| --- | --- | --- |
| [Cush](../production/portraits/originals/cush.png) | `1deace4e535d11ae30117af52d39d4553727f0dd33273922718b1e656425fe5b` | [Receipt](../production/portraits/receipts/cush-331223531862f543f61a6b6e7479fc19.json) |
| [Mizraim](../production/portraits/originals/mizraim.png) | `001aaaac88152282101af8d87f4eb828ebc5a05e324f2a97ebf808560bcae680` | [Receipt](../production/portraits/receipts/mizraim-8a52e43428644b2b0c972562a65d1542.json) |
| [Phut](../production/portraits/originals/phut.png) | `9df9744afdb691b31982d43f639dc92d8b4af8a35b398b15d2e69a603b8efb7c` | [Receipt](../production/portraits/receipts/phut-5203f488e1ba36f3ef6e794225df7784.json) |
| [Seba](../production/portraits/originals/seba.png) | `b0f7613ef83f8ed373f1087843d21d24933670dd0c38b8dc857e493e7df9d46a` | [Receipt](../production/portraits/receipts/seba-48ba124f9cfebb9c156e353aca912e0a.json) |
| [Havilah Son Of Cush](../production/portraits/originals/havilah-son-of-cush.png) | `ec332deca761a251958c86f019f8b4ca207a0c2dc7c73eea2ded102d108759ab` | [Receipt](../production/portraits/receipts/havilah-son-of-cush-315b981d65ced018de92e51825195c05.json) |

Thirty-five recent candidates await individual likeness decisions. The preceding thirty portraits are in [Madai through Tarshish](../production/portraits/keys/20261214-madai-tarshish/comparison-key.jpg), [Naamah through Magog](../production/portraits/keys/20261214-naamah-magog/comparison-key.jpg), and [Levi through Joseph](../production/portraits/keys/20261214-levi-joseph/comparison-key.jpg).

The ledger contains 73 saved attempts. All five originals were preserved. Isaac’s historical spent attempt and Tubalcain’s unresolved dispatch remain charged.

## Next eligible work

The live selector returned **sabtah, raamah, sabtecha, sheba-son-of-raamah, dedan-son-of-raamah**. Recheck assignments and continue the [serialized procedure](CONTINUOUS-PORTRAIT-PRODUCTION.md).

## Decisions and worker status

52 distinct identities have recorded owner approval at the last owner-decision checkpoint. Bilhah is finished. [Zilpah v1](../production/portraits/keys/jacob-household-trial/owner-decisions.json), [Reuben v1 and Simeon v2](../production/portraits/keys/simeon-v2-review/owner-decisions.json) have exact-version approvals. Preserve the historical unapproved Simeon v1.

000003 was verified active on its hourly schedule during this batch. Actual worker readbacks showed A and B finished with the historical Tubalcain/Lamech holds, Reviewer finished, C and Watchdog paused. The independent batch reviewer worked in the foreground session. Actual production is evidenced by the linked receipts for each completed original. Narrative release remains disabled.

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
