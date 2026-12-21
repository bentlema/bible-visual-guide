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
