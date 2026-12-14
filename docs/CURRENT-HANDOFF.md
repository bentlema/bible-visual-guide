# Current handoff — Visual Bible Guide

**Verified December 13, 2026, 22:44 Boise** against main `6fda0b4968da91c476adbd9f2058cffc217bee75` and actual Coordinator/worker task readbacks. This is the living entry point for `bentlema/bible-visual-guide`, not the separate study-guide repository. Reconcile newer main and actual runs before writing.

## Current direction: render while reviews accumulate

Mark wants independent portraits to continue while ten or more likenesses wait for morning review. [Owner direction](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119) · [Current production procedure and commands](CONTINUOUS-PORTRAIT-PRODUCTION.md).

Saved originals and pending likeness decisions are separate states. An owner review, a correction request, comparison-sheet preparation, or PR #26's unfinished two-worker qualification must not stop unrelated first candidates. Use the working serial charge/save path in finite chunks, normally five portraits. The reusable helper's maximum ten limits an invocation, not the review backlog. Do not request fresh owner permission or restart engineering for each unchanged batch.

## Verified production and decisions

The ledger contains **38 saved attempt records**, **one spent-no-original Isaac attempt** (his separately supplied approved original is preserved), and **one unresolved charged Tubalcain dispatch**. Forty assignment rows represent 39 manifest identities because Simeon v2 is a separate correction. **334 of the finite 373 manifest identities remain unassigned.**

The exact original bytes behind the recorded approvals were checked: **52 distinct owner-approved identities**, counting Simeon once at v2. Approval records supersede historical receipts' original pending labels; those receipts are not rewritten.

- Bilhah is accepted and finished. [Import evidence](../production/portraits/reviews/bilhah-foreground-import.json).
- Zilpah v1 was approved at 20:28 Boise. [Exact decision](../production/portraits/keys/jacob-household-trial/owner-decisions.json).
- Mark approved **Reuben v1 and Simeon v2** at 22:27 Boise via Walter. [Exact-version decisions](../production/portraits/keys/simeon-v2-review/owner-decisions.json). Reuben SHA-256 `bcb15da7cb44c78d435de62b87eadd0010cd3b943c02960a0f8f45bd1f21b014`; Simeon v2 `2dd838fbfa16e4d519dd3b41a47181f42a4694b1005945029705e774d20f6d98`. Do not ask again or rerender either. Simeon v1 remains historical and unapproved by this decision.
- [Full-resolution Reuben/Simeon comparison](../production/portraits/keys/simeon-v2-review/comparison-key.png). The successful Simeon original/save [push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49217355771) predates this continuation implementation.

This continuation change itself makes no image call. Published originals and receipts establish production; scheduled times do not.

## Next eligible production

Use `scripts/portrait_batch.py select --max-calls 5 --prefer levi judah dan naphtali gad asher issachar zebulun dinah joseph` on clean current main. At the source checkpoint these ten are unassigned:

| First chunk | Next chunk |
| --- | --- |
| Levi — Genesis 29:34 | Asher — Genesis 30:13 |
| Judah — Genesis 29:35 | Issachar — Genesis 30:18 |
| Dan — Genesis 30:6 | Zebulun — Genesis 30:20 |
| Naphtali — Genesis 30:8 | Dinah — Genesis 30:21 |
| Gad — Genesis 30:11 | Joseph — Genesis 30:24 |

The read-only selector skips identities already claimed on newer main. Compare Gad and Asher's actual first portraits for facial differentiation; their written profiles share features. Do not hold unrelated people for this comparison.

The reusable `scripts/portrait_batch.py` entry point retains the proven serial driver. Each batch has a unique reviewed admission under `production/portraits/incidents/batches/SLUG/admission.json`, exact ordered list, session and finite count. Use [the production procedure](CONTINUOUS-PORTRAIT-PRODUCTION.md#production-transaction). Historical Jacob and Simeon-correction modes are completed, not new assignments.

[Independent implementation review](../production/portraits/reviews/continuous-batches-20261213.md) found no remaining blockers and passed 15 focused tests. Successful publication CI must be verified before the first generic batch. Later batches reuse that reviewed code and fresh execution evidence under standing owner authorization. Tests cover more than ten preexisting pending portraits, a separate revision request, first-attempt selection, duplicate prevention, an orphan original and partial failure with independent continuation.

Publish each exact original and receipt before the next charge. Leave its likeness pending and continue. Review actual pixels and build full-resolution individual labeled keys/comparison sheets between chunks. Serialize key/approval writes with production; advancing main during a charged generation/save window can stop the serial worker.

## Automation readback

Coordinator **000003**, task `6b19dc5206308190830b9d8105f9201a`, remains enabled on its existing hourly condition-watch schedule in `America/Boise`, fresh chats, `gpt-6.2-astra` / `xhigh`. The prompt update succeeded with unchanged schedule and enabled state. [Durable prompt](../production/tasks/000003-coordinator.txt). Returned next nominal check: **December 13, 23:18:26 Boise**; no new run is inferred.

Last matched completed run at inspection: `bfba3063-9fbc-8326-9b8c-38d9bf9b1b37`, started December 13 21:54:44 Boise, completed 22:15:37. It delivered Simeon v2 for review; Mark's later 22:27 decision supersedes that pending wording.

| Slot | Actual state at inspection |
| --- | --- |
| 000004 A | Finished / disabled; historical Tubalcain recovery hold |
| 000005 B | Finished / disabled; preserve Lamech provenance hold |
| 000006 Reviewer | Finished / disabled; no new scheduled review claimed |
| 000007 C | Paused while foreground production is used |
| 000008 Watchdog | Paused; Mark and Walter monitor |

Active-session independent reviews are identified as such, not represented as unattended scheduled workers. Keep Coordinator active after tasks finish; do not create a duplicate monitor.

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
