# Current handoff — Visual Bible Guide

## December 15, 2026 · 8:00 p.m. Boise

**All 387 Genesis and Exodus people have an approved likeness.** Mark’s 7:37 p.m. decision covered the final 59 originals across nine packets. The [decision commit](https://github.com/bentlema/bible-visual-guide/commit/78cf6b0296eaaed30fbfe37348921a1655a2bad9) binds each version to its original, receipt, comparison index and owner evidence. All 59 matched the pinned packets and saved ledger slots at intake `c97603d34bda48869aaee1c258260f7cc47cb2a8`. The 59 are distinct from the 328 already approved. Zero Genesis/Exodus owner reviews remain open.

[Genesis recovery decisions](../production/portraits/keys/20261215-genesis-recovery/owner-decisions.json) approve Sabtah v1, Aram son of Shem v1, the Tubalcain replacement v1 and Matred v2. Preserve the [Matred v1 hold](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/owner-hold.json), Simeon v1 history and earlier isolated charges, including the uncertain Tubalcain dispatch. The earlier [handoff and recovery links](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) preserve all incident records and image transaction evidence.

## Written character inventory

| Registry | Reviewed | Returning IDs | New written profiles |
| --- | --- | --- | --- |
| [Leviticus](../art-direction/character-registry/leviticus-v1.json) | 1–27, all 859 verses | 12 | 5 |
| [Numbers](../art-direction/character-registry/numbers-v1.json) | 1–2, all 88 verses | 18 | 22 |

Leviticus 24 adds Shelomith daughter of Dibri, Dibri, her unnamed son, his Egyptian father and the man of Israel who strove with him. Returning IDs are `moses`, `aaron`, `nadab`, `abihu`, `mishael`, `elzaphan`, `uzziel`, `eleazar`, `ithamar`, `jacob`, `isaac` and `abraham`. The register distinguishes narrative individuals from participants in hypothetical laws and recurring rites.

Numbers 1–2 adds eleven chiefs and eleven fathers. The Judah chief and his father return as `naashon` and `amminadab`. The other returning IDs are `moses`, `aaron`, `jacob`, `reuben`, `simeon`, `gad`, `judah`, `issachar`, `zebulun`, `joseph`, `ephraim`, `manasseh`, `benjamin`, `dan`, `asher` and `naphtali`. The register labels genealogical references. Source facts and proposed visual details are separate.

The [identity-claims registry](../art-direction/character-registry/README.md) and [cross-project design](PASSAGE-IDENTITY-LINKS.md) implement Mark’s December 15 direction. Six checked assessments cover Joshua/Oshea, Serah/Sarah daughter of Asher, the two Hurs, the unresolved Ethiopian wife/Zipporah question, Naashon/Nahshon and the Gadite father called Deuel/Reuel. The source and verse cutoff travel with each claim. Exports omit later evidence and default to Scripture sources. An assessment grants no likeness decision. Numbers examples beyond chapter 2 belong to schema work and do not count toward inventory coverage.

**Resume at Numbers 3**, then finish Numbers through chapter 36 and Deuteronomy 1–34, including genealogies and individually identifiable unnamed people. Extend the written registries, resolve returning IDs, cite the pinned PCE and apply the claims model to new identity questions. The 27 new profiles are available for later review and bounded admission. The Genesis/Exodus selector returned zero eligible first candidates. New-book image calls require separate finite authority. Mark owns the S3 implementation.

## Terraform repository decision

December 15, 2026 · 8:30 p.m. Boise · [Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151). Mark will create a dedicated GitHub repository for Terraform. Start with local AWS access, then add GitHub Actions there. Hosted Terraform access remains an option. The [S3 worker pilot](S3-WORKER-PILOT.md) remains deferred. Continue publishing artwork in Git.

## Portrait operations

000003 is active hourly. Current occurrence `9317dbb2-d678-8330-ba2b-5355d5f3cded` matched the active scheduler record. The preceding completed result `9a15a6c0-1c10-8325-8f7f-efd5ed478398` matched the final [10-original receipt](../production/portraits/keys/20261215-putiel-daughter-wife-of-eleazar-nun-father-of-joshua/receipt.json) and [validation](https://github.com/bentlema/bible-visual-guide/actions/runs/49700463187). It used three workers for nine originals and one for Nun. This occurrence used zero image workers, zero dispatches, zero saves and had no interrupted calls. Numerical provider capacity is unknown. A/B remain held, C and Watchdog paused, and narrative release held.

At 8:00 p.m. Boise, `python3 scripts/portrait_throughput.py` verified 10 originals in one hour, 43 in six hours, 149 since Boise midnight and 185 in 24 hours. The 184 distinct people in 24 hours were 84 above 100 and 116 below 300.

## Continuity and validation

Independent review checked both inventories against the pinned Scripture, passage anchors, returning-profile references and individual roles. All six identity assessments passed Draft 2020-12 validation. The five identity-claims regressions and chapter/profile integrity test passed locally. Queue, offline gallery and preserved collection checks passed.

The [previous handoff](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) retains prior approval history, recovery instructions, worker trials, Eden and Bathsheba art direction and storage planning. Retain the immutable KJV PCE and use GitHub as the project record. Run `python3 scripts/identity_claims.py` and the registry tests when adding profiles or identity notes. Reconcile live main, actual results and current owner decisions at each handoff.
