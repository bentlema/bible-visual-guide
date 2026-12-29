# Resume a comparison sheet safely

[Production series](S3-SERIES.md) · [Reader](S3-BATCH-READER.md) · [Publication](PRODUCTION-PUBLICATION-PROTOCOL.md)

## Single writer

000003 keeps its hourly schedule. The scheduler has no exposed runtime control. Plan at most 27 minutes for a sheet run including closeout. Reserve three minutes and start closeout by minute 24 or earlier if required. Keep the 25-minute generation plan, 24-call aggregate ceiling, existing daily and provider limits, eight per roster, reviewed releases and all holds. The publication budget includes preflight and is never added to the generation budget.

Use actual UTC start including preflight. For scheduled runs use scheduled_for + 60 minutes as the next distinct slot even when started early. Ignore a displayed next_run_time equal to this run's own slot. For manual runs use the next scheduled slot after start. If metadata is ambiguous reconcile peek run IDs and UTC schedule before starting work. Cap each phase at the earliest of its start-relative planning deadline (25 or 27 minutes from run start), hard platform deadline if known and next distinct slot. Recheck remaining time before each transaction including closeout. Never reset the clock.

Example (UTC, rounded to seconds). A 17:18:26 scheduled run starting at 17:02:41 has its next slot at 18:18:26. Generation planning ends at 17:27:41 and sheet planning at 17:29:41 unless bounded earlier. With a three-minute reserve, begin closeout by 17:24:41 for generation or 17:26:41 for a sheet. A manual start at the same time must respect 17:18:26. A late scheduled start at 18:10 still stops planning by 18:18:26. An earlier platform deadline wins in every case. Skip if already out of time. Keep the lock throughout closeout.

Before starting, check task history, live heads, branches, handoff, open requests and receipts. Do not overlap another writer. See the [writer lock overview](architecture/operations.md#coordinator-writer-lock) for the role of the private publisher ref `refs/heads/coordination/000003`. This dedicated ref never triggers production. Do not merge it into main.

The [run-bound procedure](COORDINATOR-RECOVERY.md) governs new lock transitions. Use v3 for new acquisitions and the [fenced closeout helper](../scripts/close_coordinator.js) at the final verified boundary. A later scheduler start cannot restart the clock or transfer ownership. Never switch protocols during a run. The legacy helper validates historical transitions only. Use the [transaction recovery checks](TRANSACTION-RECOVERY.md) before new work.

### Legacy lock format

1. Use the [authenticated snapshot](#authenticated-snapshot) for both acquisition and release. Generate a fresh UUID4 for acquisition. Pass the checked commit JSON on stdin to `python3 -B scripts/coordinator_lock.py acquire UUID`. Only the original seed or a valid release is eligible. On a busy, missing or uncertain ref, stop before production. Never seize a lock by age.
2. Submit the exact returned parent, unchanged tree and message through create_commit. Use update_ref on coordination/000003 with expected_sha equal to that parent and force false. Confirm the resulting SHA by readback. Concurrent candidates are siblings, so only one can fast-forward. No files or production metadata are written by lock operations. Production writes still require their normal guard and exact-head procedure.
3. Recheck ownership before each side effect. Finish in-flight work and record material progress before release. Run the same procedure with `release UUID` on the exact acquired SHA. Never release someone else's lock. After an interrupted occurrence reconcile the recorded run, branches, any outstanding slots and surviving bytes before explicit recovery of a stranded lock. No parallel rescue writer.

### Authenticated snapshot

Use the authenticated GitHub **fetch URL** tool for this private ref. The summarized fetch_commit operation omits the required parents and tree. Local private Git credentials are unnecessary. Copy the reviewed [read-only JS function](../scripts/read_coordinator_lock.js) into the runner’s JS tool context and call it with the single GET connector as follows.

```js
const current = await readCoordinatorLock(args => tools.mcp__codex_apps__github_fetch(args))
```

The base is `https://api.github.com/repos/bentlema/bible-visual-guide-publisher/`. Parse the connector’s `structuredContent.content` as JSON. Read `git/ref/heads/coordination/000003`, then `git/commits/{sha}`. Incomplete fields trigger `commits/{sha}` at the identical SHA using the top-level parents and nested commit.tree and commit.message. A legacy release must have its matching acquisition as sole parent. A run-bound release must have its own matching idle parent. Both retain the unchanged seed tree. Confirm the ref again. Disagreement, missing evidence or permanent failure stops the run. Retry only transient lock GET failures after 5, 10 and 20 seconds within the original deadline. Never retry a mutation on an ambiguous response. Re-read the ref and exact proposed commit to reconcile, stopping on uncertainty. Do not substitute a public guide tree, a cached release or a local Git login.

## Before the single read

Skip completed packets. Eight saved originals mean zero generation calls for those identities. Verify the actual issuer and verifier jobs, source pins, prior main and staged requests, release manifests and guard status. Check for a saved checkpoint **before** requesting a read. A request on any branch requires reconciliation. Never replay an uncertain operation.

Renew the harmless private transport probe using the staged publisher procedure before a fresh batch read. Verify its ZIP size and digest, request, owner, source, nonce and receipt hash. Run the unsigned regional HEAD from the same runner. Only that preflight may retry transient errors after 5, 10 and 20 seconds. Verify private scratch, authenticated Library recovery, exact output preservation and the configured TLS proxy path if required.

Budget for the entire remaining sequence using observed stage, signer, transfer, verifier and CI times. Reserve five uninterrupted minutes for retrieval **and verification**, plus time to build, independently check, save and restore the checkpoint. The five minutes start at signing. Never spend the read without that window. If the ten outputs cannot all fit, use verified slot boundaries below. Do not begin a slot unless its entire measured transaction and closeout fit. Finish any save in flight. If capacity cannot support even one safe step, report the specific blocker once and wait for a changed condition.

## Private checkpoint

Use the existing [reader](S3-BATCH-READER.md) and series_sheet build commands. Keep private inputs outside every Git worktree. After pixel reconstruction, save only the ten derived outputs and exact metadata plan with the [checkpoint helper](../scripts/sheet_checkpoint.py). PLAN is the reviewed asset-plan.json. OUTPUT is the private build directory. ARCHIVE is a new private ZIP named for the scope.

```bash
python3 -B scripts/sheet_checkpoint.py save "$PLAN" "$OUTPUT" "$ARCHIVE"
```

Save the archive in the owner's private Library. Retain the digest, size, exact filename, version and Library receipt privately. Never include original members, credentials, signed URLs, ticket bundles or logs. Verify a fresh download against the original SHA-256. Restore to a new directory using the exact plan, then publish just the guarded plan on guide main. Preserve the archive through completion. On recovery verify the plan against main, pinned inputs, hashes and previous build evidence. If the plan never landed, reconcile the original build and archive first. Never infer a missing read is unused from an absent plan.

```bash
python3 -B scripts/sheet_checkpoint.py restore "$PLAN" "$ARCHIVE" "$NEW_DIRECTORY" "$SHA256"
```

## Resume from a verified prefix

Read full private ticket history including removed requests, staging refs, guide verification requests and live first-attempt jobs. Reconcile outstanding work first. Build two private JSON arrays in transaction order for this scope alone. ISSUED includes **all** derived private ticket requests, including outstanding ones. VERIFIED contains exact independently authenticated verifier results. Never construct ISSUED from successes alone. Confirm issuer IDs and digests against both remote histories. Refresh guide main before running from its root.

```bash
python3 -B scripts/sheet_checkpoint.py next "$PLAN" "$ISSUED" "$VERIFIED"
```

The helper checks the exact prefix against pinned verification requests. Local validation cannot authenticate remote jobs. A mismatch, missing evidence, staged-only request, duplicate or ambiguous PUT blocks new issuance. Preserve the private PUT receipt until the public verification request is confirmed. Reconcile an interrupted slot using existing evidence only. Never automatically reissue, re-upload, redraw or request a second bundle.

Continue only at the returned unused asset ID using the existing publication protocol. Verify every save before advancing. An independently verified slot is durable in S3, private ticket history and guide verifier evidence. Reconstruct the private per-asset evidence wrappers from these records after interruption. On `finalize` use series_sheet finalize, publish the single packet receipt, verify readback and present private copies to Mark. Likeness approval stays separate. Resume independent eligible rosters under the existing authorization.
