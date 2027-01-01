# Portrait and cast audit · January 1, 2027

The inventory dated December 31 at 01:52 UTC and private reader snapshot at 17:00 UTC cover the same 3,422 people. This is a snapshot comparison. No current queue state, artwork review or live release is implied.

## Reproduce privately

From this directory run `python portrait_audit.py "$PCE" "$INVENTORY" "$READER_SNAPSHOT"` and `python -m unittest test_coverage test_portrait_audit`. Use local paths for the pinned KJV, production inventory and authenticated reader export. The command checks the canon, prompt digests, identity sets, studies and selections, compares its independent section totals with coverage.py and prints aggregate counts. A temporary scene export is removed when the command exits. Keep the three inputs outside Git.

## Production and editorial records

| Check | Result |
|---|---:|
| Verified nonempty frontal prompts with distinct digests | 3,387 |
| No production prompt | 35 |
| Of those, conditional editorial studies | 23 |
| Of those, unresolved group or person readings without a study | 12 |
| People with selected approved primaries | 612 |
| Roster people in tracked cast | 1,397 |
| Selected people in tracked cast | 358 |
| Roster people without a cast token | 2,025 |
| Proposed cast IDs outside the roster | 78 |
| Open inventory questions | 180 |
| Questions explicitly referenced by a study | 73 |
| Questions without that structured reference | 107 |

See [stage and question review](stage-question-review.md) for the reason 90 sections left the initial 740-section shortlist. A matching digest establishes integrity, not suitability. A question reference is not a resolution. Some questions are reviewed in prose only. Do not add all 2,025 people to scenes automatically. The register includes genealogy, people named in speech and other roles that need no visible appearance. Review missing cast before commissioning. Genesis 26:26–33 now includes the approved Ahuzzath beside Abimelech and Phichol. That draft still has two holds.

## All 35 missing prompts

The [study register](family-review.json) now covers the eight held people used in eleven drafts. The eldest servant spans Genesis 24. Abimelech, Phichol, Judith and Bashemath daughter of Elon occur in chapter 26. Mahalath appears in 28:6–9 and the interpreter in 42:18–24. Keep the Hebrew struck in Exodus 2:11 distinct in staging from the next day’s dispute. An identity study cannot authorize a new face.

The other fifteen conditional roles cover the man in Lamech’s speech, Esau’s wife names, the repeated Anah and Dishon listings, Timna, the duke names, Zerah of Bozrah, Hur in Bezaleel’s lineage and Zur of Midian. Compare the proposed alternatives before choosing any individual reference.

Keep these twelve readings in genealogy lettering or group narration until their treatment is settled. No individual portrait is presumed.

- Genesis 10:4 — Kittim, Dodanim.
- Genesis 10:13–14 — Ludim, Anamim, Lehabim, Naphtuhim, Pathrusim, Casluhim, Caphtorim.
- Genesis 25:3 — Asshurim, Letushim, Leummim.

## Which actions could help the most scenes?

Of 4,834 drafts, 578 have matching tracked cast, 2,134 have holds and 2,122 lack individual tokens. Among held drafts, 1,025 have just one outstanding identity. In 650 of those drafts the sole outstanding person has a checked production prompt and no cast member has a pending stage study. Those 650 sections involve 141 distinct people.

| First review candidates | Sections | Check before use |
|---|---:|---|
| Jesus Christ | 207 | Owner review only. Preserve separate newborn and childhood studies. |
| Ezekiel | 35 | Check prophetic signs and appearances within visions. |
| Solomon | 29 | Separate accession from mature reign. |
| Jeremiah | 24 | Check undated scenes before assigning the call or later ministry. |
| Hezekiah | 17 | Distinguish the reign, illness and recovery. |

The section counts identify where to review first. Untracked cast, age, framing or approval requirements can still prevent use. Do not submit jobs, promote studies or change approvals from this report.

## Reference overlap in uncatalogued casts

The audit joins exact inventory and registry verse anchors to unassigned sections, counting each section once. Of 2,122 sections, 146 have selected primaries for all referenced IDs, 14 for some and 67 for none. Another 1,895 lack an exact anchor. This index is sparse. It cannot determine who appears on screen.

- Numbers 1:5–19 supplies the census leaders. Numbers 7:12–83 identifies each offerer by day. Numbers 10:14–27 repeats their order in the march. Match the twelve by tribe and father, retaining Nahshon under the existing Naashon ID. Keep the tribal ancestors and the fathers in the labels. The headings in Numbers 2 remain a camp plan.
- Joshua 6:8–14 shows Joshua commanding silence and rising early. Judges 5:12–18 returns to both singers from 5:1. Tribal references within the song do not require portraits of their ancestors.
- Romans 9:6–13 uses separate recollections of Sara and Rebecca. Keep the age study for Sarah open. In Galatians 4:28–31 the youthful figures remain distant. In Jude 8–10 the reference to Moses does not call for a visible face.

## Parallel portrait registers

Ten draft sections use separate portrait plates for people from different generations. These are references for layout, never a single gathering. The revision brings 52 more selected identities into tracked casts.

| Genesis | 1 Chronicles | Treatment |
|---|---|---|
| 10:1–5 | 1:5–7 | Match Gomer’s first son by father and surrounding names. Retain Ashkenaz and Ashchenaz locally. Keep Kittim and Dodanim in lettering. |
| 10:6–20 | 1:8–16 | Preserve Phut/Put, Sabtah/Sabta and Sidon/Zidon in their respective accounts. Keep Raamah’s sons distinct from names elsewhere. |
| 10:21–31 and 11:10–26 | 1:17–27 | Genesis supplies the explicit Aram heading. Leave Meshech in verse 17 without a face. Do not borrow Japheth’s son from verse 5 or force a match with Mash. Leave Ebal in verse 22 as text pending review alongside Obal. Match Salah/Shelah by Arphaxad and Eber. The Nahor before Terah is his father. |
| 36:31–39 | 1:43–54 | Rehoboth identifies Saul/Shaul. The final ruler follows Baalhanan and shares Mehetabel and her family details across Pau/Pai. Retain Hadar/Hadad locally. Hadad son of Bedad is fourth. No paternal inference from succession. |

The [family and succession update](https://github.com/bentlema/terraform/pull/99) and [Shem register update](https://github.com/bentlema/terraform/pull/100) preserve the existing endpoints and provisional links. Production publication remains separate.

## Households and the journey to Egypt

Seven more sections bring 82 additional selected identities into the draft registers. [Parallel evidence](https://github.com/bentlema/terraform/pull/101) covers 43 existing family links.

- Genesis 25:1–6 and 1 Chronicles 1:32–33 place Hanoch/Henoch under Midian between Epher and Abida. Preserve each account’s designation of Keturah. Leave the three names under Dedan as lettering.
- Genesis 25:12–18 and 1 Chronicles 1:29–31 place Nebajoth/Nebaioth first and Hadar/Hadad eighth under Ishmael. The latter belongs to neither Edomite reign.
- Genesis 35:21–26 groups twelve sons by mother. Exodus 1:1–7 names eleven arriving households and sets Joseph apart. In 1 Chronicles 2:1–5 follow the local order and expand Judah. Keep the two Hezrons in their respective branches.
- Genesis 46:8–25 uses 71 individual reference studies across four family leaves. This count includes Er and Onan, who died in Canaan, and Joseph and his two sons in Egypt. Removing those five leaves 66. Adding Jacob and the three already in Egypt gives 70 in the household comparison of verses 26–27. Preserve the text’s explicit exclusion of the sons’ wives. Do not stage the full register as people travelling together or infer ages from primary portraits.
