# Visual Bible Guide publication architecture

[Live handoff](../CURRENT-HANDOFF.md) · [S3 access](../S3-ACCESS.md) · [Publication protocol](../PRODUCTION-PUBLICATION-PROTOCOL.md) · [First complete packet](../S3-FIRST-BATCH.md)

The guide stores reviewed text and immutable receipts. The private publisher checks guide metadata as data and verifies the prior guard run on the identical request commit. Only its main workflow issues a short-lived, checksum-bound, conditional upload ticket. The producer sends the original bytes directly from private scratch to versioned S3. The independent verifier reads one exact version. Only sanitized verification metadata returns to Git.

```mermaid
flowchart TD
    A[Approved scope and roster] --> B[Check prior saves and publish charge]
    B --> C[Native original in private scratch]
    C --> D[Private signed conditional PUT]
    D --> E[Versioned S3]
    E --> F[Independent exact-version verification]
    F --> G[Guide receipt]
    G --> H[Eight verified originals]
    H --> I[Private comparison build and metadata plan]
    I --> J[Ten one-use publication slots]
    J --> D
    G --> K[Private gallery and owner review]
```

The eight-original gate applies to the member receipts. The private gallery requires a separate completed packet receipt for ten derived objects. Derived work uses no image-generation calls. The private issuer checks the whole ordered request history before signing and again during issuance. The carry occupies the original spent slot. Only one active Coordinator may advance the sequence. Failure preserves the exact bytes and stops the packet.

The public [media guard](../OFF-GIT-MEDIA-GUARD.md) and the private publisher staging requirement remain in effect. The owner-local gallery uses exact-version retrieval. No cross-account changes, permanent credentials, new AWS permissions or binary Git storage are part of this batch. Preserve both repositories' release checks, tested policies, affected diagrams and operational records together. Separate proposals, deployed code, live checks and owner acceptance in each handoff.

## First packet checkpoint

The separate [owner release](../../production/portraits/20261221-numbers-sheth-helek/batch-release.json) opens seven new original slots. The previous single trial has ended. The 24-call ceiling remains. A separate read-only role restricted to specific private versions is proposed for assembly, pending review. The verifier can reconstruct the labeled keys, sheet and preview against pinned source images. No new IAM capability is assumed here.
