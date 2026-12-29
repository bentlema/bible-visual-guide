# S3 production series · Coordinator runbook

Mark authorized continued portrait production on December 22, 2026. Keep 000003
as the sole writer. Retain the aggregate 24-portrait ceiling per run, daily and
provider limits, eight-person sheets, one charge per unused identity, owner
likeness review and existing holds. No automatic reissue, redraw or repeated PUT.
This supersedes pilot-only commands for new released scopes. Never replay a pilot.

Read the [exclusive writer and checkpoint procedure](S3-RESUME.md) before production. It supersedes the fixed sheet time limit.

## Old Testament portrait intake

The December 26 owner direction covers the [39 KJV books, Genesis through Malachi](../art-direction/character-registry/portrait-targets.json) in order. This is the editorial worklist. Only the matching reviewed manifests below authorize production. Keep the existing Coordinator, lock, run limits and [independent review queue](REVIEW-BACKLOG.md).

1. Run `python3 -B scripts/portrait_targets.py` from the guide root when planning future rosters. It checks the pinned PCE, counts chapters with registry notes and shows possible first profiles in first-mention order. The next chapter is independent of portrait progress. Empty candidate lists can also mean no registry yet. Recheck identity claims, namesakes, holds, current authorizations, charges, saves, outstanding requests, parent evidence and both repositories before using a name.
2. As the supply of reviewed groups runs low, continue chapter intake at the reported boundary under the same writer lock. Give existing transactions and active work priority. Use a safe text-only interval with the normal closeout reserve. Read the actual chapters and write the [registry](../art-direction/character-registry/README.md) and [continuity notes](PORTRAIT-CONTINUITY.md). Record partial progress on main with the usual guard and full checks. Never edit a registry pinned to unfinished work. Reconcile the new head before continuing.
3. Use exactly eight eligible individuals from one book per sheet. Preserve first mention order, including text order within one verse. Keep shorter remainders visible for follow-up, continue intake into later books and release other complete groups when eligible. Never pad with repeats, infer a person from an undifferentiated group, mix registries on a sheet or wait to fill three sheets. Keep individual holds separate. Review and freeze up to three groups together only after the active release is finished.
4. Stop new intake after Malachi 4. Report remaining names, unresolved identity or depiction questions, and any groups short of eight. Finish eligible work and preserve the review backlog. Do not advance to Matthew or unlock narrative production.

## Release and admission

For a roster change follow [the two-repository staging order](COORDINATOR-RECOVERY.md#interrupted-roster-rotation). Finish all prior packets, stage and check both exact candidates under the same transaction, advance the guide first, wait for green main, then advance the private reader. Any split blocks production until reconciled.

Require green main checks and byte-identical guide production/portraits/active-s3.json
and private releases/batch-reader.json. Require the active handoff and release.
Follow the [production and review queues](REVIEW-BACKLOG.md). Work in manifest order within each queue. Skip completed scopes. A release can contain up to three
ordered sheets. Check exact original and derived receipts, active branches, charges
and issued requests before every transition. Do not start through an unresolved
charge. Preserve the existing original-byte, staging, time and transport checks.

On paired rosters use [series_entry.py](../scripts/series_entry.py) for both original and sheet commands. It preserves all frozen inputs and replays the complete Git history with both sides of each merge. The integration merge `7134829` inherited Piram and Japhia’s existing records unchanged from `177a147`. It authorizes no additional charge. Require exact inheritance of the entire monitored path set from one parent, check the underlying events and stop on any ambiguous or altered history. See [operations](architecture/operations.md#inherited-production-records).

Use the [release preflight](RELEASE-PREFLIGHT.md) across all active rosters. Use one clean full-history blob-filtered guide checkout and refresh it incrementally.
Use [four-portrait admission and preservation](PORTRAIT-FOUR.md) only when all three new tools are pinned. Use the [native capacity checks](PORTRAIT-FOUR.md#evidence-for-native-calls) for admission and charge and the pinned driver for status, per-person save, validation and build for either width, then the grouped sheet route. For unmarked releases continue the existing pair route. The commands below use python3 -B. SCOPE is the active packet ID.

- scripts/series_entry.py SCOPE status
- scripts/series_entry.py SCOPE admit FIRST SECOND
- scripts/series_entry.py SCOPE charge FIRST SECOND

Admit the next two IDs at offsets 0, 2, 4 or 6. Use one isolated two-charge
commit. Require a successful guard and S3 validation before generation. Use
the exact prompts in those charges. Keep original bytes private. Every guide
pair charge, original verification request and original receipt commit subject
must start with "S3 pair - " for the fast metadata validator. Never use that
prefix for a sheet plan, a derived verification request or a sheet receipt.

## Save and verify

Use scripts/series_entry.py SCOPE prepare-request PERSON PNG CHARGE_SHA OUTPUT.
Perform the existing staged publication in docs/PRODUCTION-PUBLICATION-PROTOCOL.md
with the main publisher scripts including series_policy.py and series_protocol.py.
Use media-stage/production-UUID, one private request, its exact guarded issuer
run, authenticated ZIP and one conditional PUT. Serialize the two issuances in
roster order. Publish one verification request per version. Check the live first
attempt, owner, main SHA, workflow conclusion and safe result. Publish receipts
in roster order with scripts/series_entry.py SCOPE finalize PERSON VERIFICATION_REQUEST
EVIDENCE. Verify both on main before proceeding. Check elapsed budget after each pair.

## Sheet

For releases with both group markers follow [group publication](REVIEW-GROUPS.md) for all derived requests and the final receipt. For earlier unmarked releases continue below.

Use the subject `Verify <packet> review asset <asset-id>` for each derived verification request on main. The subject selects a filtered checkout with full ancestry. The validator requires a single new regular request, a matching event and pinned plan, the active approved packet and no final receipt. A mismatched hint fails CI. The media guard, private issuance, one conditional PUT, independent version readback and final receipt checks remain mandatory. Wait for green main checks before advancing. If validation fails, reconcile without replay.

At material closeout use `S3 handoff - <summary>` for one new section prepended after the title in docs/CURRENT-HANDOFF.md. Preserve all prior bytes, include a body, and end the section with a blank line. The push must have a single parent and no other changes. Depth-two validation checks the whole diff, proposal, permanent marker and review backlog. Wrong hints fail closed. Require both green validation and the independent guard on that exact SHA.

For eligible new plans, final receipts and explicit eight-person approvals on an active roster, follow [targeted review checks](REVIEW-METADATA-CI.md). Other decisions, other docs, code, PRs and manual validation retain the historical restoration suite. Run the full Validate Visual Bible workflow manually for a historical audit. Preserve Git ancestry and all earlier evidence links.

After eight verified originals use docs/S3-BATCH-READER.md. Validate the private
artifact with scripts/consume_series_read.py REQUEST ZIP RUN_ID ZIP_SHA256
BUNDLE_SHA256 PRIVATE_MEMBERS from publisher main. Use an absent private output
directory. Use only digest values from the exact run, without the sha256 prefix.
Use scripts/series_entry.py --scope SCOPE build GUIDE_SHA PRIVATE_MEMBERS PRIVATE_OUTPUT
in the refreshed guide checkout. This reconstructs and verifies all pixels and
labels before emitting the plan. Publish the isolated asset-plan.json, then
use scripts/series_entry.py --scope SCOPE prepare-request ASSET_ID PRIVATE_OUTPUT
PLAN_SHA REQUEST_PATH in plan order for eight keys, comparison and preview.
Use the same one-time publication path and independent verification. Record each
private ASSET_ID.json with evidence and verification_request. Use scripts/series_entry.py
--scope SCOPE finalize EVIDENCE_DIRECTORY and publish the single packet receipt.
Report the private preview and comparison for owner review. No likeness is auto-approved.

## Further releases

Use YYYYMMDD-book-slug with a single alphanumeric book token. Check the registry,
passages, same-person notes, ledger, exclusions, holds and past attempts. Prepare
the authorization and input records using Asriel–Tahan as the format. Review
distinctive face direction and exact labels. For every new roster follow [family and regional review](PORTRAIT-CONTINUITY.md) before freezing prompts. Use scripts/portrait_continuity.py freeze REVIEWER
SCOPE [SCOPE ...] with the actual reviewer identity after review. It creates review,
storage and release records plus a manifest on stdout. Preserve prior release files.
Use metadata admission and expected-head staging to install the same manifest
in both repositories only after verifying the pinned inputs and prior completion.
If a release, approved profile input or supported eight-person group is missing,
report the gap. Never invent a person or pad a sheet. No new IAM role is needed.
