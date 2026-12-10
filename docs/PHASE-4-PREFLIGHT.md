# Finite Genesis trial

The reviewed manifest covers VBG-000021–000068. The coordinator verifies the exact closure on live main, both terminal worker slots and successful push CI before preparing the batch. One fresh invocation can spend one reservation. Both the original and the authorized correction for VBG-000010 remain in the closed Test 03 archive.

## Read-only preflight

Run after Test 03 closes. The result lists the scheduler IDs to reconcile against actual worker results.

```sh
python3 scripts/phase4_preflight.py \
  --manifest-review production/editorial/phase4-genesis-48-v1-review.json \
  --platform-day-cap 48
```

The editorial receipt records `reviewer`, `author`, `decision` (ready), `reviewed_commit`, `review_url` and the manifest path, SHA-256 and byte count. The production transition pins the independent review of the exact 48-row manifest at `01b0d2781a8b22196a9d9bbecc606c8fbc0f263a`. [Independent decision](https://github.com/bentlema/bible-visual-guide/pull/10#pullrequestreview-6288380845)

## Release evidence

Publish a coordinator JSON receipt under `production/editorial/` with the following fields after completing the external checks. Local code checks identities, timestamps, evidence bytes, the archived queue and the successful closure SHA. The coordinator supplies truthful scheduler and GitHub observations.

| Field | Required observation |
|---|---|
| `closure_commit` | Published commit containing the archived, completely accepted Test 03 queue. |
| `push_ci` | `head_sha` equal to the closure commit, `event` equal to push, `conclusion` equal to success, and positive integer GitHub `run_id`. |
| `observed_at` | Timestamp with timezone after the worker completions. |
| `worker_results` | Object keyed by the 11 paid continuation scheduler IDs, including both VBG-000010 attempts. Each has its actual `task_id`, matching `result_run_id`, `recorded_status` (completed), `is_failure_message` (false), `started_at`, `result_created_at` and `completed_at`. |
| `latest_worker_runs` | Keys 000004 and 000005, each with actual last `run_id`, `recorded_status`, `started_at`, `completed_at`, and latest-result `result_run_id`, `result_created_at`, `is_failure_message`, plus `schedule_status` (finished or paused) and `next_run_time` (null). For a later terminal zero-call stop, include a nested `terminal_stop` object with its matching task/result IDs, status, timestamps and two exact `receipts` fingerprints demonstrating zero native calls, no reservation, dispatch or saved original. |
| `unresolved_requests` | Empty list after checking outstanding dispatches, reservations and results. |
| `platform_day_cap` | Total daily allowance. Use 48 unless the applicable limit is lower. Count all earlier reservations that Boise day. |

## Guarded publication and workers

From clean live main, substitute the actual evidence filenames and current main SHA:

```sh
python3 scripts/phase4_preflight.py \
  --prepare-from "$(git rev-parse HEAD)" \
  --manifest-review production/editorial/phase4-genesis-48-v1-review.json \
  --release production/editorial/phase4-release.json
```

Successful preparation adds the 48 reviewed scenes to the queue, leaves production disabled and spends zero. Rebuild the gallery with `python3 scripts/build_gallery.py`, then validate the queue and gallery. Publish and read back via [Publishing](PUBLISHING.md), then verify successful push CI. Arm using `queue.py arm-batch --batch-id phase-4-genesis-48 --expected-head SHA` from that exact checkpoint, publish and verify again. Use `queue.py assign-workers` on the armed published state and publish its two ordered slots. Odd sequences start with Worker A, even with Worker B.

Use each slot's first assignment with a unique queue ID and a matching fresh scheduled task. For later assignments use the existing published `resume-worker` transaction after the previous terminal scheduler result, both receipts and saved original match. The worker obtains the exact prompt via the manifest, verifies current text-only capability, and follows claim-worker, begin, authorize, verify-dispatch, native call, record, gallery and receipt publication with per-transition CI. No reference attachments, no prompt normalization and no replay. Independent reviewers inspect the saved originals. Preserve actual request intervals, overlap, published/accepted counts and provider usage when available for the throughput report.

At a baseline of 19, the total ceiling is 67. The new trial has 48 first attempts maximum and an inclusive Boise-day ceiling of 48 or the lower observed limit. Thirteen earlier reservations that day leave at most 35 available. An attempt spanning midnight protects both dates. Assignment reserves no capacity. Claim and begin recheck the actual remaining day, lifetime and run budgets. Stop if a lower platform allowance is observed, a result needs reconciliation, or the finite budget is exhausted.
