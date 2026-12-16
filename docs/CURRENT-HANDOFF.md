# Current handoff — Visual Bible Guide

## December 15, 2026 · 9:03 p.m. Boise

**All 387 Genesis and Exodus people have an approved likeness.** Mark’s 7:37 p.m. decision covered the final 59 originals across nine packets. The [decision commit](https://github.com/bentlema/bible-visual-guide/commit/78cf6b0296eaaed30fbfe37348921a1655a2bad9) binds each version to its original, receipt, comparison index and owner evidence. All 59 matched the pinned packets and saved ledger slots at intake `c97603d34bda48869aaee1c258260f7cc47cb2a8`. The 59 are distinct from the 328 already approved. Zero Genesis/Exodus owner reviews remain open.

[Genesis recovery decisions](../production/portraits/keys/20261215-genesis-recovery/owner-decisions.json) approve Sabtah v1, Aram son of Shem v1, the Tubalcain replacement v1 and Matred v2. Preserve the [Matred v1 hold](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/owner-hold.json), Simeon v1 history and earlier isolated charges, including the uncertain Tubalcain dispatch. The earlier [handoff and recovery links](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) preserve all incident records and image transaction evidence.

## Written character inventory

All 97 chapters and 3,106 verses of the three requested books have been inventoried against the pinned KJV PCE. Returning totals are counted per book.

| Registry | Chapters | Verses | Returning IDs | New written profiles |
| --- | ---: | ---: | ---: | ---: |
| [Leviticus](../art-direction/character-registry/leviticus-v1.json) | 27 | 859 | 12 | 5 |
| [Numbers](../art-direction/character-registry/numbers-v1.json) | 36 | 1,288 | 83 | 123 |
| [Deuteronomy](../art-direction/character-registry/deuteronomy-v1.json) | 34 | 959 | 29 | 0 |

The 128 written profiles are available for review and finite admission. Each book registry lists the returning stable IDs and their original profiles. Chapters distinguish actual unnamed people, hypothetical legal participants, collective references and genealogical occurrences. The [Numbers 1–15 checkpoint](https://github.com/bentlema/bible-visual-guide/commit/ef84d2a7417e378f24d6d1a6e89a66d07e383b0d) passed [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49714516906). Subsequent intake completed Numbers 16–36 and Deuteronomy 1–34.

The [21 identity assessments](../art-direction/character-registry/identity-claims-v1.json) include ten unresolved comparisons between Numbers 26 and Genesis 46. Sarah in Numbers 26:46 links to Serah daughter of Asher. Oshea, Jehoshua and Hoshea point to Joshua with book-specific wording. The registry distinguishes the two Hurs and leaves Moses’ Ethiopian wife unnamed. The Deir ‘Alla assessment records strong evidence of a shared Balaam literary tradition. Josephus’s Tharbis episode leaves identification with the woman in Numbers 12:1 unresolved. The [registry guide](../art-direction/character-registry/README.md) and [cross-project link design](PASSAGE-IDENTITY-LINKS.md) document witness IDs, scope, passage cutoffs and explicit external-source selection.

**Next eligible work.** Reconcile incoming owner decisions and any newly authorized finite admissions on subsequent runs. The requested written inventory is complete. The Genesis/Exodus selector returned no eligible first candidates. The 128 written profiles have no new-book image-call allocation. Keep current Git storage while Mark handles S3.

## Terraform repository decision

December 15, 2026 · 8:30 p.m. Boise · [Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151). Mark will create a dedicated GitHub repository for Terraform. Start with local AWS access, then add GitHub Actions there. Hosted Terraform access remains an option. The [S3 worker pilot](S3-WORKER-PILOT.md) remains deferred. Continue publishing artwork in Git.

## Portrait operations

000003 is active hourly. The current occurrence `88d93267-aaf8-8327-b716-9628dabb79b4` was in progress at intake. The preceding completed result `9317dbb2-d678-8330-ba2b-5355d5f3cded` matched the [written registry commit](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151), [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49706601105) and all 59 pinned decisions. Rechecked all nine packets and ledger slots, original, receipt, key and sheet bytes at intake `9cdf99373e9df6cf881155286d8c74c16e12fc88`. This occurrence used zero image workers, with zero dispatched, saved or interrupted calls. Numerical provider capacity remains unknown. A/B remain held, C and Watchdog paused, and narrative release held.

At 9:01 p.m. Boise, `python3 scripts/portrait_throughput.py` verified 0 originals in one hour, 34 in six hours, 149 since Boise midnight and 176 in 24 hours. The 175 distinct people in 24 hours were 75 above 100 and 125 below 300.

## Continuity and validation

All 21 assessments passed Draft 2020-12 and the identity validator. Seven identity tests and the book-inventory test passed locally, including cutoff visibility, explicit occurrence bindings, witness scope, and duplicate-pair rejection. Chapter totals and verse anchors match the pinned PCE. The preserved collection, offline gallery and scene queue validated. The [intake handoff](https://github.com/bentlema/bible-visual-guide/blob/9cdf99373e9df6cf881155286d8c74c16e12fc88/docs/CURRENT-HANDOFF.md) records the preceding completed run.

The [previous handoff](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) retains prior approval history, recovery instructions, worker trials, Eden and Bathsheba art direction and storage planning. Retain the immutable KJV PCE and use GitHub as the project record. Run `python3 scripts/identity_claims.py` and the registry tests when adding profiles or identity notes. Reconcile live main, actual results and current owner decisions at each handoff.
