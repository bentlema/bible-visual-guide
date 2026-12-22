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

## Reusable production reader · qualified December 22

The first S3 packet is verified and all eight likenesses are approved.
[Publisher #13](https://github.com/bentlema/bible-visual-guide-publisher/pull/13) and
[Terraform #11](https://github.com/bentlema/terraform/pull/11) cover the deployed reader. Publisher #14 corrected issuer validation. See [live qualification](../S3-BATCH-READER.md).

```mermaid
flowchart LR
  A[One Coordinator, up to 24 calls] --> B[Up to three sheets of eight]
  B --> C[Check roster, issuer history and receipts]
  C --> D[Two sessions per sheet, four exact pairs each]
  D --> E[One private five-minute bundle]
  E --> F[Private sheet assembly]
```

The role trusts only the private main reader workflow and owner identity.
IAM grants versioned portrait original reads across future packets. The workflow
selects exact versions through session policies. No per-sheet IAM changes or
approval variables. Keep the original producer limits in force until its next
release. Reader checks grant no generation or publication privileges.

## Released S3 production series · December 22

[Coordinator procedure](../S3-SERIES.md). A matching private reader manifest
binds every active guide roster to its immutable release and code digests.
One release supplies eight v001 portraits and ten ordered review files.

```mermaid
flowchart LR
  A[Reviewed registry and release] --> B[Four ordered pairs]
  B --> C[Single-use private tickets]
  C --> D[Exact version verification]
  D --> E[Eight pinned receipts]
  E --> F[Private read and sheet reconstruction]
  F --> G[Ten derived tickets and receipts]
```

The signer replays publisher history across scopes and checks guide ordering
per packet. Verification uses the existing workflow identity and the
book-specific route. The old pilot code and its release hashes remain intact.
