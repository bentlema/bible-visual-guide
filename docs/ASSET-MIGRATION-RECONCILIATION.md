# Initial migration receipt reconciliation — December 20, 2026

**PASS: report metadata reconciliation.** Mark supplied the exact final inventory, complete verified JSONL and Isaac receipt. Checked all 1,067 source paths against the catalog, all 1,056 distinct SHA-256 values, mapped keys, byte lengths, source/catalog commits, bucket, exact version IDs and alias membership. Total unique bytes 2,468,958,822. Isaac receipt matches the full verification report. The original migrator reported exact-byte independent readback for every object; this reconciliation uses those supplied receipts, not a new live S3 readback.

Source commit `351d64478f35c287cb4ab43b6a97183c6f032aef`; supplied catalog commit `4a83ae896cc3722e310f4d7734a6549a0f9b91e9`, catalog blob `2171a79b8e7bd86bf0d2d907f2b2ec3751f9a3d8` identical in the earlier reported catalog commit `27fdc792c13f4058f2afbb2caefae6d910b533a6` and live main at reconciliation.

| Destination | Unique objects |
| --- | ---: |
| people | 836 |
| books | 212 |
| reference-material | 8 |

542 PNG, 513 JPEG, one SVG. There are 11 duplicate-path aliases. The versioned [metadata-only manifest shards](../publication/migration/351d6447/) preserve exact key, opaque S3 version ID, SHA-256, byte length, format, dimensions and source paths. No original image, signed URL, token or raw uploaded file committed. Source report SHA-256s for reproducibility:

- inventory: `4d2e14a615d5b6a74b50a901e2ec9bd0f2a88631f0dc550774587374c2205c65`
- verified JSONL: `984863ccc502e83ad81ba532f2b5b70a837208012ce8f3b76db4933d94fd685c`
- Isaac receipt: `261edb05e0be60c8e5674b19bab0147e77427750ed544c9140e76da14d229e28`

Reproduction: `git show 4a83ae896cc3722e310f4d7734a6549a0f9b91e9:docs/asset-layout.json > /tmp/visual-bible-initial-asset-layout.json` then `python3 scripts/reconcile_asset_migration.py INVENTORY VERIFIED_JSONL ISAAC_RECEIPT /tmp/visual-bible-initial-asset-layout.json NEW_OUTPUT_DIR`. Keep source reports private. Note 28 actual S3 version IDs begin with an underscore or dot; future receipt validators must accept those valid opaque IDs, not require an initial alphanumeric character.

Remaining: later assets, independent recovery and offline gallery validation, actual native image pipeline, production adapter/permissions and permanent media guard. No existing assets deleted, no production cutover or budget changes.

The active catalog has since advanced to the supplemental snapshot. Initial reconciliation deliberately requires the original immutable catalog blob.

## Supplemental migration receipt reconciliation — December 20, 2026

**PASS: supplemental metadata reconciliation.** Mark published the final incremental inventory and verified JSONL to [private report commit 1d518901](https://github.com/bentlema/bible-visual-guide-publisher/commit/1d518901b8e8c740b3555ccb9e93df6ef03953d0). Exact immutable report blob IDs: inventory `eb5beaded758112d0ab1d342e49913f2a88792f2`, verified JSONL `9b721e7aec667b196130b134d78e08abc1469fce`. Both retrieved through the private repository connector after attachment delivery failed. All 162 entries match the exact approved supplemental catalog difference and inventory (path, Git blob, bytes, SHA-256, key, mapped status, source and catalog commits, version ID, bucket, type, and alias membership); no old path/key/hash changed or collided, no missing or duplicate record. Source `a94674349e2c637067586ab6f42165094659a415`, report catalog commit `8ebeb2ef0f2c3d8c45619afce576fe8174c76165`, identical catalog blob `9cbf5665bd8faa8faeffb122f0e4d3664a970275` from `ed11c3371972c72c7fe769a4b1bd1f8e3e6f565d`. Each record is an exact S3 version receipt from Mark's incremental migration script with byte-for-byte version-specific readback and AES256 enforcement; no fresh live S3 readback was performed here. 

- 71 originals and 91 comparison-key derivatives, 152 PNG and 10 JPEG, 566,521,059 unique bytes.
- Cumulative pinned snapshot: 1,229 source paths, 1,218 unique S3 objects, 11 historical aliases, 3,035,479,881 unique bytes.
- Supplemental [version manifest shards](../publication/migration/a9467434/) are sanitized metadata only, not raw reports or images.

Current production has advanced beyond the supplemental snapshot: the comparison of `a94674349e2c637067586ab6f42165094659a415` to `8ebeb2ef0f2c3d8c45619afce576fe8174c76165` found three later originals (Sihon, former king of Moab at Heshbon, Og). Take a final source inventory at a safe packet boundary; keep approved originals and older manifests unchanged. No production IAM apply, scheduler change, destructive action or hard cutover activation from this reconciliation.

## 2026-12-21T18:50:22.569Z · Final Sihon–Agag migration receipts reconciled

The owner ran the conditional copy at [082f19aa](https://github.com/bentlema/bible-visual-guide/commit/082f19aa1e82b9eea998bba90cdaac3cd615698f). Both report digests matched the completion record. The inventory matched the read-only inventory byte for byte. All 18 records matched the approved Git packet, including eight originals and ten review images, 62,546,079 bytes. Each has a distinct version ID, matching key, path, Git blob, byte count, SHA-256, media type and AES256 evidence. The Mac performed exact-version readback. This reconciliation used the reports without another AWS read. [Version manifest](../publication/migration/082f19aa/people-001.json). The 1,229 earlier mappings are unchanged. Total 1,247 paths, 1,236 unique objects, 3,098,025,960 unique bytes.

Isaac recovery passed. Preserve historical media and the production hold. No further migration PUTs. Before permanent cutover verify branch enforcement, one explicitly released fresh production portrait, private worker recovery, comparison publication and gallery access. No new charges or tickets here.

