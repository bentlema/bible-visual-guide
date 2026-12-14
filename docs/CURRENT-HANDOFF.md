# Current handoff — Visual Bible Guide

Verified December 14, 2026 at 01:45 MST against [the fifth saved original](https://github.com/bentlema/bible-visual-guide/commit/4bc388487759bf6c96c3ae969b96f21ea939c827) and [its successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49246754879).

## Current production and owner review

Fifteen first portraits in the three most recent groups await Mark's individual likeness decisions. Review [Naamah, Cainan, Mahalaleel, Jared and Enoch son of Jared](../production/portraits/keys/20261214-naamah-enoch/comparison-key.jpg), their [individual full-resolution keys](../production/portraits/keys/20261214-naamah-enoch/README.md), [independent review](../production/portraits/keys/20261214-naamah-enoch/visual-review.md) and [checksum index](../production/portraits/keys/20261214-naamah-enoch/receipt.json). The earlier [Levi through Joseph comparison](../production/portraits/keys/20261214-levi-joseph/comparison-key.jpg) and [individual keys](../production/portraits/keys/20261214-levi-joseph/README.md) cover the other ten. Independent first candidates continue while likeness decisions are pending.

Compare Jared and Enoch son of Jared first. The independent reviewer found closely similar brows, noses, swept hair and beards even with the clothing covered. All five decisions remain open.

Five calls returned five originals. Naamah’s receiving process closed after the [charge](https://github.com/bentlema/bible-visual-guide/commit/e3b365cf1125328f8fdd8183f84c621adfb85c17). The originating Coordinator recovered the exact staged file, verified all 3,619,905 bytes against the native return and [published the original and receipt](https://github.com/bentlema/bible-visual-guide/commit/893aee873729f129385c7daaef2293295877cb80). Recovery is complete. A [fresh four-person admission](../production/portraits/incidents/batches/20261214-cainan-enoch/admission.json) covered only the unused identities. Each subsequent save passed push validation before the worker advanced.

| First original | SHA-256 | Provenance |
| --- | --- | --- |
| [Naamah](../production/portraits/originals/naamah.png) | `c3fcc9dc36aa79972e499111efe3e15ceac14f0c874dad73218f3efe09c77ed5` | [Receipt](../production/portraits/receipts/naamah-1168d082e893fa4f76cd26665c7ef00c.json) |
| [Cainan](../production/portraits/originals/cainan.png) | `efcfea716adfd7c6c76f5e0c99b646158eed914e7e222d9f5019d306ad93205c` | [Receipt](../production/portraits/receipts/cainan-29c2445664d5f247956952a299ac4920.json) |
| [Mahalaleel](../production/portraits/originals/mahalaleel.png) | `883f6248812205b06dc96b43f6c320a4906bd40fdacd3727bf0672662bac01f8` | [Receipt](../production/portraits/receipts/mahalaleel-1d04566ad764eeeddc8595ef50d66a51.json) |
| [Jared](../production/portraits/originals/jared.png) | `11ccdc4f4d9c43cb6a7603520214d0c0d0f9e39c30e238d415e02829e349c910` | [Receipt](../production/portraits/receipts/jared-2475ef6321b47ea51d1de5ab9cc6e9ab.json) |
| [Enoch](../production/portraits/originals/enoch-son-of-jared.png) | `7d49ed658d1a5440ad7277b810037e12b848158e005c870f90e70478c830dfed` | [Receipt](../production/portraits/receipts/enoch-son-of-jared-a9b743647508603573b23f663f1a9ca4.json) |

The ledger has 53 saved attempts across all runs, one spent Isaac attempt and the historical unresolved Tubalcain dispatch. 319 authorized identities remain unassigned.

## Next eligible work

The live selector returned **methuselah, lamech-father-of-noah, canaan, gomer, magog**. Recheck live eligibility at the next invocation and continue the [serialized procedure](CONTINUOUS-PORTRAIT-PRODUCTION.md) under [Mark’s direction](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119).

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
