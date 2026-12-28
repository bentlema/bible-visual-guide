# Four portrait calls under one reservation

The hourly 000003 Coordinator remains the only writer. Use this route only when the matching reviewed release pins `scripts/portrait_four.py`, `scripts/review_group.py` and `scripts/verify_review_group.py` in addition to the existing production inputs. Existing releases keep their [pair procedure](S3-SERIES.md). Never convert an active roster partway through.

## Admission

Reconcile the live task, both heads, active manifests, complete ticket and read history, holds, approvals, saved receipts and any outstanding attempts. Follow [ownership and recovery](COORDINATOR-RECOVERY.md), [phase deadlines](S3-RESUME.md) and [production admission](S3-SERIES.md). Use the existing generation lock phase `pair` for either width. Stay busy through the last verified receipt. Preserve the private run identity and recheck ownership before each effect.

Run `python3 -B scripts/portrait_four.py SCOPE status`. Only offsets 0 and 4 may reserve four. Where four do not fit, two may start at 0, 2, 4 or 6. An unresolved charge blocks new work. Recalculate these values before admission and again before writing the charge.

| Input | Meaning |
| --- | --- |
| `--charged` | All calls charged in this occurrence across all scopes, including uncertain outcomes and corrections. Never exceed 24. |
| `--available` | Remaining calls after applying lower daily, provider and other limits. Reconcile unknown limits first. |
| `--remaining` | Whole seconds left until the earliest of actual run start plus 25 minutes, the next distinct slot and any earlier platform cutoff. Include preflight in elapsed time. |
| `--estimate` | Conservative seconds for this width through confirmed idle, including staging, generation, ordered saves and CI. Use current observations. |

The initial four-call planning floor is 1,200 seconds, based on twice the observed 591-second pair rounded up. It is a qualification estimate. The pair floor is 727 seconds. Use the higher of the floor and the current estimate, then reserve at least 180 seconds for closeout. Allow more if needed. If neither width fits, defer generation. No time carries over from the sheet budget.

```bash
python3 -B scripts/portrait_four.py "$scope" admit --charged "$used" --available "$available" --remaining "$seconds" --estimate "$estimate" "${people[@]}"
```

Supply the next two or four exact roster IDs. After admission, refresh all checks and use `charge` with the updated values. Publish only the returned charge files together under the [metadata guard](OFF-GIT-MEDIA-GUARD.md), with one timestamp and one source commit. Use the prefix `S3 four - ` including the trailing space for the charge, each original verification request and each original receipt, for both widths. Validate the resulting push with `python3 -B scripts/portrait_four.py validate BEFORE HEAD`. Require green checks on the exact SHA before dispatch.

## Save and resume

Use each exact pinned prompt once. Maintain one unambiguous mapping of native calls to identities and original PNGs. Immediately preserve returned originals privately with their digests, including results arriving out of order. Stop on uncertain outcomes, preserve other returned bytes, and reconcile all charged identities. Never regenerate a charged person or infer that an absent receipt permits another call.

Publish in roster order. For each person run `python3 -B scripts/portrait_four.py SCOPE prepare-request PERSON PRIVATE_PNG CHARGE_SHA PRIVATE_OUTPUT`. Follow the [publication protocol](PRODUCTION-PUBLICATION-PROTOCOL.md) for one staged request, one signer, one conditional PUT and one independent version-specific readback. Confirm the actual successful first-attempt runs, identities, step evidence and exact hashes. Use `python3 -B scripts/portrait_four.py SCOPE finalize PERSON VERIFICATION_REQUEST EVIDENCE`. Publish and verify the single receipt before issuing the next ticket. After any interruption recover only from confirmed evidence. Never automatically repeat a ticket, PUT or uncertain read.

After eight verified saves follow the [single-read procedure](S3-BATCH-READER.md). Run `python3 -B scripts/portrait_four.py SCOPE build GUIDE_SHA PRIVATE_MEMBERS PRIVATE_OUTPUT` once. It independently reconstructs all eight labels, the comparison and preview. Save and restore the [private checkpoint](S3-RESUME.md) before publishing the isolated plan. Use the pinned grouped publication route for its ten assets. Owner review remains separate for each eight-person sheet.
