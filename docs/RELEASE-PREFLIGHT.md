# One preflight for the active portrait release

Use the existing 000003 owner, schedule, lock, admission and [transaction recovery](TRANSACTION-RECOVERY.md) rules. For [group publication](REVIEW-GROUPS.md), expand private envelopes into member requests in plan order. The helper checks the private envelope blob under the first UUID, replays each separate guide request, then checks the common job once per complete group. A partially matched group fails the whole survey. It grants no right to spend, sign, read, upload, change lock state or approve work.

1. In a clean full-history guide checkout, pin both authenticated main heads, the lock and exact matching release. Survey **all** history pages, deletions, active work, failed and outstanding requests, staged refs, reads and checkpoints across the whole release. Keep current CI, policy, approval and exact verifier output checks. A current tree alone cannot prove history.
2. From the authenticated private publisher get `git/commits/PUBLISHER_SHA`, verify the SHA and use its **tree SHA** for `git/trees/TREE_SHA?recursive=1`. Require the exact returned SHA and an untruncated tree. In private scratch outside Git (0700 directory, 0600 files), prepare JSON with `tree` equal to that response body and `snapshots` equal to the ordered array of all [recovery inputs](TRANSACTION-RECOVERY.md#private-input), including untouched scopes.
3. Supply complete inputs or reuse unchanged Git blobs. In `issued` a request UUID from the **private issuance history in order** can replace that request object. The helper reconstructs its bytes from the guide wrapper and compares the exact private Git blob ID and regular-file mode. In `verified` a finalized result can use `{"receipt_blob":"…","verification_sha256":"…"}` with the pinned guide receipt blob and the digest of the independently authenticated verification object, computed by `release_preflight.evidence_digest`. Never derive this digest from the receipt itself. Use full authenticated results for new and unfinalized items. No cache files, logs, private URLs or tokens belong in Git.
4. Run the release helper once. It checks one append-only guide request history, every scope's complete transaction rules, evidence uniqueness and both release pins. Any hold invalidates the whole report.

```bash
python3 -B scripts/release_preflight.py --publisher-head "$PUBLISHER_SHA" --tree-sha "$TREE_SHA" < "$PRIVATE/survey.json"
```

5. Pass that exact output and the ordered scope strings from the authenticated active manifest to [verifyRelease](../scripts/verify_runs.js) in the Coordinator JS context.

```js
const summary = await verifyRelease(tools.mcp__codex_apps__github_fetch, replay, orderedScopes)
```

The helper brackets the audit with fresh main refs. It uses one fresh main-push page per repository for multiple assets, individually fetches absent IDs, and always rechecks every live job and required step. Four GETs maximum in flight. Its page cache expires on return. The pages accelerate lookup only and never prove completeness or absence. Recheck both heads and ownership immediately before acting. Repeat on any change.

**Fallback.** On a cache miss or unavailable page optimization, discard the partial audit and perform full [per-scope recovery](TRANSACTION-RECOVERY.md) and [direct run checks](VERIFY-RUNS.md) for every scope. If histories, identities, results, stages, jobs, checkpoints or heads differ or are uncertain, stop and reconcile. Never retry a side effect or treat absence as clearance.

## Evidence

A read-only rehearsal on guide `8cd300c4` and publisher `19daf03f` matched 14 exact private ticket blobs and the shared manifest. For ten saved originals and four keys, the live Actions helper verified 28 runs and 42 jobs in 9.4 seconds with 34 GETs, including four main ref reads. Direct lookup requires 56 GETs plus the same four refs. This measured Actions metadata only. It did not time the history survey, check stored images, inspect private artifacts or independently reconstruct verifier output.

Run the offline tests with `python3 -B -m unittest discover -s tests -p 'test_release_preflight.py'` and repeat for `test_verify_runs.py` and `test_transaction_recovery.py`.

## Between verified boundaries

Within one uninterrupted execution, keep a single `historyWindow(fetchGitHub)` from the same JS file. Call `remember(replay)` only after the full history and independent evidence checks succeed. Before another survey use `await window.changes({guide_head, publisher_head, manifest_sha256})` with freshly authenticated values. Reuse the earlier immutable history prefix only if the result has `full === false`. Check every returned addition in order against the actual Git objects, modes, CI and transaction rules. The helper discards the baseline on every use. Changes outside bounded straight-line metadata additions, policy or roster changes, merges and incomplete responses require a fresh full survey. Start every new execution cold. Refresh both heads, locks, all stages, jobs, unresolved work, decisions, exact evidence and checkpoints even on unchanged heads. No live permission is cached.
