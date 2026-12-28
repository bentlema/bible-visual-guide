# Coordinator ownership and interruption recovery

The sole writer is the existing hourly task 000003. All examples describe private, in-memory metadata. Keep the active release and all job, media, budget, scope and review checks. Never upload a lock file, task prompt, signed URL, private artifact or credential to the guide.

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
- A different occurrence may use this evidence for ordinary terminal **idle** recovery only. All terminal, head, proof and conditional-write checks still apply. A busy transaction always stops automatic recovery, even if the handoff or CI is green. Report the exact missing boundary. Never close another run using its recorded token.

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

The helper confirms each child before advancing. A lost update response requires exact readback. On an unconfirmed creation, failed fence, contradictory result or changed context, stop without replaying a mutation. If interrupted between writes, reconcile the private ref first. The original continuous owner can finish from its confirmed idle SHA. A successor must use the normal recovery rules above.

## Evidence at a boundary

Authenticate both main heads, the active manifests, policy pins, private read and ticket histories including removals and every staged branch, public charges, verifier requests, receipts, successful first-attempt jobs, outstanding workers, unused signed capabilities and preserved private checkpoints. Check all pages. Reconcile the [transaction history](TRANSACTION-RECOVERY.md) and the [owner inbox](REVIEW-BACKLOG.md). A verified prefix may have work left. Any live issuer, verifier or writer, unmerged side effect, lost response, unfinished transfer, charge lacking its receipt, competing branch, missing required checkpoint, incomplete survey or conflict blocks automatic recovery.

Only after checking those facts, project the fresh evidence to `proof` with guide and publisher set to their exact checked SHAs, history_complete and checkpoints_verified true, and unresolved, active_jobs and divergent_stages each an empty list. Do not use a template declaring success. A normal staged branch already incorporated in main is historical evidence. A pending read-only handoff CI check still requires green main before further production. Recovery grants ownership only. Reconcile again from live heads after acquiring and before dispatch.

## Failure drills

Use local fixtures with no network or provider calls. Run `python3 -B -m unittest discover -s tests -p 'test_run_lock.py'` and `python3 -B -m unittest discover -s tests -p 'test_coordinator_lock.py'`. Test restart after a busy interruption, an early scheduled start, a missing owner, a changed SHA, malformed metadata and incomplete release evidence before changing this protocol. A lock proposal is never a live qualification.

## Health and escalation

Run `python3 -B scripts/coordinator_health.py` on the clean, full-history, current guide main with the same reduced task object on stdin. Check at preflight and closeout. Report the current run separately because the scheduler may still label it in progress. Keep health reporting independent of lock writes. If acquisition fails, report the exact failed read or transition and elapsed time directly, without changing a repository.

The report compares up to six finished occurrences with additions on guide main. On changed start, optionally supply the authenticated v3 snapshot with lineage as `clock_commit` beside the reduced task's `id`. The report can then show both the original and observed start. Unassigned events between windows trigger an alert and interrupt the quiet count. Investigate them without attributing a save from timing alone. A request by itself cannot establish success. Handoff edits alone do not clear a stall.

For pending work, `watch` means the most recent completed window showed no tracked activity. At `alert` (two or more consecutive quiet windows), surface the last safe boundary, missing evidence, elapsed phase and next action in the existing Coordinator report. Escalate any ambiguous call, write, read or ownership immediately. If there is no work, distinguish idle from a stall. Never launch a watchdog writer or treat a health indicator as permission to retry.
