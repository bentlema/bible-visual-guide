# Future artwork storage architecture — deferred decision

> **Historical scope.** Limits and commands below describe an earlier phase. For current portraits follow the [S3 series](S3-SERIES.md) and [live handoff](CURRENT-HANDOFF.md). See the [archive index](archive/README.md) for replacements.

Date: 2026-12-09. Status: **deferred by owner; research only**. Continue using ordinary GitHub Git blobs for the bounded parallelization tests and the next Genesis/Exodus production trial. Initial engineering target: 100 completed original paintings/day; earlier target of 300/day remains a subsequent scaling objective, not a confirmed account entitlement or immediate generation authorization. Revisit storage before sustained larger production. Do not enable LFS, create a paid bucket, change billing, migrate or rewrite history, request credentials, or change the image-generation provider as part of this decision.

## Baseline and projected growth

Pilot originals are approximately 3.9 MB (decimal) each, with 1672 × 941 PNGs observed. Exact size varies. Estimates are raw original bytes, excluding existing assets, Git objects/pack overhead, thumbnails, gallery bundles, retry/correction outputs, replication, and backups.

| Period | 100/day images | 100/day storage | 300/day images | 300/day storage |
|---|---:|---:|---:|---:|
| 1 day | 100 | 0.39 GB | 300 | 1.17 GB |
| 7 days | 700 | 2.73 GB | 2,100 | 8.19 GB |
| 30 days | 3,000 | 11.70 GB | 9,000 | 35.10 GB |
| 90 days | 9,000 | 35.10 GB | 27,000 | 105.30 GB |
| 365 days | 36,500 | 142.35 GB | 109,500 | 427.05 GB |

GitHub recommends a compressed .git directory no larger than 10 GB; a single object is recommended at most 1 MB (hard limit 100 MB), a push is capped at 2 GB, and its recommended push rate is 6/minute per repository. The 10 GB figure is a recommendation, not a storage entitlement. Avoid large directories (recommended max 3,000 entries). Ordinary Git is appropriate for a controlled, finite Genesis/Exodus trial but not assumed sustainable indefinitely. Measure actual packed repo size, clone latency, CI bytes/time, API failures and pushes/minute. Propose a review at 5 GB and halt new work before approaching 8 GB unless owner approves a revised threshold; verify these are actual measured metrics, not image-size projections alone. Full-tree verification/clone on every transition will become expensive; use shallow/sparse/partial checkout and targeted asset fetches where compatible with exact-publication and provenance checks, and preserve an independent periodic full audit. Do not weaken verification just to increase throughput.

## Option A — Git LFS (relatively easy configuration; authenticated scheduled uploads are the key blocker)

Git stores a small text pointer with SHA-256 object ID and size, while an LFS service stores exact original bytes. The manifest, canonical relative image paths, gallery and history can remain conceptually unchanged. Existing artifact SHA-256 can be compared with the LFS oid. This is a good fit for existing integrity checks. Do not confuse the Git blob SHA of the pointer with the SHA-256 of the image.

Example future configuration (illustrative only, do not execute now):

```bash
git lfs install
git lfs track "assets/originals/*.png"
git lfs track "assets/originals/*.jpg"
git add .gitattributes
git commit -m "Configure Git LFS for original artwork"
```

Choose a new path/pattern for new artwork or explicitly test mixed ordinary Git/LFS files; broad patterns can cause already tracked ordinary files to be renormalized on later staging. Preserve accepted originals and all historical refs; no git lfs migrate import / history rewrite without separate explicit approval. An LFS pointer is never evidence that the LFS object exists. Do not commit a pointer until its original has been uploaded and verified. Existing GitHub connector operations can publish ordinary Git blobs, trees, commits and expected-head ref updates but no dedicated LFS upload operation was exposed in this review. A normal authenticated Git LFS push or supported authenticated LFS batch/object transport would need a fresh scheduled-chat capability test. Do not invent an API credential, assume connector access supplies CLI auth, or use a fallback that silently publishes a pointer alone. Use a known pilot image in a disposable test namespace with approved storage/billing; no additional generation.

GitHub's LFS billing documentation checked 2026-12-09 lists free storage and download bandwidth as 10 GiB each for Free, Pro, and Free organizations; 250 GiB each for Team and Enterprise Cloud. Additional storage is metered over time and download bandwidth is metered per billing cycle. Downloads by Actions and collaborators count against the repository owner; uploads count toward stored bytes, not bandwidth. Old object versions can accumulate. A zero budget can block operations at quota; verify actual plan, billing and budget rather than assume an entitlement. Source ZIP/tar archives default to pointer files unless the repo setting includes LFS objects; that option consumes bandwidth. LFS is not a GitHub Pages asset-delivery mechanism. Hydrate selected files only, e.g.:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/bentlema/bible-visual-guide.git
# Then explicitly fetch/checkout only the needed LFS paths.
```

Update CI, build-gallery, reviewers, verification, packaging and recovery to distinguish hydrated bytes from pointers. Provide standalone offline packages with all real referenced files; a pointer or online URL is not an offline gallery.

## Option B — Amazon S3 (managed object storage)

**December 15, 2026 · Research only.** The [S3 worker pilot](S3-WORKER-PILOT.md) covers native Codex Cloud OIDC, the open question of scheduled worker access, and a test using an existing portrait. Ordinary Git remains the production path.

Use a dedicated private bucket, content-addressed immutable keys such as originals/sha256/<prefix>/<sha256>.png, with scene ID mapped to key in a Git manifest. S3 Standard is a sensible active-review starting class; consider lifecycle tiers only after measuring access frequency, retrieval and minimum-duration charges. Enable encryption, least privilege, block public access, budget alerts and versioning as appropriate. Consider Object Lock/retention only after reviewing recovery and deletion implications. Use conditional creation (If-None-Match: *) to prevent overwrite, compare explicit SHA-256 and size, and read back exact bytes. Do not treat an S3 ETag as an original's SHA-256. Use short-lived scoped credentials (e.g. GitHub Actions OIDC for a deliberately designed trusted uploader, or presigned URLs with tight scope/expiry); verify actual background worker authentication and secure transfer of the exact native generator output. Never put access keys in prompts, task assignments, receipts or repo history. A separate trusted uploader is only viable if workers can transfer exact original bytes securely to it before losing their scratch state. Costs vary by region, class, stored GB-month, PUT/GET requests, egress, retrieval, replication and backups. Price at the selected region after measuring usage; no bucket or credentials provisioned.

## Option C — Cloudflare R2

S3-compatible object API; attractive for repeated downloads and gallery distribution because direct R2 egress is not charged (other services/operations may incur fees). Standard storage, Class A/B requests and infrequent-access retrieval are metered. Official 2026-12-08 announcement: standard rate changes from $0.015 to $0.0185/GB-month for new pay-as-you-go subscriptions starting 2027-01-01, existing subscriptions 2027-03-15 (contract terms may differ). Verify current terms, free allowances, compatibility of conditional writes/checksums, auth and backup capabilities before implementation. Use the same immutable-key + manifest design; do not assume all AWS APIs behave identically.

## Option D — Backblaze B2

S3-compatible object storage; provider pricing page currently advertises starting $6.95/TB/month and free egress up to 3× stored volume, subject to its terms. Candidate for inexpensive active archive and independent backup. Verify billing units, request/egress policies, access latency, region, conditional creation and integrity/retention features. Test exact-byte round trips and scoped credentials.

## Other candidates

- Azure Blob Storage / Google Cloud Storage: managed storage, identity and lifecycle/retention options, potentially convenient if existing cloud investments; compare egress, regional pricing and auth.
- Wasabi: S3-compatible service; verify minimum billed capacity/storage-duration and fair-use/egress terms before comparing.
- Self-hosted S3-compatible object storage (e.g. MinIO-compatible or Ceph): control and local storage economics; owner is responsible for availability, patching, capacity, redundancy, secure remote access and restore tests. Local NAS/USB can be a secondary offline copy, not the sole unattended-worker destination.
- GitHub release assets or separate per-book asset repositories: potential finite offline distribution or interim partitioning, not a durable substitute for scalable object storage. Avoid treating ephemeral CI artifacts as canonical storage.

| Criterion | Ordinary Git now | Git LFS | S3 / compatible object storage |
|---|---|---|---|
| Git/checkout integration | Direct | Pointer + hydration | Manifest + fetch/materialization |
| Existing worker upload | Proven ordinary blob path | Not yet proven | Not yet proven |
| Exact byte integrity | Existing hash validation | SHA-256 oid plus validation | Explicit SHA-256 manifest and readback |
| Repo growth | Binary history grows | Small pointers for new assets | Small manifests |
| Broad gallery distribution | Full clone/archive costly | Download bandwidth metered | Provider-dependent; CDN possible |
| Lifecycle, backup, IAM | Git-centric | Service-centric | Dedicated object policies |
| Initial engineering | Existing | Low configuration, moderate integration | Moderate integration |
| Long-run cost | Repo health and CI burden | Storage and egress | Storage, operations, transfer and retention |

## Provider-neutral design and future acceptance

Keep GitHub as control plane: queue, briefs/prompts, immutable Scripture fingerprints, manifest, reviews, receipts and gallery code. Separate data plane for full-resolution originals. Storage adapter interface should provide put-if-absent, stat/verify, get, materialize and offline pack; store provider, key/path, immutable object identity/version, SHA-256, byte size, MIME type, width/height, attempt ID and publication receipt. Upload and verify exact bytes first, then publish the queue/manifest using expected-head CAS. Orphaned objects from interrupted transactions must be discoverable and reconciled, not automatically deleted or regenerated. Never replace accepted original bytes; derivative previews are separate. Preserve historic repo records, independent backup and tested restore. Use content-addressed immutable keys, idempotent transfer retries (not image-generation retries), per-object checks, append-only ledgers, least privilege, budgets, audit logs and measured usage. Offline per-book ZIP must contain all referenced assets and work without networking; verify archive SHA-256, asset hashes and offline rendering.

Phased later work:
1. Owner selects a candidate and explicit budget/credential approach. Run zero-generation upload/download capability test in a fresh background task with an existing pilot original.
2. Implement storage abstraction behind existing publication/queue checks. Keep ordinary Git backend for legacy data and incremental rollout.
3. Test exact byte verification, same-object deduplication, stale main, overlapping upload, failed/ambiguous transfer, missing object, recovery, permissions, quota stop and backup restore.
4. Update CI, worker/reviewer docs and selective downloads; accept a small bounded pilot before wider use.
5. Produce independently validated offline gallery packages. Measure storage growth, reads/egress, latency, requests and total costs; compare candidates before 300/day production.

## Official references (checked 2026-12-09; pricing and limits can change)

- GitHub repository limits: https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits
- Git LFS pointers and limits: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage
- LFS billing: https://docs.github.com/en/billing/concepts/product-billing/git-lfs
- LFS archive configuration: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-git-lfs-objects-in-archives-of-your-repository
- Amazon S3 pricing: https://aws.amazon.com/s3/pricing/
- S3 conditional writes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html
- S3 Object Lock: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html
- Cloudflare R2 pricing: https://developers.cloudflare.com/r2/pricing/
- Announced 2027 R2 change: https://developers.cloudflare.com/changelog/post/2026-12-08-r2-pricing-update/
- Backblaze B2 pricing: https://www.backblaze.com/cloud-storage/pricing

This record is a decision aid, not a completed implementation or a cost quote. No external storage service, new billing, or credentials have been enabled.

## Accepted decision update — December 16, 2026

Mark selected verified S3 cutover as the moment the hard no-new-asset-binaries-in-Git rule takes effect. All future asset binaries and rendered derivatives must live outside Git; Git is the metadata and code control plane only. Git LFS, per-book asset repos, temporary binary staging commits and committing artwork for an Actions uploader are not acceptable steady-state solutions. Existing approved Git production may continue in the transition until direct upload is verified; preserve earlier Git originals until recovery and cutover acceptance. See [asset layout](ASSET-LAYOUT.md#hard-post-cutover-storage-boundary-accepted-december-16-2026) for the enforcement and recovery boundary.
