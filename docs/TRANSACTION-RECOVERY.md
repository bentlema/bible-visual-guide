# Reconcile an interrupted portrait transaction

Run this read-only check for **each** active scope at recovery, before starting new work, and before reporting a verified boundary to the [single writer](COORDINATOR-RECOVERY.md). Resolve uncertainty across the whole release first. A suggestion grants no generation, retrieval, upload, approval or lock authority. Keep the [series protocol](S3-SERIES.md), budget, private transport, independent verification and [owner inbox](REVIEW-BACKLOG.md) checks.

## Private input

Refresh the clean full-history guide checkout from main. Obtain both current main SHAs, matching release bytes and successful checks from authenticated GitHub. Inspect all pages of both histories, including deleted requests, outstanding staging refs, issuer and verifier jobs. Treat a stage already incorporated in main as evidence of that transaction. A divergent stage, an incomplete page or an uncertain result requires reconciliation. Never filter the history down to successful jobs.

Prepare one private JSON object per scope from fresh evidence. Keep it under an owner-only directory outside Git with mode 0600. Never include original bytes, signed URLs, tokens, raw logs or credentials. No signed capability needs to survive a restart.

| Field | Required value |
| --- | --- |
| `schema`, `scope` | Integer 1 and the active packet ID |
| `guide_head`, `publisher_head` | Exact authenticated Git commit IDs on main |
| `manifest_sha256` | SHA-256 of the publisher's exact `releases/batch-reader.json` bytes, including the final newline |
| `history_complete` | True only after the complete independent survey above |
| `unresolved` | List any unresolved transactions, active side effects or divergent stages. Any entry blocks progress |
| `read_ids` | All distinct private batch read request UUIDs for this scope. Include staged-only or interrupted requests and flag any uncertainty in `unresolved` |
| `issued` | All exact production upload request objects in private history order, starting with the original portraits, then the eight keys, comparison and preview. Include any outstanding request. Keep one entry per distinct issuance and flag any repeated issuance |
| `verified` | Corresponding safe exact-version verifier JSON objects from authenticated guide jobs, including issuer and verification commit and run IDs. For an unfinished verification preserve its partial evidence separately and flag the gap |

Use the [four-read audit](VERIFY-RUNS.md) on each nonempty verified array. Confirm each first-attempt main owner push, issuer and verifier job, matching SHA, guard, required CI steps, and exact result through GitHub. The local script cannot prove the completeness or authenticity of remote history. It compares the full supplied sequence to the guide's append-only request history, release pins, charges, per-person receipts, plan, verifier records and final receipt as applicable. The input is a private projection of durable metadata and authenticated results, never a new source of authority.

```bash
python3 -B scripts/transaction_recovery.py "$SCOPE" --publisher-head "$PUBLISHER_SHA" < "$PRIVATE/recovery.json"
```

Read both live heads and the lock again before acting. Invalidate the report on change. Check each required checkpoint separately, including a fresh private restore and digest check. A passing report alone cannot justify an idle or recovered lock.

## Action and boundary

| Result | Next safe step after all other checks |
| --- | --- |
| `check_pair_admission` | Run ordinary admission for the next untouched pair. Preserve previous charges and receipts |
| `check_read_preflight` | Reconfirm that no read or checkpoint exists anywhere. Follow the [single-use read procedure](S3-RESUME.md) including the five-minute window |
| `restore_checkpoint` | Restore the existing archive and verify all ten outputs against the pinned plan. Resume only at the returned asset ID after the exact prefix check |
| `check_final_receipt` | Verify the ten existing result wrappers and finalize only the missing receipt. No new ticket, read or PUT |
| `complete` | Leave the packet closed. Consult the separate owner decision backlog |
| `hold` or any nonzero exit | Stop new work. Preserve existing evidence privately and follow the checks below |

### Resolving a hold

- **Charged original.** Retain the exact native PNG and charge. If bytes are missing or the call is uncertain, hold that identity. Never repeat generation. If the original has already passed independent verification, finish only its missing receipt in roster order after confirming no competing stage or receipt.
- **Spent read.** Reconcile the existing artifact, preserved originals, local build and private archive. Validate the existing plan and use the same checkpoint. A missing checkpoint or absent plan does not permit another read.
- **Issued ticket or uncertain PUT.** Match the original request, its issuer, private transfer receipt and exact version. Preserve the private PUT receipt until the corresponding guide request is confirmed. Reconcile an existing verifier job rather than rerunning it. Never issue a replacement, PUT again or infer success from a missing error. Escalate if exact evidence is unavailable.
- **Lost GitHub response.** Inspect the exact candidate SHA, matching parent, current ref, staged branch, launch and check evidence. If the intended commit already landed, resume from that recorded boundary. For an unmerged candidate reconcile the original [staged transaction](PRODUCTION-PUBLICATION-PROTOCOL.md). On divergent heads or uncertain evidence, hold and report the specific phase without secrets.

Rebuild the inputs and rerun after reconciliation. Exercise the offline cases with `python3 -B -m unittest discover -s tests -p test_transaction_recovery.py`.
