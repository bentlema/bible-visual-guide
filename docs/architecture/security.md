# Trust boundaries and evidence

[Engineering guide](README.md) · [AWS inventory](infrastructure.md) · [Publication protocol](../PRODUCTION-PUBLICATION-PROTOCOL.md)

## Who can do what

| Principal | Entry point | Effective responsibility |
| --- | --- | --- |
| Coordinator | Authenticated GitHub and native image tools | Propose text, consume short-lived capabilities privately and preserve bytes. No long-lived AWS key in the task |
| `VisualBibleProductionTicketSigner` | Private [request](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/.github/workflows/asset-production-ticket-request.yml) → [issue](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/.github/workflows/asset-production-ticket-issue.yml) | Sign one conditional upload bound to the approved target and bytes |
| `VisualBibleProductionVerifier` | Public [request](../../.github/workflows/asset-production-receipt.yml) → [verify](../../.github/workflows/asset-production-verify.yml) | Independently read the specified version and check the unversioned denial |
| `VisualBibleBatchVersionReader` | Private [request](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/.github/workflows/asset-batch-request.yml) → [read](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/.github/workflows/asset-batch-read.yml) | Sign five-minute reads for verified originals in a released sheet |
| `VisualBibleShethHelekVersionReader` | Historical fixed reader | Eight pinned pilot versions only. Its completed release stays closed |
| Owner | Trusted local AWS profile | Private gallery, recovery and reviewed infrastructure administration |

GitHub Actions exchanges an OIDC identity for temporary AWS credentials. Review [production trust](https://github.com/bentlema/terraform/blob/21fb821b4023aebf533c56f0cc563d5bdbbfd6f1/aws/global/visual-bible-ticket-signer/production.tf) and [reader trust](https://github.com/bentlema/terraform/blob/21fb821b4023aebf533c56f0cc563d5bdbbfd6f1/aws/global/visual-bible-ticket-signer/batch-reader.tf) before changing paths or owners. The reader checks the GitHub provider, STS audience, repository and owner IDs, actor ID, main ref, subject and exact reusable workflow reference. A rename or different actor can break access. Investigate the mismatch before changing trust.

## Defenses along the path

1. **Before Git object creation** validate the exact proposed paths and contents with the [media guard](../OFF-GIT-MEDIA-GUARD.md). Never stage media, LFS pointers, archives, embedded bytes or artwork artifacts. A failed CI run cannot undo a leaked blob. Historical Git objects remain reachable.
2. **Before signing** enforce the [staging procedure](../PRODUCTION-PUBLICATION-PROTOCOL.md). Public main requires guard. The private publisher checks prior staging itself because its plan lacks equivalent enforced protection. Protect write access to publisher main and review workflow changes closely. The signer treats public release files as data and independently verifies ancestry, modes, digests, history and scope.
3. **During upload** authenticate the private ticket artifact against the exact run. The bearer URL expires after ten minutes. Use the reviewed consumer with the expected owner, checksum, headers and `If-None-Match: *`. One use is a workflow rule backed by conditional creation. A signed URL can remain usable until expiry. Never print it or follow redirects.
4. **On readback** verify exact VersionId, bytes, SHA-256, content type, image signature, encryption and denial of unversioned access. Check the actual workflow outcome before accepting a receipt. A successful PUT alone leaves work outstanding.
5. **For a sheet** the base role allows `s3:GetObjectVersion` on `people/individuals/*/*/v???/original.png` with transport, account, signature and version conditions. IAM wildcards alone cannot validate a roster. The trusted reader checks canonical paths and restricts two sessions to four key/version pairs each. Test intended reads and deny latest, wrong version, outside key and the opposite group. Verify the exact artifact, hashes and all eight originals under the [reader procedure](../S3-BATCH-READER.md). No listing, writes or deletion are needed.

## Handling evidence

Public evidence includes commit and run IDs, object identifiers, hashes, byte counts and sanitized verification results. Keep private request artifacts, signed links, raw responses, AWS state and originals out of Git, issues and chat logs. Delete consumed capability bundles promptly. Preserve unresolved originals privately. Escalate unexpected disclosure with times and affected IDs using the [incident procedure](operations.md#failure-triage).
