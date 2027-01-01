# Preview a frozen Visual Bible portrait or roster

For a searchable offline catalog, [build the character image inventory](../../art-direction/character-image-inventory/README.md#build-privately). It covers individual portraits through Ruth and retains the earlier version evidence. Its frontal briefs are editorial proposals.

The [adapter](bible_adapter.py) previews a released portrait or an entire eight-person roster as JSON on stdout. It reads a specific local Git commit, verifies the KJV PCE bytes and uses the guide's [packet validator](../../scripts/series_policy.py) for the ordered roster and release hashes. Run from a trusted guide checkout with the required Git objects available locally. For partial clones use [Git 2.45+](https://git-scm.com/docs/git/2.45.0) so the adapter can disable lazy fetching.

## Full roster at the production pause

Use one person ID or `--roster`. The following command reads an already completed release.

```bash
python3 -B tools/image_gen/bible_adapter.py \
  --commit 8c7dedcabb49df553b56542a2ec112ed81a05d3b \
  20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz --roster
```

`preview_roster(commit, scope)` validates each member from the same snapshot and returns a single object containing the guide commit, scope, release digest and eight ordered `requests`. It emits nothing to stdout on a validation failure, including a bad eighth member. The envelope and each request's metadata set `preview_only` to true and `render_authorized` to false. Keep exports private. They include subject records and exact prompts.

At the [pause](../../docs/CURRENT-HANDOFF.md), a separate offline comparison of both rosters against the pinned source tree matched 16 charged prompt hashes, 16 original receipts, 20 review assets and three family links. Both batches are spent. Approval and hold records must be reconciled separately from the preview. An active manifest alone cannot identify unstarted work.

## Single portrait

```bash
python3 -B tools/image_gen/bible_adapter.py \
  --commit 23dc900ac51eb0305d4508b43613596922c4b085 \
  20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz \
  achsah-daughter-of-caleb
```

Use `preview(commit, scope, person_id)` for one request in Python. The subject combines the stable person ID and life stage. The creative version stays separate. The prompt is the exact frozen text, including whitespace. Style describes that text. Never append another style instruction. The request preserves the profile, aliases, biblical anchors, regional context, artistic choices, relationship notes, shared traits and individual distinctions. The sheet metadata carries the ordered IDs, labels, one-based position, eight keys, comparison and preview names.

[Family evidence](../../docs/PORTRAIT-CONTINUITY.md) stays editorial. A relative with a visual pin must have an exact approved decision, receipt digest, object version and image digest. The adapter reads only metadata for these pins. With text-only cues the references list is empty. A shared brow or chin can still survive in the prompt. Never attach a relative's portrait to the native call.

## What the rehearsal established

At [23dc900a](https://github.com/bentlema/bible-visual-guide/commit/23dc900ac51eb0305d4508b43613596922c4b085), all 16 CLI previews matched the [existing producer](../../scripts/series_producer.py) byte for byte on prompt text. All eight available charge prompt hashes matched. Both packets retained their roster and ten derivative names. Three family links survived. Achsah's 955-byte prompt includes Caleb's gently angled brows. Bohan's note preserves uncertainty about his generation. The visual pin check was tested with synthetic metadata.

These are read-only previews, including for already charged portraits. The sandbox rejects this project. No preview reserves a call, infers a likeness decision or proves visual quality. Before enabling a real producer, reconcile both live manifests, holds, attempt history, budgets and [publication evidence](../../docs/S3-SERIES.md). Keep [owner decisions](../../docs/REVIEW-BACKLOG.md) separate from technical completion. Confirm labeled sheet and family comparisons against exact pixels before cutover.

## Paused portrait history

The [offline exporter](guide_history.py) reads the portrait records at [the production stop](https://github.com/bentlema/bible-visual-guide/commit/8c7dedcabb49df553b56542a2ec112ed81a05d3b) plus [one later owner decision](../../production/portraits/keys/20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz/owner-decisions.json). It pins all 945 baseline metadata files as a sorted path and SHA-256 index, then checks the new approval separately. Use a fresh checkout of this migration revision and a new private output path outside Git. It needs no network, image downloads, AWS credentials or model access.

```bash
umask 077
D="$(mktemp -d "$HOME/portrait-history.XXXXXXXX")"
python3 -I -B tools/image_gen/guide_history.py "$D/history.json"
```

Expected SHA-256 is `66b94687f8a92e97a9160b38ebd4dd093ab2320f2d25d8a4ccdcadc6c8b62cba`. The [handoff](../../docs/CURRENT-HANDOFF.md) gives the counts. The private [storage adapter](https://github.com/bentlema/terraform/pull/16) checks the same digest before writing anything.

- Person records preserve book occurrences, reference links, design versions where present, identity holds and the single current approved version. The six-book registry still includes people who have no original.
- A version points to an immutable original, its source and any decision evidence. Old Git paths resolve through the migration shards. Later receipts bind bucket, key, version ID, size and digest. No fresh S3 verification is implied.
- Keep historical comparison receipts as evidence. An old pending flag within a receipt records the state at creation. Use the exact version's later decision for likeness status. Group art never creates a person.
- Retain failed assignments, retired zero-call work, superseded charges and recovery evidence. Evi and Rekem retain separate replacement dispatches against existing charge slots. Counts of these records cannot establish billed calls.
- The export is metadata only and cannot be submitted as a roster. Never infer production eligibility from a missing portrait, an old approval, an unresolved call or a partially imported snapshot.

## First-portrait admission preview

Use [guide_admission.py](guide_admission.py) with the exact private export that the operator verified against the completed import. This command is offline. It checks the file digest against the reviewed snapshot, then produces an editorial report. It cannot check subsequent AWS changes.

```bash
python3 -I -B tools/image_gen/guide_admission.py "$D/history.json"
```

Each book occurrence points back to one canonical person. Validate all referenced versions and their original and decision pins before classifying that person. Historic profile labels, names and creation-time sheet statuses have no vote. Some early decisions have no separate individual receipt. The pinned decision still identifies the original.

| Outcome | Consequence for a first portrait |
| --- | --- |
| `identity_hold` | Preserve the hold and exclude the person. |
| `approved` | Keep the selected version. Never enqueue the identity again based on a stale profile label. |
| `reconcile` | Inspect remaining versions or recorded work before deciding what happened. Never replay automatically. |
| `candidate` | Review the profile, passage, setting and family links. No release is implied. |

The private report includes family cues only from approved relatives, with each role relative to the candidate. The profile and family suggestions describe artistic choices. No images are fetched. The report has no generation prompt or runnable manifest. The [handoff](../../docs/CURRENT-HANDOFF.md) records the observed totals and next editorial work. A changed export needs a fresh review before changing the pinned digest.

## Prepare the Kenaz draft

Use [guide_intake.py](guide_intake.py) at this revision with the original private export. The compiler checks the [Joshua inventory](../../art-direction/character-registry/intake/README.md), immutable Scripture, editorial roster and historical eligibility. Use a fresh output directory outside Git.

```bash
umask 077
python3 -I -B tools/image_gen/guide_intake.py "$D/history.json" "$D/kenaz-01"
```

Expect one request with SHA-256 `541b53f7f5e8ace86814c1f362bb79c9aae9595b1c4ef5523b1bfda6471c2504` for the entire `requests.json` file. The separate `inventory.json` records the continuation including age evidence, returning identities and open occurrences. Keep both local. The private operator freezes the renderer and generates the distinct manifest digest before any possible release. Its read-only plan checks the matching live ledger.

Kenaz has no verified pair of parents in this checkpoint. His son supplies one subtle shared trait. No source image is attached. For future siblings with two known parents, the compiler derives artistic emphasis from canonical identity and creative version independently of gender. The weights are prompt guidance, never a biological calculation or an image similarity guarantee. They remain stable across retries. This first release has no numerical parent weights.

The editor can review a single remainder without waiting for unrelated people. In the private system, an ordered manifest of recorded versions becomes a comparison sheet. Export it for owner review. Decisions refer to exact versions. Keep a held likeness out of reuse. A revision is feedback for a subsequent release, with separate approval and spend. An operator must verify the owner and the exact decision file before recording it. The browser cannot grant spending authority.

## Remaining Judges and Ruth inventory

Run offline with the sealed history export. Use a fresh output directory for the drafts.

```bash
python3 -I -B tools/image_gen/judges_remaining.py "$D/history.json" "$D/judges-remaining"
python3 -I -B tools/image_gen/ruth_intake.py "$D/history.json"
```

The [remaining rosters](../../art-direction/character-registry/intake/README.md#judges-family-references) compile to three ordered arrays in `waves.json`. These are templates. Empty reference arrays must be bound to the approved parent versions in metadata before release. The private operator verifies the draft digest, role order, prior approvals and holds. Review is delegated under [guide-likeness-v1](../../docs/architecture/image-gen.md#delegated-likeness-review) for these new portraits only. Ruth produces counts without requests.

## Frontal reference portraits

The [current art direction](../../docs/architecture/decisions.md#frontal-reference-portraits) applies to new Guide portraits. The request builder sets `metadata.portrait_view` to `front-direct-v1`. It replaces the old composition so a profile or a lowered gaze cannot compete with the frontal direction. Include identifying features in the subject brief. Mark limited reference portraits to a slight smirk, subtle grin, gentle smile or focused intensity. Use a closed mouth with relaxed lips and no teeth. Verify head alignment, direct eye contact and expression independently at full size. Revise open or hanging jaws, large smiles, anger, scowls and exaggerated expressions. Escalate uncertain readings. Apply to new work and corrections. Retain existing decisions and historical versions. Narrative scenes may show speech and emotion appropriate to the passage. Keep pose and gaze out of the other fields. Use `replay_frozen=True` only to reconstruct Kenaz and the original Judges rosters for verification.

To inspect the six deferred Judges drafts offline, choose an unused output directory under the private work area.

```bash
umask 077
python3 -I -B tools/image_gen/judges_remaining.py "$D/history.json" "$D/judges-frontal" --deferred
```

Expect `deferred.json` with SHA-256 `5bdd5e7de2219b5cc4a5fb5c320f3659bbb0bea4c5e1c7778428e7d758109fbb`. It contains two ordered groups of five and one. The second contains Jephthah’s daughter. Both groups are unbound. Use a fresh plan to verify the unsent identities, approvals, holds, parent versions and spending authority before any release. Do not substitute this file for the completed operator's `waves.json` or restart those waves.

## Working prompts after owner review

Run from the project root with a new output path outside Git in the private work directory.

```bash
python3 -I -B tools/image_gen/judges_working.py "$D/judges-working.json"
```

Expected SHA-256 `cbd7a9bc4d63217cb77f85099b3a847b4150e6e96fed42dce162c61511140960`. Check the original ID, disposition, parent holds and passage before using any prompt. Recheck the current inventory even when the known parent hold list is empty. The compiler refuses to overwrite a file.

The offline compiler prepares 41 front-facing working prompts from the sealed rosters. Explicit positive decisions protect the 11 approved originals. Preserve Samson v002 and the three matching preferred family selections. The other 29 are correction studies. The 24 without a known parent revision still need current evidence, identity and spending checks. Five have a direct parent hold.

| Parent to correct first | Dependent study |
|---|---|
| Joash | Gideon |
| Father of Abimelech’s mother | Abimelech’s mother |
| Dodo | Puah |
| Father of Samson’s Timnite wife | Samson’s Timnite wife |
| Micah of mount Ephraim | Micah’s son |

Verify the exact replacement before using a relative. Preserve historical prompts and votes. No new grant, queued work, billed call, asset version or distribution. The six deferred first portraits remain separate.

Dashboard checkpoint — The January 1 dashboard release preserves the owner session across same-tab reloads until the original expiration. It excludes the exact 30 held IDs from current selection while retaining eligible history. Both deployed packages matched the verified release digest in the deployment check. See [dashboard source](https://github.com/bentlema/terraform/pull/205). Terraform adoption remains open.

Diagram review — These offline working copies precede intake. They have no job, parent image binding or release authority. The existing queue and approval diagrams remain accurate.

## Through 1 Samuel

Use the [book validator](samuel_intake.py) and [character inventory](../../art-direction/character-image-inventory/README.md#build-privately) to inspect 1 Samuel with the frozen history. The source [review](../../art-direction/character-registry/intake/README.md#1-samuel) and archived Ruth record stay distinct. In the offline browser choose **1 Samuel · all** to include earlier identities and **Multiple age briefs** to compare editorial stages. The age notes and desired family links are proposals. Recheck image versions, holds and owner or delegated authority before any future use.
