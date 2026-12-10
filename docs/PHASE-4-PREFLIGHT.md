# Finite Genesis trial

The owner authorized 100 distinct first attempts on December 10. The independently reviewed first tranche covers VBG-000021–000068. The second covers VBG-000069–000120 and uses its own author manifest and independent decision. The owner requires individual visual approval and complete cast coverage for all 100 scenes before either tranche can start. See docs/CHARACTER-APPROVAL-GATE.md on main. An independently recorded needs-revision outcome in the preceding batch permits transfer after its active assignments have closed. The coordinator verifies the exact closure on live main, both terminal worker slots and successful push CI before preparing the batch. Set `calls_per_worker_run` on the release to the verified worker capability (1–3); it defaults to one. Multi-call workers get an explicit ordered list and stop at its end, a real throttle, or any uncertain result. Publish and verify each original and its two scene-specific receipts before claiming the next scene. Use distinct receipt filenames for each scene, even when one scheduler invocation covers several. Both the original and the authorized correction for VBG-000010 remain in the closed Test 03 archive.

## Read-only preflight

Run after Test 03 closes. The result lists the scheduler IDs to reconcile against actual worker results.

```sh
python3 scripts/phase4_preflight.py \
  --manifest-review production/editorial/phase4-genesis-48-v1-review.json
```

The editorial receipt records `reviewer`, `author`, `decision` (ready), `reviewed_commit`, `review_url` and the manifest path, SHA-256 and byte count. The production transition pins the independent review of the exact 48-row manifest at `01b0d2781a8b22196a9d9bbecc606c8fbc0f263a`. [Independent decision](https://github.com/bentlema/bible-visual-guide/pull/10#pullrequestreview-6288380845)

## Release evidence

Publish a coordinator JSON receipt under `production/editorial/` with the following fields after completing the external checks. Local code checks identities, timestamps, evidence bytes, the archived queue and the successful closure SHA. The coordinator supplies truthful scheduler and GitHub observations.

| Field | Required observation |
|---|---|
| `closure_commit` | Published commit containing the archived preceding queue with terminal outcomes. |
| `push_ci` | `head_sha` equal to the closure commit, `event` equal to push, `conclusion` equal to success, and positive integer GitHub `run_id`. |
| `observed_at` | Timestamp with timezone after the worker completions. |
| `worker_results` | Object keyed by the scheduler IDs producing the preceding tranche’s originals; for Test 03 include both VBG-000010 attempts. Each has its actual `task_id`, matching `result_run_id`, `recorded_status` (completed), `is_failure_message` (false), `started_at`, `result_created_at` and `completed_at`. |
| `latest_worker_runs` | Keys 000004 and 000005, each with actual last `run_id`, `recorded_status`, `started_at`, `completed_at`, and latest-result `result_run_id`, `result_created_at`, `is_failure_message`, plus `schedule_status` (finished or paused) and `next_run_time` (null). For a later terminal zero-call stop, include a nested `terminal_stop` object with its matching task/result IDs, status, timestamps and two exact `receipts` fingerprints demonstrating zero native calls, no reservation, dispatch or saved original. |
| `unresolved_requests` | Empty list after checking outstanding dispatches, reservations and results. |
| `platform_day_cap` | Known service limit or null if unavailable. Count all earlier reservations on the Boise date. |

## Guarded publication and workers

From clean live main, substitute the actual evidence filenames and current main SHA:

```sh
python3 scripts/phase4_preflight.py \
  --prepare-from "$(git rev-parse HEAD)" \
  --manifest-review production/editorial/phase4-genesis-48-v1-review.json \
  --release production/editorial/phase4-release.json
```

Successful preparation adds the 48 reviewed scenes to the queue, leaves production disabled and spends zero. Rebuild the gallery with `python3 scripts/build_gallery.py`, then validate the queue and gallery. Publish and read back via [Publishing](PUBLISHING.md), then verify successful push CI. Arm using `queue.py arm-batch --batch-id phase-4-genesis-48 --expected-head SHA` from that exact checkpoint, publish and verify again. Use `queue.py assign-workers` on the armed published state and publish its two ordered slots. Odd sequences start with Worker A, even with Worker B.

Use each slot's first assignment with a unique queue ID and a matching fresh scheduled task. For later fresh invocations use the existing published `resume-worker` transaction after the previous terminal scheduler result, both receipts and saved original match. The worker obtains the exact prompt via the manifest, verifies current text-only capability, and follows claim-worker, begin, authorize, verify-dispatch, native call, record, gallery and receipt publication with per-transition CI. No reference attachments, no prompt normalization and no replay. Independent reviewers inspect the saved originals. Preserve actual request intervals, overlap, published/accepted counts and provider usage when available for the throughput report.

For the second tranche, use the same preparation command with the second release receipt and `production/editorial/genesis-100-second-52-v1-review.json`. The code infers the next tranche from the archived batch and checks the exact independent review and manifest. Arm it with `--batch-id genesis-100-final-52`. The finite ceiling is the actual historical count plus 48 for the first tranche, then the observed count plus 52 for the second. A third rollover is rejected. When no service limit is exposed, the project adds no lower daily ceiling. If a service limit is reported, use the actual allowance and honor any subsequent throttle. A reservation spanning midnight counts toward both dates. Assignment spends no reservation.


## Character release evidence

The independent reviewer publishes `production/editorial/genesis-100-cast-review.json` with the exact combined roster fingerprint, decision, reviewer, review evidence and a scenes object keyed by every scene ID. Each scene lists its identifiable depicted characters, including unnamed people identified by relationship. Use an empty list only for an independently verified scene with no identifiable person. For each character, include character_id, life_stage and the exact approval record fingerprint. Pin the same approval in the scene cast entry. The approval record binds the owner decision, date, evidence, character, life stage, profile, visual reference and resolved_likeness text. The exact prompt must contain that approved description. The reviewer checks completeness and actual visual distinctions. The queue verifies the roster, inputs, portrait and profile bytes, approvals and final prompt at preparation and while active.
