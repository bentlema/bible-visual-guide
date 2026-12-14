# Current handoff — Visual Bible Guide

Verified December 14 at 06:52 MST against the [Sidon save](https://github.com/bentlema/bible-visual-guide/commit/7ba08093563004905188c475a1227aa47a524391) and [successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49301328598).

## Current production and owner review

Mark approved the 33 exact v1 likenesses shown in the four pinned indices at 05:29:47 MST on December 14. [Owner decisions, originals, receipt fingerprints and comparison indices](../production/portraits/keys/20261214-owner-review-33/owner-decisions.json). Recorded coverage is 85 of 387 identities. Each reviewed original was verified against its published receipt and the live ledger at `460c938a079586da93704145c35b4e7ae2b4cd07`.

Raamah, Sabtecha, Sheba son of Raamah, Dedan son of Raamah and Sidon are newly saved v1 originals. All five calls have exact published originals and receipts. Their [finite admission](../production/portraits/incidents/batches/20261214-raamah-sidon/admission.json) is consumed. These five join Seba and Havilah son of Cush for seven pending owner decisions.

[Full-resolution labeled keys](../production/portraits/keys/20261214-seba-sidon/README.md) · [Seven-person comparison](../production/portraits/keys/20261214-seba-sidon/comparison-key.jpg) · [Independent visual review](../production/portraits/keys/20261214-seba-sidon/visual-review.md) · [Checksum index](../production/portraits/keys/20261214-seba-sidon/receipt.json).

| Identity | Original SHA-256 | Published receipt |
| --- | --- | --- |
| [seba](../production/portraits/originals/seba.png) | `b0f7613ef83f8ed373f1087843d21d24933670dd0c38b8dc857e493e7df9d46a` | [Receipt](../production/portraits/receipts/seba-48ba124f9cfebb9c156e353aca912e0a.json) |
| [havilah-son-of-cush](../production/portraits/originals/havilah-son-of-cush.png) | `ec332deca761a251958c86f019f8b4ca207a0c2dc7c73eea2ded102d108759ab` | [Receipt](../production/portraits/receipts/havilah-son-of-cush-315b981d65ced018de92e51825195c05.json) |
| [raamah](../production/portraits/originals/raamah.png) | `e480f528f22c139a94eb6a71f0d51bcf4b5fd1bfa4bf57692ebb324ea168d4b6` | [Receipt](../production/portraits/receipts/raamah-e541141b7a1fb9f28bb241161e1a42e6.json) |
| [sabtecha](../production/portraits/originals/sabtecha.png) | `9b48be97325f83eb082e5f4ba1a054578182aa3776c4cdeffe20bb37e27a9dfb` | [Receipt](../production/portraits/receipts/sabtecha-a0d8dddd9070c2bc25a30e84963083b2.json) |
| [sheba-son-of-raamah](../production/portraits/originals/sheba-son-of-raamah.png) | `8db7a3f85e22e6e06663bca83e51f2bb206f823229afb096153f5fcb18b68b2f` | [Receipt](../production/portraits/receipts/sheba-son-of-raamah-7373fbd162fd59a42e7ae3fac8dd108a.json) |
| [dedan-son-of-raamah](../production/portraits/originals/dedan-son-of-raamah.png) | `a8bd8024b93e4c64a9adb8df8c777b63abda6ecf689a56371503b2c5887d7e96` | [Receipt](../production/portraits/receipts/dedan-son-of-raamah-3d4d12980819dca9445e44e2948b8d09.json) |
| [sidon](../production/portraits/originals/sidon.png) | `9e8c91451dd8e192a944a1395ccfd4823a8d399c5062f4f75c6977482adf1523` | [Receipt](../production/portraits/receipts/sidon-f4d1b4b23acc885ec7437a0133d08520.json) |

The ledger contains 78 saved attempts. Isaac’s historical spent attempt and Tubalcain’s unresolved dispatch retain their charges.

Sabtah’s [published charge](https://github.com/bentlema/bible-visual-guide/commit/05d2bf40ef85c0458e2c910c9f224aff56efc672) precedes a receiving-process failure during CI exchange. No native call was made. Its charge stays isolated. [Exact manual recovery packet](../production/portraits/incidents/batches/20261214-sabtah-dedan-son-of-raamah/manual-recovery.md).

## Next eligible work

The live selector returned **heth, elam, asshur, arphaxad, lud**. Recheck live main before claiming.

## Decisions and worker status

Bilhah is finished. [Zilpah v1](../production/portraits/keys/jacob-household-trial/owner-decisions.json), [Reuben v1 and Simeon v2](../production/portraits/keys/simeon-v2-review/owner-decisions.json) have exact-version approvals. Preserve the historical unapproved Simeon v1.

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
