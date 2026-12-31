# Editable art direction

See [the accepted architecture decision](../docs/ART-DIRECTION-DECISION.md).

`characters/<id>/vN.json` stores reusable appearance and age profiles; `styles/<id>/vN.json` stores collection style; `subjects/<id>/vN.json` stores reusable objects and places; `scenes/<scene-id>/vN.json` stores editable intent with pinned profile references. `outputs/<scene-id>/<attempt-id>.json` is reserved for actual-pixel descriptions and output provenance. The canonical queue still controls production; these files do not enable calls.

All records have schema_version 1. Use stable character/scene IDs, integer versions and repository-relative references. A scene pins its character and style profile paths, names the depicted instant within its source passage, distinguishes biblical facts from artistic staging, and points to the exact approved brief/prompt and editorial review. Use null for unknown chronological age, apparent age, or observed output data, and explain uncertainty. Do not infer appearance from a prompt when recording an actual output. Each output description should include artifact path, SHA-256, bytes, attempt ID, exact prompt identity, inspection identity/date, observed description and discrepancies. Keep historical versions and images; changing a shared profile only proposes impacted scenes. Never silently regenerate or supersede an accepted artwork.

## Depictions of divine figures

Mark permits them. Use [visual-bible v2](styles/visual-bible/v2.json) for new illustrations. The exclusion in [v1](styles/visual-bible/v1.json) records the Noah pilot convention. Preserve historical pins. A particular passage can still call for a voice, a cloud or another sign without a visible figure. Keep Jesus Christ recognizable across studies, follow each passage’s account of His appearance, and retain Mark’s personal review. See the [recorded clarification](../docs/architecture/decisions.md#divine-figures-and-the-depiction-of-jesus).

## Capture during production

1. During normal brief preparation, write the intended scene and pin the character, life-stage, subject and style versions. Edit the structured staging fields for prompt changes. The intended description is a human-readable synopsis. The preview composes the structured fields so that a synopsis cannot silently reintroduce an overridden trait.
2. After dispatch, preserve the exact request text with its byte count and SHA-256 and link the attempt. A preview goes to stdout as a **proposed text-only draft**. It never dispatches or edits the approved prompt.
3. During existing visual review, open the saved original, verify its SHA-256 and record what is visible, including uncertain details and differences from intent. Link the actual decision and receipt. The two pilot outputs now have inspected records. Completed descriptions carry a record version. Preserve a completed version before publishing a correction (retain the prior revision in Git and increment the record version).

## Read-only commands

```sh
python3 scripts/art_direction.py preview genesis-007-v001-v005 --version 1
python3 scripts/art_direction.py impact --character noah
python3 scripts/art_direction.py impact --subject noahs-ark
python3 scripts/art_direction.py impact --style visual-bible
python3 scripts/art_direction.py validate
```

Preview defaults to the most recent scene version and resolves its exact profile paths. Within a character, stage-specific appearance replaces profile defaults, then scene `appearance_overrides` replaces matching fields. Scene chronology carries its stated uncertainty independently of the selected artistic life stage and apparent years. Scene layout and lighting specify how the collection style applies to this instant.

Impact lists the latest indexed scene specifications. Character queries also return inspected output records explicitly identifying the character, including observation-only backfills. An appearance revision begins with a new profile version and a proposed scene revision referencing it.

## Incremental historical coverage

Start with earlier accepted Noah paintings, then other generated originals, then work through the inherited collection in small groups. Genesis 6:9–12 is the first observation-only example. It has a saved attempt and prompt but no retroactive scene version. Verify original bytes, open the pixels and link surviving review evidence. Keep unknown legacy request text, IDs and ages explicitly unknown. Never assign a later profile to a historical request without evidence. Existing production can continue under its ordinary authorization while the backlog is indexed.
