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
3. **Fence each transaction.** Set `begin` before the first side effect of a pair, single-use read, slot or metadata transaction. Include staging, transport renewals and handoffs. Remain busy through the verified boundary. Re-read ownership before **each** write, call, signed retrieval and PUT. A different SHA, run or token stops further effects. During a long transaction use `heartbeat` at a safe wait boundary and confirm readback. A newer ref cannot revoke an already issued ticket.
4. **Checkpoint.** Only use `idle` after confirming the transaction and complete evidence. Recheck the current heads. Use `release` from idle after work, including closeout, stops. A failed preflight with no transaction can release directly from idle. An uncertain external effect stays busy with private evidence preserved. Report its exact phase for reconciliation. Never release that owner by age.
5. **Recover.** Only the sole new occurrence can use `recover`. Require an idle v2 owner, the exact prior task run explicitly completed or failed with a completion timestamp earlier than the new actual start, unchanged main heads, the complete proof below and another exact ref read immediately before the conditional write. The transition moves directly to the new owner. There is no unlocked interval. A live, busy, unknown, absent or ambiguous owner needs explicit reconciliation. No second Coordinator, timer-based takeover or force push.

## Evidence at a boundary

Authenticate both main heads, the active manifests, policy pins, private read and ticket histories including removals and every staged branch, public charges, verifier requests, receipts, successful first-attempt jobs, outstanding workers, unused signed capabilities and preserved private checkpoints. Check all pages. Reconcile the [transaction history](TRANSACTION-RECOVERY.md) and the [owner inbox](REVIEW-BACKLOG.md). A verified prefix may have work left. Any live issuer, verifier or writer, unmerged side effect, lost response, unfinished transfer, charge lacking its receipt, competing branch, missing required checkpoint, incomplete survey or conflict blocks automatic recovery.

Only after checking those facts, project the fresh evidence to `proof` with guide and publisher set to their exact checked SHAs, history_complete and checkpoints_verified true, and unresolved, active_jobs and divergent_stages each an empty list. Do not use a template declaring success. A normal staged branch already incorporated in main is historical evidence. A pending read-only handoff CI check still requires green main before further production. Recovery grants ownership only. Reconcile again from live heads after acquiring and before dispatch.

## Failure drills

Use local fixtures with no network or provider calls. Run `python3 -B -m unittest discover -s tests -p 'test_run_lock.py'` and `python3 -B -m unittest discover -s tests -p 'test_coordinator_lock.py'`. Test restart after a busy interruption, an early scheduled start, a missing owner, a changed SHA, malformed metadata and incomplete release evidence before changing this protocol. A lock proposal is never a live qualification.

## Health and escalation

Run `python3 -B scripts/coordinator_health.py` on the clean, full-history, current guide main with the same reduced task object on stdin. Check at preflight and closeout. Report the current run separately because the scheduler may still label it in progress. Keep health reporting independent of lock writes. If acquisition fails, report the exact failed read or transition and elapsed time directly, without changing a repository.

The report compares actual start and finish times for up to six finished occurrences with additions on guide main. Each window lists the scheduler status alongside new original receipts, plans, verification requests and final sheet receipts. These are activity signals. Only independently checked evidence counts as a verified save. Git timestamps provide approximate attribution. A request by itself cannot establish success. Handoff edits alone do not clear a stall.

For pending work, `watch` means the most recent completed window showed no tracked activity. At `alert` (two or more consecutive quiet windows), surface the last safe boundary, missing evidence, elapsed phase and next action in the existing Coordinator report. Escalate any ambiguous call, write, read or ownership immediately. If there is no work, distinguish idle from a stall. Never launch a watchdog writer or treat a health indicator as permission to retry.
