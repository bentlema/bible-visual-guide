# Image pipeline rehearsal

[Architecture, tradeoffs and recovery](../../docs/architecture/image-gen.md) · [Guide preview](BIBLE.md) · [Private Terraform instructions](https://github.com/bentlema/terraform/blob/design/image-gen-sandbox/aws/IMAGE-GEN-SANDBOX.md)

This is a synthetic test. The worker has no renderer or model credentials. It generates deterministic 16 × 16 test colors. No live Guide job is eligible. Never send artwork, live inputs, secrets or release files to the sandbox. Keep scratch outside every Git checkout.

## Start locally

Run from the root of a trusted guide checkout. Use Python 3.12. Installation needs package access. The test process uses Moto and has no AWS account dependency.

```bash
PRIVATE="$(mktemp -d "$HOME/image-gen-test.XXXXXXXX")"
(
  set -eu
  umask 077
  python3 -m venv "$PRIVATE/env"
  source "$PRIVATE/env/bin/activate"
  python3 -m pip install --only-binary=:all: -r tools/image_gen/requirements-test.txt
  python3 -B -m unittest discover -s tools/image_gen -v
  python3 -B tools/image_gen/sandbox.py example trial1 > "$PRIVATE/requests.json"
  python3 -B tools/image_gen/build.py "$PRIVATE/worker.zip"
  shasum -a 256 "$PRIVATE/worker.zip"
)
```

The 18 tests cover the preview contract, concurrency, crash boundaries, redelivery, lost messages, conflicting bytes, recovery, pending owner reviews, missing monitoring data and reproducible packaging. The separate provider reservation example never leaves the tests. The ZIP includes just `worker.py` and `pipeline.py`. Verify SDK support for S3 conditional creates in the actual Lambda runtime during qualification. Local passing tests establish no live IAM, SQS poller, DLQ or latency result.

## Submit and observe after deployment

Follow the Terraform runbook for the plan, enable, smoke and disable steps. Use the private virtual environment and set `ACCOUNT` from the reviewed Terraform repository's `aws/account-id`. For repeated tests use a fresh run name. An ordered JSON array of one to eight unique synthetic requests forms a roster. A single project may have many rosters in flight. Example element for a custom style test follows.

```json
{
  "schema": 1,
  "project": "orchard",
  "subject": "pear-blossom-spring",
  "version": 1,
  "kind": "botanical plate",
  "style": {"id": "watercolor", "revision": 2, "palette": ["sage", "umber"]},
  "prompt": "Synthetic transport check only.",
  "references": [],
  "metadata": {"synthetic": true, "aspect": "3:4"}
}
```

```bash
source "$PRIVATE/env/bin/activate"
CLI=tools/image_gen/sandbox.py
BATCH="$(python3 -B "$CLI" --profile admin --account "$ACCOUNT" submit "$PRIVATE/requests.json")"
python3 -B "$CLI" --profile admin --account "$ACCOUNT" status | python3 -m json.tool
```

The report includes visible, delayed and in-flight estimates on eight queues, logical stage counts, unique completions over one and 24 hours, lifetime latency p50 and p95 in milliseconds, oldest unfinished age, incomplete groups, pending handoffs and ready sheet IDs. Lambda errors, invocations and throttles cover the previous hour. Null means no complete datapoints. The paginated scan is for this small pilot and may span concurrent updates. Recheck before taking action. Provider calls are always zero here. A pending review is an archived test result, never an approval.

Once the batch appears under `ready_sheet_ids`, export the comparison to a fresh directory.

```bash
python3 -B "$CLI" --profile admin --account "$ACCOUNT" sheet "$BATCH" "$PRIVATE/sheet"
open "$PRIVATE/sheet/index.html"
```

## Interrupted work

If submission stops, rerun `submit` on the identical manifest to deliver unsent admissions. If the worker fails, first let normal redelivery work. Examine the specific alarm, queue, Lambda log, `unfinished` row and exact S3 versions. For a missing sheet after all members finish, `missing_sheet_replay` maps the batch to a member ID. After fixing the cause and confirming the stuck identity, recover only that job. This neither consumes nor deletes its dead letter.

```bash
python3 -B "$CLI" --profile admin --account "$ACCOUNT" recover "$PK" "$BATCH"
```

Confirm the unique completion count, sheet, empty sources, resolved DLQs and absence of unexpected new versions. Never use a test replay command on a provider or production asset.
