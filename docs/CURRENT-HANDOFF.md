# Current handoff — Visual Bible Guide

Verified December 14 at 10:49 MST against the [Diklah save](https://github.com/bentlema/bible-visual-guide/commit/70ff75fbbc384dc2066b72750c7bc510b086f0ca) and [successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49351697491).

## Current production and owner review

Mark approved the 33 exact v1 likenesses shown in the four pinned indices at 05:29:47 MST on December 14. [Owner decisions, originals, receipt fingerprints and comparison indices](../production/portraits/keys/20261214-owner-review-33/owner-decisions.json). That decision brought coverage to 85 of 387 identities. Each reviewed original was verified against its published receipt and the live ledger at `460c938a079586da93704145c35b4e7ae2b4cd07`.

Mark approved 17 further exact v1 likenesses on December 14. Recorded coverage is **102 of 387**. [Heth through Lud, five](../production/portraits/keys/20261214-heth-lud/owner-decisions.json) · [Uz through Salah, five](../production/portraits/keys/20261214-uz-salah/owner-decisions.json) · [Seba through Sidon, seven](../production/portraits/keys/20261214-seba-sidon/owner-decisions.json). Fingerprints verified against 2df889bbad8dc24aa2fc99682fe0af83cdb6506f.

Ten exact v1 originals await Mark’s likeness review. Eber, Peleg, Joktan, Almodad and Sheleph are joined by Hazarmaveth, Jerah, Hadoram, Uzal and Diklah. Each new original has its own published charge, SHA-256 and saved receipt. [Ten-person comparison and full-resolution individual keys](../production/portraits/keys/20261214-eber-diklah/README.md) · [Exact fingerprints](../production/portraits/keys/20261214-eber-diklah/receipt.json).

The ledger contains 98 saved attempts. Isaac’s historical spent attempt and Tubalcain’s unresolved dispatch retain their charges.

Sabtah’s [published charge](https://github.com/bentlema/bible-visual-guide/commit/05d2bf40ef85c0458e2c910c9f224aff56efc672) precedes a receiving-process failure during CI exchange. No native call was made. Its charge stays isolated. [Exact manual recovery packet](../production/portraits/incidents/batches/20261214-sabtah-dedan-son-of-raamah/manual-recovery.md).

Aram son of Shem’s published charge is isolated. The receiver read an extra empty response during charge CI and exited before native generation. [Charge, exact prompt and manual recovery](../production/portraits/incidents/batches/20261214-aram-mash/manual-recovery.md). The corrected receiver emits exactly one JSON line per exchange.

## Next eligible work

At the Diklah save, the live selector returned **obal, abimael, sheba-son-of-joktan, ophir, havilah-son-of-joktan**. Recheck live main before claiming.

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
