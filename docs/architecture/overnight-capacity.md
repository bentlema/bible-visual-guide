# Can one Coordinator deliver six to eight review sheets overnight?

**Research only · December 26, 2026, Boise · No production change or authorization**

[Engineering guide](README.md) · [Measurements and reproducible model](overnight-evidence.md) · [Current procedure](../REVIEW-BACKLOG.md)

**Recommendation. Observe the current system first.** Keep the writer, verification boundary, schedule and release contract unchanged. Six to eight is a design target for a long evening-to-morning window. It is not a demonstrated rate. The first constraint is eligible people. The next is the cost of repeatedly getting a single asset authorized and recorded in two repositories.

| Under a 13-start evening-to-morning model | Completed sheets with sufficient supply |
|---|---:|
| Current measured components plus setup assumptions | 2 |
| Also narrow the plan and receipt checks | 3 |
| Also consolidate ten derived transactions into three groups | 4 |
| Also reduce an original pair from 7m54s to 3m30s | 6 |
| Stretch to 2m30s for both a complete pair and a complete group | 8 |

These are conditional experiments, not a promised progression. Each row after the first depends on unmeasured timings. [Reproduce the assumptions](overnight-evidence.md#slot-model) before using them for planning.

## What counts by morning

Count a scope once, when eight original receipts, eight labeled keys, the comparison and preview all have independent exact-version evidence, the final receipt is green on guide main, and the labeled image is available privately for review. Count only newly ready sheets in the window. Report opening work in progress, sheets finished from it, fresh starts completed, closing work in progress and outstanding owner reviews separately. A clearing backlog can inflate one night's count. A fast owner response can make a productive night look empty.

- **Supply.** The [two released Numbers 34 groups](../../production/portraits/active-s3.json) cover 16 people. At the study snapshot only those two groups can complete under that release. Reaching 48–64 people needs another 32–48 distinct eligible profiles. The [last roster review](https://github.com/bentlema/bible-visual-guide/commit/ca22c6998e3b505d999eff142fd0dbdadbe2db6d) found no third complete group. After excluding existing work and active identities, the Numbers candidate left was the held Zur. Adam in Deuteronomy lacks a new eligible profile. Never promote a namesake, pad a sheet or override a hold. Verify book-order scope, identity claims, continuity, parent approvals and capacity before relying on future supply.
- **Admission.** One lock, one hourly writer, 24 calls across all workers per run including failures, lower daily and provider limits, eight distinct people per sheet, up to three sheets per release. With two already released, both targets need at least two more release activations. The [inbox](../../scripts/review_backlog.py) survives rotation. Owner review does not block independent rosters. An uncertain charge, upload or read still does.
- **Time.** Model 6 PM–7 AM Boise on an ordinary night as 13 scheduled opportunities. Also test an eight-hour window. Log actual UTC starts and finishes. Do not count retries of a scheduled occurrence as new capacity. The current task plans at most 27 minutes including closeout, starts closeout by minute 24 and respects earlier deadlines. The older 45-minute language in [operations](operations.md) and [resume](../S3-RESUME.md) is not available execution time. The live Coordinator and [backlog procedure](../REVIEW-BACKLOG.md) are tighter. A platform timeout has not been established.

| Scenario | Productive minutes assumed | Max minutes per sheet for six | For eight |
|---|---:|---:|---:|
| 13 starts, no startup cost | 312 | 52.0 | 39.0 |
| 13 starts, four minutes setup each | 260 | 43.3 | 32.5 |
| One lost start, same setup | 240 | 40.0 | 30.0 |
| Eight starts, same setup | 160 | 26.7 | 20.0 |

These are ceilings before stranded minutes at transaction boundaries. Four minutes is an assumption. Apply the actual generation cutoff, setup, check waits, lock contention and closeout. Never borrow time from the next occurrence. At 20 productive minutes per start a six-sheet night needs a finished sheet every 2.17 starts, eight every 1.63.

## Where the time goes

| Work per sheet | Measured basis | Planning estimate |
|---|---|---:|
| Four original pairs | Seven routine pairs, median 7m54s through the second receipt checks | 31m36s |
| Ten derived transactions | Five post-optimization transactions, mean 169.8 seconds | 28m18s |
| Plan and final receipt | One observed commit-to-green interval for each | 12m11s |
| Combined when fully serialized | Before roster, preflight, private read, build, checkpoint, handoff and interruptions | **72m05s** |

This combines observations across packets and estimates the cost of a new one. Wall intervals may overlap in practice. No complete sheet has been timed end to end with every step under the new design. The successful examples indicate **two to three** completions in a long window if supply exists. The current release alone limits that to two. There is no guaranteed minimum.

The independent verifier was the last check by only 23 seconds total over five transactions. Even eliminating its entire runtime would have saved about **46 seconds per ten assets** at that overlap. The issuer alone averaged 53.2 seconds. Two staging guards and the gaps before their main pushes averaged another 51.6 seconds. A pair's native capture took 50–53 seconds in two measured examples, already overlapping the two calls. Increasing render concurrency first would leave most of the work in place.

## Options in order of investigation

| Candidate | Likely benefit | Risk and validation requirement |
|---|---|---|
| Prepare text-only candidate rosters ahead of demand | Avoid an empty queue and release stalls | Keep preparation distinct from authorization. Refresh pinned inputs, exclusions and approved family links before freezing. Never activate more than three groups. |
| Target narrow CI at sheet plans and final receipts | The two sampled gates consumed 12m11s including staging. One minute each would save about 10m, an untested goal. | Require a single allowed change and validated parent, exact release, eight original pins, ten planned assets, request history, ordered verification and final readback. Retain the independent guard. Unknown changes must fail or use full CI. Keep historical tests on code, PRs and audits. |
| Reduce repeated orchestration | Reuse a job-local filtered snapshot, parallelize independent read-only lookups and local checks, collect all results before writing. | Re-fetch heads at each trust boundary. Never reuse mutable authorization, credentials or a stale successful check. Time fetch, worker startup and polling separately. Do not overlap reads with changing heads. |
| Group derived metadata and signing | Start with two adjacent keys from one plan. If safe, study four keys, four keys, then comparison and preview. Ten ticket and verification transactions become three groups on each side. | Still ten distinct conditional PUTs and ten independent version checks. A group of four increases the number of ambiguous outcomes after a crash. Requires a new recovery contract. |
| Consolidate original-pair bookkeeping | Preserve charge-before-generation and the pair barrier. Evaluate two uploads per authorization round and two separately provable receipts in a single guarded publication. | Larger impact, higher consequence. Update charge replay, private issuer history, original receipt validation and all reader consumers together. Never use a grouped result to authorize a missing sibling. |
| More Coordinators, more render calls, a Git rewrite or verification by checksum alone | Poor match for measured waits | Reject for this goal. They introduce write races, change costs or break evidence links, or lose independent byte and denial checks. |

**Decision threshold.** Focused plan and receipt checks plus three hypothetical 3½-minute derived groups still cost about 54 minutes per sheet with routine original pairs and the model's other allowances. Even free derived publication leaves 31.6 minutes of pairs before other gates. Six demands improvements on the original path as well. Eight requires substantially more headroom. See the [slot model](overnight-evidence.md#slot-model) for deliberately aggressive performance targets and the effect of lost runs.

## What to evaluate first, if later authorized

1. **Baseline with no changes.** Use the [observation plan](overnight-evidence.md#how-to-establish-an-unattended-baseline). Check roster supply before attributing empty slots to CI. Record end-of-run idle time and the oldest unverified request. A failed preflight or missing profile cannot be fixed by more parallel PUTs.
2. **Replay public metadata locally.** Compare the proposed narrow checks against full CI using historical accepted and synthetic rejected changes. Keep code and workflow validation separate from routine metadata. A trustworthy narrow validator must detect stale, missing or extra requests and bind to authenticated independent success, not trust a submitted success field. Keep prior validation gates if parity is uncertain.
3. **Compare consolidation boundaries.** Grouping only the public stage leaves every private stage, signer and upload serial. Compare it with a single private group and a single public group, each with item-level evidence. For a 4/4/2 split, the derived path goes from 20 main request commits to six across both repositories. It still needs ten object-specific authorizations, ten independent PUT results and ten independent verifier results. No reduction in the number of real objects is assumed.
4. **Measure before widening.** Compare a two-item serial control against a two-item group with serial transfers, then bounded parallel transfers, isolating one change each time. Time from staging to the last required green check, including recovery and queue delays. Test interruption at each boundary. Only consider wider groups or original-pair changes after proving item-level recovery. Keep an operator stop for ambiguous outcomes. A second scheduled writer is outside this design.

## What a safe grouped experiment would require

This is a proposal for a future isolated prototype. No existing single-file command implements it.

1. **One writer admits one immutable group.** Select a contiguous unspent range within one reviewed scope. Bind schema version, release and plan digests, both source heads, group ID, count, order and every member's request ID, nonce, key, MIME, size and SHA-256. Preserve the history of removed requests. Reject duplicate IDs, keys, digests, unexpected members and mixed versions. Do not issue competing main pushes. Keep the owner staging guard, exact parent and non-force update. Inspect both logs independently after any uncertain update.
2. **Keep the private trust boundary.** Revalidate scope, source, stage and current heads before credentials and again at issue. One independently authenticated short-lived conditional capability per item. Never grant a bucket-wide capability. Do not move originals or keys into Git, Actions artifacts or logs. Keep existing private transport for capability material only. Do not share credentials across roles. A workflow rename can change the OIDC identity and needs a separate trust review.
3. **Bound the in-flight work.** Begin with serial transfers and two verification tasks, then consider at most two uploads in flight after proving recovery. Check remaining deadline and expiry for the last member, including queue delay, the transfer limit and cleanup. Current PUT tickets last 600 seconds and the consumer requires more than 45 seconds remaining. That minimum alone is insufficient as a group budget. Preserve the separate single-use five-minute read and verification window, its probe, exact approved scope and two four-member sessions. No speculative reads.
4. **Prove each item independently.** A separate verifier validates the exact request set before assuming its existing role. Keep denial of latest access and one GET per exact version. Match owner, key, VersionId, AES256, size, MIME, signature and SHA-256. Record a unique item result binding request, ticket, issuer, commit, run, attempt, verification request digest and version. A shared job ID alone cannot identify an item. Collect successful evidence even if a sibling fails. An absent, extra, conflicting or failed result blocks aggregate success and finalization. No automatic replay.
5. **Journal partial outcomes before advancing.** Persist the non-secret intent before dispatch and protect the private response immediately after each PUT. Keep exact bytes and checkpoint digests private. Record item states independently. For example, if keys 1 and 3 succeed while key 2 has an unknown outcome, preserve 3 and stop at 2. Never reissue 1 or 3. Reconcile 2 from existing evidence or escalate. A crash between remote success and local receipt cannot be solved by a local ledger alone. Without a proven resolution path, stop the experiment. Advance only the contiguous verified prefix and finalize only all ten. No substitute for explicit owner approval.
6. **Version and roll back safely.** Isolate experiments from live credentials, schedules, production keys and charges. Preserve all v1 readers, pinned scripts and evidence. Finish active scopes before any schema transition. Test a separate v2 namespace against synthetic records in both repositories. Never mix protocols within a scope. On drift or ambiguity stop new admissions, retain verified results, reconcile under their original schema and revert the choice only for untouched future scopes.

### Why ordinary parallel jobs are insufficient

The [private history validator](https://github.com/bentlema/bible-visual-guide-publisher/blob/b893b2e9fc66567062c8602d7b784d72b4deccae/scripts/production_main.py), [staging check](https://github.com/bentlema/bible-visual-guide-publisher/blob/b893b2e9fc66567062c8602d7b784d72b4deccae/scripts/production_staging.py) and [guide verifier](../../scripts/verify_series_asset.py) assume a single isolated request. A later private head can invalidate the preceding signer. [Checkpoint recovery](../../scripts/sheet_checkpoint.py) expects equal issued and verified prefixes. [Packet history](../../scripts/packet_history.py) and the [private reader](https://github.com/bentlema/bible-visual-guide-publisher/blob/b893b2e9fc66567062c8602d7b784d72b4deccae/scripts/production_batch_reader.py) also depend on original transaction boundaries. Simply widening the job matrix breaks those assumptions.

[GitHub matrix controls](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) can limit workers and disable sibling cancellation on failure. Use strict aggregation regardless. [Actions concurrency](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#concurrency) can replace pending work under default settings and cannot serve as the two-repository ledger. Compare a bounded worker pool inside the independent verifier job with a bounded matrix. Measure runner starts, billed minutes, queue delays and evidence survival. Retain [workflow identity restrictions](https://docs.github.com/en/actions/reference/security/oidc).

[AWS presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) can remain reusable until expiry. [Conditional creation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html) evaluates the current object, including delete-marker behavior. It cannot replace the spent-request ledger. [Exact-version retrieval](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html) remains essential. A [Batch Operations manifest](https://docs.aws.amazon.com/AmazonS3/latest/userguide/batch-ops-create-job.html) can specify versions but does not itself prove the application-level checks. No new AWS service is recommended.
