# Current handoff — Visual Bible Guide

**Purpose:** This is the living entry point for every new conversation and coordinator run. The repository is `bentlema/bible-visual-guide`, NOT `bentlema/bible-study-guide`. It is a rolling, verified checkpoint, not a replacement for the live queue or scheduler. Historical hashes are references, never reset targets.

**Last verified:** December 10, 2026, 12:01 MST. [Published independent reviews](https://github.com/bentlema/bible-visual-guide/commit/f1213cd609c74bac0ca5126220412cdea287f2bb) and [successful push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48622759194). [PR #6](https://github.com/bentlema/bible-visual-guide/pull/6) fixed the exact-prompt instructions and reconciled the two earlier pre-claim stops.

## Resume procedure

1. Read this file, AGENTS.md, and live main. Inspect relevant branches/PRs, commits, CI, queue, receipts, reviews, and the actual latest runs and saved settings of the existing tasks. Match scheduler run IDs to their results; do not infer completion from a scheduled time or a prior run's result.
2. Reconcile this snapshot with actual live state. Preserve newer work, do not reset or duplicate work, and do not interrupt healthy active tasks. Report verified completions, active work, blockers and owner decisions needed.
3. Continue already authorized work only. Read the specific current task/scene instructions. Refresh this handoff at each material milestone, including blocked/partial completions and changes in authorization, and before ending a coordinator session. See the maintenance rule below.

## Current milestone — Test 03 production
The two pilots, VBG-000009 and VBG-000015, are independently accepted. Both published original PNGs match their worker receipts. Ten additional exact scenes have independently approved text inputs. Production uses the existing two ordered slots with at most one call per fresh invocation. See the [continuation workflow](TEST-03-TEXT-CONTINUATION.md), current assignments below and the live queue.

Preserve the 195 inherited paintings, historical archives, accepted originals, blocked VBG-000004, deferred VBG-000007/000008 and historical recovery gaps. Eight lifetime reservations preceded this continuation, including one historical validation rejection. Do not retry a dispatched or uncertain call. Owner authorization is recorded at `3499116ffd168c2310112e37dafaf7c0ed278e0d`.

## Completed milestone — editable art direction

The [accepted decision](ART-DIRECTION-DECISION.md) and initial metadata at `570fc96d3aabcebd31a222133215758f10af7d40` now have a working [preview, impact query and validator](../scripts/art_direction.py). The [metadata guide](../art-direction/README.md) covers the production workflow, scene overrides, exact request preservation and incremental backfill.

The coordinator directly inspected the hash-verified PNGs for VBG-000009 and VBG-000015 and completed both output records with observations, uncertainty and the existing independent acceptance receipts. A third observation records the earlier accepted Noah in Genesis 6:9–12, with its historical prompt and attempt. That initial milestone had two indexed scene specifications and three inspected outputs. The current index has 12 specifications and five inspected outputs. All 44 standard-library tests, metadata validation, queue validation, gallery check and collection verification passed. This milestone used zero image-generation calls.

Next metadata work can begin with the remaining earlier Noah original in Genesis 6:5–8 and then the other generated originals. The 195 inherited paintings still need incremental indexing. Proposed appearance revisions can be previewed in text. The ten assignments now have published author inputs and independent editorial decisions.

## Current production and independent review

- The ten continuation scenes have two saved originals and two independent pixel decisions. VBG-000016 is accepted. VBG-000010 needs revision because the foreground threshold reads as a separate structure from the complete ark standing outside. Eight continuation scenes are pending. Including the two pilots, Test 03 has three accepted, one needs revision and eight pending. The collection has 195 inherited accepted paintings and eight accepted generated originals. The historical blocked VBG-000004 is outside the Test 03 allowlist.
- The queue is enabled for the existing Test 03 allowlist. There are no unresolved dispatches or in-flight attempts. Each worker used one reservation and made one native call. Test 03 has used four reservations including the two pilots, and total reservations are 10 of 18 lifetime and 4 of 18 on December 10 in America/Boise. This independent review used zero calls. Provider request IDs, usage, cost and actual rendering concurrency were unavailable.
- Fresh worker occurrences scheduled for 11:35 MST produced matching terminal results. The result creation time followed the matching run start in both cases. Both scheduler-specific receipts per worker, exact artwork commit, full PNG SHA-256, byte size and decoded dimensions (1,672 × 941 each) were verified. [Worker A receipt push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48621365442) and [Worker B receipt push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48619764034) succeeded.
- The previous pre-claim stops used zero reservations. [Worker A stop](../production/runs/worker-a-test03-cont-000010-01-vbg-000010.json) and [Worker B stop](../production/runs/worker-b-test03-cont-000016-01-vbg-000016.json) remain preserved. All ten exact author inputs were independently approved before activation. [PR #6](https://github.com/bentlema/bible-visual-guide/pull/6) preserves the period-terminated bytes without appending LF. Guard and author work in PRs #3–#5 remains integrated.

| Scene / worker | Queue invocation / scheduler run | Run start / result created / completed (UTC, Dec 10) | Evidence |
|---|---|---|---|
| VBG-000010 / 000004 | `test03-cont-000010-01` / `d2ae594c-65a8-832d-a07a-a447dee1804d` | 18:37:50.047570 / 18:54:39.924136 / 18:54:40.299853 | [Scene receipt](../production/runs/worker-a-test03-cont-000010-01-d2ae594c-65a8-832d-a07a-a447dee1804d-vbg-000010.json) · [Run receipt](../production/runs/worker-a-test03-cont-000010-01-d2ae594c-65a8-832d-a07a-a447dee1804d.json) · [PNG commit](https://github.com/bentlema/bible-visual-guide/commit/473f5d5f1e1b36cdfb503dd724617fbe2c33d439) · [Review](../production/reviews/genesis-007-v006-v010.md) |
| VBG-000016 / 000005 | `test03-cont-000016-01` / `22694652-aa78-8320-b481-92905d5f656d` | 18:31:27.325108 / 18:47:06.884590 / 18:47:07.157555 | [Scene receipt](../production/runs/worker-b-test03-cont-000016-01-22694652-aa78-8320-b481-92905d5f656d-vbg-000016.json) · [Run receipt](../production/runs/worker-b-test03-cont-000016-01-22694652-aa78-8320-b481-92905d5f656d.json) · [PNG commit](https://github.com/bentlema/bible-visual-guide/commit/3e59b15c33ecc3de691fb5e8ece281fe353bb4c7) · [Review](../production/reviews/genesis-008-v013-v014.md) |

Worker A's observed tool interval was 18:49:12.436–18:49:35.936 UTC (23.499 s as recorded). Worker B's was 18:41:36.507–18:41:56.552 UTC (20.045 s). The worker runs overlapped by 9 min 17 s, and their tool intervals did not overlap. From the earliest worker start to the last worker's original readback was 18 min 39 s for two originals (3,762,934 and 3,549,297 bytes). This is a two-scene timing sample.

## Existing reusable scheduled tasks

| Task | ID | Model / effort | Verified state |
|---|---|---|---|
| 000003 Coordinator | `6b19dc5206308190830b9d8105f9201a` | gpt-6.2-astra / xhigh | Prior run `dd6bd4a0-22d4-8324-8310-f4ce3661e5e9` completed at 18:20:49 UTC. One existing-task continuation verified active for December 10 at 12:25 MST. Original prompt, model, effort and fresh chat verified unchanged. No recurrence. |
| 000004 Worker A | `6b19dccb73c08190a5c4f655a10a4de5` | gpt-6.2-sol / low | Matching run completed. VBG-000010 needs revision. |
| 000005 Worker B | `6b19dd04b8408190a57e7d6e2403287e` | gpt-6.2-sol / low | Matching run completed. VBG-000016 accepted. |
| 000006 Reviewer | `6b19dd4a9fb48190a3b0ed8424844ca6` | gpt-6.2-sol / xhigh | This one-time review is recorded under run `cb531c28-a530-8321-9c1a-94720bf527f2`. |

**Next action for coordinator 000003 at 12:25 MST.** Reconcile the VBG-000010 visual failure and determine what recovery is authorized under the remaining budget. Preserve both originals and all receipts. There are eight pending scenes and eight remaining lifetime reservations, so completing the eight pending first attempts would exhaust the current cap. Phase 4 requires ten independent continuation acceptances and remains gated.

## Conditional owner authorization — Phase 4 capacity trial (2026-12-10)

Owner: "I will be gone for about an hour. Please proceed with the larger capacity trial if the 10 are accepted. If there is an issue with the 10, please proceed in trying to fix it."

- First finish Test 03 exactly as authorized. Resolve verified defects proactively (including the three proposal findings), preserve authorship/review independence and recover deterministic bookkeeping safely. Do not bypass actual tool restrictions, CI, ownership, reserved-call accounting or native dispatch verification. A rejected or uncertain dispatched call is not an invitation to replay it. Preserve all history and stop/notify if a genuine blocker cannot be resolved within the existing finite limits.
- Only after all ten remaining exact scene IDs are accepted with independent actual-pixel review and exact originals on live main, all worker runs terminal, no ambiguity, terminal queue closure and successful CI: owner authorizes the previously proposed **finite 48-new-call capacity trial**, with up to 48 NEW independently ready, nonduplicate Genesis (then Exodus if necessary) subsection assignments. Prepare an explicit reviewed manifest, stable IDs, pinned versioned scene/prompt/brief inputs, test audited batch rollover and enforce separate cap of 48 incremental reservations (if the verified baseline is 18, total lifetime cap 66); daily limit at most 48 total reservations on an America/Boise calendar day including earlier calls, or lower actual allowance. Do not erase historical counts or consume capacity-trial allowance on failed Test 03 corrections. Start with two existing worker slots; use up to three calls per invocation only if validated safe continuation and current task/tool limits support it, otherwise keep one. No schedule faster than allowed or circumvention. No new recurring production, storage migration, new billing path, extra workers/tasks without verified need and authorization, no 100/day or 300/day phase, and no work beyond finite cap. Treat 48 as a maximum, not an obligation to exhaust.
- Measure actual published/accepted counts, reservation and provider usage when available, native request and end-to-end timings, overlap, GitHub contention, review throughput, sizes and failures. Pause at cap or real blocker; report findings and any owner action needed. Do not wait for another owner approval to begin this specific trial once prerequisites are met. The owner's absence is not a deadline or permission to bypass safeguards. Use existing Coordinator, Worker A/B and Reviewer as completion-driven finite handoffs within supported schedules; avoid duplicate assignments and do not interrupt active work. If continuation cannot be scheduled, publish exact status and next safe action instead of claiming unattended progress.

## Durable decisions and owner priorities

- Complete a comprehensive illustrated KJV Bible for books, chapters and meaningful subsections; start with Genesis and Exodus. Target 100 images/day, eventually 300+ only if demonstrated capacity and actual allowances permit.
- Production progress over procedural perfection. Automate handoffs and bounded safe bookkeeping recovery; missing nonessential metadata is unavailable, not a stop condition. Keep genuine ownership, call limits, exact-original preservation and actual platform restrictions.
- Immutable KJV PCE source `source/data/TEXT-PCE.txt`, SHA-256 `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`. Distinguish scriptural fact from artistic staging.
- Maintain established watercolor and engraved-pen style. Every painting should retain versioned intended visual descriptions, shared character/style/subject profiles, exact prompt bytes, original and checksum, observed descriptions after actual pixel inspection, and review/revision history. Track biblical chronological ages separately from apparent ages; preserve age uncertainty and avoid imposing modern aging on long-lived patriarchs. Profile changes identify affected indexed scenes before separately authorized regeneration. Noah's long white flowing hair is an illustrative potential revision, not an approved change to existing paintings.
- Ordinary GitHub image blobs for now. No Git LFS, external storage, provider/billing changes or unrelated study-repo edits without approval. No automatic native image-call retry or replacement of accepted originals.
- Keep production finite and within actual authorization. Prefer verified completion-triggered review and handoffs, not arbitrary waiting. Preserve actual tool constraints. Do not claim unattended progress or schedules without tool verification.

## Key repository reading

- [AGENTS.md](../AGENTS.md), [README.md](../README.md)
- [Art direction decision](ART-DIRECTION-DECISION.md), [metadata contract](../art-direction/README.md)
- [Text-only pilot](TEST-03-TEXT-PILOT.md), [Test 03](PARALLEL-TEST-03.md), [parallel production](PARALLEL-PRODUCTION.md)
- [Publishing](PUBLISHING.md), [Genesis/Exodus trial](GENESIS-EXODUS-PRODUCTION-TRIAL.md), [storage decision](STORAGE-ARCHITECTURE-OPTIONS.md)
- [Queue](../production/queue.json), [task instructions](../production/tasks/), [run receipts](../production/runs/), [reviews](../production/reviews/), [gallery](../index.html)

## Maintenance rule (owner-approved)

The Coordinator owns this rolling document. Any foreground agent acting as coordinator must refresh it after material project changes or before handing off/ending a work session: new owner decisions, architecture or workflow implementation, completed/blocked production or review, activation/closure, scheduling/configuration changes, and next assignment. Workers publish their ordinary receipts; they do not compete for the handoff file on every scene. The reviewer may refresh it when acting as the handoff coordinator. The next coordinator reconciles receipts and actual scheduled-task readbacks before refreshing.

Record a verified timestamp, the inspected main SHA (the content checkpoint immediately before the handoff commit, not a self-referential hash), CI evidence/status, actual queue/budget/coverage, active task IDs and settings, newly approved decisions, remaining blockers/owner decisions, and the next safe action. Update the snapshot in place, preserving history in Git and durable ADRs/receipts rather than accumulating a transcript. Clearly distinguish scheduled/running, generated, reviewed/accepted, and pending states. Do not invent test/usage evidence. If a task is already running, don't interrupt it or claim its future changes are reflected; note its run and reconcile once it finishes. Read latest main, use non-force expected-head publication, and merge/reapply only the intended handoff changes on ordinary races. If publishing fails, report the actual failure and keep the draft. Do not introduce per-scene documentation gates, recurring monitoring or duplicate tasks just to update this file.

A new chat can begin with: "Resume the Visual Bible Guide project at https://github.com/bentlema/bible-visual-guide. Read docs/CURRENT-HANDOFF.md and AGENTS.md, verify live main and existing scheduled tasks, and continue from the latest authorized checkpoint. Keep the handoff current."
