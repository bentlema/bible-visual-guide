# Character image inventory

This is the shared index of character artwork for the Visual Bible Guide, study Bible, Bible reader and future reference works. Portraits are its first collection. Start with the [offline browser](../../tools/image_gen/character_inventory.py) for research. Check the live ledger for permission to use any image. The index contains no paintings, credentials or release authority.

## Coverage at the December 31, 2026 checkpoint

Scripture review covers Genesis through Ruth, 236 of 929 Old Testament chapters. Continue at 1 Samuel 1. These counts describe the reviewed registry. They cannot establish the total number of people in Scripture. Returning people appear under their original book. For example, Deuteronomy adds occurrences but no new identity in this index.

| Original book | Registry entries | Stored versions | Frontal briefs |
| --- | ---: | ---: | ---: |
| Genesis | 367 | 345 | 335 |
| Exodus | 54 | 52 | 52 |
| Leviticus | 5 | 5 | 5 |
| Numbers | 123 | 122 | 122 |
| Deuteronomy | 0 | 0 | 0 |
| Joshua | 41 | 41 | 41 |
| Judges | 71 | 65 | 71 |
| Ruth | 16 | 0 | 15 |
| **Total** | **677** | **630** | **641** |

Of the 620 people with stored versions, 611 have an approved likeness and nine await owner review in the last operator report. There are nine historical versions and one held version in addition to those 620. For example, Matred v001 stays held while v002 remains approved. Preserve the 35 identity holds separately. Fourteen unresolved occurrences in the Joshua, Judges and Ruth continuation files remain outside the person count.

The 641 proposals include 620 possible views of existing likenesses, six deferred Judges first portraits and 15 new [Ruth studies](../character-registry/intake/ruth-portraits.json). The 620 are a comparison set. Inspect the actual painting before commissioning anything. David's entry in Ruth records ancestry only. Wait for the narrative in Samuel to choose his first age. For Jesse, resolve the need for a suitable reference for Obed, whose first brief depicts an infant.

## How to read a record

- A stable person ID joins appearances and aliases across books. Preserve namesakes as separate people. A person can have no images or any number of images.
- A portrait has a life stage and a named slot. The full identity is `<origin>/<person>/portraits/<stage>/<slot>/vNNN`. The historical slot `primary` makes no assertion about angle. An additional frontal, three-quarter or profile view gets its own slot. A later age starts its own sequence. Give distinct studies at the same angle separate slots when both are needed.
- A correction to the same study advances v001 to v002. Keep its predecessor, prompt bytes, description, image digest, review and holds intact. Use the exact asset ID, source ID and digest for a consuming work. Resolve the immutable S3 version privately before use. Preserve an existing edition's pins when a new revision arrives.
- `source_id` joins a historical version or a deployed job. `prompt`, `prompt_sha256`, `evidence` and `provenance` identify the available text. `description` and `view` describe the intended appearance and composition. `observation`, `angle`, `gaze` and `observation_source` describe the available visual evidence. Unknowns stay null. An older descriptive note alone cannot certify the actual angle or eye line.
- The prospective `frontal` brief has its own digest, Scripture reference, age, framing, camera, gaze and any supplied family links. Its `based_on` identifies the existing version where one exists. A proposed view has no version reservation. Require current approval and an exact reference before using any parent or existing face. Retain the original artistic weights regardless of the child's sex.
- The reader filters on the latest version in this snapshot. It shows older versions under the same person. Use **Escalated** for owner decisions, **Deferred** for dependent first portraits and **Unchecked paintings** for people missing structured visual evidence. Approval of likeness, frontal suitability, use as a reference and permission to publish are distinct questions.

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

Use the [private Portrait Studio and operator](https://github.com/bentlema/terraform/blob/524162a4a99db948456fa5459dda6f0eaa6e79c4/aws/render/README.md#manual-art-direction) for a revision discussion. A case groups related studies. Edit the intended age, painted likeness, framing, reference scope, continuity notes and KJV anchors. Download the JSON after each pass, then reopen it to continue later. The private archive ties the exact reference bytes and source versions to each pass. It leaves earlier decisions and the published inventory unchanged.

For example, an adult primary portrait can have several proposed changes to v002. Pass p003 still describes v002 until an image is assigned. A separate `full-body/adult/standing-front/v001` starts its own history. Use the exact preferred face as the continuity reference once approved. An additional straight-on view uses a separate slot when the original design remains valid. A requested redesign of that original uses its next revision.

**Samson.** Judges 13 records Manoah's questions and Samson's calling. Judges 14:6 attributes strength to the Spirit of the LORD. Judges 16:13 and 16:19 identify seven locks. The later scene at the pillars follows the loss of his sight in Judges 16:21. For a sighted reference study before capture, keep the head level and gaze direct. Age around thirty and a powerful build are the owner's art direction. Keep the existing family cues and the Guide's rich watercolor and fine pen treatment. Approve the revised Manoah before binding him as a reference for Samson, then use the approved revised Samson for the full-length study. Keep external art out of Git.
