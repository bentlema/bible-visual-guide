# Current handoff — Visual Bible Guide

**Purpose:** This is the living entry point for every new conversation and coordinator run. The repository is `bentlema/bible-visual-guide`, NOT `bentlema/bible-study-guide`. It is a rolling, verified checkpoint, not a replacement for the live queue or scheduler. Historical hashes are references, never reset targets.

**Last verified:** 2026-12-10 10:28 MST, pre-handoff main [3039891e0362c3a92301fda15cf697058233e35a](https://github.com/bentlema/bible-visual-guide/commit/3039891e0362c3a92301fda15cf697058233e35a), [successful push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48600398693). Both first Test 03 continuation invocations stopped before claim on the exact prompt newline mismatch. Reconciliation is required before either slot advances.

## Resume procedure

1. Read this file, AGENTS.md, and live main. Inspect relevant branches/PRs, commits, CI, queue, receipts, reviews, and the actual latest runs and saved settings of the existing tasks. Match scheduler run IDs to their results; do not infer completion from a scheduled time or a prior run's result.
2. Reconcile this snapshot with actual live state. Preserve newer work, do not reset or duplicate work, and do not interrupt healthy active tasks. Report verified completions, active work, blockers and owner decisions needed.
3. Continue already authorized work only. Read the specific current task/scene instructions. Refresh this handoff at each material milestone, including blocked/partial completions and changes in authorization, and before ending a coordinator session. See the maintenance rule below.

## Current milestone — Test 03 production
The two pilots, VBG-000009 and VBG-000015, are independently accepted. Both published original PNGs match their worker receipts. Ten additional exact scenes have independently approved text inputs. Production uses the existing two ordered slots with at most one call per fresh invocation. See the [continuation workflow](TEST-03-TEXT-CONTINUATION.md), current assignments below and the live queue.

Preserve the 195 inherited paintings, historical archives, accepted originals, blocked VBG-000004, deferred VBG-000007/000008 and historical recovery gaps. Eight lifetime reservations preceded this continuation, including one historical validation rejection. Do not retry a dispatched or uncertain call. Owner authorization is recorded at `3499116ffd168c2310112e37dafaf7c0ed278e0d`.

## Completed milestone — editable art direction

The [accepted decision](ART-DIRECTION-DECISION.md) and initial metadata at `570fc96d3aabcebd31a222133215758f10af7d40` now have a working [preview, impact query and validator](../scripts/art_direction.py). The [metadata guide](../art-direction/README.md) covers the production workflow, scene overrides, exact request preservation and incremental backfill.

The coordinator directly inspected the hash-verified PNGs for VBG-000009 and VBG-000015 and completed both output records with observations, uncertainty and the existing independent acceptance receipts. A third observation records the earlier accepted Noah in Genesis 6:9–12, with its historical prompt and attempt. There are two indexed scene specifications and three inspected outputs. All 44 standard-library tests, metadata validation, queue validation, gallery check and collection verification passed. This milestone used zero image-generation calls.

Next metadata work can begin with the remaining earlier Noah original in Genesis 6:5–8 and then the other generated originals. The 195 inherited paintings still need incremental indexing. Proposed appearance revisions can be previewed in text. The ten assignments now have published author inputs and independent editorial decisions.

## Current production and independent review

- Live queue enabled. Eight lifetime reservations, two on December 10 (America/Boise), caps 18 lifetime / 18 daily / one per invocation. Seven accepted generated originals plus 195 inherited, including the two accepted pilots. All ten continuation scenes are pending, zero newly reserved, generated or visually accepted. No unresolved dispatch or active claim. One other pending scene (000004) remains blocked.
- PRs [#3](https://github.com/bentlema/bible-visual-guide/pull/3), [#4](https://github.com/bentlema/bible-visual-guide/pull/4) and [#5](https://github.com/bentlema/bible-visual-guide/pull/5) merged. PR #2 remains a historical draft. Reviewer 000006 completed run `dc79a641-bc7c-8329-bff2-0be60763f814`. It verified all ten exact prompt/brief/spec sets, all 45 KJV PCE verse lines, and source, reference and profile pins. The seven unchanged prompts retained their hashes. The other three corrections cover no exposed land (000012), the eight family members by relationship (000013) and Noah and his sons receiving the message (000019). All 30 input fingerprints were checked again on integrated main.
- Guard and author commits remain ancestors of main. Integrated main `13cf3505d4e6ecdd87e74c371c08bd745ce6a4c6` passed 45 local tests plus queue, art direction, collection and gallery checks and [push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48598445721). [Activation](https://github.com/bentlema/bible-visual-guide/commit/c3210c37c2a11024746ca49771246871b7b9cc8a) ([push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48598936805)); [Worker A assignment](https://github.com/bentlema/bible-visual-guide/commit/2d33586ba5f7f8209a9617a8b5b091816fd716fe) ([push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48599382043)); [Worker B assignment](https://github.com/bentlema/bible-visual-guide/commit/f329d8f20c2483174f0eeac687b84b90ac40f026) ([push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48599879015)). Engineering issue #1 closed as completed.
- The earlier two pilot tool intervals were 27.3 s and 22 s without observed overlap. Provider usage and actual rendering concurrency remain unavailable. Gather fresh native intervals, receipt readbacks and bottlenecks as scenes publish.
- Both matching worker results are terminal. Each result timestamp follows its matching run start. On live main both target assignments remain unclaimed; both scenes are pending with empty attempts, artifacts and reviews. No referenced original exists for either scene, so there is no pixel review or observed-output metadata. The two runs used zero new reservations and made zero native calls. No native timing or provider usage was available. Both failed attempts to publish their stop evidence; the exact recovered receipts below preserve the pre-claim records. The queue CLI could not produce a normal run receipt because no queue run was claimed.

| Scene / worker | Queue invocation | Scheduler run | Result created / terminal (UTC, Dec 10) | Elapsed | Stop evidence |
|---|---|---|---|---|---|
| VBG-000010 / 000004 | `test03-cont-000010-01` | `0a21f6e4-3be0-8323-9d19-478bc3ea5073` | 17:09:20.725574 / 17:09:20.937890 | 222.17 s | [Scene stop receipt](../production/runs/worker-a-test03-cont-000010-01-vbg-000010.json) |
| VBG-000016 / 000005 | `test03-cont-000016-01` | `6bc819b0-6ddc-832a-add1-240456661aab` | 17:15:21.947382 / 17:15:22.184003 | 225.96 s | [Scene stop receipt](../production/runs/worker-b-test03-cont-000016-01-vbg-000016.json) and [worker stop record](../production/runs/worker-b-test03-cont-000016-01.json) |

- Rechecked the brief, spec and prompt fingerprints against both editorial attestations. The approved prompt files are 1,374 and 1,051 bytes respectively and both end in period (0x2e). Appending LF changes the independently attested hashes. The next coordinator action is to reconcile the task/pilot trailing-LF instruction with the actual capability contract and exact approved bytes. Either resolve the instruction with verified support for dispatching the approved files as saved or prepare versioned prompts with the LF and obtain independent exact-byte review before resuming. Keep the original inputs and attestations. The first ordered assignments remain 000010 and 000016. No successor worker or Phase 4 has been arranged.

## Existing reusable scheduled tasks

All use fresh chats. The coordinator continuation has exactly one occurrence, and its original prompt, model, effort and fresh-chat setting were confirmed by readback.

| Task | ID | Model / effort | Verified state |
|---|---|---|---|
| 000003 Coordinator | `6b19dc5206308190830b9d8105f9201a` | gpt-6.2-astra / xhigh | Previous run `82478838-0ae8-832f-ba6c-e8cbed13266f` completed at 10:07:31 MST. One continuation scheduled for December 10 at 11:15 MST to reconcile both stops. |
| 000004 Worker A | `6b19dccb73c08190a5c4f655a10a4de5` | gpt-6.2-sol / low | Finished. VBG-000010 stopped before claim. No next occurrence. |
| 000005 Worker B | `6b19dd04b8408190a57e7d6e2403287e` | gpt-6.2-sol / low | Finished. VBG-000016 stopped before claim. No next occurrence. |
| 000006 Reviewer | `6b19dd4a9fb48190a3b0ed8424844ca6` | gpt-6.2-sol / xhigh | This bounded review handoff reconciled both pre-claim stops. No additional review arranged. |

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
