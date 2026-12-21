# Production publication protocol — installed, qualification pending

The synthetic and one native portrait transfer have passed through separate test-only roles. The production path adds canonical production publication without changing their scope or current Git-based production.

## Single-call qualification on December 21

The [Sheth scope](portrait-authorizations/20261221-numbers-sheth-helek.json) permits one approved first portrait only. The remaining seven rows and all derived work are held. Follow the [producer procedure](S3-NUMBERS-PRODUCER.md). Keep every transaction to one regular metadata file and one parent. Check every proposal before Git object creation, including handoffs.

Stage the exact commit on a unique media-stage/ branch from verified main. For a private ticket the exact branch must be `media-stage/production-<request_id>` using the request's lowercase UUID. Inspect the successful first-attempt guard on the staging push and SHA. Wait at least two seconds after success. Recheck that main still equals the parent. Fast-forward main with an expected-head non-force update to the same SHA. Never use a merge commit for a charge, ticket request or verifier request. Stop and reconcile on changed parent or an uncertain result.

The private publisher checks its prior successful staging run before starting the signer. It cannot enforce a paid branch rule on its present plan. The public guide requires the guard check on main. No private ticket, AWS credential or raw log belongs in Git.

## Protocol

Initial scope is Numbers individual PNG portraits and PNG/JPEG derived comparison keys. The shared Python contract is byte-identical in both repos. The producer prepares a metadata-only charge **before generation** with the existing authorization and prompt pins plus `storage` containing `backend: "s3"`, canonical `key`, `stage_id` and integer `creative_version`. The exact immutable charge commit and SHA-256 become provenance. For derived comparison keys, create a metadata-only asset plan at `production/portraits/keys/<packet-id>/asset-plan.json` pinning each key, byte count, digest, MIME type and packet ID; production adapter must derive this from verified member originals and source manifest.

After one existing authorized generation, retain exact bytes in private scratch, verify image decode and compute length/hash. Request one private ticket with schema 1, purpose `production-asset-upload`, UUID4 request ID, 64-hex nonce, SHA-256, size, content_type, structured asset descriptor, source_commit, source_sha256. The target is **derived**, not caller-supplied. Exact private metadata-only request at `requests/production-tickets/<uuid>.json` triggers the owner-main signer; it validates pinned public metadata before OIDC and privately delivers one 600-second signed conditional PUT. Consume one ticket, validate scope/identity/request hash/expiry and exact bytes, PUT once. If uncertain, retain original and reconcile; do not repeat blindly, commit media or regenerate.

The public push adds exactly one `publication/production-verification-requests/<uuid>.json` with fields schema 1, purpose `verify-production-asset`, request (the exact upload request), version_id, issuer_commit, issuer_run, ticket_sha256 and s3_request_id. Production verifier validates source ancestry and charge or comparison plan before assuming a version-read-only role. Read that exact version, enforce SSE-S3/AES256, content type, length, digest and magic bytes; unversioned HEAD must be denied. Only sanitized metadata in logs and summary. A successful workflow must be tied to the producer's exact request and commit before a saved receipt or gallery entry is finalized.

## Which requests can receive a ticket

Before assuming the AWS role and again at issuance, the signer fetches the private publisher’s current `refs/heads/main` with the job’s read-only repository token and independently checks the public guide’s `refs/heads/main` without credentials. The event must have added exactly one regular request file in a single-parent commit. The commit must still be on publisher main and its request must be unchanged. On the guide, the source commit must be reachable from main. The signer reads Git objects directly from a bare partial clone and never runs guide code. It compares the pinned and current file modes and blob IDs, checks the source SHA-256, and checks the reviewed roster, registry, input, adapter and storage pins. A comparison plan must match its eight charged and verified members. An existing final receipt, missing evidence or failed fetch blocks signing. Unrelated later commits are allowed.

These checks sample both repositories. They cannot revoke a ticket after issuance. The uploader uses a private pipe for the URL and disables curl configuration files, redirects and automatic retries. Reconcile an uncertain outcome before any further attempt. Never publish a ticket or upload URL in Git, an issue or a log.

## Cutover remains separate

The production roles were applied by the owner and both workflows are installed. A clean Terraform plan cannot confirm a live upload. Keep the existing Sihon–Agag packet on Git through the final review files. Honor the hold on new dispatches. Check [the handoff](CURRENT-HANDOFF.md) and [transition runbook](S3-TRANSITION.md) for current gates. Only use a fresh, independently authorized candidate after release. Never duplicate an earlier test portrait. Preserve existing historical assets. The production verifier checks a single-parent request and requires a specific version on every GET. Receipt publication uses an explicit field allowlist and still requires independent inspection of the real successful job.
