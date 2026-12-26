# Automated batch reader

000003 is the single scheduled Coordinator. Keep the 24-portrait ceiling across
workers and existing provider limits. A run can process up to three sheets of eight.
The signed reader grants zero generation calls or uploads. Never reopen the completed
Sheth–Helek packet, reuse qualification requests, or change AWS settings in a worker.

Apply the [single-writer and recovery procedure](S3-RESUME.md) first. Renew the harmless transport probe and verify the regional endpoint from the actual runner before spending a fresh read.

1. Read current guide and publisher main, confirm guards and applicable release,
   and reconcile outstanding transactions. Require a compatible producer, issuer,
   verifier and builder before generation. If no active release exists, exit quietly.
2. At roster release, verify the private releases/batch-reader.json contract in
   publisher docs/ARCHITECTURE.md and its exact guide release digests. Require all
   eight charge, receipt and independent verification records on main in roster order.
   Check private requests/batch-read history, prior plans, outputs and active writers.
3. Use private publisher scripts/production_batch_reader.py prepare SCOPE GUIDE
   from a clean publisher checkout with issuer history and the current guide snapshot.
   If Git HTTPS authentication is unavailable, follow the authenticated snapshot procedure below.
   Check the exact JSON proposal with the guide media guard. Publish one regular file
   requests/batch-read/UUID.json using media-stage/batch-UUID, matching prior guard,
   and the expected-head non-force procedure. Never mix this with a release change.
4. Verify owner, push event, main SHA, attempt one, successful staging and both
   signing sessions. Each session must allow its intended version and deny latest,
   wrong version, outside key and the opposite group. Require one sheet-read-RUN-1
   artifact from that exact run. Verify its private archive digest and length and
   the read.json digest printed by the signer. No unexpected files or redirects.
5. Match request ID, source commit, run, order and all eight member fields to the
   original request. Validate every URL with production_packet_reader.check_url
   before any fetch. Use private scratch outside Git and exclusive writes. Within
   five minutes verify the exact regional HTTPS GET, version ID, size, SHA-256,
   PNG, content type and AES256 before building. Never print URLs or credentials.
   Remove the private bundle promptly. Preserve any ambiguous results privately.
6. Require independent reconstruction before publishing the ten derived files
   under their own release. Preserve the ordered verification receipt. Do not
   infer owner likeness acceptance. Never auto-repeat a request, charge or PUT.

The deployed reader supports released packets across books. The existing
Sheth–Helek upload and assembly authorizations are spent. A new release must
explicitly cover its own roster and compatible publication tooling.

## Authenticated snapshot for offline preparation

The scheduled workspace may have the owner’s GitHub connector but no private Git HTTPS credentials. Use the same authorized GitHub connection to read the exact Git objects. Keep the publisher private. Never paste a token into Git, substitute a branch ZIP, or change workflow permissions. This fallback supports only the local prepare command. The actual issuer still checks full history in Actions.

1. Reconcile current main branches and issuer jobs as above. Pin publisher main as HEAD_SHA and take the eight distinct issuer_commit values from the verified member receipts. For all inputs and outputs use private mode 0700 scratch outside **every** Git worktree. Check parent directories too. Keep the full-history guide checkout separate.
2. For each distinct SHA including HEAD_SHA use the authenticated publisher Git Data API. Get `git/commits/SHA`, then `git/trees/TREE_SHA?recursive=1` with the returned commit.tree.sha. Write `INPUT/SHA.json` containing the two parsed responses under `commit` and `tree`. Require a complete tree. Never use the commit ID as TREE_SHA.
3. At the pinned publisher head fetch the exact bytes of `releases/batch-reader.json`, each original `requests/production-tickets/REQUEST_ID.json` from receipt verification.request_id and all non-test Python modules directly under scripts. Store each blob as `INPUT/blobs/BLOB_SHA` using its tree entry. Preserve encoding and final newlines. Keep all private files out of Git.
4. Run the [snapshot helper](../scripts/publisher_snapshot.py) in an isolated interpreter with eight issuer arguments. Use a new destination. It verifies the Git IDs of the commits, trees and blobs. If anything is missing, signed in an unsupported format or mismatched, stop and obtain an authenticated checkout. Never fabricate history or use a partial snapshot to decide whether an issuance is spent.
5. Recheck the two live heads, prior requests, active branches and matching releases. Continue from step 3 above with the prepared metadata. The local helper has no capability to request a ticket, issue a read, transfer bytes or update remote refs.

```bash
# GUIDE, INPUT and DEST are absolute paths. Pass eight receipt issuer SHAs as "$@".
python3 -I -B "$GUIDE/scripts/publisher_snapshot.py" "$INPUT" "$DEST" "$HEAD_SHA" "$@" &&
(
  cd "$DEST" &&
  git show HEAD:releases/batch-reader.json > "$INPUT/manifest.json" &&
  cmp "$INPUT/manifest.json" "$GUIDE/production/portraits/active-s3.json" &&
  python3 -B scripts/production_batch_reader.py prepare "$SCOPE" "$GUIDE" > "$INPUT/request.json"
)
```

Before spending a read, verify private artifact transport and the regional endpoint from this execution environment. For a required HTTPS proxy use a TLS-verified CONNECT tunnel to the exact S3 hostname, preserving the signed path, query and response checks. Never send signed URLs in logs, arguments or redirects. Stop on uncertain transfer. Keep verified outputs for recovery.
