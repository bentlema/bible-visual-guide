# First complete S3 portrait packet

> **Historical scope.** Limits and commands below describe an earlier phase. For current portraits follow the [S3 series](S3-SERIES.md) and [live handoff](CURRENT-HANDOFF.md). See the [archive index](archive/README.md) for replacements.

The carry is the [approved Sheth adult v001](../production/portraits/keys/20261221-numbers-sheth-helek/owner-decisions.json). The single-call qualification stays closed. Code installation by itself grants zero calls. Consult [the handoff](CURRENT-HANDOFF.md) before any production work.

## Approved continuation · December 21

Mark released the seven remaining originals and the ten review files. Keep the ceiling at 24 native calls per run. Zimri is now verified. Six identities remain. Automatic replacement attempts remain prohibited. See the [exact release](../production/portraits/20261221-numbers-sheth-helek/batch-release.json). The production test limit is superseded for this continuation. Keep all original evidence and review the first sheet before scaling.

The owner selected a separate AWS read-access proposal for review. Do not apply it without owner approval. The owner-local instructions below describe an alternative only. The scheduled Coordinator must stop after all eight originals are saved until the private read path is reviewed, applied and checked. Use the same Pillow build for production and verification. For the owner-local reader, run `python3 -B scripts/verify_s3_sheet.py --commit FULL_RECEIPT_SHA --members PRIVATE_MEMBER_DIRECTORY --gallery PRIVATE_GALLERY_DIRECTORY` after recovery. Reconstruct every labeled PNG, compare the ordered JPEG and preview with exact expected bytes and check the ten version-backed hashes. This deterministic check supplements visual review.

## Finite release

The guide and private issuer each check their trusted copy of `scripts/production_batch.py`. Its expected digest must match the exact approved `production/portraits/20261221-numbers-sheth-helek/batch-release.json` on guide main. An absent record, placeholder digest, changed reviewed input or lost carry stops the continuation. Keep the original qualification, credentials, route definitions and charge history intact. Require a separate owner decision for any additional packet or retry.

| Slot | Creative | Purpose |
| --- | --- | --- |
| 0 | Sheth, adult | Existing S3 receipt and owner approval, no new call |
| 1–4 | Zimri, Salu, Cozbi, Zur | Adult v001, at most one native call each |
| 5–7 | Gilead, Jeezer, Helek | Mature adult v001, at most one native call each |
| 8–15 | Eight individual labeled keys | Same member order, one PNG each |
| 16–17 | Comparison and preview | One JPEG and one PNG |

## Publication

1. Confirm both live main revisions, checks, signed-off release, current holds, budget, other workers and all staging and publication records. Clone the complete guide text with history. Keep exact original bytes outside any repository. Use the approved ChatGPT native route only after real capability checks. Never rerender Sheth or dispatch through the legacy producer.
2. Run `python3 -B scripts/s3_numbers_packet.py --scope 20261221-numbers-sheth-helek status`. Reconcile each prior entry against the real first-attempt issuer and verifier jobs. Use the paired procedure below for slots 2 through 7. Use [the producer procedure](S3-NUMBERS-PRODUCER.md) and [exact staging protocol](PRODUCTION-PUBLICATION-PROTOCOL.md) on each metadata addition. The private branch must be named `media-stage/production-<request_id>`. The reviewed charge must be on main before the one native call. Never infer successful verification from a local JSON file or a scheduled time.
3. Require all eight receipts and enforce one original per identity. A charge without a receipt blocks the next pair. Any missing bytes, ambiguous issuance or uncertain upload requires private preservation and reconciliation. Deleting a record never restores permission.
4. For owner-local assembly, from a clean, trusted guide checkout at the reviewed main SHA, with Git history, Python, Pillow per `requirements-portraits.txt` and the existing owner AWS profile, run `python3 -B scripts/assemble_s3_packet.py --profile admin --commit FULL_REVIEWED_SHA`. This is a read-only S3 operation. It checks each pinned receipt before download, retrieves eight exact versions into private scratch and builds ten outputs there. The only checkout addition is the metadata plan. Inspect names, references, order, full images and layout. Keep that scratch directory until verification completes.
5. Stage and promote the single `asset-plan.json`. Use `scripts/s3_numbers_keys.py` with the same scope and its `prepare-request` command in slot order for the exact ten files. Follow the same single-use staging, private ticket, conditional PUT and independent version verification for every object. Use the exact name without the file extension as asset ID. Store the ten sanitized verifier pairs outside Git. Finalize and promote only the packet receipt. Never publish an image, signed URL or private log in Git.
6. Use `scripts/private_packet_gallery.py --profile admin --commit FULL_RECEIPT_SHA --receipt production/portraits/keys/20261221-numbers-sheth-helek/receipt.json` in a trusted refreshed checkout. Verify the ten downloads and open the resulting private page, comparison and keys. Independently inspect the actual sheet, preserve Sheth's decision and seek owner likeness review only for the seven new candidates. Stop before the next packet.

## Evidence and limitations

A local rehearsal used a disposable Git history, synthetic portrait data, a stand-in for the private Sheth image and simulated verification responses. It exercised seven producer saves, publisher guide checks for all seventeen new slots, key generation, comparison finalization and gallery mapping. The issuer tests exercise ordered private request histories with no AWS calls. Production evidence requires actual first-attempt workflow results, versions, byte counts, SHA-256, content types, AES256 and denied unversioned HEAD. The owner recovery path uses the existing private profile. No new IAM role, worker read privilege, public S3 access or separate API billing is introduced.


## Paired production · December 21

This procedure supersedes serial charge instructions only for the remaining six released identities.
One Coordinator writes all Git metadata. Keep the aggregate 24-call ceiling and the one-call
limit per identity. Reconcile both main heads, earlier guard and verification runs, active work,
private scratch and current admission first. Require clean green main and the matching publisher
pair implementation. Keep the immutable batch release and pinned producer unchanged.

| First | Second |
| --- | --- |
| salu-father-of-zimri | cozbi-daughter-of-zur |
| zur-father-of-cozbi | gilead-son-of-machir |
| jeezer | helek |

1. Use one full-history, blob-filtered checkout per run. Fetch changes into it after each
   advancement. Run `python3 -B scripts/s3_pair.py admit FIRST SECOND` on clean main.
   Use elapsed time since actual start. Plan to finish within 25 minutes. Allow realistic
   time for the entire pair before charging. Never require 25 unused minutes before a nominal
   scheduled timestamp. Preserve work immediately if the estimate is exceeded.
2. Run `python3 -B scripts/s3_pair.py charge FIRST SECOND` once. Stage the two returned
   charge files together through the guard in one isolated commit. Wait for exact green
   main validation before either native call. The shared commit identifies both charges.
3. Submit two distinct approved native prompts once each, concurrently if supported.
   Never combine portraits into one image. Preserve each exact PNG immediately in separate
   private paths. If calls must serialize, overlap publication with generation where possible.
   Measure starts and finishes separately. No unsupervised workers or paid APIs.
4. Prepare each request with the pinned producer, its own path and the shared commit.
   Stage one ticket at a time in roster order. Wait for the first signer to succeed before
   advancing publisher main again. Upload each promptly and once. The second ticket may
   proceed while the first independent readback runs. Keep each guide verification request
   separate. Finalize receipts in roster order even when readbacks finish in reverse.
5. For guide pair charges, individual verification requests and individual receipts only,
   start the commit subject with `S3 pair - `. Validate the exact parent and complete
   diff, source history, release and evidence. Keep media checks on both branches.
   Verify actual issuer and verifier runs independently. A green metadata check alone
   cannot establish a successful readback. Require two verified receipts before advancing.
   Use ordinary full checks on implementation, handoff and packet completion. Stop on
   uncertainty, preserving returned bytes privately and reconciling each sibling without retries.

No reader deployment or new sheet authority follows from this change.
