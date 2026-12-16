# Current handoff — Visual Bible Guide

## December 15, 2026 · 8:59 p.m. Boise

**All 387 Genesis and Exodus people have an approved likeness.** Mark’s 7:37 p.m. decision covered the final 59 originals across nine packets. The [decision commit](https://github.com/bentlema/bible-visual-guide/commit/78cf6b0296eaaed30fbfe37348921a1655a2bad9) binds each version to its original, receipt, comparison index and owner evidence. All 59 matched the pinned packets and saved ledger slots at intake `c97603d34bda48869aaee1c258260f7cc47cb2a8`. The 59 are distinct from the 328 already approved. Zero Genesis/Exodus owner reviews remain open.

[Genesis recovery decisions](../production/portraits/keys/20261215-genesis-recovery/owner-decisions.json) approve Sabtah v1, Aram son of Shem v1, the Tubalcain replacement v1 and Matred v2. Preserve the [Matred v1 hold](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/owner-hold.json), Simeon v1 history and earlier isolated charges, including the uncertain Tubalcain dispatch. The earlier [handoff and recovery links](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) preserve all incident records and image transaction evidence.

## Written character inventory

| Registry | Reviewed | Returning IDs | New written profiles |
| --- | --- | --- | --- |
| [Leviticus](../art-direction/character-registry/leviticus-v1.json) | 1–27, all 859 verses | 12 | 5 |
| [Numbers](../art-direction/character-registry/numbers-v1.json) | 1–15, all 590 verses | 39 | 59 |

Leviticus 24 adds Shelomith daughter of Dibri, Dibri, her unnamed son, his Egyptian father and the man of Israel who strove with him. Returning IDs are `moses`, `aaron`, `nadab`, `abihu`, `mishael`, `elzaphan`, `uzziel`, `eleazar`, `ithamar`, `jacob`, `isaac` and `abraham`. The register distinguishes narrative individuals from participants in hypothetical laws and recurring rites.

Numbers 1–2 adds eleven chiefs and eleven fathers. The Judah chief and his father return as `naashon` and `amminadab`. The other returning IDs are `moses`, `aaron`, `jacob`, `reuben`, `simeon`, `gad`, `judah`, `issachar`, `zebulun`, `joseph`, `ephraim`, `manasseh`, `benjamin`, `dan`, `asher` and `naphtali`. The register labels genealogical references. Source facts and proposed visual details are separate.

The [identity-claims registry](../art-direction/character-registry/README.md) and [cross-project design](PASSAGE-IDENTITY-LINKS.md) implement Mark’s December 15 direction. Six checked assessments cover Joshua/Oshea, Serah/Sarah daughter of Asher, the two Hurs, the unresolved Ethiopian wife/Zipporah question, Naashon/Nahshon and the Gadite father called Deuel/Reuel. The source and verse cutoff travel with each claim. Exports omit later evidence and default to Scripture sources. An assessment grants no likeness decision. Numbers examples beyond chapter 2 belong to schema work and do not count toward inventory coverage.

Numbers 3–15 adds 37 written profiles and references 21 additional returning people. Among them are the two Levite chiefs and their fathers, Hobab, Eldad and Medad, the unnamed young reporter, the spies and their named fathers, and the Sabbath stick gatherer. The unnamed Ethiopian wife has her own occurrence. Joshua’s Oshea and Jehoshua forms point to the approved Joshua identity.

Two additional [checked assessments](../art-direction/character-registry/identity-claims-v1.json) bring the total to eight. The Balaam/Deir ‘Alla assessment concerns a shared named literary tradition. Its vision evidence first appears at Numbers 24:4. Josephus names Tharbis and Zipporah in different episodes. His account leaves the identity of the woman in Numbers 12:1 unresolved. Both external assessments require explicit opt-in for export. Stable witness IDs distinguish an artifact or work from its editions.

**Resume at Numbers 16**, then complete Numbers through chapter 36 and Deuteronomy 1–34. There are 64 new written profiles across Leviticus and Numbers. The Genesis/Exodus selector returned zero eligible first candidates. New-book image calls require separate finite authority. Mark owns S3.

## Terraform repository decision

December 15, 2026 · 8:30 p.m. Boise · [Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151). Mark will create a dedicated GitHub repository for Terraform. Start with local AWS access, then add GitHub Actions there. Hosted Terraform access remains an option. The [S3 worker pilot](S3-WORKER-PILOT.md) remains deferred. Continue publishing artwork in Git.

## Portrait operations

000003 is active hourly. The current occurrence `88d93267-aaf8-8327-b716-9628dabb79b4` was in progress at intake. The preceding completed result `9317dbb2-d678-8330-ba2b-5355d5f3cded` matched the [written registry commit](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151), [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49706601105) and all 59 pinned decisions. Rechecked all nine packets and ledger slots, original, receipt, key and sheet bytes at intake `9cdf99373e9df6cf881155286d8c74c16e12fc88`. This occurrence used zero image workers, with zero dispatched, saved or interrupted calls. Numerical provider capacity remains unknown. A/B remain held, C and Watchdog paused, and narrative release held.

At 8:57 p.m. Boise, `python3 scripts/portrait_throughput.py` verified 0 originals in one hour, 34 in six hours, 149 since Boise midnight and 176 in 24 hours. The 175 distinct people in 24 hours were 75 above 100 and 125 below 300.

## Continuity and validation

The registry test checks the pinned Scripture, chapter continuity, passage anchors and returning-profile links. All eight assessments passed Draft 2020-12 validation and the identity validator. Targeted regressions cover the witness scope, canonical-only export and passage cutoff. The preserved collection, offline gallery and scene queue validated locally.

The [previous handoff](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) retains prior approval history, recovery instructions, worker trials, Eden and Bathsheba art direction and storage planning. Retain the immutable KJV PCE and use GitHub as the project record. Run `python3 scripts/identity_claims.py` and the registry tests when adding profiles or identity notes. Reconcile live main, actual results and current owner decisions at each handoff.
