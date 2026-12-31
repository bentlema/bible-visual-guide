# Visual Bible Guide engineering guide

[Phase 1 baseline, preserved proposals and roadmap](phase-1.md)

**December 31, 2026.** The [character image inventory](../../art-direction/character-image-inventory/README.md) joins existing versions, historical prompts, observed details and proposed frontal views. See [how the offline index is built](image-gen.md#character-image-inventory) and the [review backlog](../REVIEW-BACKLOG.md) for pending decisions. No release is attached to the export.

**Production checkpoint · December 30, 2026.** The [handoff](../CURRENT-HANDOFF.md) confirms terminal retirement of the hourly Coordinator and exclusive ownership by image-gen at epoch 1. Kenaz v001 and the first 24 Judges portraits received owner approval. The next 41 resulted in 32 [delegated approvals](image-gen.md#delegated-likeness-review) and nine escalations. Six first portraits remain deferred. Use the [frontal reference standard](decisions.md#frontal-reference-portraits) for new drafts. Keep private comparisons for exceptions and retrospective browsing. The old roster, system map and recovery directions below describe the preserved legacy system. Keep the schedule paused.

The project turns the immutable KJV Pure Cambridge Edition into an illustrated reading collection. Portraits establish continuity for future scenes. A successful upload proves storage, an independent receipt proves which bytes were saved, and Mark Bentley determines who may approve a likeness.

**Start a shift** with the [current handoff](../CURRENT-HANDOFF.md), [active roster](../../production/portraits/active-s3.json) and [operations checklist](operations.md). Read live main in both repositories before acting. A newer receipt may have landed since the handoff. This guide describes the December 22, 2026 production design. It grants no calls.

[Portrait intake through Malachi](../S3-SERIES.md#old-testament-portrait-intake) defines which books the Coordinator inventories. The active S3 manifest separately identifies which exact people may be produced. The [review backlog](../REVIEW-BACKLOG.md) tracks owner decisions across releases.

## Isolated engineering work · December 29, 2026

The [image pipeline proposal and test evidence](image-gen.md) cover an SQS rehearsal with no live renderer, a [read-only portrait adapter](../../tools/image_gen/BIBLE.md), cost comparison and cutover gates. No production route changes.

## Legacy throughput changes · December 27, 2026

The former hourly Coordinator used one writer, the aggregate ceiling of 24 and separate eight-person owner reviews. The production contract is selected by exact release pins, even when new tools are present on main.

1. [Handoff-only pushes](../S3-SERIES.md#sheet) validate the isolated addition and retain the independent guard.
2. [Release preflight](../RELEASE-PREFLIGHT.md) reuses verified immutable history inside one run and refreshes live evidence.
3. [Grouped publication](../REVIEW-GROUPS.md) reduces ten private and ten guide request commits to three each. All ten PUTs and version checks remain distinct.
4. [Generation waves](../PORTRAIT-FOUR.md) reserve up to four identities with per-person preservation. Keep pairs when four do not fit.
5. [Review metadata CI](../REVIEW-METADATA-CI.md) replays exact plans, final receipts and eligible owner decisions without restoring historical media.

Existing Joshua releases retain their pinned pairs and single-asset route. Use fresh, reviewed dual-repository releases to activate groups and waves. Check the current handoff for live qualification. Do not count simulations toward production.

## System map

This map documents legacy publication. See the [current four-queue route](image-gen.md#release-and-monitor-kenaz) for new portraits.

```mermaid
flowchart TD
    A["Guide · Scripture, registry and release"] -->|pinned inputs| B["000003 · ChatGPT Coordinator"]
    B -->|metadata request| C["Private publisher · GitHub Actions"]
    C -->|short-lived signed access| B
    B -->|conditional PUT| D["Private versioned S3"]
    D -->|eight pinned originals| B
    B -->|version and request| E["Guide · verification Action"]
    E -->|independent version read| D
    E -->|sanitized evidence| B
    B -->|receipts| A
    D -->|private gallery| F["Owner"]
    F -->|version decisions| A
    G["Terraform · IAM and storage"] --> C
    G --> D
    G --> E
```

| Boundary | Responsibility | Start here |
| --- | --- | --- |
| [Public guide](../../README.md) | Editorial intent, release and attempt ledger, version evidence, validation and owner decisions | [Lifecycle and data contracts](lifecycle.md) |
| ChatGPT | One scheduled writer, native rendering, private byte handling and ordered publication | [Operations and recovery](operations.md) |
| [Private publisher](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/docs/ARCHITECTURE.md) | Rechecks source and request history, issues private bearer capabilities | [Security and workflow identities](security.md) |
| [Terraform](https://github.com/bentlema/terraform/blob/main/docs/ARCHITECTURE.md) and AWS | State, trust policies and versioned object storage | [Infrastructure inventory](infrastructure.md) |
| Owner workstation | Exact-version retrieval, local review and recovery | [Gallery access](../S3-ACCESS.md) and [packet review](../PRIVATE-PACKET-GALLERY.md) |

## Who holds the writer lock?

The image-gen writer owns new Guide portraits. The private publisher retains the terminal 000003 record. Do not use an old run, a release commit or a new scheduled occurrence to take ownership.

See [how the writer lock works](operations.md#coordinator-writer-lock) for the actors, state transitions and failure cases. The [recovery runbook](../COORDINATOR-RECOVERY.md) shows a completed run and the evidence required after an interruption.

## Take over without the original conversations

Begin with the [live handoff](../CURRENT-HANDOFF.md). The steps below support legacy evidence recovery only.

1. Obtain read access to the private publisher, its Actions evidence and the infrastructure repository through the owner. Public metadata alone supports a local audit. Operating the writer also requires access to the existing scheduled task, authenticated GitHub writes and private artifacts, native originals, private scratch and regional HTTPS. Keep administrator credentials on the trusted workstation.
2. Run the [read-only checks](operations.md#first-shift) and account for one member from charge through verifier to receipt. Locate the first incomplete transition in both repositories. If evidence conflicts, preserve it and reconcile before dispatch.
3. Follow the [series runbook](../S3-SERIES.md), [publication protocol](../PRODUCTION-PUBLICATION-PROTOCOL.md) and [reader procedure](../S3-BATCH-READER.md). Apply the latest recorded owner decisions and all holds. The [scene queue](../../production/queue.json) has separate limits and remains subject to the [likeness gate](../CHARACTER-APPROVAL-GATE.md).
4. For a design change, consult the [decision register](decisions.md), review affected code and update the handoff. [Archived procedures](../archive/README.md) explain old records and cannot authorize a replay.

An engineer can reconstruct the operating rules from Git. Git cannot restore an expired private capability, an unsaved original, account access or the scheduled task itself. Report those gaps explicitly.
