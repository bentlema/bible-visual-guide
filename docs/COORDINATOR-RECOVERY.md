# Coordinator ownership and interruption recovery

**Migration exception · December 30, 2026.** The hourly task 000003 is paused. Its last idle checkpoint now has a verified terminal retirement record. The image-gen writer holds epoch 1. Use [Kenaz status](architecture/image-gen.md#release-and-monitor-kenaz) to investigate the new job. Follow the [handoff](CURRENT-HANDOFF.md) and [terminal retirement procedure](architecture/image-gen.md#writer-retirement-and-transfer). A retirement record permanently closes the legacy path. Leave the private branch intact. Never interpret that record as a normal idle owner, release or failure to clear.

The following recovery procedure describes the legacy hourly task 000003. See [how the writer lock works](architecture/operations.md#coordinator-writer-lock) for ownership and state transitions. Keep the active release and all job, media, budget, scope and review checks. Never upload a lock file, task prompt, signed URL, private artifact or credential to the guide.

## Reading a completed run

Read the private publisher’s [coordination history](https://github.com/bentlema/bible-visual-guide-publisher/commits/coordination/000003/) from acquisition to release. Match the scheduler occurrence to the run ID, then follow the parent chain. The GitHub account alone cannot distinguish two runs. Check the guide and publisher evidence independently. The following example omits the private record and shows Git commit times in UTC on December 29, 2026.

| UTC | State and phase | What happened |
| --- | --- | --- |
| 06:00:07 | `idle` · preflight | The Coordinator acquired the lock. |
| 06:01:32 | `busy` · pair | The owner began work on [Lasharon and Taanach](https://github.com/bentlema/bible-visual-guide/commit/e6aac9cfb35bb97c9d8458e943a5a27ba3d49341). |
| 06:07:34 | `busy` · pair | The same owner recorded a heartbeat. The original deadline still applied. |
| 06:13:42 | `idle` · pair | The owner had verified both receipts for [Lasharon](https://github.com/bentlema/bible-visual-guide/commit/a2946af06a18c62519f679ea56d122b46c8cf1ec) and [Taanach](https://github.com/bentlema/bible-visual-guide/commit/22d2748e60fbe921b9d7bf36395159335b04f789). It retained the lock. |
| 06:13:53 | `busy` · metadata | The same owner began the handoff. |
| 06:15:24 | `idle` · metadata | The [handoff](https://github.com/bentlema/bible-visual-guide/commit/ffc855260fe2b3b8477c638cd79154dbd91da929) passed its checks. The owner recorded a verified checkpoint. |
| 06:16:59 | `released` · closeout | The owner released the lock. A later occurrence could now attempt normal acquisition. |

If the run had stopped at 06:15:24, a successor would have needed the terminal idle recovery checks below. Stopping at 06:13:53 would instead leave a busy handoff requiring explicit reconciliation. Even a successful handoff check cannot supply the missing idle transition.

## Private ref lifecycle

Use the authenticated [snapshot reader](S3-RESUME.md#authenticated-snapshot). Use `python3 -B scripts/run_lock.py ACTION` with the following bundle on stdin. This helper prints a proposal only. The connector must authenticate each source. A local JSON file cannot establish authority.

| Field | Required source |
| --- | --- |
| commit | Fresh normalized result for the private coordination ref, including the exact SHA, parent, message and tree |
| task | Fresh authenticated peek of 000003 with recent runs. Keep id, is_enabled and run_details.run_history.runs with id, recorded_status, started_at, scheduled_for, completed_at. Never include the task prompt. |
| run_id, token | This occurrence's actual scheduler ID and a separate fresh UUID4 held for the entire run. Never infer an occurrence from the hour. |
| guide, publisher | Both current main commit SHAs after reconciliation |
| phase, transaction | Use preflight and none initially. For begin use pair, slot, read or metadata and a unique lowercase alphanumeric or hyphenated work ID. Keep both unchanged through heartbeat and idle. |
| owned_sha | For every operation after acquisition, the SHA confirmed by readback of the preceding ownership write |
| proof | For idle and recover, the authenticated reconciliation described below |

The helper uses UTC at execution. Use actual scheduler start, observe any earlier platform and next-slot limit, and check the time for the **whole** operation plus closeout before beginning. Preflight and ownership operations count against the same clock. A heartbeat never extends a deadline.

1. **Acquire.** Use `acquire` from a validated release. A v1 release must match its preceding acquisition. A missing current run, overlapping run, missing parent, wrong tree or unbound busy record stops the attempt.
2. **Commit once.** For every transition, submit exactly the returned parent, tree and message to create_commit on the private publisher. Advance only coordination/000003 with expected_sha equal to that parent and force false. Re-read that ref and check exact new SHA, single parent, unchanged seed tree and exact message. Preserve the new SHA privately. On a lost response query the exact outcome. Never retry a mutation blindly. A race loser stops before any side effect.
3. **Fence each transaction.** Set `begin` before the first side effect of a pair, single-use read, slot or metadata transaction. Include staging, transport renewals and handoffs. Remain busy through the verified boundary. Before **each** production write, call, signed retrieval and PUT, refresh the lock and peek and run `check` with the owned SHA, phase and transaction. This read-only check returns the exact SHA and original deadline. Never submit its output as a write. Check main ancestry, time, authorization and transaction-specific evidence separately. During a long transaction use `heartbeat` at a safe wait boundary and confirm readback. A newer ref cannot revoke an already issued ticket.
4. **Checkpoint.** Only use `idle` after confirming the transaction and complete evidence. Recheck the current heads. Use `release` from idle after work, including closeout, stops. A failed preflight with no transaction can release directly from idle. An uncertain external effect stays busy with private evidence preserved. Report its exact phase for reconciliation. Never release that owner by age.
5. **Recover.** Only the sole new occurrence can use `recover`. Require an idle owner, the exact prior task run explicitly completed or failed with a completion timestamp earlier than the new actual start, unchanged main heads, the complete proof below and another exact ref read immediately before the conditional write. The transition moves directly to the new owner. There is no unlocked interval. A live, busy, unknown, absent or ambiguous owner needs explicit reconciliation. No second Coordinator, timer-based takeover or force push.

## Start changes and closeout · December 28, 2026

Start new acquisitions with v3. Never upgrade an active owner in place. The reader still checks paired legacy releases. V2 has no pinned slot and cannot use the changed-start rule. Preserve the exact task ID, scheduler ID, UTC scheduled_for, initial start and deadline, separate private UUID4 and last confirmed SHA. The scheduler can report a later start under the same ID. A second execution has no right to copy a token from Git, adopt an owner, repeat a slot or restart a budget.

If the scheduler start changes, stop new effects immediately. Preserve any returned bytes and receipts privately. Use `readCoordinatorLock(get, undefined, true)` to collect the exact current record, uninterrupted same-owner lineage and acquisition boundary. Use that returned object as `commit`. Only a later observation within the original deadline, following the authenticated acquisition commit, with the same unique slot, ID, token, tree and ordered transitions and no competing occurrence qualifies. An earlier or unknown start, changed slot, broken ancestry or incomplete evidence stops the operation. Never substitute a different start in peek data.

- A continuous execution still holding its original credentials may only complete a proven `idle` and `release`, or release its existing idle. A changed-start idle remains closed to work even if the scheduler subsequently reverts the field.
- A different occurrence may use this evidence for ordinary terminal **idle** recovery only. All terminal, head, proof and conditional-write checks still apply. Busy still blocks acquisition and ordinary recovery, even with green CI. Only the [isolated roster finalizer](#interrupted-roster-rotation) can resolve the exact metadata case below. Report any other missing boundary. Never use another run’s recorded token to act as that owner.

Prepare the closeout callbacks during preflight. For early starts, aim to finish the full handoff and both lock writes before the named slot when feasible. Count all evidence checks and both readbacks against the reserve. Use measured times and retain at least three minutes for closeout. The next distinct slot and original hard caps still apply. Do the full reconciliations as work progresses. After the final material transaction, verify the isolated handoff, exact stage and green main jobs. Refresh both heads, history changes, stage survey, active work and outstanding effects. Close immediately before preparing the user report. Never use the reporting phase to start another transaction.

Use [closeCoordinator](../scripts/close_coordinator.js) once for final closeout. Keep the callbacks and intermediate values private. `get` is the authenticated GitHub fetch callback. `context(action, commit)` returns fresh reduced task and both heads, plus the full authenticated proof for idle. `propose(bundle, action)` invokes the live `python3 -B scripts/run_lock.py ACTION` with the exact bundle on stdin and parses only successful JSON. Never supply a custom clock.

```js
const result = await closeCoordinator({run_id, token, owned_sha}, {
  read: full => readCoordinatorLock(get, undefined, full),
  context, propose,
  create: args => tools.mcp__codex_apps__github_create_commit(args),
  update: args => tools.mcp__codex_apps__github_update_ref(args)
})
```

The helper refreshes the scheduler, both heads and the ref before creation and again before moving the ref. A detached child has no authority. The helper confirms each child before advancing. A lost update response requires exact readback. On an unconfirmed creation, failed fence, contradictory result or changed context, stop without replaying a mutation. If interrupted between writes, reconcile the private ref first. The original continuous owner can finish from its confirmed idle SHA. A successor must use the normal recovery rules above.

## Evidence at a boundary

Authenticate both main heads, the active manifests, policy pins, private read and ticket histories including removals and every staged branch, public charges, verifier requests, receipts, successful first-attempt jobs, outstanding workers, unused signed capabilities and preserved private checkpoints. Check all pages. Reconcile the [transaction history](TRANSACTION-RECOVERY.md) and the [owner inbox](REVIEW-BACKLOG.md). A verified prefix may have work left. Any live issuer, verifier or writer, unmerged side effect, lost response, unfinished transfer, charge lacking its receipt, competing branch, missing required checkpoint, incomplete survey or conflict blocks automatic recovery.

Only after checking those facts, project the fresh evidence to `proof` with guide and publisher set to their exact checked SHAs, history_complete and checkpoints_verified true, and unresolved, active_jobs and divergent_stages each an empty list. Do not use a template declaring success. A normal staged branch already incorporated in main is historical evidence. A pending read-only handoff CI check still requires green main before further production. Recovery grants ownership only. Reconcile again from live heads after acquiring and before dispatch.

## Failure drills

Use local fixtures with no network or provider calls. Run `python3 -B -m unittest discover -s tests -p 'test_run_lock.py'` and `python3 -B -m unittest discover -s tests -p 'test_coordinator_lock.py'`. Test restart after a busy interruption, an early scheduled start, a missing owner, a changed SHA, malformed metadata and incomplete release evidence before changing this protocol. A lock proposal is never a live qualification.

## Health and escalation

Run `python3 -B scripts/coordinator_health.py` on the clean, full-history, current guide main with the same reduced task object on stdin. Check at preflight and closeout. Report the current run separately because the scheduler may still label it in progress. Keep health reporting independent of lock writes. If acquisition fails, report the exact failed read or transition and elapsed time directly, without changing a repository.

The report compares up to six finished occurrences with additions on guide main. On changed start, optionally supply the authenticated v3 snapshot with lineage as `clock_commit` beside the reduced task's `id`. The report can then show both the original and observed start. After a verified terminal roster repair, the full paired release records a separate metadata_release_after_completion timestamp. This never extends the scheduler window, credits the old run with new work or clears a quiet alert. Unassigned events between windows trigger an alert and interrupt the quiet count. Investigate them without attributing a save from timing alone. A request by itself cannot establish success. Handoff edits alone do not clear a stall.

For pending work, `watch` means the most recent completed window showed no tracked activity. At `alert` (two or more consecutive quiet windows), surface the last safe boundary, missing evidence, elapsed phase and next action in the existing Coordinator report. Escalate any ambiguous call, write, read or ownership immediately. If there is no work, distinguish idle from a stall. Never launch a watchdog writer or treat a health indicator as permission to retry.

## Interrupted roster rotation

### Why the old release could remain active

At the December 29 01:18 UTC slot the scheduler reported two starts for one occurrence. The rotation began at 01:07:18. Both stage guards had passed by 01:07:55. Guide main advanced at 01:08:05 and the scheduler changed the start from 00:54:43 to 01:11:44 while [guide validation](https://github.com/bentlema/bible-visual-guide/actions/runs/52422592548) was running. Validation succeeded at 01:11:55. The previous clock rule correctly denied further writes, but the next occurrence could only recover idle owners. The publisher still had the former manifest. The scheduler's internal reason for changing its report is unknown.

The operator reconciled the stopped owner after termination. The original [publisher stage](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/52422538877) was the only pending private commit. A conditional fast-forward and [main guard](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/52438550411) restored matching manifests. The operator verified the closing idle and paired release separately. There were no new media operations.

### Prepare future changes

1. Finish and verify every old packet. Keep prior approvals and unresolved reviews in the inbox. Freeze eligible inputs under normal review. Use one v3 metadata transaction named `<book>-<count>-rosters-<first eight characters of scheduler ID>`. Use the identical `media-stage/<transaction>` branch name in both repositories. Capture both original heads. Keep all other work out of this transaction.
2. Follow normal admission and proposal checks for each single-parent commit. Stage guide then publisher, including the exact same manifest bytes. Check **both** first-attempt stage guards and wait at least two seconds after the later one. Recheck the original clock, ownership, both branches and both bases. Advance guide only. Check the guide push guard and full validation, then recheck the fence and promote the existing private candidate only. Verify the private push guard, exact release bytes and full preflight before idle. Never change a roster in place.
3. Budget for both full checks, readbacks and closeout. Prepare fences before the first side effect. For early starts, defer a new rotation if the measured full transaction plus reserve cannot finish before the named slot. This extra scheduling margin never extends the true deadline. A changed start stops new effects even if a job subsequently passes.

### Finish only a proven rotation

A later, sole in-progress 000003 occurrence may reconcile a **terminal** changed-start owner before ordinary acquisition. The busy fence stays in place. No acquiring busy, second writer, takeover by age, unchecked token reuse, clock reset, recreated stage, rendering, signing, AWS access or production work in the repair occurrence. The original record is preserved as history. A detached commit alone proves nothing.

- Require the full authenticated v3 lineage to the acquisition boundary. Freeze the successor ID, start and slot at dispatch. If unavailable, changed or ambiguous, stop. Require unique IDs and slots, complete hourly history across the interruption, terminal timestamps, no overlap, the exact terminal owner row, and the original deadline. The stage commits, GitHub stage events and guide main pushes must all predate the changed start. The guide checks may finish later.
- Use [auditRosterStages](../scripts/roster_stages.js) on both repositories. It checks exact trees, parents, path sets, bytes, staged refs, owner jobs and required steps, ordering, outstanding workflows and ancestry. Three older non-ancestor guide drafts are pinned by both branch and SHA. Two contain old handoffs. The superseded Numbers 34 files match the activated release at `78c5590`. Any new divergence stops the repair.
- Independently complete the [boundary survey](#evidence-at-a-boundary) and [transaction replay](TRANSACTION-RECOVERY.md) for every prior and incoming scope. Use both original bases for the completed prior release. During a split, use the exact staged publisher tree for the incoming release comparison and inspect actual publisher main and all history for outstanding work. Require original and final receipt replay, authenticated issuer and verifier jobs, parent pins, private checkpoint restores, intact approvals and **zero** new charges, reads, tickets, saves or conflicting stages. The guarded counterpart alone is an expected pending change. Any other discrepancy blocks repair. Never count a staged tree as live admission.

Use [finishRosters](../scripts/finish_rosters.js) one step at a time. Supply `get`, `read`, `create` and `update` as for closeout, `audit: auditRosterStages`, and these two callbacks.

- `context(report)` refreshes the full authenticated survey, the reduced scheduler and both current main heads. Return `{task, guide, publisher, proof}`. Include the ordinary proof fields plus `proof.rotation` with the exact `transaction`, `busy_sha`, `candidate`, `manifest` (Git blob SHA) and ordered `scopes` from that verified rotation. Invalidate changed evidence. Never set flags merely to obtain a proposal.
- `propose(bundle)` invokes [roster_recovery.py](../scripts/roster_recovery.py) with private JSON on stdin on the clean full-history guide main checkout. Parse successful JSON only. The helper supplies its own UTC time and rechecks policy pins, eligibility, continuity, receipts, scheduler and exact transaction. Keep all inputs and output private.

The first argument is a private object with this field contract. Never pass a former owner's token as a credential.

| Fields | Source |
| --- | --- |
| run_id, entry_start, entry_slot | Successor's original ID, started_at and scheduled_for |
| terminal_row | Exact reduced old row from authenticated recent runs |
| transaction, busy_sha | Original transaction and its last busy SHA, including after any heartbeat |
| guide, publisher, candidate | Current main SHAs and exact publisher stage SHA |
| expected_lock | Fresh confirmed private tip SHA, initially busy or the verified closing idle child |

Call `finishRosters(entry, action, callbacks)` for the exact observed step.

1. **promote** only when guide is already the checked stage and publisher is exactly its old base. One non-force expected-head update can publish only the existing staged child. Confirm the exact ref, wait for green publisher main, then repeat the survey with the new publisher head. Skip promotion if already landed.
2. **idle** only after both exact stages are main, all checks pass and the full live release replay is clean. Confirm the closing idle child by exact readback. Carry only its new SHA as `expected_lock`.
3. **release** only from that verified closing checkpoint, including after another interruption. Confirm the paired terminal release. End the repair occurrence. The next occurrence requires normal fresh acquisition and preflight.

If a write response is lost, read back only. Stop on an unknown commit SHA, failed comparison, changed clock or conflicting result. Never retry an uncertain mutation. A later occurrence must start from the actual observed step. Code changes, handoffs, approvals, single-use reads, calls, verification or ticket transactions and all other busy states remain outside this procedure. Keep explicit operator reconciliation for them.

Run `python3 -B -m unittest discover -s tests -p test_roster_recovery.py` and `python3 -B -m unittest discover -s tests -p test_close_coordinator.py`. These use synthetic events without production writes.
