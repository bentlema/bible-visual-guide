# Published recovery readback

On December 10, 2026 (Boise), the recovery operator verified a separate clean Git checkout of [8099c81](https://github.com/bentlema/bible-visual-guide/commit/8099c81d26ce2d3a2bacac3f3645244f1fde9468). The remote main ref at inspection and the checkout HEAD both resolved to that full commit. The checkout remained clean after verification. This receipt covers recovery and reproducibility. Independent editorial review remains assigned to Reviewer 000006.

| Published material | Checks performed |
| --- | --- |
| 18 Noah household images | All PNGs decoded successfully. Their dimensions, byte counts, and SHA-256 matched the recovery manifest. All matched the saved archive byte for byte and the [earlier checksum list](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/reference-batches/noah-household-01/SHA256SUMS). All eight individual profile blobs and all nine original/revised image pairs matched the earlier decision record. |
| 14 early-family images | Six revised individuals, two illustrated sheets, and six earlier generically named images matched the saved source files byte for byte. All PNGs decoded and matched the manifest dimensions, byte counts, and SHA-256. The two unrecovered earlier files have no substitutes. |
| 14 profiles and 14 draft prompts | All 28 text files matched their previously pinned Git blobs and SHA-256, including direct byte comparison against each cited PR commit. These are draft prompt files. Historical native request bytes remain unknown. |
| Two labeled keys | Regenerated both keys into an empty output location from the clean checkout. Both PNGs matched the published bytes. Comparing every portrait rectangle with an independently resized, uncropped copy of its original yielded zero changed pixels across all 14 panels. |

The Noah key SHA-256 is `b49f068ae09274aa1518b7a2581d3464006d5570e0808de7f0bd69e5acd910d2`. The early-family key SHA-256 is `da0993009433818bdb674f6781df0037212cc3765e36bffe91e9688dfc68ee1e`. The complete expected set was exactly 32 separate historical PNGs plus these two derived keys. The earlier six generic filenames remain unbound to individual identities.
