# Operating and recovering production

**Legacy procedure.** The Coordinator is retired. Start with the [current release and observation procedure](image-gen.md#release-and-monitor-kenaz). The commands and task instructions below explain previous records. Keep the task disabled.

Start with the [Coordinator writer lock](#coordinator-writer-lock) and [recovery runbook](../COORDINATOR-RECOVERY.md). Use [transaction reconciliation](../TRANSACTION-RECOVERY.md) and the [bounded audit](../VERIFY-RUNS.md) for durable evidence. These procedures grant no new dispatch, read or upload authority.

Use the [durable owner inbox and multi-roster dispatch procedure](../REVIEW-BACKLOG.md) for overnight production. Pending owner reviews do not block independent releases.


[Engineering guide](README.md) · [Transaction commands](../S3-SERIES.md) · [Private publisher](https://github.com/bentlema/bible-visual-guide-publisher) · [Guide Actions](https://github.com/bentlema/bible-visual-guide/actions)

## First shift

Use Git with partial-clone support, Python 3 with venv and the pinned [portrait dependencies](../../requirements-portraits.txt). Start in a private working directory. The following inspection makes no production writes. Full ancestry is required for history checks. Blob filtering avoids downloading old artwork up front. A historical checkout can still fetch large files.

```bash
set -e
umask 077
if [ -n "${SSL_CERT_FILE:-}" ]; then export GIT_SSL_CAINFO="$SSL_CERT_FILE"; fi
git clone --no-tags --single-branch --branch main --filter=blob:none https://github.com/bentlema/bible-visual-guide.git guide
python3 -m venv visual-env
. visual-env/bin/activate
cd guide
python3 -m pip install --only-binary=:all: -r requirements-portraits.txt
git rev-parse HEAD
git status --short
python3 -B -m unittest discover -s tests -p 'test_production_series.py'
python3 -B -m unittest discover -s tests -p 'test_media_guard.py'
python3 -B - <<'PY'
import json, pathlib, subprocess, sys
manifest = json.loads(pathlib.Path("production/portraits/active-s3.json").read_bytes())
for packet in manifest["packets"]:
    subprocess.run([sys.executable, "-B", "scripts/series_producer.py",
                    packet["scope"], "status"], check=True)
PY
```

When private Git HTTPS authentication is unavailable, the [authenticated snapshot procedure](../S3-BATCH-READER.md#authenticated-snapshot-for-offline-preparation) supplies verified Git objects for offline sheet preparation. Use the authorized connector for live request and workflow checks. The partial snapshot cannot establish complete history. The issuing workflow performs its own full checks. Use the configured HTTPS proxy tunnel where required for regional reads. Keep private material outside all Git worktrees, including parent directories.

In another private directory obtain a full-history checkout of [publisher main](https://github.com/bentlema/bible-visual-guide-publisher/tree/main) using authorized GitHub access. From guide root run `cmp production/portraits/active-s3.json "$PUBLISHER/releases/batch-reader.json"` with PUBLISHER set to that checkout's absolute path. Success is silent. Refresh each clean checkout with `git fetch origin main` and `git merge --ff-only origin/main` on local main. Stop on local edits or divergence. Record both SHAs, the [handoff](../CURRENT-HANDOFF.md), open staging branches and outstanding requests. Check live Actions on those SHAs. Status alone cannot establish that a remote workflow succeeded.

### Trace a known save

Open the [Asriel receipt](../../production/portraits/20261222-numbers-asriel-tahan/receipts/asriel.json). Compare the [charge commit](https://github.com/bentlema/bible-visual-guide/commit/4b20ff2e34afd5429beb4351008f0ae990f61937) with `verification.source_commit`. Hash the committed charge bytes and compare both source digests. Match the private [issuer](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/51094514155) and public [verifier](https://github.com/bentlema/bible-visual-guide/actions/runs/51094883774) to their recorded commits, request ID and first attempts. Verify version, key, hash and size agree between original and verification. This sample was 3,424,269 bytes. Use historical evidence for inspection only.

## Coordinator configuration

The December 22 baseline is one enabled task, **000003 – Visual Bible – Coordinator**, hourly at minute 18 (UTC start anchor 2026-12-13 23:18:26), a fresh chat on Astra Low. Check actual task settings, run history and [native capacity evidence](../PORTRAIT-FOUR.md#evidence-for-native-calls). Keep unreported counters distinct from reported exhaustion. A real limit, unresolved restriction or unknown consumption under a known cap stops admission. A schedule is no guarantee of execution. Never start a second writer to compensate for a missed run.

If the task is lost, reconcile pending work and confirm there is no other enabled or in-flight writer before owner-controlled restoration. Use this instruction text with the linked runbooks. Refresh time-limited transport evidence separately. A mode label alone cannot establish native access.

> Operate as the sole 000003 Coordinator. Read live bentlema/bible-visual-guide main AGENTS.md, docs/CURRENT-HANDOFF.md, docs/architecture/operations.md, docs/S3-SERIES.md, docs/OFF-GIT-MEDIA-GUARD.md, docs/PRODUCTION-PUBLICATION-PROTOCOL.md and docs/S3-BATCH-READER.md. Read bentlema/bible-visual-guide-publisher main README, architecture, native-image procedure and publication protocol. Reconcile both heads, runs and holds. Work only under matching reviewed releases. Use native ChatGPT generation and private scratch. No paid API, extra compute, AWS changes, new tasks or media in GitHub. Follow the preflight, timing, staging, verification and recovery rules here. Respect the aggregate 24-call ceiling and all lower limits. Stop on uncertainty, preserve originals, report progress and update the handoff. Never infer likeness approval.

## Coordinator writer lock

**December 30 migration complete.** The [separate handoff](image-gen.md#writer-retirement-and-transfer) retired the confirmed idle checkpoint. Never use a normal release or reactivate the schedule.

One run at a time can reserve portraits, request signed access, publish assets and update production metadata. This rule spans both repositories and all active rosters. Within one reservation the Coordinator can run permitted image calls in parallel. A second writer could otherwise see the same unused identities and charge them twice.

| Actor | Responsibility |
| --- | --- |
| ChatGPT scheduler | Starts an occurrence and reports its ID, scheduled slot, actual start and status. Finishing or restarting a chat leaves the Git lock in place. |
| 000003 Coordinator | Acquires the lock, marks each transaction busy, checks ownership before each effect, records verified progress and releases the lock. GitHub attributes these writes to the connected account. Use the run ID to identify the occurrence. |
| Private publisher on GitHub | Stores the lock history on `refs/heads/coordination/000003`. Advancing this branch changes no files and triggers no production work. Never merge it into `main`. |
| GitHub Actions and S3 | Workflows validate requests, issue signed access and verify stored versions. S3 stores the artwork. Neither a green job nor a successful upload releases the lock. |
| Walter and engineering | Walter reports stalls. An operator investigates uncertain outcomes using the [recovery evidence](../COORDINATOR-RECOVERY.md#evidence-at-a-boundary). An alert neither changes the lock nor grants write authority. |

### How a run proves ownership

The [authenticated reader](../../scripts/read_coordinator_lock.js) reads the private branch tip. Its commit message records the state, transaction and both repository heads. A v3 owner is bound to the task, run ID, scheduled slot, original start and deadline, and a fresh private token. A restarted execution cannot adopt a token from history. Keep the raw record private.

For each ordinary transition, [run_lock.py](../../scripts/run_lock.py) checks the evidence and proposes a single child of the observed tip with the same file tree. The Coordinator creates that commit and asks GitHub to advance the branch **only if it still points to the expected parent** (`expected_sha`, `force=false`). This is a compare-and-swap. Two contenders can prepare children of the same parent, but only one can advance the branch.

The Coordinator reads the branch again and confirms the exact tip, parent, tree and message. Creating a commit alone grants no ownership. If a write response is lost, read back the outcome and stop if uncertain.

### Normal transitions

```mermaid
flowchart TD
    R["Released · no owner"] -->|Acquire| I["Idle · owned"]
    I -->|Begin one transaction| B["Busy · owned"]
    B -->|Heartbeat during a wait| B
    B -->|Verify and checkpoint| I
    I -->|Release after closeout| R
    I -->|Terminal retirement verified| T["Retired · no legacy successor"]
```

**Idle** is the checkpoint between transactions. The run still owns the lock, even if preflight finds nothing to do. **Busy** covers a generation reservation (`pair`, including an eligible [four-person wave](../PORTRAIT-FOUR.md)), a signed read (`read`), sheet publication (`slot`) or a metadata change (`metadata`), including the handoff.

Before each production write, image call, signed retrieval or PUT, the owner refreshes scheduler and branch evidence and checks the exact SHA, token, phase and transaction. This read-only check leaves the branch unchanged. A heartbeat advances the branch without extending the deadline.

After verifying the last transaction, [closeCoordinator](../../scripts/close_coordinator.js) confirms **idle** and then **released** as separate conditional updates. A run already idle needs only the release. See the [Lasharon and Taanach example](../COORDINATOR-RECOVERY.md#reading-a-completed-run).

### If the writer disappears

The deadline stops new work. It cannot cancel an issued ticket or establish whether an image call or upload succeeded. An interrupted run can therefore leave an owned branch tip. Never clear it by age, delete the branch or repeat an uncertain operation.

| Observed tip | What a later run can do |
| --- | --- |
| `released` | Validate the release against its idle parent and acquire with a fresh identity after checking for overlap. Reconcile production eligibility separately. |
| `idle` | The sole new occurrence can [recover directly](../COORDINATOR-RECOVERY.md#private-ref-lifecycle) only if the previous run completed or failed before this run started, both heads still match and all evidence is clean. Ownership passes in one conditional update. |
| `busy` | Stop for reconciliation. The only automated exception is a [staged roster change](../COORDINATOR-RECOVERY.md#interrupted-roster-rotation) after the previous run ended with a changed start time. The repair run must prove every prerequisite, finish only that change and end without starting production. |
| Terminal retirement | Stop. No legacy acquisition or recovery. Verify replacement ownership separately. |
| Missing or contradictory evidence | Preserve private evidence and escalate. Keep the current branch intact. |

If the scheduler reports a different start for the same ID, stop new effects. Only the continuous owner with its original token and [verified history](../COORDINATOR-RECOVERY.md#start-changes-and-closeout--december-28-2026) may close normally. The clock never restarts.

## Run budget and preflight

1. Record UTC start. Use the [exclusive writer and resumable sheet procedure](../S3-RESUME.md). Plan 25 minutes for generation or up to 27 minutes total with sheet publication, subject to platform limits and the next distinct hourly slot (scheduled_for plus one hour for scheduled runs, next actual slot for manual starts). Include preflight and at least three minutes for [verified closeout](../COORDINATOR-RECOVERY.md). Keep the acquisition clock even if a later scheduler observation changes. Use full measured times from the handoff. Wait up to five minutes for pending CI. Reuse the filtered clone. Check both releases, policy pins, prior saves, actual jobs, permission to publish and remaining daily/provider allowance. Count every worker together. The maximum is three sheets of eight per run.
2. Reconcile charges before doing new work. If eight saves exist, skip generation probes and go directly to sheet reconciliation. Otherwise verify [native capture](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/docs/NATIVE-IMAGE-PILOT.md) and authenticated private artifact retrieval with harmless bytes. Confirm access to the raw native result. Test lossless transfer into exclusive mode 0600 files outside Git and compare length and SHA-256. Never spend a render or ticket as a probe.
3. Perform unsigned HTTPS HEAD against the [regional bucket root](infrastructure.md). Require 200 or 403 with AWS request ID and region us-west-2. A 403 here demonstrates connectivity only. Only this probe retries transient transport failures, timeouts, 408, 429 or 5xx after 5, 10 and 20 seconds. Four attempts total. Stop immediately on permanent failure. Keep TLS verification enabled.
4. Use [pair admission](../S3-SERIES.md#release-and-admission) at offsets 0, 2, 4 and 6. Publish the isolated two-charge commit and confirm on main before either call. Parallelize the two native calls where supported. Capture each PNG immediately. Overlap safe preparation, serialize issuance in roster order and wait for the preceding signer before advancing publisher main. Confirm both saves before admitting another pair.
5. Finish in-flight saves first. Reserve uninterrupted time for [private reads](../S3-BATCH-READER.md), verification and checkpoint creation. Resume [sheet publication](../S3-SERIES.md#sheet) at verified boundaries. Preserve verified bytes if interrupted. At material run end record one handoff with UTC, both SHAs, scope, attempts, verified saves, timings, blockers and next safe action. Report owner decisions separately. Use the [single-section handoff procedure](../S3-SERIES.md) and wait for both checks.

## Failure triage

| Observation | Next safe action |
| --- | --- |
| CI slow or guard missing | Check the exact event and SHA. Compare checkout and validation timings. Pair-only subjects use `S3 pair - ` including the trailing space. Use the documented subject for a single sheet asset or handoff. Engineering changes require full validation. Never relabel a change to skip checks. |
| Branch moved or staging outcome unknown | Read both refs and request history. Locate the exact commit and prior guard. Preserve newer work. Recompute admissions against the new base before any fresh write. |
| Charge exists without receipt | Treat the attempt as spent. Locate native output, issuer history, S3 response and verifier. Preserve exact bytes. Escalate an unknown result without redrawing. |
| Signer refused, expired URL or uncertain PUT | Check staging, actor, source pins and whether signing occurred. Preserve request ID and response privately. Have the authorized operator reconcile the exact version. Never issue a replacement or repeat the transfer automatically. |
| Verifier failed or receipt absent | Compare first-attempt job and request evidence, including AES256, size, MIME, hash and version. Finalize only a proven save with the reviewed tool. Quarantine inconsistencies. |
| Partial sheet or expired read | Check prior request, private member bytes, plan and every output slot. Preserve valid progress. Stop before any repeated read or issuance. Escalate missing bytes or ambiguous slots. |
| Unexpected AWS access or exposed signed URL | Stop the affected path, restrict exposure and notify the owner privately with run IDs and time. Have the administrator assess session and object activity before resumption. Keep bearer material out of reports. |

## Restore and verify

Use [S3 access](../S3-ACCESS.md) for individual recovery or the full historical export with AWS CLI on the owner workstation. The [restore drill](../S3-HISTORICAL-RESTORE.md) verified 1,236 versions serving 1,247 paths including aliases. Preserve the original PCE encoding. Use the maintained restore entry point to avoid local `queue.py` shadowing the Python standard library. Open the resulting local index and inspect representative links and images. Compare counts, hashes and offline validation with the drill.

New production requires its own receipts and [private gallery](../PRIVATE-PACKET-GALLERY.md). The historical restore excludes later production. A deleted exact version needs separate recovery evidence. Git history cannot recover S3-only bytes. Preserve damaged evidence and escalate missing versions to the owner. Never silently substitute another image.

## Inherited production records

After the guide merged engineering work with newer Joshua receipts, Git’s full path history included merge `7134829`. Its second parent `177a147` already contained those exact charges, verification requests and receipts. Counting the merge as a new transaction stopped the Adonizedek roster. Keep both sides of history, validate the inherited trees, then replay every actual event in ancestry order. Any changed or invented record, conflicting branch, deletion, repeated reservation or ambiguous merge stops work. Never rewrite history, remove existing receipts or retry the calls.

The current series uses the [paired entry point](../../scripts/series_entry.py). Use `python3 -B scripts/series_entry.py SCOPE status` and replace the executable name only on paired producer commands. For paired sheet operations use `python3 -B scripts/series_entry.py --scope SCOPE build ...` and the same entry point for prepare-request and finalize. The frozen producer and sheet files remain byte-identical. Use the four-portrait entry point when its reviewed pins are present. Always require green checks, the private issuer's independent history replay, the current lock and full live evidence checks.
