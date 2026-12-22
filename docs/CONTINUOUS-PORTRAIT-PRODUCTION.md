# Continue portrait production while reviews wait

> **Historical scope.** Limits and commands below describe an earlier phase. For current portraits follow the [S3 series](S3-SERIES.md) and [live handoff](CURRENT-HANDOFF.md). See the [archive index](archive/README.md) for replacements.

Owner decision: December 13, 2026, Boise. [Recorded direction](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119). Mark wants independent people rendered continuously within the existing finite Genesis/Exodus authorization, even when ten or more portraits await his morning review. This supersedes any earlier interpretation that all likeness decisions or the next concurrency trial must finish before unrelated first portraits can proceed.

## Separate production from approval

An original becomes **saved / owner review pending** after its exact bytes, prompt, receipt and charged attempt are durably published. That releases the serial production path to the next eligible identity. Independent visual review and Mark's individual likeness decision can follow later. Neither the pending-review count nor a correction request is a global stop condition. Ten is a convenient review-group size, not a backlog ceiling.

Only Mark approves a likeness. Until he does, do not use that candidate as an approved identity for dependent scenes or age-stage derivatives. Preserve rejected and superseded originals; a revision is a distinct version with its own authority and charge. Approval of one image never implies approval of the entire batch. The finite-100 narrative release remains disabled under its existing cast gate.

## Keep the working serial path productive

Use the bounded general first-candidate mode of the proven foreground charge/save driver. Prefer five portraits per invocation; its maximum of ten is an invocation bound, not a service quota or a pending-review cap. Continue further finite invocations across scheduled Coordinator runs until the authorized eligible manifest is exhausted, the owner pauses, or an actual execution/provider limit prevents work. Each invocation has its own ordered list, session and one-use admission. Do not create a new scheduled task per picture.

The current manifest is finite: 373 eligible Genesis/Exodus entries before consumed assignments are excluded. Re-read the manifest and ledger before each batch. Choose only missing first candidates without any existing assignment or original. Saved, approved, rejected, spent and uncertain identities must not be selected again by this path. Existing separate recovery and revision procedures remain available for their own records.

PR #26's two-worker transport qualification is a separate throughput improvement. Its unfinished checks must not stop the qualified single-worker path. A/B remain held and C remains paused while the foreground path is used. Watchdog 000008 stays paused; Mark and Walter monitor progress. Do not claim that an active-session worker is an independently scheduled task.

## Production transaction

Select the next five without changing the ledger:

```bash
python3 scripts/portrait_batch.py select --max-calls 5 --prefer levi judah dan naphtali gad asher issachar zebulun dinah joseph
```

Publish a fresh admission at `production/portraits/incidents/batches/UNIQUE_SLUG/admission.json`, with separate pinned source and review records. The source `kind` and review `scope` are `one-worker-first-portrait-batch`; `batch_id` matches `UNIQUE_SLUG`, `people` is the exact ordered list and `max_calls` is its finite invocation cap (at least the list length, at most ten). Use the session, claimant secret hash, live ledger/manifest pins, holds, actual capacity observations and at-most-one-hour expiry described in [the proven foreground procedure](JACOB-FOREGROUND-TRIAL.md). Pin `jacob_trial.DEPENDENCIES` plus `scripts/portrait_batch.py` as the generic implementation. This is a fresh execution record under standing authorization, not a new owner approval request.

After publication/readback and its successful push CI, run one uninterrupted receiving process with the reviewed exact list. For example:

```bash
python3 -u scripts/portrait_batch.py run EXPECTED_MAIN SESSION PRIVATE_SECRET CAPABILITY_DIR \
  --admission production/portraits/incidents/batches/UNIQUE_SLUG/admission.json \
  --people levi judah dan naphtali gad --max-calls 5
```

Respond to the established `publish`, `verify-push-ci`, `check-live` and `generate-once` exchanges in that same receiving execution. The helper itself does not call an image provider. There is no resume or retry of an interrupted generation process. Select a new unused suffix under a fresh admission after reconciling the earlier attempt.

1. Read current main, this handoff, all relevant actual run states and owner decisions. Select the next finite unassigned list. Publish a unique session-bound admission with independently reviewed exact source/input pins using the established foreground process. Reuse the implementation review while its relevant bytes are unchanged; do not make unchanged code another engineering project.
2. Before each image call, publish its unique charge with an expected-head, non-force update and verify the exact successful push CI. Inspect the actual native capability and service status. Numerical provider capacity is **unknown** when not exposed; that alone does not prevent authorized work. Respect an actual reported limit or restriction.
3. Call the built-in image generator once with the pinned prompt. Save the exact returned original immediately, hash it, and publish the original, receipt and saved ledger transition together. Verify publication and CI before advancing.
4. Leave the image pending for review and move directly to the next eligible identity in the batch. Do not wait for Mark, a labeled sheet, or an unrelated correction. At the end of a chunk, retain partial progress and prepare the next eligible chunk.
5. Perform review, comparison-key and approval-record writes between production transactions or chunks. The serial driver checks the exact live main head, so an unrelated approval/key commit must not race an in-flight image save. Publish individual full-resolution labeled keys and full-resolution comparison sheets, with smaller contact sheets only as supplementary previews. A partial group is still reviewable; do not wait for exactly ten.

## Failures stay local unless the cause is shared

Preserve every attempted call and any returned original. Do not repeat an uncertain submission, overwrite an original, or erase a charge to free a slot. End the affected invocation safely, leave its unused suffix unassigned, and exclude the uncertain identity from subsequent first-candidate selection. Once the service and publication path permit it, a fresh bounded invocation can work on other identities. A real shared service restriction, unavailable original-preservation path or unresolved active writer can stop that path; an ordinary pending review cannot.

Use Mark's approved manual-recovery process when needed: supply the exact self-contained prompt, identity/version and Scripture reference, required original filename, upload instructions, and concrete Git commands if local publication is necessary. If a returned original already exists, recover it rather than requesting another generation. A requested manual replacement must be clearly distinguished from an uncertain earlier charge.

## Coordinator outcome

Every production run should advance eligible paintings when the working path is available. Report new saved originals separately from independent review and owner approval. Record pending reviews, isolated failures and the next eligible identities in `docs/CURRENT-HANDOFF.md`. Keep the existing hourly Coordinator schedule active after a batch. The schedule is a wake-up opportunity, not proof of execution or a guarantee of overnight throughput.

Initial priorities at the decision checkpoint: Levi, Judah, Dan, Naphtali, Gad, Asher, Issachar, Zebulun, Dinah and Joseph. The list is advisory; skip anything claimed or completed on newer main. Compare Gad and Asher's actual first portraits for facial differentiation without holding unrelated people.
