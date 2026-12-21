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

The catalog is a routing decision, not evidence of upload or owner approval. For each Git image path, record the exact SHA-256 and destination key. The [snapshot](https://github.com/bentlema/bible-visual-guide/commit/351d64478f35c287cb4ab43b6a97183c6f032aef) covers 1,067 Git paths and 1,056 distinct SHA-256 hashes totaling 2,468,958,822 unique bytes. This is a tracked-image snapshot. It excludes historical-only files, off-repository assets and later work.

| Destination | Paths | Objects |
| --- | ---: | ---: |
| Individual portraits | 397 | 397 |
| Family lineups | 2 | 2 |
| Comparison keys | 448 | 437 |
| Book covers | 66 | 66 |
| Chapter overviews | 129 | 129 |
| Passage art and viewing copies | 17 | 17 |
| Reference material | 8 | 8 |
| Total | 1,067 | 1,056 |

- 374 original files matched portrait ledger paths and digests. Isaac matched the owner-supplied SHA-256. Map descriptive stages to stable editorial slugs such as adult, child, blessing and later-life. Preserve the source text and avoid assigning numerical ages without evidence. The 12 initial destinations remain unchanged.
- Preserve Matred and Simeon v001 and v002 separately, including the hold and superseded history. Preserve the Noah household first and richer-color sets separately. v001 denotes the first archived file for the specific route, not automatic likeness acceptance.
- Eleven byte-identical repeated comparison keys share their lexicographically first Git path's destination. The other paths carry alias_of. Keep the original packet memberships. A mixed Genesis and Exodus packet retains a combined book label.
- Keep the six [unidentified early portraits](../art-direction/reference-recovery/README.md) by original number under reference-material/early-family/unidentified. Do not use them as named likenesses. Preserve two illustrative references separately. Owner identification is needed only to promote the six to named portraits.
- Keep chapter overviews distinct from verse-specific scenes. Retain five candidate-source files and twelve passage originals. A viewing JPEG is a display copy even when its original is unavailable. Keep all review decisions and provenance in Git.
- The [migration tool](https://github.com/bentlema/terraform/commit/4872505d15bd2b9032139528215e2a5609195fb2) reads the catalog from fetched origin/main and uses inventory_commit with `--snapshot`. Verify the inventory and Isaac before the separate bulk operation. Conditional writes and exact S3 version downloads verify every unique object. Retain private verification logs and reconcile receipts before cutover. New images need separate reconciliation.

Git remains authoritative for profiles, prompts, Scripture references, approval history, manifests, queue and receipts. Keep Git originals until full inventory, recovery, gallery and scheduled worker checks pass. No Git deletion or workflow switch is authorized by this catalog.

## Post-migration layout audit

[December 16 routing audit](ASSET-LAYOUT-AUDIT.md): the pinned source-inventory/catalog check passed. Compare actual object keys and versions with receipts, then review ambiguous asset semantics and later additions before cutover. Keep the in-flight upload and original snapshot unchanged.

## Hard post-cutover storage boundary (accepted December 16, 2026)

Mark confirmed that artwork and rendered asset files must not be committed to Git after the verified S3 cutover, even temporarily as an upload staging mechanism. This includes full-resolution originals, preview/thumbnail files, composite and comparison sheets, and rendered book/chapter artwork, maps, charts and other media; no LFS workaround or temporary Git asset branch. Git remains the control plane for textual profiles, prompts, source code, specifications, catalog keys, manifests, checksums, approval ledgers and S3 versioned receipts. Use existing S3 layout and verified content-preserving transfer; no loss of exact generated bytes, approvals or provenance.

Mark explicitly chose the effective point: **at S3 cutover, after direct upload is verified**, so the already authorized Git-based production may continue temporarily with unchanged image allocation while the new storage route is proven. Do not publish further asset binaries to Git after cutover; enforce with CI/worker admission checks, not just prompts. If a post-cutover off-Git transfer fails, preserve exact original bytes and reconcile/retry transfer or hold the work; never regenerate to compensate or fall back to committing media. Preserve existing Git originals and history until migration, exact-byte restore, and offline gallery checks are complete; no history rewrite, deletion, new budget or worker privilege change authorized. GitHub Actions may trigger work or verify/publish metadata, and may transfer bytes obtained from a supported non-Git staging path, but committing new assets first is disqualified as a permanent architecture.


## Initial bulk migration checkpoint — December 16, 2026

Mark reported 1,056 versioned objects verified byte-for-byte for all 1,067 pinned source paths. Counts match the catalog, including 11 duplicate-path aliases. Full receipt reconciliation and actual placement audit are pending; existing originals remain in Git and the hard no-new-assets-in-Git rule has not yet taken effect. See [audit](ASSET-LAYOUT-AUDIT.md#initial-migration-completion-reported--december-16-2026).

## December 20, 2026 · Supplemental asset inventory classified (not yet uploaded)

Mark supplied the current tracked-image inventory at source commit `a94674349e2c637067586ab6f42165094659a415`: 1,229 paths, 1,218 unique objects, 3,035,479,881 unique bytes. All 1,067 earlier paths match their previous SHA-256, Git blob, size and destination. Added exactly 162 new unique entries (566,521,059 bytes): 71 originals (five Leviticus and 66 Numbers) and 91 derived key images across ten review packets (71 labeled keys, ten comparison JPEGs, ten previews). All 71 charge and receipt hashes and all 162 artwork digests match their exact packet manifest pins. Stage slugs are derived from the pinned editorial profiles: 40 adult, 27 mature-adult, two young-adult, one older-adult and one middle-aged-adult. Both replacement originals are the first recovered/published creative version, so v001; prior spent attempts did not produce recovered originals. No old key, creative version or approval changed. No new key or hash collisions. This is a classification result only; supplemental S3 version receipts remain pending. Original catalog blob 2171a79b8e7bd86bf0d2d907f2b2ec3751f9a3d8 remains accessible at the original source catalog commit `4a83ae896cc3722e310f4d7734a6549a0f9b91e9`. Use the separate incremental migrator to copy only this catalog's new keys; preserve original version manifest shards as the baseline.

