# Genesis and Exodus character-reference candidates

> [Restore this artwork privately](../../docs/S3-ACCESS.md). Filenames below are relative to `production/portraits/` in the restored archive.

[Issue 18](https://github.com/bentlema/bible-visual-guide/issues/18) authorizes one missing individual candidate per reconciled person, including the two requested revisions. The [manifest](manifest.json) lists 373 proposed requests. This document records the input census. Actual calls and publications belong in worker receipts.

| Input census | Genesis | Additional in Exodus | Combined |
| --- | ---: | ---: | ---: |
| Chapters inventoried | 50 | 40 | 90 |
| Verses covered by the book audits | 1,533 | 1,213 | 2,746 |
| Registry entries after cross-book deduplication | 367 | 54 | 421 |
| Individuated entries eligible by identity | 335 | 52 | 387 |
| Other entries with a proposed profile and an unresolved identification | 20 | 2 | 22 |
| Collective-or-person queries without an individual design | 12 | 0 | 12 |
| Individualized written profile records, including unresolved identifications | 355 | 54 | 409 |
| Existing revised individual candidates excluded from generation | 14 | 0 | 14 |
| Individuated entries with a proposed request | 321 | 52 | 373 |

The Exodus registry also contains 29 pointers to people already counted in Genesis. The 421 are registry records, including queries and possible aliases. No total of historically distinct persons is claimed for the unresolved cases. Book notes record additional unenumerated groups and ambiguous roles that do not justify separate records or portraits.

The 373 entries consist of two requested revised individual originals and 371 first-candidate requests. Rachel’s midwife (Genesis 35:16–19) and Tamar’s midwife (Genesis 38:27–30) each have a separate request keyed to the person attended and the recorded birth. The first two entries pin [Seth’s proposed prompt](../../art-direction/character-priority/prompts/seth-revised-v1.txt) and [Enos’s proposed prompt](../../art-direction/character-priority/prompts/enos-revised-v1.txt). The next 24 prioritize identifiable people from the [100-scene cast audit](../../art-direction/character-registry/cast-audit.md). The remainder follow the order of their earliest cited appearance in Genesis and then Exodus. Scene cast gaps, including uncertain names or disputed wife identities, stay visible in the audit and [exclusions](exclusions.json). The proposed personnel order makes no change to the narrative queue.

## Reviewing one person

Find the stable ID in the [manifest](manifest.json). Each row records the book and citation, proposed life stage, exact prompt file and SHA-256, source profile file and SHA-256, version, and the SHA-256 of the canonical individual profile record. In a shared book file the row’s JSON pointer identifies that one record. A blank pointer indicates a standalone versioned file. The individual record digest uses UTF-8 JSON with sorted keys, unescaped Unicode and no separator whitespace. These pins distinguish current design text from approved likenesses. The relevant texts may be read in the [Genesis register](../../art-direction/character-registry/genesis-v1.json) and [Exodus register](../../art-direction/character-registry/exodus-v1.json).

The [recovery evidence](../../art-direction/reference-recovery/reconciliation.json) identifies exactly which images were preserved. Compare the Noah household (`../../art-direction/reference-recovery/noah-household-key.png`) and the six revised early Genesis individuals (`../../art-direction/reference-recovery/early-family-six-key.png`). The two labeled historical illustrations are separate source evidence. The [priority profile reconciliation](../../art-direction/character-priority/README.md) documents Enos’s beard treatment for Mark’s review. Seven previously authored designs from PR 11 are retained in their original v1 files for Isaac, Rebekah, Jacob, Esau, Leah, Rachel and Laban. Supplemental facial details in proposed requests are artistic decisions.

[Browse each individual profile and proposed prompt](individual-designs.md).

## Verifying the census

From the repository root run:

```bash
python3 art-direction/character-registry/compile_manifest.py --check
python3 scripts/portrait_queue.py validate-manifest
```

The compiler checks all 29 cross-book ID pointers, preserves the SHA-256 of every already pinned profile, verifies both separately prepared revised prompts, and reconciles every unique registry record to an eligible request or exclusion. It verifies that no person or request digest occurs twice. Verification does not reserve a call. Independent review, publication, exact-head CI and assignment evidence remain prerequisites to worker dispatch. Mark approves final likeness versions.
