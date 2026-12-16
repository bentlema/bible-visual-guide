# Asset routing audit — December 16, 2026 (Boise)

Mark noticed overview artwork in the migration output and asked that all assets be audited against the [approved 16-category layout](ASSET-LAYOUT.md). This is a **catalog and source-inventory audit**, not a live S3 reconciliation or visual review of every image. Do not pause or change the in-flight bulk upload, rewrite the pinned catalog, overwrite objects, retire Git originals, or interrupt portrait production.

## Pinned migration snapshot

- Git source: `351d64478f35c287cb4ab43b6a97183c6f032aef`.
- Initial complete catalog: [27fdc792](https://github.com/bentlema/bible-visual-guide/commit/27fdc792c13f4058f2afbb2caefae6d910b533a6).
- The catalog at the inspected current main `d634dd68b16a387fdf04dbd4b806354440126626` was identical to that pinned catalog.
- Mark's previously uploaded inventory and the pinned catalog were compared locally: 1,067 paths, 1,056 distinct keys and SHA-256 values, 2,468,958,822 unique bytes. No missing or extra source paths, digest disagreements, conflicting keys, multiple destination keys for the same digest, or incorrect alias references.

| Target prefix | Source paths | Distinct objects | Unique bytes |
| --- | ---: | ---: | ---: |
| people/ | 847 | 836 | 2,271,360,894 |
| books/ | 212 | 212 | 167,137,442 |
| reference-material/ | 8 | 8 | 30,460,486 |
| Other 13 approved prefixes | 0 | 0 | 0 |
| Total | 1,067 | 1,056 | 2,468,958,822 |

All source paths under assets/ were checked against their expected destination category and book/chapter/passage coordinates. All portrait originals and portrait comparison-key paths route under people/. Art-direction and recovery material accounts for 26 people paths and eight reference-material paths. This classification check uses provenance and filenames, not pixel inspection.

## Book-oriented artwork

| Asset type | Count | Example canonical route |
| --- | ---: | --- |
| Book cover or overview | 66 | `books/01-genesis/cover/v001/original.jpg` |
| Chapter overview | 129 | `books/01-genesis/chapter-001/overview/v001/original.jpg` |
| Verse-specific scene and viewing copies | 17 | `books/01-genesis/chapter-005/verses-001-005/scene-001/v001/original.png` |

No book, chapter or passage source file maps to people/ in the pinned catalog. The 11 files named production/portraits/keys/overview-{32,34,36,38,40,42,44,45,46,47,48}/key.jpg are **portrait comparison sheets**, not narrative book/chapter artwork. Each pinned members.json was read; its member count matches the filename and every member has a Genesis reference. Their people/comparison-keys/genesis/ routes are therefore supported even when a packet README calls the broader project Genesis and Exodus.

## Remaining verification after the migration

1. Obtain the final private inventory.json and verified.jsonl from the actual Mac bulk run; verify source and catalog commits and compare each receipt's key, source path(s), SHA-256, size and S3 version ID against the pinned catalog and inventory.
2. Enumerate current objects and version IDs in the private bucket read-only. Compare actual keys with expected canonical keys and receipts. Account separately for worker tests, later legitimate uploads and historical versions. An absent expected key, extra/unrecognized key, wrong prefix, digest discrepancy or unexpected version must be investigated, not ignored or automatically deleted.
3. Review thumbnails and provenance of assets with ambiguous purpose, including old reference material, multi-person keys, decorative illustrations and diagrams, against all sixteen approved categories. Add any images generated or imported after the pinned snapshot to a new inventory. A book-themed illustration does not belong in people/ merely because it depicts people; a labeled portrait reference does.
4. If an actual misplacement is found, record old key + version, exact source/digest, proposed canonical key, and reason. Verify complete bytes at the new key before updating references and receipts. Retain the old version and Git source until Mark explicitly approves retirement. No blind prefix-wide moves or deletion.
5. Re-run audit and restore checks before storage/gallery cutover. Keep this work independent from the currently authorized portrait production and hosted-worker transport test.

Current status: **catalog check passed; actual bucket/receipt reconciliation and visual classification audit pending.** Mark subsequently confirmed the suspect lines were likely portrait comparison sheets; no specific misplaced book object was identified. No S3 queries, writes, moves or deletions were made by this audit.

## Initial migration completion reported — December 16, 2026

Mark's Mac bulk run returned `PASS: 1056 versioned objects verified byte-for-byte for 1067 paths`, matching the pinned catalog exactly. This is owner-provided completion evidence; actual receipt-to-catalog reconciliation, current bucket listing/placement review, ambiguous asset visual audit and later-image reconciliation are still required. Retain the private final inventory.json and verified.jsonl, including exact version IDs. No cutover or asset retirement follows solely from this pass.
