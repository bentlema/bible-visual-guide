# Overnight portrait production and review

## Image-gen review queue · December 31, 2026

Last operator report at 01:52:36 UTC. Reconcile against exact current versions before recording decisions. These decisions address likeness only. Publication remains separate. The [inventory](../art-direction/character-image-inventory/README.md) and the [handoff](CURRENT-HANDOFF.md) describe the dated evidence.

| Judges sheet | Escalations | First portraits waiting on them |
| --- | --- | --- |
| 05 | Jephthah’s mother | Jephthah, followed by his daughter after he is approved |
| 07 | Gideon son of Joash, Puah son of Dodo, Samson’s wife at Timnath, Micah’s son consecrated as priest, the woman from Bethlehemjudah | Gideon’s sons Jether, Abimelech and Jotham, plus Puah’s son Tola |
| 04 | Samson and Sisera | None of the six deferred requests |
| 06 | Young man of Succoth | None of the six deferred requests |

The retired Coordinator has no production authority. Keep it stopped. The remainder of this page preserves its historical procedure.

## Historical overnight procedure

The existing hourly 000003 Coordinator is the only writer. Keep its lock, 27-minute total planning limit, 24-minute closeout cutoff, earlier deadlines, three-minute reserve, provider and daily limits, and aggregate 24 native calls per run. Count failed attempts. There is no overnight budget increase. Use [series admission](S3-SERIES.md), [checkpoint recovery](S3-RESUME.md) and [continuity](PORTRAIT-CONTINUITY.md) on every run.

## Work across independent rosters

1. From clean green main, run `python3 -B scripts/review_backlog.py` at entry, after transitions and before closeout. This read-only view never authorizes work. Check both main heads, identical manifests, staging, outstanding reads and tickets, remote job evidence and private checkpoints. Resolve the reconcile list and any uncertain operation before new work. Never skip or repeat a charged identity or a spent request.
2. When all active sheets have final verified packet receipts on main, prepare up to three disjoint, book-ordered groups of exactly eight in one release. Do not wait to fill three if fewer are eligible. Review each independently and use one continuity freeze with all selected scopes. Verify matching guide and publisher manifests before dispatch. Never rotate away an unfinished packet. An owner decision is not a release prerequisite for unrelated people. Use only approved parents for visual references. Keep dependent identities on hold if required evidence is unavailable.
3. Work in manifest order within each list. At a verified boundary an earlier unfinished sheet does not prevent an independent admitted original pair in another active scope. Finish in-flight transactions first. Alternate a complete pair and a complete sheet slot when both fit. Start with publication when both lists have work, then give the next fitting turn to originals. Carry the next turn in the handoff across runs to prevent starvation. If only one fits, do it. Never interleave inside a pair, signed retrieval, checkpoint or ticket. Maintain one writer, unique identities, per-scope order, verified saves, ordinary deadlines and all stop conditions. A publication candidate may need only finalization. Follow the exact prefix on both repositories before taking action.
4. After finalization verify the receipt on main. Preserve the private checkpoint. It contains the eight labeled keys, comparison and preview. Keep the private filename, Library reference and archive digest available for later review. Report all pending sheets together, oldest dated scopes first, with the labeled comparison and pending names. Retrieve existing private checkpoints by scope and verify against the plan before display. Do not request an extra S3 read or render. Never publish media, private links, credentials or tickets in Git.

## Durable inbox

Git is the journal. Each production/portraits/keys/SCOPE/asset-plan.json and its final receipt.json identify one completed S3 sheet. The inbox spans all releases and has no three-sheet limit. Generate a summary with `python3 -B scripts/review_backlog.py --summary` or see the full Validate Visual Bible job summary after a receipt or decision commit. A plan alone is work in progress. A historical receipt's original pending flag is immutable.

On an explicit owner response use the established owner-decisions.json format, binding the quote, date, reviewed comparison and preview digests and each decided person's exact original and receipt. Retain earlier entries when recording partial approvals. Preserve holds separately. Only matching explicit approvals remove people from the pending list. A pending decision never confers likeness or reference rights. Resolve inconsistent evidence before acting. This view checks recorded metadata, not live AWS or job authenticity. The original split Sheth decisions are recognized by exact file digest only.
