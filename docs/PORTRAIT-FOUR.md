# Four portrait calls under one reservation

The hourly 000003 Coordinator remains the only writer. Use this route only when the matching reviewed release pins `scripts/portrait_four.py`, `scripts/review_group.py` and `scripts/verify_review_group.py` in addition to the existing production inputs. Existing releases keep their [pair procedure](S3-SERIES.md). Never convert an active roster partway through.

## Admission

Reconcile the live task, both heads, active manifests, complete ticket and read history, holds, approvals, saved receipts and any outstanding attempts. Follow [ownership and recovery](COORDINATOR-RECOVERY.md), [phase deadlines](S3-RESUME.md) and [production admission](S3-SERIES.md). Use the existing generation lock phase `pair` for either width. Stay busy through the last verified receipt. Preserve the private run identity and recheck ownership before each effect.

Run `python3 -B scripts/portrait_four.py SCOPE status`. Only offsets 0 and 4 may reserve four. Two may start at 0, 2, 4 or 6. An unresolved charge blocks new work. Recalculate the full budget before admission and again before recording a charge.

### Evidence for native calls

Follow the [owner decision](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7682196959) and [continued portrait policy](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119). A native service that offers **no numerical counter** can still accept bounded first attempts. Record the missing counter as `unreported`. The actual balance stays unknown. Never convert plan percentages, elapsed time, previous successes, or a reset assumption into calls. Never spend a test image to check capacity.

Inspect the actual runner’s native image tool, exact original-byte capture, service notices, known limits and previous stops. A missing tool, denied access, failed lookup of an expected counter, service error, ambiguous restriction, incomplete ledger or unverifiable usage against a known ceiling requires a hold. Keep every earlier applicable limit or denial in effect until reconciled by an authoritative update or confirmed reset. Later silence cannot clear it. Include calls outside this roster and other workloads when the limit covers them.

Use [native_capacity.py](../scripts/native_capacity.py) on the clean live guide checkout for both `admit` and `charge`. It calls the unchanged pinned `portrait_four.prepare`. Its internal numeric `available` argument is the requested reservation width **only after** all applicable limits allow it. It is never published as provider telemetry. The helper checks evidence supplied by the Coordinator. It cannot query the account or authenticate remote inputs by itself.

Pass private JSON on stdin. For `admit`, supply only the key `evidence`. For `charge`, refresh after confirmed busy acquisition and supply `evidence` plus `lock`, the same private [run_lock check bundle](COORDINATOR-RECOVERY.md) with the fresh authenticated snapshot, reduced task, current heads and original private credentials. No prompt, signed URL, lock or raw observations in Git. Use the following exact fields inside `evidence`.

| Field | Source and interpretation |
| --- | --- |
| observed_at, run_id, guide | Actual UTC timestamp from this inspection, scheduled run UUID and exact live guide main SHA. Refresh within 60 seconds of each invocation and after the latest lock transition for charge. |
| native_tool, service | Use `image_gen__imagegen` and `no_restriction_observed` only after checking native access, byte preservation and service status on this runner. A hold takes priority over all counts. |
| reconciled, outstanding | Boolean true only after all limits, prior restrictions, usage and outstanding work have been reconciled. Require integer zero outstanding before a new wave. |
| charged | All charges this occurrence across all scopes, failed attempts, corrections and uncertain outcomes included. The charge step also checks a floor from all S3 portrait charge records since the original run start. Aggregate ceiling 24. |
| provider_remaining | Actual nonnegative integer remaining calls when supplied, including zero. Use the literal string `unreported` only for an unexposed numeric meter with no unresolved restriction. |
| daily | Applicable daily constraint in the format below. Use `none_reported` only when no daily ceiling applies or is reported. |
| other | Array of every other applicable constraint, including carried limits, with an empty array only after a complete survey finds none. |

Each constraint is either `{"remaining": N}` for verified remaining calls or `{"limit": N, "used": M}` for an absolute ceiling and verified total consumption in its actual window. All counts are nonnegative integers. Missing values, booleans, fractions and unverified consumption cannot qualify. Include existing commitments in consumption. If a real limit allows two but not four, admit only an eligible pair. If fewer than two remain, hold without charging.

Use whole seconds left until the earliest of actual run start plus 25 minutes, the next distinct slot and any earlier platform cutoff. Count preflight. Estimate through confirmed idle including staging, generation, ordered saves and CI. Keep at least 180 seconds for closeout. The floors are 1,200 seconds for four and 727 for two. Use the higher of the floor and the current measured estimate in the handoff. No time carries over from the sheet budget.

```bash
python3 -B scripts/native_capacity.py "$scope" admit --remaining "$seconds" --estimate "$estimate" "${people[@]}" < "$private/admission.json"
```

The read-only result lists proposed paths. Verify the exact next two or four people and allow time for the entire wave. For the local charge preparation, run the same command with `charge` and the newly observed private bundle after a verified `pair` begin. The helper rechecks the lease and caps remaining time by the original clock. A hold or partial local result grants no permission to publish. Reconcile first. Never call the numeric driver directly to override a hold.

Publish only the returned charge files together under the [metadata guard](OFF-GIT-MEDIA-GUARD.md), with one timestamp and one source commit. Recheck the live lock and both heads before each effect. Use the prefix `S3 four - ` including the trailing space for charge, each original verification request and each original receipt, for both widths. Validate with `python3 -B scripts/portrait_four.py validate BEFORE HEAD`. Require green exact-SHA CI and guard. Immediately before dispatch recheck the actual tool, service and lower limits for the still unsent members under this existing reservation. Never count a reservation twice. On a new restriction, refusal or uncertain result stop, preserve all charges and any returned bytes, and report the exact reason privately. No replay or automatic retry.

## Save and resume

Use each exact pinned prompt once. Maintain one unambiguous mapping of native calls to identities and original PNGs. Immediately preserve returned originals privately with their digests, including results arriving out of order. Stop on uncertain outcomes, preserve other returned bytes, and reconcile all charged identities. Never regenerate a charged person or infer that an absent receipt permits another call.

Publish in roster order. For each person run `python3 -B scripts/portrait_four.py SCOPE prepare-request PERSON PRIVATE_PNG CHARGE_SHA PRIVATE_OUTPUT`. Follow the [publication protocol](PRODUCTION-PUBLICATION-PROTOCOL.md) for one staged request, one signer, one conditional PUT and one independent version-specific readback. Confirm the actual successful first-attempt runs, identities, step evidence and exact hashes. Use `python3 -B scripts/portrait_four.py SCOPE finalize PERSON VERIFICATION_REQUEST EVIDENCE`. Publish and verify the single receipt before issuing the next ticket. After any interruption recover only from confirmed evidence. Never automatically repeat a ticket, PUT or uncertain read.

After eight verified saves follow the [single-read procedure](S3-BATCH-READER.md). Run `python3 -B scripts/portrait_four.py SCOPE build GUIDE_SHA PRIVATE_MEMBERS PRIVATE_OUTPUT` once. It independently reconstructs all eight labels, the comparison and preview. Save and restore the [private checkpoint](S3-RESUME.md) before publishing the isolated plan. Use the pinned grouped publication route for its ten assets. Owner review remains separate for each eight-person sheet.
