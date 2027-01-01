# Visual Bible Guide

This repository is the durable home for the Visual Bible painting workflow. The owner's goal is consistent, Scripture-grounded artwork with automatic continuation and controlled usage.

## Storage boundary · December 21, 2026

All artwork, including temporary originals, keys, previews and exports, stays outside Git. Use private scratch and versioned S3. Never stage media, embed it, send it to a Git blob API, or use LFS. Follow [metadata admission](docs/OFF-GIT-MEDIA-GUARD.md) and [publication](docs/PRODUCTION-PUBLICATION-PROTOCOL.md) before any write. Old Git artwork instructions are retired. Recover exact versions with [private access](docs/S3-ACCESS.md). If a transfer is uncertain, preserve bytes privately and reconcile. No fallback or automatic retry.

## Current portrait route · December 22, 2026

Read the [engineering guide](docs/architecture/README.md), [current handoff](docs/CURRENT-HANDOFF.md) and [series procedure](docs/S3-SERIES.md). For released S3 portraits these supersede earlier serial, scene-worker and pilot instructions below. Sheth–Helek is approved and closed. Preserve independent owner review, existing holds, one Coordinator and the aggregate 24-call ceiling. Only the regional connectivity probe has the [bounded retry rule](docs/architecture/operations.md#run-budget-and-preflight).

## Permanent relationship reviews

Apply the [relationship editorial standard](docs/architecture/relationship-editorial-standard.md) to every book and every new or revised relationship, including cross-book identifications. Verify the pinned KJV PCE and check relevant parallel passages. For each uncertain link, record stable endpoints, relationship type, exact Scripture references, competing readings where applicable, confidence and rationale. Keep probable and unresolved links out of automatic ancestry and inferred kinship. Only probable parent links may appear in the explicitly enabled, marked generation preview. Preserve prior decisions and evidence when revising a judgment.

## Working rules

- Read `README.md`, `production/queue.json`, `docs/WORKER.md`, and the assigned scene brief before production. GitHub's current `main` is authoritative; preserve newer changes.
- Preserve accepted artwork and existing scene IDs. Never regenerate a missing historical painting merely to fill a recovery gap. Keep recovered candidates distinct from accepted artwork.
- Use the immutable KJV PCE source and its recorded checksum. Distinguish the passage's statements from artistic choices. Preserve the established watercolor and engraved-pen style using actual reference images as editorial evidence. In tool modes that disallow attachments, carry the reference findings into text only.
- Use the built-in image-generation tool. API generation requires the owner's explicit choice; never switch providers or billing paths silently.
- Publish the job reservation and generation-attempt record before calling the image tool. Use a non-force Git push or an expected-head update. A failed publication is a stop condition, not permission to generate.
- Honor the queue's allowlist, total call limit, per-run limit, and daily limit. Corrections count as image calls. Never retry an uncertain image-generation result automatically.
- Follow the [editable art-direction workflow](art-direction/README.md) during existing preparation, dispatch and review. Capture intended staging and pinned profiles before generation, preserve the exact dispatched prompt bytes, and describe the hash-verified original during visual review.
- Save each returned original immediately, record its hash and actual generation prompt, and publish before advancing. Missing or ambiguous outputs require reconciliation.
- Inspect actual image pixels before recording visual acceptance. Identify who performed a review and its scope honestly. Do not claim a new task or unattended execution from an active-session subagent alone.
- Report real usage when exposed; otherwise record it as unavailable. Do not invent credit or dollar measurements.
- Keep shared queue and gallery publication serialized. Do not force-push, reset published work, or modify the separate `bentlema/bible-study-guide` repository.
- Maintain checkpoints so a fresh worker can continue without the old conversation. Stop when the configured pilot or production limit is reached.

## Character likeness approval before finite 100-image production

Follow [the owner-approved character continuity gate](docs/CHARACTER-APPROVAL-GATE.md). Build a complete Bible-wide registry book by book, including individually identifiable one-time and genealogy-only mentions and unnamed individuals. Begin with Genesis; preserve stable cross-book identities, aliases, distinct namesakes and age stages. The owner communicates each individual appearance approval in **03 — Visual Bible — Art Direction**; publish exact versioned approval evidence in GitHub. Do not treat scene acceptance as a likeness approval. Do not arm or dispatch the 100-image test until all depicted identifiable people in the manifest have individually owner-approved versioned visual profiles, scene pins and resolved prompts, and the validated independent review/CI and release check pass. This is a later owner prerequisite overriding earlier start-now instructions. Preserve running Test 03 work, existing originals and prior review/ledger evidence; do not generate extra reference portraits without a bounded authorization or use the 100 narrative calls for them.

## Continue portraits while likeness reviews wait

Mark's December 13 direction is [continuous portrait production](docs/CONTINUOUS-PORTRAIT-PRODUCTION.md). The finite Genesis/Exodus first-candidate portrait queue continues while other portraits await owner review or a separately authorized correction. Saved originals free the production path; pending likeness decisions do not impose a global pause or a review-backlog cap. That serialized procedure was superseded for released S3 packets by ordered pairs. Record each exact original and receipt before moving to the next eligible identity. Only dependent artwork waits for that character's approved version; the existing finite-100 narrative release remains held. Do not turn completion of each bounded batch into another request for Mark's permission.

## Implementation

Use Python's standard library for queue/state management where practical. Test state transitions, duplicate prevention, publication requirements, integrity checks, and budget enforcement. Keep image generation separate from deterministic validation and gallery building.

## Historical scene parallel tests

For mode `parallel_test`, follow [docs/PARALLEL-PRODUCTION.md](docs/PARALLEL-PRODUCTION.md) instead of the historical pilot's serial assignment instructions. Use the documented new CLI commands; keep shared publication serialized. The queue starts disabled; only an explicit coordinator arming after CI and verified fresh-chat task setup can enable this two-call test. Do not hand-edit worker state or create recurring production.

For the finite twelve-scene successor, use docs/PARALLEL-TEST-03.md and the current numbered assignments. Test 03 preparation leaves production disabled. The earlier two-call description applies to Tests 01 and 02.

For the owner-approved two-scene text-only pilot within Test 03, use docs/TEST-03-TEXT-PILOT.md. The alternate briefs and prompt bytes are separately reviewed. Image references are editorial evidence only. Follow the pilot's one-scene role scope and reviewer activation instructions.

## Required current handoff

Read [docs/CURRENT-HANDOFF.md](docs/CURRENT-HANDOFF.md) at the beginning of every coordinator session or fresh conversation. Reconcile it with live main, the queue, CI, actual task/run results and newer decisions before resuming. The Coordinator (including a foreground agent acting in that role) owns the handoff: update it after every material milestone or authorization/scheduling change, including blocked/partial completion, and before handing off or ending a session. Follow its maintenance rule, preserving a verified timestamp, source checkpoint, evidence, live task status, outstanding decisions and next safe action. Do not infer success from a scheduled time. Publish with an expected-head non-force update. Workers keep publishing their ordinary receipts; do not create per-scene handoff gates or unnecessary recurring tasks. Preserve newer work and never reset to a historical checkpoint.

## Engineering standards

For software, tests, automation and their documentation, consult the owner's **Engineering Standards** (edition `1.0.0-draft.2`, file `docs/ENGINEERING-STANDARDS.md`) when available through authorized access. Keep the source private. Anyone without access can work from the guidance below.

- Start with the intended behavior and a focused test when practical. Preserve existing contracts while refactoring. Exercise a likely failure and report what was verified.
- Follow Robert C. Martin’s testing and dependency practices. Favor John Ousterhout’s approach when design advice conflicts. Hide complexity behind a clear interface and explain non-obvious constraints.
- Apply Mark Bentley’s principle independently. Favor KISS over DRY if eliminating repetition would make the code harder to follow, test or change.
- Use the same terms for each concept in identifiers, comments, tests, architecture diagrams, overviews and runbooks. Name different operations separately and update related references in the same change.
- Update affected documentation with the change. All project instructions, editorial decisions, approvals and operational limits remain in effect.

## Image generation engineering records

Review the [Guide image architecture](docs/architecture/image-gen.md), its Mermaid flows, the linked private Terraform SVGs and the related runbooks on every commit and PR. Update affected views with the implementation. For changes to the image pipeline or its Guide adapters, add a fresh line starting with `Diagram review — ` to the chapter. State what changed, why any unchanged views still apply and how this was verified. Unrelated changes need no content edits.

Keep the three native SVGs in the private Terraform project. When shared behavior changes, review the matching Terraform revision and update the chapter links together. Preserve the off-Git media boundary, historical receipts and production holds. Distinguish the proposed dashboard and automation from verified runtime behavior. The [architecture check](.github/workflows/image-gen-docs.yml) checks local stage order, Mermaid structure and private link names. Review the actual service arrows and permissions in Terraform separately.

## Pull request and roadmap stewardship

- Link every substantial PR to a GitHub issue stating its objective, scope and acceptance checks. Record future ideas and unfinished work in linked issues before retiring the proposal.
- Review open PRs at each weekly project review and before major integrations. Check dependencies, review findings, branch divergence, CI and deployed behavior. Split long-running work into independently reviewable changes. Keep main representative of accepted work and explicitly record deployment differences.
- Never close a PR solely because of age. Before closing superseded work, compare it with main, preserve unique sources at exact commits, link decisions and review findings, verify the records, then post a closing summary naming the replacement and remaining gaps. Retain historical branches during reconciliation. Never reintroduce historical media into Git.
- Keep the decision register, handoff and affected architecture views current. A merge or issue closure grants no deployment, publication, spending or artwork approval.

### Permanent narrative gate

Apply the [character approval gate](docs/CHARACTER-APPROVAL-GATE.md) and [preservation record](docs/architecture/phase-1.md). Keep the 100-scene release disabled pending complete cast coverage, stage-specific individual owner approvals, independent review, release checks and current authorization. Preserve recorded exceptions. Never interpret an old budget or closed campaign as a new grant.
