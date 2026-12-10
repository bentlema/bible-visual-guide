# Editable art direction

See [the accepted architecture decision](../docs/ART-DIRECTION-DECISION.md).

`characters/<id>/vN.json` stores reusable appearance and age profiles; `styles/<id>/vN.json` stores collection style; `subjects/<id>/vN.json` stores reusable objects and places; `scenes/<scene-id>/vN.json` stores editable intent with pinned profile references. `outputs/<scene-id>/<attempt-id>.json` is reserved for actual-pixel descriptions and output provenance. The canonical queue still controls production; these files do not enable calls.

All records have schema_version 1. Use stable character/scene IDs, integer versions and repository-relative references. A scene pins its character and style profile paths, names the depicted instant within its source passage, distinguishes biblical facts from artistic staging, and points to the exact approved brief/prompt and editorial review. Use null for unknown chronological age, apparent age, or observed output data, and explain uncertainty. Do not infer appearance from a prompt when recording an actual output. Each output description should include artifact path, SHA-256, bytes, attempt ID, exact prompt identity, inspection identity/date, observed description and discrepancies. Keep historical versions and images; changing a shared profile only proposes impacted scenes. Never silently regenerate or supersede an accepted artwork.

Initial records describe the approved text-only pilot, not a new visual acceptance. The pending visual reviewer should inspect and record the generated originals separately. Coverage is partial: the two pilot scenes are seeded; inherited paintings and additional scenes still need indexing. This is intentionally nonblocking for the existing production workflow.

## Read-only queries

```sh
python3 scripts/art_direction.py impact --character noah
python3 scripts/art_direction.py impact --subject noahs-ark
python3 scripts/art_direction.py impact --style visual-bible
python3 scripts/art_direction.py validate
```

The index is derived from the latest version of each indexed scene. Its results are not complete for unindexed artwork. Validation checks the pinned profile IDs, exact brief, prompt, attestation, reference and original hashes, and output inspection state. It never schedules or generates images. A future prompt compiler may emit preview drafts but may not replace historical request bytes.
