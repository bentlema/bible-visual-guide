# Visual Bible Guide asset layout

**Accepted December 15, 2026.** Use stable, human-readable S3 keys for the private bucket `bible-visual-guide-assets-123082034440-us-west-2-an`. This replaces the earlier proposal to name production objects by hash. The [machine-readable catalog](asset-layout.json) defines the 16 allowed top-level prefixes and the initial source-to-key mappings. No empty objects are needed to represent folders.

| Prefix | Contents |
| --- | --- |
| `people/` | Individual portraits, families, groups and labeled comparison keys |
| `charts-and-diagrams/` | Explanatory figures, covenants, feasts and comparisons |
| `maps/` | Geography, territories and routes |
| `books/` | Narrative paintings, book covers and introductions |
| `places/` | Illustrated locations and landscapes |
| `genealogies/` | Family trees, priestly lines and royal descent |
| `timelines/` | Historical and prophetic chronology |
| `architecture/` | Buildings, structures and reconstructions |
| `artifacts/` | Objects, tools and furnishings |
| `nature/` | Plants, animals and natural features |
| `culture-and-daily-life/` | Occupations, clothing, agriculture and travel |
| `symbols-and-types/` | Symbolism and typology |
| `animations/` | Motion studies and animated explanations |
| `reference-material/` | Style guides, palettes, scale and historical references |
| `branding/` | Logos, banners and watermarks |
| `system/` | Operational indexes, inventories and isolated transfer tests |

## Stable names

Use lowercase ASCII slugs with hyphens. Choose one home per logical asset. Link to shared art from multiple books rather than copying it. Preserve the registry ID, including disambiguators. Use the exact reference-stage ID from the portrait manifest. If only descriptive prose is available, assign and review a stable slug before migration. A profile revision, generation attempt and approved artwork version are distinct identifiers.

- `people/individuals/<person-id>/<stage-id>/v001/original.png`
- `people/families/<family-id>/v001/original.png`
- `people/groups/<group-id>/v001/original.png`
- `people/comparison-keys/<book>/<packet-id>/v001/display.webp`
- `books/01-genesis/chapter-001/verses-001-005/scene-001/v001/original.png`
- `books/66-revelation/cover/v001/original.png`
- `books/02-exodus/introduction/<asset-id>/v001/original.svg`
- `maps/exodus-and-wilderness/<map-id>/v001/original.svg`

Use KJV canonical numbering 01–66. Pad chapter, verse, scene and creative version numbers to three digits. Keep the source format intact. As appropriate, store siblings named `display.webp`, `thumbnail.webp`, `print.pdf`, `animation.mp4` or `interactive.html`. A creative revision gets a new directory. S3 version IDs support recovery and must also be recorded.

## Migration and publication

The catalog is a routing decision, not evidence of upload or owner approval. For each Git image path, record the exact SHA-256 and destination key. Initial mappings cover first portraits with explicit stage IDs, including Isaac's owner-supplied original. Add remaining mappings after checking identity, stage, revision and source bytes. Unmapped images stay in inventory for review. Never invent a version from a filename or automatically promote a candidate. Keep earlier versions and owner decisions intact.

Use [the migration check](https://github.com/bentlema/terraform/pull/4) against a fetched origin/main. Only the explicit single-copy test can write Isaac. Use conditional creation, download the exact S3 version, verify bytes, then preserve bucket, key, version ID, source commit, digest, size, type, dimensions and applicable attempt ID in a Git receipt. Never overwrite a mismatched object. Retain SHA-256 for integrity and duplicate detection. Reconcile equal content before bulk transfer.

Git remains authoritative for profiles, prompts, Scripture references, approval history, manifests, queue and receipts. Keep Git originals until the full inventory, restore, gallery and actual scheduled-worker round trips pass. No migration, history rewrite or worker permission change follows from this decision alone.
