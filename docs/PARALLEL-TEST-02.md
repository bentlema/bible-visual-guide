# Visual Bible concurrency confirmation Test 02

Test 02 is limited to two new native image calls using ordinary GitHub blobs. The coordinator spends zero calls.

| Slot | Sequence | Passage | Scene |
| --- | --- | --- | --- |
| 000004 | VBG-000007 | Genesis 6:13–17 | `genesis-006-v013-v017` |
| 000005 | VBG-000008 | Genesis 6:18–22 | `genesis-006-v018-v022` |

The two briefs quote the immutable Windows-1252 KJV PCE source and list the four approved style references and both earlier Genesis 6 paintings. The catalog contains a chapter-level Genesis 6 illustration of the prepared ark. The scoped brief for the announcement depicts no ark, while the provision scene confines itself to household preparation. The accepted catalog and recovery inventory show no subsection original or candidate for these two exact ranges. The passages are editorial drafts pending independent review. Genesis 6:1–4 remains blocked.

## Editorial review and state transitions

An independent editorial reviewer compares the exact brief and prompt with the KJV PCE lines and reference images. Save a UTF-8 JSON receipt per scene under `production/editorial/` containing `scene_id`, `decision` set to `ready`, distinct `author` and `reviewer` identities, and an ordered `inputs` list of fingerprints for the brief, prompt and listed references. Each fingerprint is an object with `path`, `bytes` and SHA-256 in `sha256`. Reference each receipt through a matching fingerprint under `editorial_review` in the corresponding plan entry. Commit and publish the prepared editorial plan and verify push CI before rollover. The draft plan deliberately has no review attestations.

For each command, substitute the exact inspected live published head and begin with a clean checkout. Publish each transition by expected-head non-force update, fetch and verify the new head and its CI before proceeding.

```bash
python3 scripts/queue.py verify-publication
python3 scripts/queue.py rollover --prior-batch parallel-test-01 --batch-id parallel-test-02 --expected-head LIVE_SHA --plan-file production/editorial/parallel-test-02-draft.json
python3 scripts/queue.py arm-batch --batch-id parallel-test-02 --expected-head LIVE_SHA
python3 scripts/queue.py assign-workers
```

Rollover archives the terminal batch and its exact controls and assignment identities at an immutable source commit, preserves its queue records, and creates a disabled, unassigned successor. Validation requires source checkpoint history, so checkouts must have full history. The lifetime reserved-call balance starts at five and the lifetime and Boise daily ceilings are seven. The per-batch allowance is two and the per-run allowance is one. An attempt reserves budget even when the outcome is uncertain. Arming requires current clean main and both reviewed inputs. Assignment publication is separate and both slots must exist before either worker starts.

After both independent image decisions are published, the CLI pauses production. From that terminal published head, use `close-batch --batch-id parallel-test-02 --expected-head LIVE_SHA` to attach the final archive. Preserve all IDs and records. A blocked attempt requires reconciliation before archival and cannot be retried automatically.

## Observed timing

Test 01's scheduler runs overlapped, as recorded in [the earlier trial](GENESIS-EXODUS-PRODUCTION-TRIAL.md). That overlap did not establish overlapping image calls. Test 02 has no worker or native tool timing evidence at preparation.

For Test 02, save actual UTC clock readings taken immediately before calling and immediately after receiving the native image tool response. Save task/run windows and claim, reservation, dispatch, verify-dispatch, preservation and result publication evidence separately. Use null for unavailable readings. The reviewer computes request overlap as `max(0, min(endA, endB) - max(startA, startB))` only from valid direct observations for both calls. A positive result establishes overlap of observed in-flight native tool requests. Provider rendering overlap requires separate provider-side evidence.
