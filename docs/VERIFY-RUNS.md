# Consolidated issuer and verifier audit

Use this read-only check in the existing 000003 Coordinator when reconciling [transaction evidence](TRANSACTION-RECOVERY.md). Keep the release, one writer, current scheduling and all admission checks. This groups metadata reads only. Every asset still needs its own issuance, conditional upload and independent version readback.

## Procedure

1. Record both live main heads and the coordination ref. Reconcile the complete release and all active, failed and staged requests across both repositories. Use a separate ordered recovery snapshot per active scope. A missing verification, unresolved request or conflicting result blocks work even when all earlier entries passed.
2. Use the reviewed [verifyRuns function](../scripts/verify_runs.js) from the validated guide checkout in the Coordinator’s JS context. Supply only the authenticated GitHub GET connector. Pass the same private snapshot’s `verified` array, ordered by original, labeled key, comparison and preview. Each entry supplies numeric `issuer_run` and `verification_run` plus `issuer_commit` and `verification_commit` as full lowercase Git SHAs. The helper takes 1–18 entries. For an empty, independently confirmed prefix, there are no prior jobs to check.
3. Await one audit at a time. For each asset the helper concurrently reads the issuer run, issuer jobs, verifier run and verifier jobs, at most four requests in flight. It checks both repository identities, owner, original and triggering actors, main push, first attempt, head commit, workflow IDs and paths, reusable workflow revisions, exact job sets, successful staging, issuance, delivery and readback steps. It drains the four reads before advancing. It never follows a result URL or requests credentials, logs, artifacts or S3 objects.

```js
const summary = await verifyRuns(tools.mcp__codex_apps__github_fetch, snapshot.verified)
```

4. On any error stop the audit, record the sanitized slot and phase, and reconcile before acting. A missing response or a changed workflow requires investigation. Never retry a side effect. Independently check exact verifier output, issuer evidence, media guards, required CI steps, request history and private checkpoints. Run the [local recovery validator](../scripts/transaction_recovery.py) on the same snapshot. Recheck both main heads and ownership before acting. Discard stale observations on change. Neither the audit nor its counts authorize a write or prove that supplied history was complete.

## Validation

Run `python3 -B -m unittest discover -s tests -p test_verify_runs.py` offline. Fixtures cover 18 assets, the four-read bound, malformed input, response errors, wrong identities, changed workflows, missing or skipped steps, and failure with other reads still in flight.

A December 27 read-only rehearsal on the [Elidad–Shiphtan receipt](../production/portraits/keys/20261226-numbers-elidad-shiphtan/receipt.json) and its eight original receipts passed 36 run checks and 54 job checks in 72 GETs over 11.4 seconds. This measures one metadata audit. No serial control or complete production cycle was timed. Keep the v1 transaction boundaries and full plan and receipt validation.

A second rehearsal against the open Elizaphan–Ammihud prefix checked all 16 saved assets, 32 runs and 48 jobs in 64 GETs over 12.5 seconds. Replaying the eight original and eight derived requests against their guide commits and private issuance records returned `restore_checkpoint` with `comparison` next. Both tests used metadata alone. Reconcile fresh live evidence before production.

## Current transaction boundary

Use [whole-release preflight](RELEASE-PREFLIGHT.md) first. [Grouped releases](REVIEW-GROUPS.md) extend replay to three precise derived transactions. Each requires complete member evidence before sharing job identifiers.

## Previous single-request boundary

This implementation consolidates the Coordinator’s evidence checks into a single bounded operation per scope. Keep generation in authorized pairs and every stage, ticket, conditional PUT, commit and independent readback separate. The current production verifier checks one immutable request addition against one parent. A multi-file push cannot satisfy that contract. A future grouped protocol needs isolated tests of per-member evidence, interruption after each PUT, partial verifier results, duplicate IDs and history replay before any write-path change. Retain the original full CI for plans and final receipts. Record end-to-end elapsed time separately from audit time. No six-to-eight-sheet throughput claim follows from these read timings.
