# Recovered character references

> [Restore this artwork privately](../../docs/S3-ACCESS.md). Filenames below are relative to `art-direction/reference-recovery/` in the restored archive.

Six early Genesis portraits are ready for Mark’s exact-image review. The Noah household table connects eight richer-color portraits to the existing Flood-era decision record. The reference beside each portrait identifies the person in Scripture. Clothing, facial features and settings are artistic choices.

[Recovery evidence, profile and draft-prompt hashes, original fingerprints and observations](reconciliation.json) · [Owner authorization](https://github.com/bentlema/bible-visual-guide/issues/18)

## Early Genesis family

Six-person labeled comparison key (`early-family-six-key.png`)

| Person | Scripture | Written profile | Candidate portrait |
| --- | --- | --- | --- |
| Adam | Genesis 5:1–5 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/adam/v1.json) | Original PNG (`early-family/rich-color/adam.png`) |
| Eve | Genesis 3:20 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/eve/v1.json) | Original PNG (`early-family/rich-color/eve.png`) |
| Cain | Genesis 4:1–2 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/cain/v1.json) | Original PNG (`early-family/rich-color/cain.png`) |
| Abel | Genesis 4:2 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/abel/v1.json) | Original PNG (`early-family/rich-color/abel.png`) |
| Cain’s wife | Genesis 4:17 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/cains-wife/v1.json) | Original PNG (`early-family/rich-color/cains-wife.png`) |
| Enoch, son of Cain | Genesis 4:17 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/enoch-son-of-cain/v1.json) | Original PNG (`early-family/rich-color/enoch-son-of-cain.png`) |

## Noah’s household

Eight-person labeled comparison key (`noah-household-key.png`) · [Prior version-specific decisions](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/reference-batches/noah-household-01/owner-decisions.json)

| Person | Scripture | Written profile | Rich-color portrait |
| --- | --- | --- | --- |
| Noah | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/noah/v2.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/noah.png`) |
| Noah’s wife | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/noahs-wife/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/noahs-wife.png`) |
| Shem | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/shem/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/shem.png`) |
| Shem’s wife | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/shems-wife/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/shems-wife.png`) |
| Ham | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/ham/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/ham.png`) |
| Ham’s wife | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/hams-wife/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/hams-wife.png`) |
| Japheth | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/japheth/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/japheth.png`) |
| Japheth’s wife | Genesis 7:13 | [Profile](https://github.com/bentlema/bible-visual-guide/blob/ffd1f45ad7bb38f0f1ebb48e93c903fd88f0eb41/art-direction/characters/japheths-wife/v1.json) | Original PNG (`../reference-batches/noah-household-01/rich-color-v2/japheths-wife.png`) |

## Provenance and open items

The two keys use whole, proportionally resized copies of the individual originals. Names and references sit outside the paintings. The generated family lineups and two earlier illustrated keys remain available separately in the evidence manifest. Run `python art-direction/reference-recovery/compose_keys.py` using the Pillow version recorded there to rebuild the composites.

PR #16 identifies the Noah portraits by SHA-256 and their eight profile versions by Git blob. All 18 Noah PNGs matched the previously published checksum list, including both nine-image sets. Art Direction recorded the owner’s rich-color decision for the Flood-era designs. The remaining source and release checks still apply.

For early Genesis, issue #18 records approval of the eight written profiles and praise for the revised images. Exact individual visual approvals remain pending. The [revised standalone paintings of Seth and Enos](../../production/portraits/keys/early-family-revisions/README.md) have since been published and independently reviewed. The initial revision looks for Adam and Abel were compared to the labeled illustrative sheets, the shepherd/cultivator details and the six-identity roster. Adam’s revised rendering reads older than PR #17’s proposed apparent age. The plaid/colored wraps, staff and staging are visual evidence, not biblical claims.

Six earlier, generically titled early-family images are preserved separately. Their exact identity-to-original bindings remain unverified. The original files ending in 4(2) and 6(2) could not be retrieved. Historical generation prompts and provider usage could not be verified. The hashes for draft prompts identify the available drafts only.
