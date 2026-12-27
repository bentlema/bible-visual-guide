# Architecture decision register

[Engineering guide](README.md) · [Archived procedures](../archive/README.md)

These are the consequences of the current design as of December 22, 2026. The linked records provide the underlying evidence.

| Choice | Reason and alternative | Operational cost |
| --- | --- | --- |
| [Immutable Scripture and editable intent](../ART-DIRECTION-DECISION.md) | Preserve the text, intended appearance, dispatched prompt and actual visual observations separately. A flattened prompt loses why a feature changed. | Track affected scenes when a profile changes. |
| [Versioned private S3](../S3-TRANSITION.md) with metadata in Git | Git review works well for evidence. Binary history made checkouts expensive. Rewriting history would invalidate evidence links. | Filter clones and keep recovery tooling available. Old Git objects remain reachable. |
| [Guard before creation and in CI](../OFF-GIT-MEDIA-GUARD.md) | A push-time scan alone detects violations after object creation. | Check every proposed payload and introduced commit. |
| [Private issuer and separate verifier](security.md) | Direct worker credentials would expand the trust boundary. Issuer success cannot establish stored byte identity. | Correlate two repositories and independent Actions runs. |
| [Reusable reader](../S3-BATCH-READER.md) | The fixed eight-version pilot required IAM changes per roster. A workflow-bound role and narrower sessions support future releases. | The trusted workflow must validate every pin and prove denials. |
| [One Coordinator and ordered pairs](../S3-SERIES.md) | Independent writers can race budget and request history. Overlapping two calls reduces idle time. | Serialize tickets, preserve ambiguous attempts and stop at the pair boundary until both saves verify. |
| [Eight-member review and separate approval](../CHARACTER-APPROVAL-GATE.md) | A labeled comparison exposes visual collisions. Byte integrity cannot decide likeness. | Publish ten derivatives per sheet. Hold dependent scenes while unrelated authorized portrait work can proceed. |

## Prospective portrait direction · December 26, 2026

[Reviewed family links and regional evidence](../PORTRAIT-CONTINUITY.md) travel inside the hashed inputs for new releases. Existing artwork and active releases remain immutable. A private family view reuses verified bytes without another S3 read.

## Under study · December 26, 2026

[Overnight capacity](overnight-capacity.md) compares narrower CI, grouping requests and bounded concurrency. No implementation decision has been made. Preserve the current contracts while measuring unattended outcomes, supply and recovery.

## Maintaining the guide

For changes to paths, identities, release contracts, storage or scheduling, update the affected chapter, diagrams, command examples and linked runbook in the same change. Coordinate [publisher documentation](https://github.com/bentlema/bible-visual-guide-publisher/blob/main/docs/ARCHITECTURE.md) and [infrastructure records](https://github.com/bentlema/terraform/blob/main/docs/ARCHITECTURE.md) with their own implementation changes. Preserve prior decisions with dates and replacement links.

Use a focused engineering PR. Check links, execute read-only examples, run affected tests and the media guard, then inspect both PR and main checks. Document what was proposed, merged, deployed, exercised live and approved separately. Update the [handoff](../CURRENT-HANDOFF.md) with evidence and the next safe action. Keep volatile counts there and in receipts so architecture examples stay reproducible.
