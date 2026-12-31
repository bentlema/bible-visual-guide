# Character image inventory

## Preferred portraits

The [selector](../../tools/image_gen/portrait_selection.py) attaches approved_revisions and preferred_portraits to reconciled characters in both inventory exports. The latter maps stage/slot to a logical asset ID. The browser displays the current choice first and uses it for status and view filters. The original state, portraits, historical counts and brief bindings remain the dated source. Use resolve(person, stage, slot, pin) for exact historical lookups. Omit pin to choose an approved default. A hold suppresses default selection. Always recheck current rights and holds before reuse.

The first three revisions are [Option B](https://github.com/bentlema/bible-visual-guide/issues/76#issuecomment-8267739529). REGISTER is the offline baseline. The S3 path discovers additional approved primary revisions automatically without edits to the register.

## S3 discovery

Use Python 3.12 with boto3 in the private operator environment. Set GUIDE_INVENTORY_AWS_ACCOUNT to the expected account ID before running either character_inventory.py or bible_prompts.py. An unset variable explicitly retains the offline behavior. When configured, a failed AWS check stops the export. Never fall back silently.

For repeated refresh of a trusted private JSON export, use one dedicated output directory per inventory. Run from a trusted checkout. Keep the source separate from the output.

```bash
export GUIDE_INVENTORY_AWS_ACCOUNT="$(cat "$TERRAFORM_CHECKOUT/aws/account-id")"
"$PY" -I -B tools/image_gen/inventory_refresh.py "$SOURCE_JSON" "$PRIVATE_DIR" --interval 900
```

Omit the interval for a single pass. This foreground process runs until stopped or a failure occurs. Open current/inventory.html again to see changes. The matching JSON and prior content-addressed snapshots stay in the private directory. On failure inspect evidence before restarting. Keep the last snapshot for comparison only. No scheduler, cloud write, automatic approval or worker change.

The trusted input is the operator-controlled approved prefix in the existing Oregon archive. Restrict write access to trusted approval producers. A declared owner name alone is not proof of identity. Read access needs bucket versioning status, version listing for that prefix, exact version reads and consistent ledger GetItem reads. Preserve private credentials, object keys and version IDs outside Git.

The reader requires an owner-approved manifest in the existing Option B schema. Stage-specific primary revisions begin with a recorded v001 job. Ordered chains must match predecessor key, version, bytes and digest. New PNGs without a completed manifest remain invisible. Verify the manifest body checksum and each pinned S3 image checksum via metadata. Check ledger holds, collisions and changed reads before accepting a batch. Duplicate versions, delete markers, unsupported manifests and missing evidence stop refresh. Scans are checked twice, without a transactional snapshot. Review rights and holds again before any downstream use.

## Bible-wide prompt pass

On December 31, 2026 the draft extended through Revelation. Use the [offline compiler](../../tools/image_gen/bible_prompts.py) to include [the later research](../character-registry/intake/README.md#portrait-drafts-through-revelation). The book list and its verse checks cover 66 books. Only the register through 1 Samuel has undergone the earlier book-by-book review. A citation is an anchor for research. It does not prove every identification, age, family relationship or costume.

| Contents | Count |
|---|---:|
| Earlier characters | 757 |
| Additional provisional named people | 2,285 |
| Earthly ministry of Jesus Christ, for Mark’s personal review only | 1 |
| Additional provisional unnamed individuals | 275 |
| Separate teaching and parable roles | 104 |
| Total characters and roles | 3,422 |
| Existing identity holds without a frontal proposal | 35 |
| Primary frontal briefs | 3,387 |
| Additional age briefs across 32 characters | 39 |
| Open questions kept outside the character count | 180 |

The 630 existing portrait versions keep their exact prompts and approval history. The 3,426 proposed prompts all request an eye-level, head-and-shoulders frontal view with direct gaze. No proposed prompt allocates a version. Use the earlier private inventory to include its observations. Omit the last option and its value to work from the checkout alone. Choose a new private output directory outside Git.

```bash
python3 -I -B tools/image_gen/bible_prompts.py "$OUT" --observations "$PREVIOUS_JSON"
```

Open the exported HTML offline. **Personal review · Jesus Christ** opens the original earthly-ministry portrait and two additional scene proposals. Expand **Proposed scene prompt** under the Transfiguration or the risen Jesus appearing to His disciples. The scenes use [style v2](../styles/visual-bible/v2.json) and keep their own lighting and viewpoint. They sit outside the portrait and age counts. Mark personally reviews all three. The `depiction_permitted` field describes editorial scope. A separate production release is still needed to run a job. Search for a name, alias, identifier or an indexed verse such as `Revelation 2:13`. Book filters include origin and selected evidence, so totals across books overlap. For example, find Moses with `Deuteronomy 1:1` under his Exodus key. Earlier register anchors include contextual uses such as a place or a tribe. Read the passage before treating a person as present. Choose **Multiple age briefs** to see linked studies. Follow a parent’s name to see the proposed reference. Use **Copy prompt** for a personal draft and retain the original for comparison. The JSON carries identical catalog data, prompt digests and source credit. Keep both files private.

The `draft_through` field describes proposal coverage. The `through_book`, `chapters_reviewed` and `next_chapter` fields retain the verified registry boundary. The historical snapshot may lag production. Check the live ledger before relying on a decision or a particular image version.

This is the shared index of character artwork for the Visual Bible Guide, study Bible, Bible reader and future reference works. Portraits are its first collection. Start with the [offline browser](../../tools/image_gen/character_inventory.py) for research. Check the live ledger for permission to use any image. The index contains no paintings, credentials or release authority.

## Coverage at the December 31, 2026 checkpoint

Scripture review covers Genesis through 1 Samuel, 267 of 929 Old Testament chapters. Continue at 2 Samuel 1. These counts describe the reviewed registry. They cannot establish the total number of people in Scripture. Returning people appear under their original book. For example, Deuteronomy adds occurrences but no new identity in this index.

| Original book | Registry entries | Stored versions | Primary frontal briefs |
| --- | ---: | ---: | ---: |
| Genesis | 367 | 345 | 335 |
| Exodus | 54 | 52 | 52 |
| Leviticus | 5 | 5 | 5 |
| Numbers | 123 | 122 | 122 |
| Deuteronomy | 0 | 0 | 0 |
| Joshua | 41 | 41 | 41 |
| Judges | 71 | 65 | 71 |
| Ruth | 16 | 0 | 16 |
| 1 Samuel | 80 | 0 | 80 |
| **Total** | **757** | **630** | **722** |

Of the 620 people with stored versions, 611 have an approved likeness and nine await owner review in the last operator report. There are nine historical versions and one held version in addition to those 620. For example, Matred v001 stays held while v002 remains approved. Preserve the 35 identity holds separately. Thirty-two unresolved questions across Joshua through 1 Samuel remain outside the person count. The nine escalations reflect the December 31, 01:52:36 UTC production snapshot. Check the [handoff](../../docs/CURRENT-HANDOFF.md) for later owner instructions.

The 722 primary proposals include 620 possible views of existing likenesses, six deferred Judges first portraits, 15 [Ruth studies](../character-registry/intake/ruth-portraits.json), David as a youth and 80 new individuals in [1 Samuel](../character-registry/intake/README.md#1-samuel). The 620 are a comparison set. Inspect the actual painting before commissioning anything. David keeps his Ruth identity. The narrative at 1 Samuel 17:42 supplies his first age. For Jesse, resolve the need for a suitable reference for Obed, whose first brief depicts an infant.

Five additional studies bring the total to 727 proposed prompts. Select **Multiple age briefs** for Samuel, Saul, Jesse and David. Select **1 Samuel · all** for the 80 new identities and 22 returning keys, including ancestral references. **1 Samuel · first** filters to the 80 new people. **Open family question** isolates affected drafts. These filters describe the offline snapshot.

## How to read a record

- A stable person ID joins appearances and aliases across books. Preserve namesakes as separate people. A person can have no images or any number of images.
- A portrait has a life stage and a named slot. The full identity is `<origin>/<person>/portraits/<stage>/<slot>/vNNN`. The historical slot `primary` makes no assertion about angle. An additional frontal, three-quarter or profile view gets its own slot. A later age starts its own sequence. Give distinct studies at the same angle separate slots when both are needed.
- A correction to the same study advances v001 to v002. Keep its predecessor, prompt bytes, description, image digest, review and holds intact. Use the exact asset ID, source ID and digest for a consuming work. Resolve the immutable S3 version privately before use. Preserve an existing edition's pins when a new revision arrives.
- `source_id` joins a historical version or a deployed job. `prompt`, `prompt_sha256`, `evidence` and `provenance` identify the available text. `description` and `view` describe the intended appearance and composition. `observation`, `angle`, `gaze` and `observation_source` describe the available visual evidence. Unknowns stay null. An older descriptive note alone cannot certify the actual angle or eye line.
- The prospective `frontal` brief has its own digest, Scripture reference, age, framing, camera, gaze and any supplied family links. Its `based_on` identifies the existing version where one exists. A proposed view has no version reservation. Require current approval and an exact reference before using any parent or existing face. Retain the original artistic weights regardless of the child's sex.
- The reader filters on the latest version in this snapshot. It shows older versions under the same person. Use **Escalated** for owner decisions, **Deferred** for dependent first portraits and **Unchecked paintings** for people missing structured visual evidence. Approval of likeness, frontal suitability, use as a reference and permission to publish are distinct questions.

The optional `later_frontal` list preserves each new brief, prompt digest, note and its preceding `after_stage`. A stage name alone cannot serve as an image pin. For new family links, `reference_stages` identifies the proposed life stage for each known parent. The `family_question` field flags an unresolved reference even when an editorial appearance exists. Returning people can have separate `samuel_occurrences` with their supporting words and anchors.

## Prompt audit

[Source resolution](../../tools/image_gen/portrait_evidence.py) matches 373 dispatch texts to receipts, 167 charged prompts to recorded versions, two owner-reported prompts and 22 earlier study versions with draft text only. The last 24 lack confirmed exact dispatch text. The post-cutover set adds 66 frozen requests for Kenaz and Judges. Preserve unsubmitted and superseded proposals separately. Group lineups and narrative scenes have different composition rules.

Of 564 historical version records, 439 request a three-quarter view, 33 a turn, five a near-frontal face, two a profile and three an explicit frontal face. Another 82 leave the angle unspecified. These are instructions. A face can be frontal while its eyes look away. Reconcile the 14 early family designs against the approved originals before using them, especially the apparent age of Adam.

[Pose corrections](../../tools/image_gen/legacy_pose.py) revise a copy, leaving scars, light direction, costume and individual features intact. The [current standard](../../docs/architecture/decisions.md#frontal-reference-portraits) puts the whole face square to the viewer at eye level. Keep an upright head, level chin, centered nose and both eyes looking at the viewer. Preserve the watercolor treatment, expression, family resemblance and natural asymmetry. Scene direction remains independent.

## Build privately

From a full Guide checkout, use Python 3.11 or later with the standard library. The output directory must be new and outside Git.

```bash
umask 077
private_dir="$(mktemp -d "$HOME/character-images.XXXXXXXX")"
python3 -I -B tools/image_gen/character_inventory.py "$private_dir/catalog"
open "$private_dir/catalog/Character-Image-Inventory.html"
```

Keep the JSON and HTML private. For a rebuild with the reviewed observation supplement, append `--observations /path/to/Character-Image-Inventory.json` to the Python command and use a fresh output path. The supplement's digest is pinned. Only those notes are read from the prior export. A checkout alone recovers 14 historical observations. The supplemented snapshot adds 25 inspected originals and nine reviewer summaries. The latter have no independently checked image digest here.

## Continuing production

This is a dated projection of the sealed history, frozen roster inputs and the December 31, 01:52:36 UTC operator report. The builder checks the source hashes and checkpoint totals. A different release needs a new reconciliation. Never use the projection to grant a decision or infer a current budget.

1. Reconcile escalations and deferred first portraits against [current evidence](../../docs/CURRENT-HANDOFF.md). Keep the retired Coordinator stopped.
2. Bind each later image to its private version, image digest and exact dispatched prompt. Have the reviewer describe the verified painting, including age, pose, head turn, chin, camera height, eye direction and confidence. Preserve uncertainty and keep a separate reference-suitability result. Audit the existing originals before planning missing views.
3. Feed independently eligible portraits from the registry under bounded release authority. Recheck references and holds at dispatch, then keep eligible work moving even if a dependent family is waiting. Preserve duplicate protection and stop on uncertain provider outcomes. Refresh the index from verified results.
4. Keep publication and scene use under their own review. Dashboard development can follow continuous intake.

## Manual passes and external references

Use the [private Portrait Studio and operator](https://github.com/bentlema/terraform/blob/2412c73c0b93eb520216eb6ccf7a14a34a8360ad/aws/render/README.md#manual-art-direction) for a revision discussion. A case groups related studies. Edit the intended age, painted likeness, framing, reference scope, continuity notes and KJV anchors. Download the JSON after each pass, then reopen it to continue later. The private archive ties the exact reference bytes and source versions to each pass. It leaves earlier decisions and the published inventory unchanged.

For example, an adult primary portrait can have several proposed changes to v002. Pass p003 still describes v002 until an image is assigned. A separate `full-body/adult/standing-front/v001` starts its own history. Use the exact preferred face as the continuity reference once approved. An additional straight-on view uses a separate slot when the original design remains valid. A requested redesign of that original uses its next revision.

The optional [dependency check](https://github.com/bentlema/terraform/blob/2412c73c0b93eb520216eb6ccf7a14a34a8360ad/aws/render/revision_plan.py) follows the verified archive. It reads the current decision and exact source evidence. A portrait requested in the same pass takes precedence over the previous face when planning a dependent study. Wait for explicit acceptance before use. Record any additional permission needed for external material. No image is sent.

**Samson.** Judges 13 records Manoah's questions and Samson's calling. Judges 14:6 attributes strength to the Spirit of the LORD. Judges 16:13 and 16:19 identify seven locks. The later scene at the pillars follows the loss of his sight in Judges 16:21. For a sighted reference study before capture, keep the head level and gaze direct. Age around thirty and a powerful build are the owner's art direction. Keep the existing family cues and the Guide's rich watercolor and fine pen treatment. Approve the revised Manoah before binding him as a reference for Samson, then use the approved revised Samson for the full-length study. Keep external art out of Git.
