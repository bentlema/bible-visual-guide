# Off-Git media admission guard — staged implementation

The owner-approved permanent boundary is defined in [ASSET-LAYOUT.md](ASSET-LAYOUT.md). Existing Git artwork is grandfathered, not deleted. This PR supplies a dormant CI safeguard; it does not cut over publication or activate the marker.

- `python3 scripts/media_guard.py --index` checks staged Git changes before a local commit. A connector producer must instead inspect the exact proposed paths and contents **before** creating any Git blob/tree; do not stage image data to invoke this command.
- CI checks every introduced commit (including a merged branch and added-then-removed media), not merely the net endpoint diff. It rejects new or modified media extensions, archives, nonregular files, non-UTF-8/control-byte data, common inline media data URIs and LFS pointers. Text larger than 16 MiB is rejected for bounded verification. Existing unchanged files and deletions remain allowed.
- On main and pull requests CI checks media only when the base or head has the ordinary text marker `publication/off-git-media-required`. Once active, removing the marker is rejected. The activation commit must be isolated after the final migration/producer/review/recovery gates. Require the resulting GitHub check in branch protection; CI on a direct push detects a violation too late to prevent creating the Git object, so direct connector workers must enforce pre-blob admission separately. The guard is a defense in depth, not a cryptographic proof of absence of all possible encoded media.

Before activating, implement and review metadata-only receipt paths, version-specific verification, private recovery and comparison-key generation, and complete migration receipt reconciliation. No queued generation, IAM changes, budgets, historical file deletion or activation is performed in this branch.

## Before a worker calls GitHub

For S3 producer transactions, including production charges, verification requests and receipts, construct the exact tree entries in memory. Pass their JSON array to `scripts.media_guard.check_proposal(raw_utf8)` and submit only its returned entries to the connector's tree creation operation. For a shell preflight from private scratch, use `python3 scripts/media_guard.py --proposal "$PRIVATE/tree.json"`. Confirm the printed SHA-256 still identifies the same bytes immediately before sending. A changed base, path or payload requires a new check. Use the verified current base tree and an expected-head, non-force branch update. Read back the commit. Do not upload an unchecked blob, archive or LFS pointer first.

The permitted array contains 1–256 regular non-executable UTF-8 entries and is limited to 16 MiB. Each object has exactly `path`, `mode` set to `100644`, `type` set to `blob` and inline `content`. Worker extensions are JSON, Markdown and plain text. Duplicate paths, invalid JSON, data URIs, obvious bearer credentials and long encoded runs are rejected. This content check supplements per-transaction schema, exact path, source approval, file-count and run identity checks. It grants no authority to edit arbitrary text. For the private ticket request, validate the same inline entry format using the reviewed guide helper in scratch before sending it to the publisher.

The helper cannot intercept unrelated clients. CI is a second check. A repository administrator still needs to verify required checks and direct-push restrictions at activation. Keep the current legacy packet on its existing Git route until complete. Never add or remove the permanent marker to test on live main.

## Exact commit staging for the guide

After local proposal checks, create a unique media-stage/ branch pointing to the candidate commit based on current main. A push to that prefix runs the guard even before marker activation. The initial branch at main has no transaction and cannot qualify. Inspect the successful guard job for the candidate SHA and branch. Confirm main still equals the reviewed parent, then use an expected-head fast-forward of that same commit only if independently authorized. Any change requires a new preflight and check. A staged push does not trigger main-only publication.

This prepares a check for repository rules. It does not enable enforcement, qualify the separate private publisher, or authorize any production work. Never send a violating fixture to GitHub. Use the disposable repositories in tests/test_media_guard.py locally.
