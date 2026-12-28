# Publish a comparison sheet in three verified groups

Only the existing 000003 Coordinator may operate this path. Use it after the guide and [private publisher](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/docs/ARCHITECTURE.md) pass deployment CI and the next matching reviewed release pins both `scripts/review_group.py` and `scripts/verify_review_group.py`. Existing unmarked releases finish as individual assets. Never convert a partly published sheet. A partial marker, policy drift or mismatched private manifest stops the procedure.

## Qualification

The first eligible group is the live qualification. Check all four version-specific results from the independent readback, resume from clean scratch using the verified checkpoint, reconcile the full group and confirm the next offset before continuing. Record timing and outcomes in the handoff. Do not issue a synthetic request to test production. If the four-key path fails, hold that transaction and preserve all its evidence.

| Start | Members in plan order | Next verified boundary |
| --- | --- | --- |
| 0 | First four labeled keys | 4 |
| 4 | Remaining four keys | 8 |
| 8 | Comparison JPEG and preview PNG | 10 |

## One group

1. Apply the [series runbook](S3-SERIES.md), [lock and checkpoint rules](S3-RESUME.md) and [whole release audit](RELEASE-PREFLIGHT.md). Require eight verified originals and their immutable plan. The five-minute read-and-verify window and one-read rule are unchanged. Restore the ten private outputs against the recorded checkpoint hash. Do not request the originals again.
2. Reserve one uninterrupted group before touching a ticket. Initially allow at least six minutes plus 90 seconds per additional file and the greater of this estimate and observed complete group time. Keep the full closeout reserve and earlier deadlines. Probe private transport and the regional endpoint, verify time left and transition the lock to busy phase `slot`. Recheck ownership before each effect.
3. Use a full [scope recovery input](TRANSACTION-RECOVERY.md) with one ordered issued request and one authenticated verified result per asset, including originals, expanded from the private envelopes. Supply the freshly verified private publisher head. Generate one envelope only in new private scratch. All paths below except Git outputs are private and outside every Git worktree. Use restrictive permissions and `umask 077`.

```bash
python3 -B scripts/review_group.py "$scope" prepare "$snapshot" "$output" "$envelope"
```

4. Follow the standard proposal, guard, staged-step, main and issuer protocol with the first UUID as the filename and branch suffix. Preserve the exact sorted JSON bytes of the envelope. This is one private request, one immutable commit and one first-attempt issuer job for the group. The [private consumer](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/scripts/consume_production_group.py) authenticates the bundle and every source before the first upload. Budget at least 90 seconds per remaining PUT plus 45 seconds before ticket expiry. Preserve its claim, individual attempt markers, response digests and receipts. Each asset still needs a separate conditional PUT. Do not print or retain signed URLs.
5. After every upload has a verified receipt, create the standard public requests from the same envelope, the confirmed private commit, the new receipt directory and integer run ID. Inspect all files. Apply the guard to the exact proposal. Use one staged guide commit with precisely those two or four new regular files and the exact subject printed below. No request may be added to a completed slot.

```bash
python3 -B scripts/review_group.py "$scope" verify-files "$envelope" "$issuer_sha" "$put_receipts" "$issuer_run"
```

6. Require the main media guard, complete group validation and first-attempt independent verifier to pass. The worker checks every version, size, encryption, MIME, signature, digest and denial of mutable access. Require the full ordered result array with separate UUIDs, request and ticket hashes, keys and version IDs. Verify the exact job and output for that commit. No run or commit may be shared across groups. Use the new release preflight with the full per-item results. For direct fallback, use `verifyRuns` with each distinct transaction only after the full group has passed `review_group.replay` and the private envelope, stage, issuer and individual results all match. Confirm idle only after the whole group is safe.
7. At offset ten, concatenate the three authenticated result arrays in plan order. Run the finalizer once, verify the final receipt on main and present the private comparison and preview for explicit owner review. Preserve queued reviews and allow unrelated eligible work.

```bash
python3 -B scripts/review_group.py "$scope" finalize "$ten_results"
```

## Interruption

Never infer success from a shared workflow conclusion. On partial issuance, a missing response, timeout, failed job, upload ambiguity or missing output, hold the entire group. Preserve the busy transaction, checkpoint, per-item records, original stage and both commit IDs. Reconcile each UUID against the exact versions and authenticated issuer and verifier evidence. If only the guide request is missing and all original PUTs are proven, recheck the entire history and recover that missing metadata only under the recovery procedure. Unresolved effects require explicit reconciliation. No regrouping, singleton fallback, repeated read, redraw, reissue, PUT, rerun or blind retry.
