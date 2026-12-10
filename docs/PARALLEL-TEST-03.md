# Finite multi-image concurrency test

The coordinator prepared this test with zero native image calls. Test 03 uses the existing fresh-chat slots and ordinary GitHub image blobs. The production target remains 100 published images per day, with 300 subject to demonstrated capacity. This test measures up to 12 images. A successful short run alone cannot establish daily capacity.

| Worker | Sequence | Passage | Scene ID |
| --- | --- | --- | --- |
| 000004 | VBG-000009 | Genesis 7:1–5 | `genesis-007-v001-v005` |
| 000004 | VBG-000010 | Genesis 7:6–10 | `genesis-007-v006-v010` |
| 000004 | VBG-000011 | Genesis 7:11–16 | `genesis-007-v011-v016` |
| 000004 | VBG-000012 | Genesis 7:17–20 | `genesis-007-v017-v020` |
| 000004 | VBG-000013 | Genesis 7:21–24 | `genesis-007-v021-v024` |
| 000004 | VBG-000014 | Genesis 8:1–5 | `genesis-008-v001-v005` |
| 000005 | VBG-000015 | Genesis 8:6–12 | `genesis-008-v006-v012` |
| 000005 | VBG-000016 | Genesis 8:13–14 | `genesis-008-v013-v014` |
| 000005 | VBG-000017 | Genesis 8:15–19 | `genesis-008-v015-v019` |
| 000005 | VBG-000018 | Genesis 8:20–22 | `genesis-008-v020-v022` |
| 000005 | VBG-000019 | Genesis 9:1–7 | `genesis-009-v001-v007` |
| 000005 | VBG-000020 | Genesis 9:8–11 | `genesis-009-v008-v011` |

The draft plan includes the exact files and hashes. The queue, scene catalog, accepted asset index, and recovery inventory show no prior attempt or exact subsection entry for these twelve. Chapter-level paintings remain intact. Genesis 6:13–17 and 6:18–22 remain coverage gaps. Genesis 6:1–4 remains blocked.

## Independent editorial review

Use the [numbered reviewer assignment](../production/tasks/000006-reviewer.txt). Review all twelve in one fresh run if the context allows. If it does not, publish bounded progress with exact reviewed fingerprints and a list of unresolved entries. Make zero native image calls.

- Check the immutable Windows-1252 KJV PCE SHA-256 and compare each brief’s exact verse block with the source, preserving brackets and punctuation. Scope the prompt to the stated moment and verify any inference is identified as staging in the brief.
- Compare the twelve compositions with each other and with the inherited Genesis 7–9 chapter paintings. Check entry preparations versus actual entry and closure, rising versus prevailing waters, grounding versus drying versus departure, the olive leaf sequence, worship, and the covenant before its sign. Check Noah and ark continuity. Exclude a visible divine person, graphic violence and unsupported historical identifications.
- Open the actual reference pixels. Check each exact 3–5-item list for useful, distinct inputs and continuity where applicable. Where a reference shows details of a later event, verify the prompt specifically excludes those details. Compare ordered brief, prompt and reference fingerprints to `draft_inputs`.
- For each ready scene write a separate JSON attestation under `production/editorial/`, with `scene_id`, `decision: "ready"`, actual `author` and independent `reviewer`, and the ordered `inputs` fingerprints. Preserve the draft plan. Publish a separate approved plan with each attestation’s fingerprint at `editorial_review`. If any scene is unresolved, document the exact finding and hold the batch. Every changed input requires a fresh fingerprint and independent review.

## Foreground activation after approval

The coordinator verifies Test 02 is archived, twelve attestations match the input files, and push CI passed. Use a full-history clean checkout of live main and use the current SHA separately at each step. Publish and read back each transition before proceeding.

```bash
python3 scripts/queue.py verify-publication
python3 scripts/queue.py check-plan --batch-id parallel-test-03 --plan-file production/editorial/parallel-test-03-approved.json
python3 scripts/queue.py rollover --prior-batch parallel-test-02 --batch-id parallel-test-03 --expected-head LIVE_SHA --plan-file production/editorial/parallel-test-03-approved.json
python3 scripts/queue.py arm-batch --batch-id parallel-test-03 --expected-head LIVE_SHA
python3 scripts/queue.py assign-workers
```

Rollover creates a disabled successor. Arming requires the published rollover and an explicit later action. The baseline must be exactly six prior reservations. The new batch allows at most 12, with lifetime and America/Boise daily ceilings of 18, at most six calls per run, and six specific scenes per worker slot. No other rollover is authorized after Test 03. Activate the two existing worker assignments together only after both ordered slot lists are published and verified.

## Worker continuation and preflight

Read the [worker transaction instructions](../production/tasks/000004-worker-a.txt). The capability JSON lives outside the checkout and reflects the tool contract actually visible in that run. Record these fields from the active invocation before every new claim and refresh paths on checkout changes.

- Set `access` to `available` only after inspecting the callable `tool` (`image_gen__imagegen`). In `current_contract` record `parameter: "referenced_image_paths"`, boolean `ordered_local_paths_permitted` and an `observation` quoting the relevant current tool instructions. Check that ordered paths, their use for this request and the exact return transport are permitted. Stop on a changed identity, unsupported parameter or contrary instruction.
- Set `reference_limit` to the current declared integer for local paths, or null if omitted. Set `historical_receipt` to `production/runs/worker-a-21381f2d-52ec-8323-a80f-344e038b014a.json`. Its pinned Test 02 validator observed a five-path upper bound on this exact tool and parameter when six paths were rejected. Current runtime success is unverified until an approved call succeeds. The project cap is four, reduced by any lower current limit. A conversation-image limit supplies no local-path evidence.
- Preserve exact editorial `inputs` and `parameters` containing only the exact UTF-8 prompt, ordered absolute `referenced_image_paths`, and `transparent_background: false`. Inspect all approved reference pixels. If the full list does not fit, stop before claim.
- Verify `original_access` (`local_file` or `data_url`) against the actual return contract. Exercise the same byte-preserving copy or data URL decode on the first approved reference, saving the result outside the checkout. Give the absolute `scratch_directory` and absolute `transport_fixture` path under it. Validation compares the staged bytes with the source. The fixture tests transport only. Include contract, historical receipt and digest, declared limit, project/effective cap, limitations and transport evidence in each durable receipt.
- The only permitted runtime trial is the scene's single authorized dispatch. On rejection or uncertainty preserve the reservation, publish the evidence and block without retry.

Each worker can advance only to its next unused assigned scene after publishing the exact prior original and verifying the live result. Each scene gets a separate claim, reservation and dispatch marker. A healthy peer can progress concurrently. A paused or ambiguous state stops new dispatches. If there is no in-flight work in the slot and the former invocation has ended, the foreground coordinator can publish `resume-worker --worker SLOT --run-id NEW_RUN_ID --expected-head LIVE_SHA --reason 'actual stop evidence'` to bind the next unclaimed assignment to a fresh invocation. The previous run’s records remain intact. A claimed or dispatched scene never transfers to the new invocation. An interrupted or ambiguous dispatch must be reconciled and its reserve remains spent.

## Actual timing and closure

The independent reviewer uses published originals and receipts. For each scene inspect actual pixels and verify the original path, byte count, dimensions and SHA-256 against live main. Publish `review` decisions, notes and rebuilt gallery. For each worker account for assigned, claimed, reserved, dispatched, successful, rejected, ambiguous, saved, accepted, revision and unstarted counts. Keep scheduler IDs and scheduler windows separate from queue run, attempt and dispatch IDs.

For each successful request with direct before/after observations calculate duration from those UTC readings. For each cross-slot pair with complete valid intervals compute `max(0, min(endA,endB) - max(startA,startB))`. Report all positive intersections, omitting rejection and ambiguous intervals from the overlap calculation. Report scheduler overlap separately. Compute observed published throughput as originals verified on main divided by elapsed wall-clock time from the earliest observed valid call start to the last result readback, with the observation window and count. Record usage only as actually exposed. These observations describe the test window and observed tool requests. Provider rendering requires provider-side timing evidence.

When all 12 are independently reviewed, the queue pauses automatically. If fewer complete, the coordinator may use `finish-partial --batch-id parallel-test-03 --expected-head LIVE_SHA --reason 'actual stop evidence'` after reviewing saved outputs and confirming any unfinished assignments were never started. Keep the queue paused for ambiguous work and retain evidence. Archive only through `close-batch` from the exact live checkpoint. No corrections, automatic retries or recurring continuation are authorized.

## Recovery of the first Test 03 worker pair

The first pair ended before any image call. The two published receipts and scheduler completion evidence identify one never-reserved claim. The coordinator may use `release-test03-claim --expected-head LIVE_SHA` only at the verified incident queue. This retains the original assignment, claim and run, replaces the assignment ID in the same ordered position, and requires a fresh invocation. Both slots then follow the bounded publication loop in PUBLISHING.md.

After both workers terminate, the foreground coordinator checks the scheduler results, reads back each published original and compares its blob, size, dimensions and SHA-256 with its scene receipt and queue record. Schedule reviewer 000006 once when those checks establish reviewable outputs. There is no fixed waiting interval. If neither worker publishes an original, keep review inactive. Explicitly list any partial coverage or uncertain dispatches.
