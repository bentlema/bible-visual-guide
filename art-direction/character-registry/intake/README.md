# Continuing Scripture review after the import

The [Joshua continuation](joshua-16-24.json) adds the remaining nine chapters to the [frozen Joshua registry](../joshua-v1.json). Its anchors are chapter and verse in the KJV Pure Cambridge Edition of Joshua. The editorial review covers all 244 verses, including the cities, tribal names and legal roles. It contributes no new first-portrait candidate. Kenaz, father of Othniel, remains a separate candidate from Joshua 15.

Run the [check](../../../tools/image_gen/joshua_intake.py) from the Guide checkout. Set `D` to the directory of the private verified import.

```bash
python3 -I -B tools/image_gen/joshua_intake.py "$D/history.json"
```

The check requires the exact history, continuation and Scripture digests. It matches each chapter to its verse count and every returning reference to a canonical approved identity. Its 57 references to existing identities include ancestral names for tribes. Follow the spelling and relationship notes when distinguishing the two Shechems, Noah daughter of Zelophehad, and Nachor son of Terah. The two open occurrences concern Abiezer and the valley of the son of Hinnom. They leave the 35 imported person holds unchanged. Record Joshua’s death at 110 as an age anchor. Any later depiction at that age needs separate review.

## Coverage at handover

The original intake script still reports 202 chapters through Joshua 15. The continuation brings editorial coverage to 211 of 929. Continue at Judges 1. Before changing production ownership, compare the base registry digest and chapter boundary with the verified import, check for any intervening intake, then carry the continuation and its digest forward once. Stop and reconcile overlaps or gaps. Keep all existing releases and their source pins intact. Chapter coverage never authorizes dispatch.
