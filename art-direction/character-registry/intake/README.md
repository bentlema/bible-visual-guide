# Continuing Scripture review after the import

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

These 24 first portraits can stand independently. Appearance, wardrobe, age estimates and placement are artistic choices except where supported by the passage. Keep individual decisions and notes per exact version. Save the approved parent versions before preparing Samson. Preserve evidence for the other 47 identities and reconcile dependencies when building later rosters. A new roster requires its own reviewed source pin. Continue Scripture inventory at Ruth 1, independently of rendering.
