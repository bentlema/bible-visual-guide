# S3 transition runbook

> **Historical scope.** Limits and commands below describe an earlier phase. For current portraits follow the [S3 series](S3-SERIES.md) and [live handoff](CURRENT-HANDOFF.md). See the [archive index](archive/README.md) for replacements.

**December 21, 2026 · Production uses versioned private S3.** Mark approved removing current-tree media after replacement checks and retaining Git history. The [historical restore](S3-HISTORICAL-RESTORE.md), [live verifier](https://github.com/bentlema/bible-visual-guide/actions/runs/50902094012), [owner recovery and approval](../production/portraits/keys/20261221-numbers-sheth-helek/owner-decisions.json) and [guard](OFF-GIT-MEDIA-GUARD.md) establish the storage change. Use [private access](S3-ACCESS.md) and check [the handoff](CURRENT-HANDOFF.md). The single portrait allowance is spent. No regular batch, additional ticket, comparison publication or retry is released.

The archived comparison check covers all eight individual keys, comparison JPEG and preview PNG for Sihon–Agag. The eight-member generator, verification and private gallery tests use offline fixtures. The single Sheth release excluded derived files. A live new eight-person packet still needs separate authorization and validation.

Sections 1 and 2 are historical records. **Do not repeat the migration.** Section 4 describes the completed test.

## 1. Pin a completed packet

Sihon–Agag is complete. Require all eight new original receipts, eight individual labeled keys, one comparison JPEG and one preview PNG with their packet index, no in-flight charges, and successful CI. Preserve owner decisions and the original files. Confirm the hold and fetch the guide from a trusted full clone on the operator's Mac. Use a new detached worktree so other checkouts are unaffected.

```bash
cd "$HOME/git/bible-visual-guide"
git fetch origin main
SNAPSHOT=$(git rev-parse --verify 'origin/main^{commit}')
WORK=$(mktemp -d "$HOME/visual-review.XXXXXXXX")
git worktree add --detach "$WORK/guide" "$SNAPSHOT"
cd "$WORK/guide"
git log -1 --oneline
python3 -B scripts/check_s3_boundary.py
```

Review the printed full SHA and inventory before proceeding. The checker expects the last reconciled catalog, 15 shards, 1,218 unique objects and 1,229 paths. It compares tracked media to the historical snapshot and matches charge, registry stage, source, hash and receipt pins. It emits 18 mappings only on a complete packet. Exit 2 means incomplete. Exit 1 means inconsistent or unavailable. Stop on either result. No AWS request is made by this command.

## 2. Verify existing versions and copy only missing objects

Use the same clean worktree. Require explicit owner authorization for a live write and a clean shell with the named `admin` profile. Keep other asset writers stopped. Confirm GitHub main still matches the reviewed SHA. The following command reads S3 without uploading.

```bash
REVIEWED_SHA=$(git rev-parse HEAD)
git fetch origin main
python3 -B scripts/migrate_s3_boundary.py --reconcile --profile admin --commit "$REVIEWED_SHA"
```

The helper checks the administrator, bucket owner and versioning. It compares the current version IDs for all 1,218 earlier keys to their manifest entries. It stops on any unexpected version history or delete marker for the targets. Any existing target must match the current HEAD metadata, exact version GET, bytes, type, AES256 and SHA-256 before any missing object can be created. An exit 2 with a private `missing.json` identifies the remaining keys. If all 18 already verify, skip the write command.

Only if authorized to copy **confirmed missing** objects, run this from the same reviewed checkout.

```bash
git fetch origin main
python3 -B scripts/migrate_s3_boundary.py --apply --profile admin --commit "$REVIEWED_SHA"
```

Each write is conditional with the exact SHA-256 checksum and automatic CLI retries disabled. If any outcome is uncertain, stop. Preserve the report, inspect the actual versions and rerun only the read-only reconciliation after connectivity returns. Never change the key or regenerate an image to resolve a transport error. Neither command grants permission to overwrite or delete an object.

Each live run creates a fresh private `$HOME/visual-boundary-*` directory. Require `inventory.json`, `verified.jsonl` and the final `complete.json`. Reconcile their digests and each version, key, size and SHA-256 independently against the pinned source before updating the catalog and publishing sanitized manifest metadata. Keep raw reports private. Expect 1,236 distinct objects and 1,247 original paths only if the 18 distinct additions all pass. A new catalog ends the one-time preflight. Never run the historical 162-object migration script for this delta.

## 3. Recover an exact version

The owner can rehearse this read-only step before packet completion. Use an updated trusted full guide checkout containing the recovery helper and a freshly fetched origin/main. An existing Isaac manifest entry makes this independent of the active packet.

```bash
git fetch origin main
python3 -B scripts/recover_s3_version.py --profile admin \
  --commit 1ca10a5db4116c241806b2e1d223ee1ea7a5e886 \
  --receipt publication/migration/351d6447/people-006.json \
  --key people/individuals/isaac/adult/v001/original.png
```

The helper resolves one trusted tracked entry at the exact commit, checks main ancestry and reads only its explicit version. It verifies version, SHA-256, length, MIME type and AES256 before publishing a private 0600 file in a fresh 0700 folder under the owner's home. Open it privately to verify it decodes and matches the intended subject. Record pass/fail and sanitized receipt references. Never send the bytes, local paths, bearer URLs or credentials in a public report. The tool also accepts a version-backed Numbers portrait receipt or comparison packet receipt and its exact listed key. Repeat recovery for actual S3-only content before relying on it. An owner-local download does not give the Coordinator a way to hydrate a later session automatically.

## 4. Qualify new production after explicit release

Start only a fresh, independently reviewed Numbers scope, honoring the call budget and [S3 producer procedure](S3-NUMBERS-PRODUCER.md). Confirm an approved storage plan pinned to the deployed adapters. Charge and publish once before generation. Preserve the exact original in protected scratch outside Git. Apply the [publication protocol](PRODUCTION-PUBLICATION-PROTOCOL.md). Check the two actual workflows against their exact commits and first attempts. Require one successful conditional PUT and a successful independent GET of that version with matching bytes, SHA-256, format and AES256 plus denied unversioned HEAD. Never issue a duplicate production PUT as a test.

Complete the receipt, private retrieval, review, comparison files and gallery checks. Confirm workers validate every metadata tree before sending it to GitHub, the branch policy enforces the media check, and a staged violation is rejected in a disposable test. Keep old Git content intact. Verify the owner release and all evidence before an isolated permanent marker commit. After activation, stop on any failed publication, keep the exact bytes privately and reconcile. Do not fall back to media commits.


## 5. Preserve offline validation after current-tree removal

The read-only validation workflow rehearses a media-free checkout at the candidate commit. In a disposable runner worktree it keeps the candidate text, excludes the 1,247 catalog paths from the index, and materializes the exact legacy test inputs from immutable history at 082f19aa. It verifies the catalog, manifests and SHA-256 of each object against 4b458714. The runner discards the worktree after validation. There is no AWS login, artifact publication, staging of new media or change to production storage.

Before the marker, normal checks still run on the checkout. After the marker, the full legacy suite runs on the isolated fixture. Unexpected partial deletion, early deletion, changed historical bytes or an unlisted media path stop validation. The original checkout serves a text recovery page. CI checks that page and uses the pinned archive index only in the temporary checkout. The separate media guard inspects the original Git changes. The fixture is for offline tests only. Production recovery uses the exact S3 versions.
