# Continuing Scripture review after the import

## Portrait drafts through Revelation

Mark requested a text-only pass to the end of the Bible. This extends research beyond the older series scope. It changes neither the reviewed register through 1 Samuel nor any production scope. The [2 Samuel review](2-samuel-review.md) records a separate editorial pass through all 24 chapters. The [1 Kings reading](1-kings-review.md) covers all 22 chapters. The [2 Kings reading](2-kings-review.md) covers all 25 chapters. The [1 Chronicles reading](1-chronicles-review.md) covers all 29 chapters. The [2 Chronicles reading](2-chronicles-review.md) covers all 36 chapters. The [Ezra reading](ezra-review.md) covers all 10 chapters. The [Nehemiah reading](nehemiah-review.md) covers all 13 chapters. The [Esther reading](esther-review.md) covers all 10 chapters. The [Job reading](job-review.md) covers all 42 chapters. The [Psalms reading](psalms-review.md) covers all 150 psalms. The [Proverbs reading](proverbs-review.md) covers all 31 chapters. The [Ecclesiastes reading](ecclesiastes-review.md) covers all 12 chapters. The [Song of Solomon reading](song-of-solomon-review.md) covers all eight chapters. The [Isaiah reading](isaiah-review.md) covers Isaiah 1–8. Continue that pass at Isaiah 9. The frozen inventory validator still resumes at 2 Samuel 1.

The [six source files](canon/) supplement the prior register. They contain 2,665 proposed characters or roles, 286 returns under prior IDs and 148 additional open questions. The first anchor of each row has an exact matching phrase in the pinned KJV Pure Cambridge Edition. The [compiler](../../../tools/image_gen/bible_prompts.py) checks all 31,102 verse positions in 1,189 chapters, verifies the existence of supplemental anchors and keeps family references and alternate age studies linked to stable keys. A primary anchor may introduce a person before the age pictured. Look at the study reference separately. No check claims to identify every person mentioned, or to resolve every shared name or indirect descent.

**Method and credit.** Adapted from Brady Stephenson’s [BibleData](https://github.com/BradyStephenson/bible-data/tree/86b26c978427ede8939bc8f18a84ce40622cb3ef), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Book, Person, PersonLabel, PersonVerse and PersonRelationship indexes supplied discovery hints and crosswalk keys. The KJV text in this project controls the wording. The new register adds people, splits namesakes, omits uncertain matches and revises verse and relationship associations. No other translation text is included. Keep this attribution with redistributed adaptations.

**How to revise.** Preserve historical IDs and prompt bytes. Reconcile the KJV wording and the full context. In a source row, `ref` locates the mention and `wording` is the exact phrase. The optional `art_ref` anchors the study, `other` records selected cross-references and `later` lists additional studies in reference order, which can run from adulthood back to infancy. Family entries pair a proposed parent key and supporting verse. Check adjacent verses, omitted generations and variant names before admitting a link. Treat `question` as research only. Never infer a depiction decision from a mention. Mark permits divine figures to be depicted. The earthly-ministry portrait of Jesus Christ and two additional scene proposals share the same person key. Use the scene’s own lighting and composition for the Transfiguration and the appearance after the resurrection. The `scene_studies` list stores editable proposals subject to personal review. These proposals grant no job release, delegated review or publication. See the [current decision](../../../docs/architecture/decisions.md#divine-figures-and-the-depiction-of-jesus).

Named subjects with little descriptive evidence use varied template-based art direction. Features, expressions and ages without explicit textual evidence are creative choices. Keep teaching roles distinct from historical family lines. Keep all private observations and exports outside Git. After an intentional edit, recompute `SOURCE_SHA` over the exact bytes of the six JSON files concatenated in `SOURCES` order, review the changed counts, run the complete inventory tests and rebuild the [private browser](../../character-image-inventory/README.md#bible-wide-prompt-pass).

**December 31, 2026.** The [Ruth portrait proposals](ruth-portraits.json) supply 15 subject and setting briefs plus an age deferral for David. The [character image inventory](../../character-image-inventory/README.md) checks the register, relationships, anchors and stages before composing the frontal briefs. These proposals leave the frozen Judges requests, approvals and grants intact.

The [Joshua continuation](joshua-16-24.json) adds the remaining nine chapters to the [frozen Joshua registry](../joshua-v1.json). Its anchors are chapter and verse in the KJV Pure Cambridge Edition of Joshua. The editorial review covers all 244 verses, including the cities, tribal names and legal roles. It contributes no new first-portrait candidate. Kenaz, father of Othniel, remains a separate candidate from Joshua 15.

Run the [check](../../../tools/image_gen/joshua_intake.py) from the Guide checkout. Set `D` to the directory of the private verified import.

```bash
python3 -I -B tools/image_gen/joshua_intake.py "$D/history.json"
```

The check requires the exact history, continuation and Scripture digests. It matches each chapter to its verse count and every returning reference to a canonical approved identity. Its 57 references to existing identities include ancestral names for tribes. Follow the spelling and relationship notes when distinguishing the two Shechems, Noah daughter of Zelophehad, and Nachor son of Terah. The two open occurrences concern Abiezer and the valley of the son of Hinnom. They leave the 35 imported person holds unchanged. Record Joshua’s death at 110 as an age anchor. Any later depiction at that age needs separate review.

## Coverage at handover

The original intake script still reports 202 chapters through Joshua 15. The continuation brings editorial coverage to 211 of 929. The Judges inventory below continues this boundary. Keep the original six registries and their digests intact. Stop and reconcile overlaps or gaps. Keep all existing releases and their source pins intact. Chapter coverage never authorizes dispatch.

## Judges

The [index](judges.json) pins the Joshua continuation, [Judges 1–10](judges-01-10.json), [Judges 11–21](judges-11-21.json) and the three editorial rosters. Together the sections cover all 618 KJV PCE verses. Every chapter has a count and review. Occurrence anchors give supporting verses for each decision. They are not an exhaustive concordance. Across both sections there are 42 distinct returning keys, including ancestral uses in tribal names, 71 new individuals and 11 open questions. A returning name alone never authorizes likeness use. Keep unresolved kinship, namesakes and incomplete evidence separate. See the [current handoff](../../../docs/CURRENT-HANDOFF.md).

Run the compiler with the verified, private history export and an unused output directory.

```bash
python3 -I -B tools/image_gen/judges_intake.py "$D/history.json" "$D/judges-draft"
```

| Draft | Focus |
| --- | --- |
| [Judges 01](judges-01-roster.json) | Adonibezek, the man of Luz, Chushanrishathaim, Eglon, Ehud, Shamgar, Deborah and Jael |
| [Judges 02](judges-02-roster.json) | The Ammonite king, Ibzan, Elon, Hillel, Manoah, Manoah’s wife, Delilah and Micah’s mother |
| [Judges 03](judges-03-roster.json) | Barak, Sisera’s mother, the prophet of Judges 6, Phurah, Oreb, Zebah, Zebul and the woman of Thebez |

These 24 first portraits can stand independently. Appearance, wardrobe, age estimates and placement are artistic choices except where supported by the passage. Keep individual decisions and notes per exact version. All 24 owner approvals were verified on December 30. Keep those versions intact.

## Judges family references

These nine rosters preserve the original release directions. For [new reference portraits](../../../docs/architecture/decisions.md#frontal-reference-portraits), keep head angle and eye direction out of the subject, setting and family cues. The compiler supplies the straight-on pose and direct gaze. Vary expression through the brows, mouth and facial tension. Reserve directional looks and profiles for scene briefs or a separately requested view.

[Judges 04](judges-04-roster.json), [05](judges-05-roster.json) and [06](judges-06-roster.json) start with 24 people. [07](judges-07-roster.json) and [08](judges-08-roster.json) follow with 16. [09](judges-09-roster.json) contains the final seven. The [compiler](../../../tools/image_gen/judges_remaining.py) checks that all 71 candidates appear exactly once across nine sheets and that every named reference comes from an earlier wave. The 11 open questions remain separate.

Of the remaining 47, 30 use text, 13 request one parent and four request both. Samson at Judges 14:5 is sighted, before his capture. Follow the direction for long uncut hair. His deterministic artistic emphasis is 55% on Manoah's hairline and eye spacing and 45% on his mother's cheekbones and mouth. Those weights describe art direction and do not measure heredity. Preserve youth and child stages in peaceful, age-appropriate portraits.

## Ruth

[Four chapters](ruth.json) cover 85 verses, 16 new individuals and ten returning keys. Distinguish the nearer kinsman from Boaz. Naomi and Mara refer to one woman. Keep the household reference to Orpah’s mother unresolved. The [validator](../../../tools/image_gen/ruth_intake.py) checks wording, family anchors and prior identities against the sealed history and Judges. Editorial coverage reaches 236 of 929 chapters. Continue at 1 Samuel 1. Ruth has no render grant.

## 1 Samuel

The [book inventory](1-samuel.json) continues from the exact Ruth register. The [validator](../../../tools/image_gen/samuel_intake.py) checks the immutable PCE bytes, every chapter and verse in order, exact occurrence wording, prior identities, aliases, family evidence, cycles and stage links. Run from a full Guide checkout with the verified history file.

```bash
python3 -I -B tools/image_gen/samuel_intake.py "$D/history.json"
```

Expected coverage is 31 chapters and 810 verses, 267 of 929 Old Testament chapters overall. Next is 2 Samuel 1. The 80 new individuals include individually identifiable unnamed people. The 22 earlier keys can include a reference to an ancestor, people or place without a scene appearance. Anchors support editorial decisions and do not claim to list every occurrence. Keep 18 open questions separate from the identities. Revisit Ahiah and Ahimelech, Abinadab and Ishui, and Zeruiah’s family links as later evidence arrives.

There are 33 parentage rows. One known parent suffices for recording a relationship. Retain Agag’s mother at 15:33 without inventing a father. Jonathan’s maternal identity remains open. The reference stages for Samuel’s and Saul’s children require adult likenesses. The [private inventory](../../character-image-inventory/README.md) distinguishes a proposed study from an approved painting.

David keeps `ruth/david`. Compare 13:14 and 15:28 with 28:17 for the succession language. The first frontal brief draws on 16:11–13 and 17:42. Jesse and David’s unnamed mother are both attested in 22:3 in the context of 17:12. The later portrait follows the beard mentioned at 21:13. Do not infer a precise age or hair colour from the word ruddy. Additional studies cover Samuel as judge and elder, Saul as father and Jesse in old age. All proposals use the same direct gaze. No chapter review issues a grant, changes a decision or starts a job.
