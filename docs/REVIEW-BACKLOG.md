# Overnight portrait production and review

**December 31 · Samson and Manoah.** Mark requested new designs. On Judges 04 the owner can choose **Revise** for Samson v001 while deciding the other entries on their own merits. The current owner form requires the entire sheet. Preserve the earlier approval for Manoah v001 on Judges 02. Keep the new [manual studies](architecture/decisions.md#manual-art-direction) outside routine delegated approval. No decision was written as part of drafting.

## December 31, 2026 · Judges 06 owner approval pending ledger verification

Mark approved all eight v001 likenesses in `review-0f88db2ae561.json`. This includes the young man of Succoth. No other sheet or publication is authorized by this decision. The previous operator count is historical. Verify the original private pins and live plan, preserve prior decisions and reconcile any conflicts before recording. Confirm by readback.

Batch `0f88db2ae56117ded0f0bd4a22d897c6bf77019ea0027660d660734a0538bfb9`  
Pins SHA-256 `915730dc9f60d2330a48064d6aa7035c59c16c8abd1f3cbd89e9c469f1558bb5`  
Raw vote file SHA-256 `7256edb0d0418d902c64078157c46cdc43c8719bc6d449fd23d752bdcf75acd1`

| Job | Image SHA-256 | Owner choice |
| --- | --- | --- |
| `visual-bible/jabin-king-of-hazor-in-judges-adult/v001` | `ccad07cee4f0ea7e146ba2659b371965b645c959f476b34003a2d44254a65a1f` | approve |
| `visual-bible/lapidoth-husband-of-deborah-adult/v001` | `6c84bfe585515c34639ff8bb8b18e3bf23ba0b75d9e6c7ca324a807397a7b0f3` | approve |
| `visual-bible/heber-the-kenite-adult/v001` | `1e3c8748ebf38b36f5bbe173aaf87ac1226062b965d09d2605914712dcb35108` | approve |
| `visual-bible/midianite-camp-dreamer-adult/v001` | `7818477bd56975762653706bc4633267a29d57ee0ff0b0054c9e9ab97b3be50c` | approve |
| `visual-bible/midianite-camp-interpreter-adult/v001` | `bfa7a4942abeeae83c896cb7853200aa3cb434321ad4f21ec8c5f8aa9e04c833` | approve |
| `visual-bible/zeeb-prince-of-midian-adult/v001` | `a1b46a41fad9df55a2dfd3595a3968c3faa815b465837e030004dcaa138ade81` | approve |
| `visual-bible/zalmunna-king-of-midian-adult/v001` | `a84b2bd73169b36ce3beefe9a3c5b43bdfe3cf9e46032c6837b86e6a7856f462` | approve |
| `visual-bible/young-man-of-succoth-young-adult/v001` | `f4ab2e90ce536f4e1f13efb5a15669c25b18a8d443c2216e62012ee5302fdf7a` | approve |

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
