# Portrait and cast audit · January 1, 2027

## Judges 04–09 owner review complete · January 1, 2027

All 41 decisions are recorded. Eleven approvals and 30 revision requests match the six batch rosters and pinned finals. Judges 08 approves Jair and the founder of Micah’s images. Correct direct gaze for Abimelech’s armourbearer, Gilead’s wife, Samson’s companion, the woman of Gaza, the man called by Delilah and the Levite at Gibeah. Square the companion’s shoulders to the camera. Judges 09 requires direct gaze for Samson’s young guide and the Levite’s servant. Preserve age and use restrained closed-mouth expressions.

The 30 exact v001 holds cover 22 earlier approvals and eight escalations. Samson v002 remains selected. Applying the holds to the December 31 snapshot projects 590 eligible people, 637 matching sections, 2,221 held sections and 1,976 without individual cast. Judges 16:1–3 and 20:1–11 join the six previously identified matches requiring review. These counts are projections, not publication approvals. No dispatch or asset changes.

Diagram review — All six sheets completed the existing owner transaction. The same scene audit now checks the complete hold register. No queue, infrastructure or permission changes.

## Owner holds in scene selection · January 1, 2027

Judges 04 through 07 supplied 22 exact revision holds. The pinned jobs match 22 inventory source IDs. Fourteen still carried earlier approvals and eight were escalated. The [scene audit](../section-review/coverage.py) excludes the exact [held versions](../section-review/owner-revisions.json) even when a reader snapshot still marks them approved. Keep these entries after replacement. Samson v002 remains eligible. An owner approval alone does not promote an asset.

Applying these holds to the December 31 snapshot gives 598 eligible people, 639 cast matches, 2,219 held sections and 1,976 sections without individual cast. Six former matches need attention in Judges 4:1–5, 4:6–10, 9:22–29, 15:1–8, 18:21–26 and Psalms 83:11–12. Another twelve sections already had other holds. These are offline projections. Refresh this list after subsequent reviews. The live dashboard still uses its own inventory selection.

Diagram review — The existing scene audit filters the input to its draft export. No inventory edits, release grants, publication, rendering, infrastructure or queue changes.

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
| Roster people in tracked cast | 1,638 |
| Selected people in tracked cast | 598 |
| Roster people without a cast token | 1,784 |
| Proposed cast IDs outside the roster | 85 |
| Open inventory questions | 180 |
| Questions explicitly referenced by a study | 76 |
| Questions without that structured reference | 104 |

See [stage and question review](stage-question-review.md) for the reason 90 sections left the initial 740-section shortlist. A matching digest establishes integrity, not suitability. A question reference is not a resolution. Some questions are reviewed in prose only. Do not add all 1,784 people to scenes automatically. The register includes genealogy, people named in speech and other roles that need no visible appearance. Review missing cast before commissioning. Genesis 26:26–33 now includes the approved Ahuzzath beside Abimelech and Phichol. That draft still has two holds.

The [identity cast review](identity-cast.md) checks each explicit identity hold against the reader export, including proposed records without profiles.

[Unnamed participants](https://github.com/bentlema/terraform/pull/185) adds 21 source relationships involving ten proposed people. The reader projects a relationship only when both records are present. Do not count these as 21 new live links or ten approved portraits. The four Samaria reports represent four participants in one report.

[Kings and Jeremiah](https://github.com/bentlema/terraform/pull/186) records 19 additional links. Benhadad’s retreat in 1 Kings 20:30 restores one adult review within an already held section. Ahab’s use of brother in 20:32–33 does not establish descent. Keep the sick king in 2 Kings 8 in a separate study without claiming that the two names prove distinct people. Jeremiah 1:1 supports the father link to Hilkiah without assigning the high priest’s likeness.

[Samuel review](https://github.com/bentlema/terraform/pull/187) restores Saul’s son Abinadab and seven sibling links through Saul. Keep Ishui unresolved. Do not substitute Jesse’s son or the ark custodian. Reuse the adult study in 1 Chronicles 8–10 with the same review requirement as 1 Samuel 31. The reader ID for Malchishua retains the spelling Melchishua from 1 Samuel 14:49. At Nob, 1 Samuel 22:20 places Ahimelech one generation above Abiathar. The Ahimelech in 1 Chronicles 24:6 is one generation below him.

[Luke and the Gospel encounters](https://github.com/bentlema/terraform/pull/188) adds 19 records. The two Luke-only links through the proposed Cainan in 3:36 do not supply parent links. Preserve his genealogy review. Retain Levi’s identity hold in both Mark and Luke. Neither the high priests of Acts 5 and 25 nor the unnamed women of different anointing accounts should share portraits by role alone.

[Casiphia and the royal courts](https://github.com/bentlema/terraform/pull/189) adds 25 links. Distinguish the eleven positions in Ezra 8:16 from Iddo, the recipient. The three Elnathan mentions keep their positions without deciding identity by repetition. Keep Zechariah’s study under review. In Esther 7:9 Harbonah reports and Ahasuerus orders. Retain the chamberlain’s study separately from Harbona in 1:10. The alliance in Nehemiah 13:4 does not specify a family line.

[Prophetic roles](https://github.com/bentlema/terraform/pull/190) adds 14 relationships. Ezekiel 41:1–4 now carries both the prophet’s later vision review and the guide’s vision review. The second hold changes the number of single-person gaps by one. Do not substitute the measuring figure in Zechariah 2. The father in Daniel 11:6 is the southern king in the passage. No parent has been supplied for the daughter of women in 11:17.

[Chronicles](https://github.com/bentlema/terraform/pull/191) adds 35 links. The five sons in 1 Chronicles 2:6 supply ten sibling pairs. Keep Zimri distinct from Zabdi pending review and do not assign the later musicians’ likenesses to Ethan and Heman. Do not assign Ahlai to Jarha’s wife. In 2 Chronicles 31:13 ten overseers serve under both brothers. All ten now have local records, including a proposed study for Jehiel. Do not borrow the likeness from 29:14.

[Household roles](https://github.com/bentlema/terraform/pull/192) adds ten links. Both sons in 2 Kings 4 help their mother and one reports the supply exhausted. The father question remains open. In Judges 17 the Levite’s service in the household does not make him Micah’s child.

[Scene-only roles](scene-only-roles.md) records 21 cast IDs with 32 assignments outside the person graph. [Three additional links](https://github.com/bentlema/terraform/pull/194) retain Davidic descent without assigning Solomon’s face, the visit in Daniel 11:6 without a marriage and the warning in Revelation 2:18–21 without using the earlier queen’s portrait.

[Local assignments](https://github.com/bentlema/terraform/pull/195) adds six relationships. Three new adult studies bring the editorial register to 226 studies. They do not change the 3,387 verified production prompts or resolve the 35 roster gaps. The 85 proposed cast IDs remain outside the production roster.

| Passage | Local role | Scope |
|---|---|---|
| Nehemiah 11:21 | Ziha with Gispa at Ophel | The children of Ziha in Ezra 2:43 and Nehemiah 7:46 are a return-list heading. |
| Isaiah 20:1 | Tartan sent by Sargon | The envoy at Jerusalem in 2 Kings 18:17 has a different commission. Reserve the comparison. Adding the Ashdod role moves this draft out of the single-person shortlist. |
| 2 Chronicles 31:12–13 | Jehiel under Cononiah and Shimei | Keep him first among the ten overseers. Avoid transferring the Heman family relationship from 29:14. |

## Jesus Christ and the mountain accounts

The 227th editorial study preserves one identity and adds a separate transfiguration hold in Matthew 17:1–8, Mark 9:2–13, Luke 9:28–36 and 2 Peter 1:16–18. All four sections already had multiple outstanding people. The single-person shortlist is unchanged. Owner review remains required.

Keep the newborn in Matthew 1 and Luke 2 distinct from the young child in Matthew 2 and the twelve-year-old in Luke 2:41–52. Luke 2:40 and 2:52 use narration for growth. Keep the figure among the candlesticks and the rider in Revelation separate from the mountain treatment. These six treatments share one character record.

## Ezekiel’s visible signs

Two more studies bring the register to 229. Ezekiel 5:1–4 uses a shorn head and beard for the division of hair. The morning after the death in 24:18 and the explanation in 24:19–27 use the bound head covering and uncovered lips. The pot in 24:1–5 does not inherit that treatment. The bereavement portrait cannot show the shoes, so include them in the wider scene.

The shaving and explanation sections move off the single-primary shortlist. The preceding loss scene already needed both husband and wife. Use [validator 198](https://github.com/bentlema/terraform/pull/198) or later before packaging.

## Multiple stages in one section

Thirteen sections use multiple tokens for one person. Keep one entry in the reader and retain every pending stage in first appearance order. The export test checks all thirteen against the actual briefs. The selected primary alone cannot clear a change of age or condition.

| Section | Person | Pending stages |
|---|---|---|
| Judges 16:15-22 | Samson | captivity |
| 2 Kings 21:1-9 | Manasseh | adult |
| 2 Chronicles 24:1-3 | Joash | adult |
| 2 Chronicles 33:1-9 | Manasseh | adult |
| 2 Chronicles 34:1-7 | Josiah | youth |
| Psalms 105:16-23 | Joseph | youth, young-adult |
| Acts 7:9-16 | Joseph | youth |
| Acts 7:17-29 | Moses | infant, age-40 |
| Acts 22:1-5 | Paul | student, mature-ministry |
| Acts 22:6-16 | Paul | mature-ministry |
| Acts 22:17-21 | Paul | mature-ministry, young-adult |
| Acts 26:9-18 | Paul | mature-ministry |
| 2 Corinthians 11:30-33 | Paul | mature-ministry |

The [reader test](https://github.com/bentlema/terraform/pull/182) uses a synthetic Samson filter to exercise both directions of a link, including a single verse among several cards. The [CI check](https://github.com/bentlema/terraform/pull/183) runs it with Node. The fixture tests navigation only. For the actual birth scene in Judges 13:24–25 retain the newborn review and mother’s portrait. Verify real focus and scrolling in the authenticated browser after release.

## All 35 missing prompts

The [reader comparison paths](scene-links.md) now cover every primary guidance passage and its listed comparisons. The 12 lettering entries have two reference results each and no assigned cast. The 23 identity studies have 13 assigned appearances and 15 reference-only results. These counts are per entry and can overlap in a section.

The [study register](family-review.json) now covers the eight held people used in eleven drafts. The eldest servant spans Genesis 24. Abimelech, Phichol, Judith and Bashemath daughter of Elon occur in chapter 26. Mahalath appears in 28:6–9 and the interpreter in 42:18–24. Keep the Hebrew struck in Exodus 2:11 distinct in staging from the next day’s dispute. An identity study cannot authorize a new face.

The eight cast studies account for 13 appearances in 11 drafts. Keep the steward’s silver beard and umber mantle consistent through all five sections of Genesis 24 without naming him Eliezer. Abimelech appears twice. At the meeting in Genesis 26:26–33 reserve distinct positions for the ruler, Ahuzzath and Phichol. The two women in 26:34–35 each retain a separate study. Keep the possible name correspondences with chapter 36 open. The interpreter remains distinct from Joseph. Leave the Hebrew in Exodus 2:11 separate from both roles in verse 13.

The private audit checks every occurrence of each conditional study against its identity hold. A hold for age alone cannot satisfy this check. The other 15 study prompts remain outside the cast. All 23 remain editorial drafts.

Each of the 23 identity studies has short wording cues in [portrait guidance](portrait-guidance.json). The audit checks every cue against its cited KJV passage before comparing the study decision. The 23 studies now include 27 additional wording checks. The private audit rejects a missing comparison, a repeated verse within a study, reuse of its primary passage or a partial name. A wording match locates the role without deciding whether two listings share one face.

- Compare Adah and Bashemath through Elon, and Mahalath and Bashemath through Ishmael and Nebajoth. The russet and blue wraps are design choices for the two comparisons. They cannot establish identity.
- In 1 Chronicles 1:38–41 keep both Anah positions and both Dishon positions. Preserve Dishan as a separate spelling. Genesis 36:22 and 1 Chronicles 1:39 identify Timna as Lotan’s sister with different word order. Neither verse settles the duke label.
- In 1 Chronicles 1:44 Jobab reigns. His father Zerah receives no regalia. Compare Hur through Uri in 1 Chronicles 2:20 with the scene in Exodus 17:12 before sharing a likeness.
- The order Evi, Rekem, Zur, Hur and Reba agrees in Numbers 31:8 and Joshua 13:21. Neither list identifies Zur by his daughter. Keep the comparison with Numbers 25:15 open.

The other fifteen conditional roles cover the man in Lamech’s speech, Esau’s wife names, the repeated Anah and Dishon listings, Timna, the duke names, Zerah of Bozrah, Hur in Bezaleel’s lineage and Zur of Midian. Compare the proposed alternatives before choosing any individual reference.

Keep these twelve readings in genealogy lettering or group narration until their treatment is settled. No individual portrait is presumed.

- Genesis 10:4 — Kittim, Dodanim.
- Genesis 10:13–14 — Ludim, Anamim, Lehabim, Naphtuhim, Pathrusim, Casluhim, Caphtorim.
- Genesis 25:3 — Asshurim, Letushim, Leummim.

The parallel lettering check verifies eight matching names and one local variant in 1 Chronicles 1:7, 11–12. Keep Genesis Caphtorim and Chronicles Caphthorim. Both lists place the parenthesis after Casluhim. The three names under Dedan appear in Genesis 25:3. In 1 Chronicles 1:32 the branch stops at Dedan, and verse 33 takes up Midian. These checks concern the wording of the lists and leave portrait eligibility open.

A case-insensitive whole-word search of the 31,102 pinned verse bodies found 20 verse matches across the twelve exact roster spellings. All are in the genealogy lists. The following comparison terms were searched separately. Preserve the readings in each scene. Similar spelling alone does not settle identity.

| Comparison | KJV occurrences | Visual decision |
|---|---|---|
| Caphthorim | 1 Chronicles 1:12 | Keep the local spelling opposite Caphtorim in Genesis 10:14. |
| Chittim | Numbers 24:24, Isaiah 23:1,12, Jeremiah 2:10, Ezekiel 27:6, Daniel 11:30 | Use ships, coast or trade goods as the passage directs. Leave Kittim in the register. |
| Caphtorims | Deuteronomy 2:23 | Picture a people moving into the Avims’ villages. |
| Caphtor | Deuteronomy 2:23, Jeremiah 47:4, Amos 9:7 | Use a place label without fixing modern coordinates. |

See [coast and trade](scene-links.md#coast-and-trade).

[Jonadab’s kinship and the royal household](https://github.com/bentlema/terraform/pull/201) adds seven links. Record David as his uncle without attaching Jonadab to Mikloth’s son in 1 Chronicles 8:32.

## Which actions could help the most scenes?

Of 4,834 drafts, 645 have matching tracked cast, 2,213 have holds and 1,976 lack individual tokens. Among held drafts, 1,078 have just one outstanding identity. In 664 of those drafts the sole outstanding person has a checked production prompt and no cast member has a pending stage study. Those 664 sections involve 141 distinct people.

| First review candidates | Sections | Check before use |
|---|---:|---|
| Jesus Christ | 204 | Owner review only. Preserve separate newborn and childhood studies. |
| Ezekiel | 33 | Keep the shaving sign, bereavement and later temple vision under separate review. |
| Solomon | 30 | Separate accession from mature reign. |
| Jeremiah | 29 | Use the [dated roll and prison scenes](scene-links.md#jeremiah-and-the-fall-of-jerusalem) as anchors. Keep undated scenes open. |
| Hezekiah | 18 | Follow the [illness and recovery notes](scene-links.md#hezekiah-across-three-accounts) within the same likeness. |

The section counts identify where to review first. Untracked cast, age, framing or approval requirements can still prevent use. Do not submit jobs, promote studies or change approvals from this report.

## Reference overlap in uncatalogued casts

Judges 14:7 makes the woman a participant in Samson’s conversation. In 14:10 his father goes down to her before the feast. Judges 16:31 identifies his father as Manoah. In contrast, her father bars Samson’s visit in 15:1 and the Timnite is explicitly identified by marriage in 15:6. The two earlier drafts now require the Timnite woman’s portrait. Keep her younger sister offscreen in 15:2 because the father proposes a match without recording her presence. See [Judges relationship evidence](https://github.com/bentlema/terraform/pull/112).

The [treatment register](scene-treatments.md) assigns one visual approach to every section without individual tokens across all 66 books. The [open casting table](open-casting.md) covers all 30 unresolved sections. Other treatment choices can still require editorial review.

The audit joins exact inventory and registry verse anchors to unassigned sections, counting each section once. For the 1,976 sections, the private audit partitions exact matches into all, some or no selected IDs, and reports sections lacking an exact anchor separately. The local reader snapshot gives 80 with all exact matches selected, 7 with some, 53 with none and 1,836 without a reference. Refresh after any inventory or cast change. This index is sparse. It cannot determine who appears on screen.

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
- Genesis 46:8–25 uses 71 register studies plus a separate inset for Shaul’s mother across four family leaves. This count includes Er and Onan, who died in Canaan, and Joseph and his two sons in Egypt. Removing those five leaves 66. Adding Jacob and the three already in Egypt gives 70 in the household comparison of verses 26–27. Preserve the text’s explicit exclusion of the sons’ wives. Do not stage the full register as people travelling together or infer ages from primary portraits.

## Esau and Seir

Seven revisions add 39 selected people to existing casts. The number of matched drafts stays unchanged. [Parallel references](https://github.com/bentlema/terraform/pull/102) supplement 36 paternal links. The two accounts have different levels of detail.

| Passages | Editorial treatment |
|---|---|
| Genesis 36:4–5, 10–14 and 1 Chronicles 1:35–37 | Read the five sons under Esau. Keep the names of the wives local. Match Zepho and Zephi between Omar and Gatam. Genesis supplies Timna’s maternal role. The Chronicles list does not justify making her Eliphaz’s son. |
| Genesis 36:15–19 | Letter Korah under Eliphaz. Use Esau’s son only with Jeush and Jaalam. |
| Genesis 36:20–25 and 1 Chronicles 1:38–40 | Use the paired positions Hemam/Homam, Alvan/Alian, Shepho/Shephi and Ajah/Aiah within the same households. Leave the Timna, Anah and Dishon identifications open. |
| Genesis 36:26–28 and 1 Chronicles 1:41–42 | Keep Hemdan/Amram and the dependent group in lettering. Match Zaavan/Zavan and Akan/Jakan in Ezer’s line. Use Dishan’s Uz alongside Aran. |
| Genesis 36:40–43 and 1 Chronicles 1:51–54 | Match Alvah/Aliah by position between Timnah and Jetheth. Preserve all eleven titles. Keep four as lettering to avoid assuming a portrait from another list. Show the dukes separately from the eight reigns. |

These comparisons guide draft layouts. They do not change the production identity register or clear a pending study.

## Migration, blessing and burial

[Dashboard links](https://github.com/bentlema/terraform/pull/164) record the blessing of each son in Genesis 49:28 and the sons’ shared burial of their father in 50:12–13. Keep Joseph’s blessing in 48:15 alongside his later blessing. The two notices of Jacob blessing Pharaoh in 47:7,10 share one link.

Genesis 46:5–7 places Jacob in the travelling household. Eleven sons travel while Joseph is in Egypt. Genesis 46:26 excludes the sons’ wives from its count of 66 descendants. Verse 27 gives 70 for the whole house. Keep the count apart from the larger family register. Exodus 1:1–5 explicitly sets Joseph apart and gives 70. Stephen’s account in Acts 7:14 gives 75. The KJV passage does not supply five additional names to illustrate.

After Joseph’s briefing in Genesis 46:31–34, show the five brothers of 47:2 without identifying a subset by face. At the blessing in 48:13–20 retain the positions of the sons as Jacob crosses his hands. His right rests on Ephraim. Return to all twelve sons for chapter 49, using the sequence of the blessings rather than a reconstructed seating plan. In chapter 50 the little ones and livestock stay in Goshen during the burial journey. Keep the messenger of 50:16 unnamed.

## Joseph’s brothers on the grain journeys

Use the twelve sons in Genesis 35:22–26 as the family register. The brothers’ travel groups are reconstructed from the explicit numbers, detention and release. A cast entry applies to the whole section, including separate locations. It does not imply that everyone shares a single frame.

| Passage | Visible group and transition |
|---|---|
| Genesis 42:1–24 | Ten go down. Benjamin stays with Jacob. Joseph receives the ten, uses an interpreter and binds Simeon. |
| Genesis 42:25–38 | Nine travel home. Joseph gives orders in Egypt. Keep the traveller in 42:27 anonymous even though all nine are in the cast. |
| Genesis 43:15–25 | Nine return with Benjamin. Joseph’s steward brings Simeon out, restoring the eleven. |
| Genesis 43:31–34 and 44:6–13 | Use Reuben and Benjamin at the ends of the order. The meal and the search follow birth order. The cast token order is not a seating plan. |
| Genesis 44:30–34 and 45:1–15 | Keep Joseph in Judah’s appeal. After the attendants leave, retain Joseph and all eleven brothers. |
| Genesis 45:21–28 | Eleven return to Jacob. Joseph remains in Egypt. |

“Lad” in Genesis 43:8 and 44:33 describes Benjamin in his family context. Genesis 46:21 records his sons without giving his age on this journey. Keep the existing selected likeness and leave the exact age open.

## Genesis narrative review

Nineteen further revisions add 52 selected identities. Those two passes brought the count to 449 selected people. These additions develop existing scenes without releasing any portrait holds.

- Genesis 4:17–22 and 7:13 distinguish Cain’s family from Seth’s line and track all eight people entering the ark.
- Genesis 11:27–30 and 22:20–24 distinguish both Nahors. Keep Iscah separate from Sarai. Place Aram below Kemuel and Rebekah below Bethuel.
- Genesis 14:1–16 and 21–24 reverse the order of the two coalitions as the narrative moves to battle. Bela is the city also called Zoar. The king remains unnamed. Retain Abram’s three allies in the closing allocation.
- Genesis 15:2 and 24:50–61 keep Eliezer and the unnamed servant separate. Genesis 18:7 and 37:15–17 give the young man and the man at Shechem their explicit tasks. Joseph’s youth study remains open.
- Genesis 19:30–38, 20:14–18 and 21:15–21 use later family studies and time changes. Genesis 23:8, 26:34 and 41:45 use lineage insets for fathers named in the account. Genesis 32:16–20 stages the servants separately.

At that point fifteen selected Genesis identities lacked a cast reference. Review the parents and wife in the Edomite royal notices separately from the succession, revisit the four names under Dishon, and check the unnamed mothers and fathers for purely relational references. Do not stage people as present solely because their names occur.

## From Paran to the allotments

Thirteen revisions add 55 selected identities. Two more drafts have matching tracked cast. [Dashboard evidence](https://github.com/bentlema/terraform/pull/103) records twelve people sent by Moses.

- Numbers 13:3–17 names twelve scouts. The paternal register is a separate reference plate. Reuse Joshua for Oshea and Jehoshua. Follow the same group through the report and the outcome in Numbers 14:36–38. The two grape bearers remain unnamed.
- Numbers 13:22 puts Ahiman before Sheshai. Joshua 15:14 and Judges 1:10 reverse them and retain Talmai third. Preserve the different accounts of expulsion and death. The Arba and Anak studies identify the family.
- Numbers 32:41–42 distinguishes Jair and Nobah. Numbers 34:17–29 places Eleazar and Joshua above ten representatives. Keep the fathers of Shemuel and Pedahel separate despite their shared name Ammihud.
- Genesis 36:31–39 and 1 Chronicles 1:43–54 add five relatives outside the royal sequence. Genesis 38:2,11 identifies the fathers of Judah’s wife and Tamar. Genesis 46:10 identifies Shaul’s mother outside the count.

Seven selected Genesis identities remain outside casts. Genesis 20:12 distinguishes the mothers without identifying them by name. Keep them in the speaker’s account. Retain the four names in Genesis 36:26 as text pending the Dishon review. Leave Mezahab in lettering pending a decision on the two daughter clauses in Genesis 36:39.

## Levite households and inheritance

Fourteen revisions bring 51 more selected people into the registers. [Dashboard evidence](https://github.com/bentlema/terraform/pull/104) supplements 25 links.

- Exodus 6:16–25, Numbers 3:17–20 and 1 Chronicles 6:1–3,16–19 align Levi’s three branches. Keep Gershon/Gershom, Shimi/Shimei, Izhar/Izehar and Mahali/Mahli local. The shared father Uzziel supports Elzaphan/Elizaphan in Numbers 3:30. Distinguish the son of Parnach in Numbers 34:25.
- Numbers 1:5–15 supplies the twelve fathers in census order. Numbers 3:24 names Eliasaph son of Lael, distinct from Eliasaph son of Deuel. Leave the separate Amminadab question in 1 Chronicles 6:22 open.
- Numbers 16:1 and 26:8–11 place Dathan and Abiram under Eliab, alongside Nemuel in the later register. Do not include the fathers in the confrontation. The later account expressly preserves Korah’s children.
- Numbers 26:29–33, 27:1–4 and Joshua 17:1–4 trace the claim from Machir through Gilead, Hepher and Zelophehad. The sisters and Eleazar appear at both hearings. Moses hears the original claim and Joshua participates in the allotment. Preserve the different order of the sisters in Numbers 36:11. Do not resolve Jeezer and Abiezer from list position alone.
- Exodus 35:30–35 and Leviticus 24:10–12 use family insets for relatives who identify the participants. In Numbers 26:59 keep Jochebed’s mother unnamed.

## Royal lists and remaining selected portraits

Twenty-two revisions add 43 selected identities. Seven previously unassigned sections now have matching tracked studies. The [Jordan review](https://github.com/bentlema/terraform/pull/105) and [Midian review](https://github.com/bentlema/terraform/pull/106) add seven defeat links. These are source changes only.

- Numbers 20–21 and Joshua 12:1–6 distinguish Moses’ eastern campaigns from Joshua’s western list. The earlier king of Moab belongs in the recollection at Heshbon.
- Joshua 12:7–24 lists 31 western titles. Use 28 campaign studies. Leave Hebron as a title because Hoham dies in 10:23–26 and another notice of a king occurs in 10:37. Do not assume the Arad of Numbers 21:1 or the Shimron of Joshua 11:1 identifies the individual behind the later title. Debir rules Eglon in 10:3. The king at Debir in 10:38–39 has a separate ID.
- Numbers 31:8 and Joshua 13:21–22 place Zur between Rekem and Hur. Leave that entry as text. Cozbi’s father in Numbers 25:15 has his own reference. Balaam follows the royal list.
- Keep the Ethiopian wife in Numbers 12:1 separate from the three people called forward. Use no automatic alias. In Judges 11:1–2 distinguish Gilead’s wife from Jephthah’s mother.

### Fourteen selected studies outside the current cast

The [offscreen register](offscreen-review.json) accounts for all 14 selected identities outside the cast in this snapshot. The private audit checks that each anchor lands in exactly one section. It reports newly unreviewed selections, entries now in the cast and entries no longer selected. These last two categories can overlap. Check the inventory and the passage before changing a scene.

These are editorial choices for the snapshot. They do not revoke approvals or prevent later use.

| Reference | People | Treatment |
|---|---|---|
| Genesis 20:12 | Abraham’s and Sarah’s mothers | Retain the distinction in Abraham’s words. |
| Genesis 36:26 and 1 Chronicles 1:41 | Hemdan, Eshban, Ithran, Cheran | Preserve the group in lettering while the Dishon assignment remains open. |
| Genesis 36:39 and 1 Chronicles 1:50 | Mezahab | Keep the disputed parent line out of the portrait layout. |
| Exodus 12:29 | Pharaoh’s firstborn | Keep the night scene on the household’s response. |
| Numbers 9:6 | Unnamed deceased man | Follow the petitioners and their question. |
| Numbers 24:7,17 | Agag and Sheth | Preserve the comparison and oracle without identifying a particular visible person. |
| Joshua 15:6 and 18:17 | Bohan | Show the boundary stone. |
| Judges 8:19 and 9:1 | Gideon’s mother and Abimelech’s maternal grandfather | Keep the kinship statements in speech and household labels. |

Judges 10:1–5 and 11:1–11 retain the existing holds for Tola and Jephthah. Family references cannot clear those holds.

## Treatment review

[The first five books](scene-treatments.md) account for 309 drafts without tracked cast. The next twelve books account for another 171. The audit separates these 480 treatments and 556 in poetry and wisdom plus 532 in the prophets from 503 sections outside the current review. Four revised scenes gained approved references. The [reader filters](https://github.com/bentlema/terraform/pull/108) show the two editorial treatments for portrait gaps in the Whole Bible archive. These filters change neither family links nor ancestry calculations.

The [historical review](scene-treatments.md) adds twelve casts with pending requirements. Seven additional sections need just one existing prompt without a separate stage hold. Counts reflect the saved snapshot. No approvals have changed.

The [poetry review](scene-treatments.md) adds six casts with outstanding requirements. The audit compares the marked Psalm headings to the pinned text independently of the cast. A name in the heading alone does not grant a portrait assignment.

[The prophets](scene-treatments.md) add 17 newly assigned sections and one expanded prisoner scene. Three conditional Ezekiel studies bring the study count to 220. Their five appearances remain held and do not change the production roster.

## Reader stage detail

The optional schema 1 `stages` index uses book, chapter and inclusive range (repeat a single verse), then held person ID. Each ordered list preserves the study labels for that person. The six-field scene rows keep one link per person. In this snapshot 904 sections have 995 held person appearances and 999 stage labels. These counts overlap the broader portrait holds.

In Judges 16:15–22 the adult and captive resolve to a single Samson entry with captivity pending. In Acts 7:17–29 keep both infant and age forty for Moses. In Acts 22:1–5 retain student and mature ministry for Paul. A study label describes the pending illustration, without establishing a disputed identity or granting approval. Rebuild with the [compatible reader](https://github.com/bentlema/terraform/pull/113).

## Stephen’s account and the royal parallels

- Acts 7:21 recalls the rescue and adoption in Exodus 2:5–10. Reuse the approved daughter of Pharaoh from that passage. Hebrews 11:24 recalls the family designation Moses declined. Keep adoption distinct from birth parentage.
- The KJV reads “Jesus” in Acts 7:45. Stephen moves from Moses through entry into the land to David and Solomon. Joshua 1:1–2 places Joshua at the crossing and Joshua 18:1–3 connects him to the tabernacle at Shiloh. Retain the KJV wording and use Joshua’s entry-period study for the illustration. See [relationship evidence](https://github.com/bentlema/terraform/pull/114).
- Compare the twelve-year-old Manasseh and the two courts in 2 Kings 21:1,5 and 2 Chronicles 33:1,5. The adult framing is an illustration choice. Neither account dates every act. In 2 Chronicles 34:1–3 distinguish Josiah’s age at accession from his eighth and twelfth years of rule. In 24:1–3 avoid collapsing Joash’s accession and later household into a single moment.

## Exodus 2 continuity

Exodus 6:20 names Aaron and Moses. Numbers 26:59 adds Miriam as their sister and names both parents. First Chronicles 6:3 confirms the children of Amram. Use those [sibling links](https://github.com/bentlema/terraform/pull/115) in the family tree. The watcher in Exodus 2:4 and speaker in 2:7 represent one unnamed sister. Keep her provisional study outside automatic ancestry. Miriam is the leading candidate. The role does not establish another daughter.

The sister calls the mother. Pharaoh’s maid fetches the ark. Use separate tokens for the two actions. Keep the infant portrait before the interval in 2:10. The second newborn in 2:22 is Gershom, the son of Moses and Zipporah. His birth study does not replace the later portrait in 18:1–6. These changes add three pending appearances in sections already on hold.

## Midian and the appointment of judges

Exodus 4:20 says Moses took his wife and sons. Reuse the two sons identified in Exodus 18:2–6 and 1 Chronicles 23:14–15. Keep the date of Zipporah’s return to her father open. The singular son in Exodus 4:25 remains unnamed. Show only Zipporah in that passage. In 18:1–6 Moses receives the announcement before the greeting in verse 7. The shared cast for these sequences does not put Jethro on the road to Egypt.

[Family and counsel links](https://github.com/bentlema/terraform/pull/116) distinguish Jethro’s advice in Exodus 18:17–24 from Moses’ appointment of judges in verses 25–26. Deuteronomy 1:9–18 recalls the tribal selection, the four levels and the referral of hard cases. Keep Moses as the speaker there without adding Jethro to the scene.

## Pharaoh’s summonses

- Exodus 7:10,20 places both brothers before Pharaoh. In 8:16–19 the instruction to Moses and Aaron’s stroke precede the magicians’ admission to Pharaoh. In 9:10 both stand before Pharaoh, with Moses scattering the ashes. A shared section does not put everyone in the same shot.
- Exodus 8:8,25, 9:27, 10:16 and 12:31 name both brothers. The call in 10:24 names Moses. Distinguish these [summonses and the prayers](https://github.com/bentlema/terraform/pull/117). In 12:21 Moses calls the elders. The reference to both men in 12:28 recalls the command and does not require Aaron in the foreground.
- Preserve the warning in 10:28–29 and the night summons in 12:31. Leave the means of communication open. Keep the household response in 12:29–30 without assigning an age or staging the death of Pharaoh’s firstborn. Second Timothy 3:8 names opponents of Moses without assigning a particular action to either man in these scenes.
- Preserve the order of each song. Psalm 78:44–45 puts flies before frogs. Psalm 105:28–31 puts darkness before blood and frogs before flies. Exodus 7–10 supplies narrative context without rearranging either poem.

## Crossing and wilderness witnesses

Exodus 14:8–10 places Pharaoh in the pursuit. Psalm 136:15 explicitly names him with his host in the overthrow. Reuse his selected portrait for the approach, without inventing a close view of his last moments. Remove the previous poetry-only treatment for Psalm 136:10–16. Psalm 77:20 names Moses and Aaron as leaders. Exodus 15:20 identifies Miriam by her relationship to Aaron without requiring him in the timbrel scene.

[Wilderness evidence](https://github.com/bentlema/terraform/pull/118) distinguishes Aaron’s charge to preserve the manna from Joshua’s orders at Rephidim. Keep Hur on the hill with Aaron. Deuteronomy 25:17–19 recalls the attack on the weary rear of the company. That recollection does not require a portrait of the ancestor Amalek.

## Sinai and the priestly houses

Exodus 19:24–25 anticipates Aaron’s ascent. Exodus 24:1–2 gives the limits of approach and 24:9–11 shows the company ascending. Joshua rises with Moses in 24:13. Leave his stopping point open, with Aaron and Hur available to the elders. Only Moses is described entering the cloud. Joshua speaks again on the descent in 32:17.

Exodus 6:23 identifies both parents of the four sons. Compare Numbers 3:2–4 and 26:60–61 with 1 Chronicles 6:3 and 24:1–2. Use the earlier register for Nadab and Abihu. Neither lived to participate in the later division by lot. The sixteen and eight in 1 Chronicles 24:4 count heads of houses. Keep [descent distinct from direct parentage](https://github.com/bentlema/terraform/pull/119).

The father, office and colleague of Ahimelech agree in 2 Samuel 8:17 and 1 Chronicles 24:3,6. Keep him distinct from the father of Abiathar in 1 Samuel 22:20 and the Hittite in 26:6. The parallel list in 1 Chronicles 18:16 reads Abimelech. Preserve that spelling and defer assigning a likeness in that verse.

## Tabernacle craftsmen

Exodus 31:2,6 and 35:30–35 introduce the craftsmen. Moses calls both in 36:2. Exodus 38:21–23 distinguishes Ithamar’s accounting responsibility from the work of Bezaleel and Aholiab. Compare [their family links](https://github.com/bentlema/terraform/pull/120) with 1 Chronicles 2:19–20. Pair the selected Uri and Bezaleel portraits in that register. Leave Hur in lettering until the identification is reviewed. Do not substitute the portrait from Rephidim or Caleb son of Jephunneh.

Second Chronicles 1:5 names the maker of the altar in Exodus 38:1–7. Show Bezaleel during construction and reuse the altar alone at Gibeon. Exodus 40:31 includes Aaron’s sons in the washing. Their names follow Exodus 28:1 and 1 Chronicles 6:3.

## Ordination and the eighth day

Exodus 29 gives the instructions. Leviticus 8 recounts the ceremony. Use the sons named in Exodus 28:1 and Numbers 3:2–3 for the collective references to Aaron’s sons. At the first ram in Exodus 29:15–18 all five lay hands on the animal. The matching ceremony appears in Leviticus 8:18–21. Preserve the local order of each account, including where the sprinkling appears in Exodus 29:21 and Leviticus 8:30.

The [anointing and service links](https://github.com/bentlema/terraform/pull/121) distinguish oil poured on Aaron’s head from the sprinkling of the priests and garments. All four sons are called on the eighth day. Leviticus 9:9,12–13,18 describes their assistance collectively. Leave the division of work among them open. After the deaths in chapter 10, only Eleazar and Ithamar join Aaron in the instructions of 10:12–15.

## Leviticus speakers and witnesses

Use Moses and Aaron for the joint addresses in 11:1, 13:1, 14:33 and 15:1. Separate them from the people in illustrative cases. In 16:1–2 Moses receives the instructions for Aaron. In 16:17 the priest is alone. Keep the successor in 16:32 unnamed.

Leviticus 21:24 and 23:44 explicitly describe Moses communicating the instructions. Compare the [surviving sons](https://github.com/bentlema/terraform/pull/122) in 10:12 and the bread provision in 24:9. The inset for 24:10–12 identifies the accused through Shelomith, daughter of Dibri, and his unnamed Egyptian father. No family link to his opponent is stated. Keep the family inset separate from the later judgment.

## Numbers camp and census order

Numbers 1:5–15 names the representatives. The tally in 1:20–46 moves Gad to third. Use the order of the four standards in chapter 2 for the twelve offering days of chapter 7 and the march in chapter 10. At the collective gift in 7:1–9 leave wagon partners unspecified. Keep the two transport groups distinct from the Kohathites.

| Side and sequence | Tribal counts in order | Total |
|---|---|---:|
| East, first | Judah 74,600 · Issachar 54,400 · Zebulun 57,400 | 186,400 |
| South, second | Reuben 46,500 · Simeon 59,300 · Gad 45,650 | 151,450 |
| West, third | Ephraim 40,500 · Manasseh 32,200 · Benjamin 35,400 | 108,100 |
| North, fourth | Dan 62,700 · Asher 41,500 · Naphtali 53,400 | 157,600 |
| All four | Levites excluded from this count | 603,550 |

[Camp evidence](https://github.com/bentlema/terraform/pull/123) supports the Gad captain by name, tribe and position. Preserve Reuel in Numbers 2:14 and Deuel in 1:14, 7:42 and 10:20. Leave the father’s variation open. Do not use 2:14 to establish Deuel’s name or to connect this captain to the Midianite household. Numbers 3:24 names a different Eliasaph, son of Lael.

## Levite households and the two counts

| House | Position and chief | Males from one month | Service count, ages 30–50 |
|---|---|---:|---:|
| Gershon | West · Eliasaph son of Lael | 7,500 | 2,630 |
| Kohath | South · Elizaphan son of Uzziel | 8,600 | 2,750 |
| Merari | North · Zuriel son of Abihail | 6,200 | 3,200 |
| Arithmetic sum | | 22,300 | 8,580 |

**Open question.** Numbers 3:22,28,34 sum to 22,300. Verse 39 states 22,000. Preserve both readings. The text here gives no explicit reason for the difference of 300. Use the stated total in the redemption comparison. The 22,273 firstborn less 22,000 leaves 273. Five shekels each gives 1,365, matching verses 43,46–51. Show a collective handover without individual shares.

Numbers 3:32 places Eleazar over the chiefs. Numbers 4:16 describes his charge of sanctuary materials. Ithamar directs the Gershonite and Merarite loads in 4:28,33. Compare the [oversight and payment links](https://github.com/bentlema/terraform/pull/124). Keep the service counts in 4:36,40,44,48 distinct from the age twenty-five instruction in 8:24. The latter passage describes a change in duties at fifty. Leave any proposed explanation of the starting ages open.

## From the camp to Eshcol

Numbers 11:24–30 places Eldad and Medad in the camp. Avoid adding two extra elders to the stated seventy. The young man reports to Moses and Joshua objects afterward. In 12:11–13 Aaron pleads for Miriam and Moses prays for her. The comparison in 12:14 does not place their father at the tent.

[Delegation links](https://github.com/bentlema/terraform/pull/125) trace the twelve sent in 13:3–17 to the report before Moses and Aaron in 13:25–27. The father studies stay in the introductory register. The two bearers in 13:23 remain unnamed. Keep Caleb’s individual appeal in 13:30 distinct from Joshua and Caleb’s joint appeal in 14:6–9. A reporting link does not assign the adverse verdict to either man. Compare the outcome in 14:36–38.

Deuteronomy 1:37 and 42–43 retain Moses as the speaker. Keep the Amorites and the comparison with bees in 1:44. Numbers 14:45 names Amalekites and Canaanites. Preserve both descriptions at Hormah without merging the groups.

## Korah and the Reubenite households

Keep [the two family registers](https://github.com/bentlema/terraform/pull/126) distinct. Genesis 46:9 reads Phallu. Numbers 26:5–9 and 1 Chronicles 5:3 read Pallu. Retain that generation between Reuben and Eliab when reading the shorter wording in Deuteronomy 11:6. Nemuel appears in the register but is not included in the summons of Numbers 16:12. On appears in 16:1 without an explicit later fate.

Numbers 16:27 places Dathan and Abiram at their tent doors. Numbers 26:10 includes Korah in the swallowing but does not specify his position at the tents. Verse 11 preserves his children. Use Exodus 6:24 for their names in the register only. Do not add these sons to the incense bearers. Keep the 250 in 16:35 distinct from the 14,700 in 16:49. Psalm 106:16–23 moves from the rebellion to the earlier calf episode in its own sequence.

## Meribah and the two successions

Exodus 17:5–7 directs a stroke at Horeb. Numbers 20:7–13 directs speech to the rock at Kadesh and records two strokes. Keep these accounts distinct. Compare Numbers 27:12–14, Deuteronomy 32:48–52 and Psalm 106:32–33.

**Open geography question.** Numbers 20:22–29, 33:37–39 and Deuteronomy 32:50 name Mount Hor. Deuteronomy 10:6 names Mosera. Retain each passage’s language. Do not assign a common coordinate or silently reorder Moseroth and Benejaakan in Numbers 33:30–33. Reuse the southern Canaanite ruler from Numbers 21:1 in the parallel notice of 33:40. Keep Joshua 12’s title separate.

The [two successions](https://github.com/bentlema/terraform/pull/127) involve different actions. Moses transfers Aaron’s garments to Eleazar on Mount Hor. Moses later lays hands on Joshua before Eleazar. Numbers 34:16–18 assigns the two men a joint responsibility fulfilled in Joshua 14:1 and 19:51.

## Balaam and Balak across the accounts

Numbers 22–24 separates the summons by envoys, the road encounter and the meeting near Arnon. Keep the fathers in the introductory genealogy, the angel design under review and the successive altar sites distinct. Numbers 31:8 precedes Moses’ account in 31:16. Use his narration for the counsel at Peor. The altar instructions in 23:1–3 and the teaching in Revelation 2:14 are separate actions.

Deuteronomy 23:4–5, Joshua 24:9–10 and Nehemiah 13:1–3 recall the attempted curse and blessing. Use inset portraits during recitation. Keep the assembly in its own period. Compare Micah 6:5, 2 Peter 2:15–16 (Bosor), Jude 11 and Revelation 2:14 (Balac). Retain the KJV forms in lettering and reuse the existing identities.

Open for review — Joshua 24:9 describes war while Jephthah asks whether Balak ever fought Israel in Judges 11:25. Hostile action through hiring Balaam could differ from direct combat. Preserve each speaker’s wording and leave a battlefield encounter unillustrated. See [reader evidence](https://github.com/bentlema/terraform/pull/128).

## Census portraits and inheritance

The twelve counts follow the register order in Numbers 26:7, 14, 18, 22, 25, 27, 34, 37, 41, 43, 47 and 50. Their sum is 601,730 (verse 51). Keep the 23,000 in verse 62 separate because the Levite count begins at one month and excludes them from the inheritance tally.

Use [Joseph’s sons](https://github.com/bentlema/terraform/pull/143) as portrait headings (Genesis 41:50–52, Numbers 26:28). The six sons of Gilead in 26:30–32 and the three sons of Ephraim in 26:35 form separate sibling groups. Keep Eran beneath Shuthelah. First Chronicles 7:20–21 repeats Shuthelah after Zabad, with two Tahath positions earlier. Retain the sequence in lettering. Do not equate Tahan in 7:25 with the census entry on name alone.

Open question — Genesis 46:21 lists Ard and Naaman among Benjamin’s sons. Numbers 26:40 places them under Bela. First Chronicles 8:1–5 names Addar and Naaman under Bela, while 8:7 has a further Naaman entry. Broader descent wording could explain a difference of level. Keep the local groupings without equating Addar with Ard or merging the Naaman entries.

Use Genesis 46:10–17, 24 alongside Numbers 26:12–27, 42–51 as family registers. Those likenesses identify ancestral branches. They do not place the ancestors among the men being counted. Distinguish Judah’s Zerah from the Simeonite name and keep Hezron under Pharez here. Preserve uncertain spelling correspondences in lettering.

Genesis 46:17 and 1 Chronicles 7:30 name Serah as sister in Asher’s family. Numbers 26:46 places Sarah under that same father alongside the same Beriah branch. Use [Asher’s daughter](https://github.com/bentlema/terraform/pull/130) and retain Sarah on this leaf. Never substitute Abraham’s wife.

For [Zelophehad’s daughters](https://github.com/bentlema/terraform/pull/129), distinguish the sisters’ petition in Numbers 27 from the family heads’ concern in Numbers 36. Keep the five individual marriages unpaired. Joshua 17:1–6 reports ten portions for Manasseh without assigning ten to the sisters. First Chronicles 7:15 confirms daughters but leaves the wording about the second open. Do not infer a new parent from that phrase.

## Asher’s household

[Eight sibling lists](https://github.com/bentlema/terraform/pull/148) add 78 pairs. Genesis 46:17 identifies Serah beside her four brothers. In Numbers 26:44–46 keep Jimna and Jesui in lettering. The number of names differs across lists. Keep Imnah, Isuah and Ishuai in 1 Chronicles 7:30 without forcing the names into the two census positions.

| Passage in 1 Chronicles | Composition and identity limits |
|---|---|
| 7:31–33 | Retain Malchiel’s father wording for Birzavith. Under Heber place Japhlet, Shomer, Hotham and their sister Shua. Follow Japhlet to Pasach, Bimhal and Ashvath. |
| 7:34–35 | Keep the sons of Shamer together and the sons of Helem together. Leave the possible Shomer and Shamer correspondence open. The Shamer of the Levite genealogy in 6:44–47 supplies no portrait here. |
| 7:36–37 | The sentence runs across the verse break. Suah heads Zophah’s eleven sons. Do not reuse Shua of verse 32. Keep one household across the two lines of lettering. |
| 7:38–40 | Ara ends Jether’s list and Arah starts Ulla’s. The tally of 26,000 closes the Asher register. |

## Reading closing family headings

[Seven reviewed lists](https://github.com/bentlema/terraform/pull/149) supply another 286 pairs. In 1 Chronicles 8:14–27 read the household name at the end of each group before assigning names from the preceding verses. Keep the five groups in verse order. There are nine names under Beriah, seven under Elpaal, nine under Shimhi, eleven under Shashak and six under Jeroham. Preserve the repeated names in their respective groups. The children can be linked as siblings even when their father has no matching inventory entry.

In 1 Chronicles 25:4–5, Heman’s fourteen named sons supply 91 pairs. Preserve the three unnamed daughters as a group. In verse 3 keep the written six beside the five named sons of Jeduthun. Do not supply a sixth name from the later lots.

In Esther 9:7–10 Haman’s ten sons supply 45 pairs. Preserve the order across three lines of three, three and four names. End on the report of the untouched spoil.

## Benjamin’s registers

[Benjamin’s family links](https://github.com/bentlema/terraform/pull/147) preserve each local grouping. Reuse Benjamin, Bela and Ashbel as family headings in Numbers 26:38–40 and 1 Chronicles 8:1–2. Genesis 46:21 spells the first name Belah. Use Bela and Becher in 1 Chronicles 7:6 with Jediael in lettering. No inference about Ard or Naaman follows from matching Bela.

In 1 Chronicles 7:7–11 keep the five sons under Bela, nine under Becher and seven under Bilhan. Each of the first two lists contains a Jerimoth. Keep the two positions separate. Bilhan’s son Benjamin remains in the lower generation. The figures 22,034, 20,200 and 17,200 belong to the respective houses. The three linked names Abihud, Abishua and Ahoah in 8:3–5 represent only part of Bela’s second list. Preserve both Gera positions without deciding whether the name repeats one individual.

## Unnamed groups and repeated names

[Six family groups](https://github.com/bentlema/terraform/pull/155) add 46 sibling links. [Thirty-one further Chronicles groups](https://github.com/bentlema/terraform/pull/156) add 63. The graph connects existing records only. It does not name unnamed figures or establish birth order from study numbers.

| KJV passage | Editorial treatment |
|---|---|
| Acts 19:13–20 | Count seven sons of Sceva. The passage identifies their father without placing him in the house. Keep the escape offscreen. The valuation belongs to the later public burning of books. |
| Acts 21:8–11 | Preserve Philip’s four unnamed daughters. Leave the content of their prophecy open. Agabus arrives after many days and performs the sign with Paul’s girdle. |
| Mark 15:21 and Ruth 1:2–5 | Alexander and Rufus identify Simon without accompanying him in the shot. Mahlon and Chilion travel with their parents before the later losses. |
| Numbers 13:22 and Joshua 15:14 | Ahiman comes first in Numbers, Sheshai first in Joshua. Keep the three identities across the changed order. |
| 2 Chronicles 21:1–4 | Preserve both Azariah positions in verse 2. No sibling edge between the two mentions. Keep their personal identification open. |
| 1 Chronicles 2:27–33, 4:15 and 7:18 | Keep Ram’s children separate from Onam’s line. Caleb’s grandson Kenaz belongs under Elah. Preserve the three names under Hammoleketh without resolving her brother’s identity here. |
| 1 Chronicles 8:35, 9:41 and 25:2 | Preserve Tarea and Tahrea locally. Keep all four names under Asaph in the text even though only three are linked in that household list. |

[Gibeon household](https://github.com/bentlema/terraform/pull/157) adds 36 sibling pairs among nine registered children. Compare 1 Chronicles 8:29–32 with 9:35–38. Keep the tenth position, Ner, in lettering pending identification. Preserve Zacher and Shimeah in the earlier list and Zechariah and Shimeam in the later one. Do not attach Saul to the Kish named beside Zur.

## Royal households and public offices

[Ten reviewed households](https://github.com/bentlema/terraform/pull/154) add 207 sibling pairs. These links record named members of each register without claiming the lists are exhaustive.

| Passage | Direction |
|---|---|
| 1 Samuel 1:3 and 8:1–4 | Eli’s sons Hophni and Phinehas serve as priests at Shiloh. Samuel’s sons Joel and Abiah judge at Beersheba. Keep the two offices and generations apart. |
| 1 Samuel 14:49–50 and 2 Samuel 21:7–8 | Distinguish Saul’s children from the office of Abner. The spared Mephibosheth is Jonathan’s son. The man paired with Armoni is a son of Saul and Rizpah. |
| 1 Samuel 17:12–14 and 1 Chronicles 2:13–15 | Samuel counts eight sons. Chronicles names seven and gives David the seventh position. Preserve each reading. Do not invent a missing name or infer why the totals differ. |
| 2 Samuel 3:2–5, 5:13–16 and 1 Chronicles 3:1–9, 14:4–7 | The Hebron lists place Abigail’s son second under the readings Chileab and Daniel. Preserve the local names. Samuel names eleven Jerusalem births. Both Chronicles lists contain thirteen positions. Retain the repetitions within each list without using name similarity to assign another portrait. |
| 2 Samuel 6:3 and 1 Kings 4:3, 16:34 | Keep Uzzah and Ahio with the cart. Distinguish Shisha’s two scribes from the recorder. Hiel’s firstborn and youngest belong at separate stages in the rebuilding of Jericho. |
| 2 Kings 19:37 and Isaiah 37:38 | The two attackers depart for Armenia. Their brother Esarhaddon succeeds Sennacherib. |
| 2 Chronicles 11:18–22 and 12:16 | Preserve the uncertainty about the first three children’s mother. The text names four children of Maachah. Keep the seven named people within the larger household totals. |

## First Chronicles household registers

[Twelve household lists](https://github.com/bentlema/terraform/pull/153) add 162 sibling pairs. These relationships follow the named children in each passage. They supply no identification for an unnamed mother or child.

| KJV passages | Review decision |
|---|---|
| 2:25–26, 47 | Keep the five names in verse 25 together. Atarah is explicitly Onam’s mother. Jahdai’s sons form a separate list. |
| 3:22–24 and 25:3 | Both Shemaiah and Jeduthun have five written names beside a count of six. Preserve each count and leave its explanation open. Elioenai’s seven sons are all named. |
| 4:5–7, 16, 20 | Ashur’s children share a father across two maternal lines. Keep Jehaleleel’s Ziph and Ziphah separate. End Shimon’s list at Tilon. |
| 5:13–14 and 7:19 | Abihail’s son Michael and the Michael above Gilead occupy different generations. Keep Shemida’s son Shechem distinct from the son of Gilead in Numbers 26:31. |
| 8:8–11, 38 and 9:44 | The seven names under Hodesh precede Hushim’s two. Both Azel lists give the same six names in order. Reuse the six identities. |

Compare 2:3–5 with 4:1 and 4:21. Genesis 38:6–11 records the death of Judah’s son Er while Shelah was still young. The son of Shelah called Er belongs with Laadah. Keep the second Er in lettering. In 4:24 use the Simeon heading to distinguish Zerah from Judah’s son. Retain Jarib as written.

Compare Genesis 46:13, 21, 24 and Numbers 26:23–24, 35, 48–49 with 1 Chronicles 7:1–13. Keep Becher of Benjamin separate from Becher of Ephraim. The [Issachar review](https://github.com/bentlema/terraform/pull/146) distinguishes parallel list positions from personal identification.

| House and position | Genesis 46 | Numbers 26 | 1 Chronicles 7 | Treatment |
|---|---|---|---|---|
| Issachar 1 and 4 | Tola, Shimron | Tola, Shimron | Tola, Shimron | Reuse the two portraits. |
| Issachar 2 | Phuvah | Pua | Puah | The same father, order and flanking names support a correspondence. Preserve local lettering in the later lists. |
| Issachar 3 | Job | Jashub | Jashub | The later lists agree. The third position alone does not settle whether Job is Jashub. |
| Naphtali 1 and 4 | Jahzeel, Shillem | Jahzeel, Shillem | Jahziel, Shallum | Match Genesis and Numbers. Preserve the Chronicles forms as lettering pending review. |
| Naphtali 2 and 3 | Guni, Jezer | Guni, Jezer | Guni, Jezer | Reuse both portraits in all three registers. |

Judges 10:1 gives the judge Tola a different father, Puah son of Dodo. Keep that household distinct from Issachar’s sons. Neither the midwife of Exodus 1:15 nor Jashub of Ezra 10:29 supplies a likeness here.

In 1 Chronicles 7:2–5, retain the six named sons of Tola and four named sons of Izrahiah. Leave open whether the written five includes Izrahiah. The 22,600, 36,000 and 87,000 figures describe differently scoped groups. Display them separately without summing them.

[Merari’s household](https://github.com/bentlema/terraform/pull/131) uses the Mahali of Exodus 6:19 as Merari’s son Mahli in Numbers 3:20 and 1 Chronicles 6:19, 23:21 and 24:26. Mushi’s son in 23:23 belongs one generation lower. Keep the parallels at 6:47 and 24:30 visible for identity review. The marriages in 23:22 identify households only. The older David study remains required at 23:6.

## Levite cities and family headings

In Numbers 35:1–8 Moses receives the command in Moab. Keep the two measurements separate and show six refuge cities within the total. Joshua 21:4–8, 19, 26, 33, 40–41 gives 13 cities to Aaron’s branch, 10 to the rest of Kohath, 13 to Gershon and 12 to Merari. Check the sum of 48 against Numbers 35:6–7 and compare 1 Chronicles 6:54–63. Use ancestral portraits in the legend. At Shiloh the request goes to Eleazar, Joshua and the tribal heads.

Keep Hebron the city distinct from Kohath’s son. Joshua 21:11–13 and 1 Chronicles 6:55–56 distinguish the priests’ city and pasture from Caleb’s fields and villages. Retain Beeshterah at Joshua 21:27 and Ashtaroth at 1 Chronicles 6:71. Leave exact site equivalence and reconciliation of the lists for map review.

The Gershom heading in 1 Chronicles 6:16–17, 62, 71 belongs to Levi’s son, called Gershon in Genesis 46:11 and Joshua 21:6. In 1 Chronicles 23:14–17 Gershom belongs to Moses with Eliezer as in Exodus 18:2–4. Follow [the three sibling groups](https://github.com/bentlema/terraform/pull/132) at 1 Chronicles 23:6, 12, 19. Compare the ordered four in 24:23 and preserve the supplied wording there.

## Musicians, gatekeepers and treasury custody

First Chronicles 16:37–43 distinguishes service before the ark from service at Gibeon. Keep Heman and Jeduthun together at the latter. The two mentions of Obededom in verse 38 need no identity decision for this scene.

First Chronicles 25:3 states six but lists five names. Preserve both observations. Verse 17 assigns the tenth lot to Shimei without naming his father there. Leave his placement open. The 288 instructed singers in verse 7 agree with 24 groups of twelve, but verse 9 passes from Joseph to Gedaliah before giving a count. Preserve the wording of each lot.

The [gatekeeper groups](https://github.com/bentlema/terraform/pull/133) distinguish the firstborn sons in 26:2–5 from Simri’s appointment in verse 10. Keep the four direct names and the additional brethren in verse 7 distinct. Avoid choosing a firstborn for Hosah or assigning Elihu and Semachiah a father. The directional diagram follows verses 14–18 without reconstructing an exact floor plan.

Compare 23:7–8 with 26:21–22. The former groups Jehiel, Zetham and Joel under Laadan. The latter places Zetham and Joel under Jehieli. Retain both readings for review before linking the generations. Use 23:15–17 and 26:24–25 to identify the two branches of Moses. Keep the treasurer Shebuel distinct from Heman’s son in 25:4. Keep Shelomith son of Zichri distinct from the Izharite in 23:18. Verse 28 names earlier donors without placing them together in the treasury.

At Josiah’s Passover in 2 Chronicles 35:10–19, verse 15 attributes the order to earlier leaders. Compare 2 Chronicles 5:12 and 1 Chronicles 25:1–8. Reuse the three music portraits in a historical inset. The descendants of Asaph and the porters keep their stations while others bring their portions. The adult Josiah study remains on hold.

## Priestly divisions and the announcement to Zacharias

Use this lettering order from 1 Chronicles 24:7–18. Verse 19 supplies the ancestral heading of Aaron. Verses 4–6 give sixteen heads from Eleazar and eight from Ithamar without identifying the branch of every numbered lot.

| Verse | First entry | Second entry |
|---|---|---|
| 7 | 1. Jehoiarib | 2. Jedaiah |
| 8 | 3. Harim | 4. Seorim |
| 9 | 5. Malchijah | 6. Mijamin |
| 10 | 7. Hakkoz | 8. Abijah |
| 11 | 9. Jeshua | 10. Shecaniah |
| 12 | 11. Eliashib | 12. Jakim |
| 13 | 13. Huppah | 14. Jeshebeab |
| 14 | 15. Bilgah | 16. Immer |
| 15 | 17. Hezir | 18. Aphses |
| 16 | 19. Pethahiah | 20. Jehezekel |
| 17 | 21. Jachin | 22. Gamul |
| 18 | 23. Delaiah | 24. Maaziah |

Compare Abijah in 24:10 with Abia in Luke 1:5. Keep the local spelling in each register. The course identifies Zacharias’s service. Luke 1:8–10 describes a separate drawing for incense duty. Leave the calendar date open. Elisabeth’s descent from Aaron is explicit. No intermediate generations are supplied. See [reader evidence](https://github.com/bentlema/terraform/pull/134).

Daniel 8:16–18 and 9:21–23 link Gabriel’s two appearances. Luke 1:19 and 26 name the messenger in both announcements. Reuse the identity without extending it to the unnamed voice by Ulai or the unnamed angel in Matthew 1:20. Preserve the difference between the earlier questions and Gabriel’s responses. At Luke 1:57–66 retain the newborn hold, Elisabeth’s spoken choice and Zacharias’s written confirmation in that order.

## The presentation and the Passover visit

In Luke 2:21–24 mark the eighth day separately from the presentation after purification. Compare Exodus 13:1–2, 12 for the firstborn and Leviticus 12:1–8 for the timing and offerings. Luke allows either pair of birds. Do not show four birds or add a lamb. Use Matthew 1:21, 25 for Joseph’s naming role.

Luke 2:25–35 distinguishes Simeon blessing God, blessing Joseph and Mary, and speaking directly to Mary. At 2:36–38 Anna’s father is Phanuel. Aser identifies the tribe. Use the [Asher link](https://github.com/bentlema/terraform/pull/135) only for a register inset. Retain the KJV wording on widowhood without calculating an exact age. Keep Anna’s late husband offstage.

The shepherds find a babe in a manger in Luke 2:16. Matthew 2:11 shows the visitors entering a house. Keep separate studies and leave elapsed time open. Luke 2:39 summarizes the return to Nazareth. Preserve Matthew 2:13–23 in its own sequence without inserting extra encounters in Luke.

Luke 2:41–52 requires the twelve-year-old study. Keep the day’s journey and the finding after three days as reported. Avoid adding the intervals into a new total. Preserve Mary’s question and the reply to both adults. The household language and submission in verse 51 do not alter Luke 3:23.

## John at Jordan and the two hearers

Matthew 3:3 identifies the wilderness voice with John. John 1:23 gives his own use of Isaiah 40:3. Preserve Esaias in the Gospel lettering. Luke 3:2 names Zacharias as father. Use the father in a register margin without placing him beside the adult preacher.

| Passage | Scene direction |
|---|---|
| Matthew 3:13–17 | Preserve the objection and answer, then the declaration about the Son. |
| Mark 1:9–13 | Retain Nazareth, the direct address and immediate transition to the wilderness. |
| Luke 3:19–22 | Close the account of Herod’s actions separately. Show Jesus praying at the opening of heaven. Avoid inferring an imprisonment date from the order of these verses. |
| John 1:28–42 | Keep the testimony retrospective. Separate the next day in verse 29 from the following day in verse 35. Only Andrew is named among the two hearers. |

[Reader links](https://github.com/bentlema/terraform/pull/136) distinguish the two hearers from Simon, whom Andrew brings later. Mark 6:17 describes Herod’s marriage to Herodias. Matthew 14:3–4 and Luke 3:19–20 preserve the rebuke and imprisonment. Keep Philip the husband and Philip the tetrarch separate pending evidence.

John 3:14 looks back to Numbers 21:4–9. The well at Beer in Numbers 21:16–18 is a separate episode. John 3:22–30 places the work near Salim before John was imprisoned. Follow John 4:1–2 when showing who performed baptisms in Jesus’s company.

## Fishing partners and the Zebedee household

Keep the [parallel evidence](https://github.com/bentlema/terraform/pull/137) attached to the specific action in each passage. Andrew’s earlier encounter in John 1:35–42 does not put him in the named cast of Luke 5. The identity of the second hearer remains open.

| Passage | Visual distinction |
|---|---|
| Matthew 4:18–22 and Mark 1:16–20 | Simon and Andrew cast. James and John mend. Mark includes hired servants remaining with Zebedee. |
| Luke 5:1–11 | Jesus teaches from Simon’s ship. The net breaks, both ships begin to sink and the partners return to land. |
| Matthew 13:47–52 | The sorting on shore is a comparison. Leave the workers anonymous. |
| John 21:1–14 | Jesus stands ashore. The net remains intact. Five disciples are identifiable by name or family and two are unnamed. The beloved disciple is one of the seven. Leave his exact identity open. |

Matthew 20:20–24 gives the opening request to the mother with her sons present. Mark 10:35–41 gives the request to James and John. Preserve the speakers in each account without inventing a private conversation or identifying their mother as Salome. Both accounts turn to service and ransom.

John 1:42 gives Jona and John 21:15–17 uses Jonas in the address to Simon. Preserve the local forms for the father of Simon. Leave Andrew’s paternal link open. The renewed call in John 21:19, 22 belongs after breakfast. Verse 23 expressly corrects the rumour about the other disciple.

## Bread, witnesses and the supper

| Passage | Provisions and people | Remains |
|---|---|---|
| 2 Kings 4:42–44 | Twenty barley loaves and ears in the husk for a hundred men. Keep the bearer and the questioning servitor distinct in the narration. | Unnumbered |
| Matthew 14:13–21, Mark 6:35–44, Luke 9:10–17, John 6:1–15 | Five loaves and two fishes for about five thousand men. Matthew also mentions women and children. John supplies the barley, lad, Philip and Andrew. | Twelve baskets |
| Matthew 15:29–39 and Mark 8:1–9 | Seven loaves and a few small fishes for four thousand after three days. Retain Mark’s approximation and Matthew’s additional women and children. | Seven baskets |

Matthew 16:9–12 and Mark 8:19–20 recall both events separately. Preserve the answers in Mark. Mark 6:40 gives hundreds and fifties while Luke 9:14 specifies fifties. Keep the two hundred pennyworth as a proposed expense in Mark 6:37 and an estimate of insufficiency in John 6:7. Avoid staging a purchase.

In John 6:31–32 show Moses in the recalled wilderness scene from Exodus 16:14–18. Moses identifies the giver. Distinguish ordinary spoiled leftovers from the sabbath provision of Exodus 16:22–24.

The [reader evidence](https://github.com/bentlema/terraform/pull/138) traces the disciple at supper through John 13:23–26, 19:26–27, 20:2–8 and 21:7, 20. Keep the name unresolved. The home arrangement with Mary supplies no biological link. Compare John 6:71, 12:4 and 13:2, 26 for the father of Judas. Do not substitute Simon Peter.

## Review of instructions and remembered households

Of 111 sections with all exact inventory matches selected in the previous snapshot, 21 gained a cast. Twenty match approved portraits. Joshua 20:1–6 requires the older Joshua study. At that checkpoint the remaining 90 included two reviewed sections deliberately left anonymous. A separate check of direct instructions in the KJV found 18 additional sections without exact inventory anchors. All 18 use selected portraits, giving 38 additional cast matches across the two checks. These counts describe the local reader snapshot.

- Exodus 2:23–25 names Abraham, Isaac and Jacob in that order. Leviticus 26:42 reverses the sequence. Use a covenant inset in both and avoid identifying the dying king from an inventory match alone.
- In Leviticus 2:1–3 and 3:1–5 keep the priests anonymous. Aaron’s sons are described collectively. In 6:8–9, 17:1–2 and 22:1–2 Aaron is an addressee. In 7:31–34 label his household’s portion separately from the officiating priest’s share.
- Use Moses at the opening or closing notice of the commands. Keep him separate from the priest, debtor, borrower and other illustrative roles. In Numbers 10:1–10 the sons of Aaron sound the trumpets. Do not cast Aaron as the trumpeter.
- Deuteronomy 24:9 recalls Miriam. Use Numbers 12:14–15 for the separate memory of her exclusion. Joshua 20:1–6 recalls the charge through Moses. Compare Numbers 35:9–15, 22–28 for the difference between refuge, judgment and return.

## Joshua map and memorial review

All 23 previously unassigned sections were checked. Four now match selected portraits. Joshua 11:16–23 and 24:29–33 remain held for the mature and older Joshua studies respectively. The other 17 retain maps, objects or collective scenes. Ten of those 17 have exact inventory matches, chiefly tribal headings and place names.

- Joshua 3:16 says the water rose very far from the city Adam in the KJV. Do not locate the heap at Adam or cast the man Adam. Keep the crossing opposite Jericho.
- The eastern grants in 13:8–14 and 24–33 recall Moses and former kings. Use Manasseh and Machir for the explicit genealogy in 13:31. Keep the towns of Jair collective. Compare [the reader references](https://github.com/bentlema/terraform/pull/139).
- The stone of Bohan is approached upward in 15:6 and downward in 18:17. Keep the landmark consistent without promoting the uncertain parent link. Preserve the stated totals in chapter 15 and leave exact reconciliation of the southern names open. In 19:47 Dan’s name explains the city’s renaming. Use the ancestor only beside that explanation.
- Compare Joshua 24:29–31 with Judges 2:6–10. Preserve Timnathserah and Timnathheres locally, both north of Gaash. In 24:32 distinguish the town of Shechem from Hamor’s son and the sons who sold the ground. Genesis 33:19 says money and Joshua says silver. Preserve both readings. Verse 33 identifies the hill with Phinehas without placing him at either earlier burial.

### False title matches found during review

The king of Bela belongs at Genesis 14:2, 8, where the city is also called Zoar. Exclude Psalms 5:2, Isaiah 6:5, Jeremiah 46:18, Zechariah 14:16, Matthew 25:34, Luke 23:2 and John 19:14 from his cast suggestions. The shared title King cannot identify the speaker or subject as the ruler of Bela. The raw overlap figures above still include the original inventory references. The compiler already corrects these references. The local inventory predates that correction.

### Reconciled scene suggestions

The offline audit keeps `unassigned_reference_overlap` for comparison. Use `reviewed_reference_overlap` for triage. Among 1,976 sections without individual cast assignments, 78 have only selected portraits in the reference matches, seven have mixed matches, 53 have only unselected matches and 1,838 have no match. A reference alone never establishes presence. The [138 casting decisions](cast-review.md) retain the existing compositions, including the offscreen burial in Deuteronomy 34 and the distant household in Galatians 4.

[Lookup corrections](lookup-review.json) record the set differences between the older catalog and the reviewed compiler output for ten identities. Besides Bela, Psalm 83:9 moves to the Jabin in Judges. Ezra 7:2–3 follows the later priestly line. The Mattaniah and Hashabiah exclusions prevent unsupported identifications in 2 Chronicles 20:14 and Nehemiah 11:15. Registry evidence remains separate.

To refresh, verify the six intake shards against SOURCE_SHA in tools/image_gen/bible_prompts.py. Compare catalog anchors by ID with the cited output of reviewed_references after reviewed_returns, skipping question rows. Check additions and removals against this file before reuse. The pass covered 3,099 source rows and 2,950 reviewed identities. Reapplying these corrections is idempotent. Expect stale_lookup_rows to fall from ten to zero after a verified inventory refresh. This audit does not publish a catalog or establish the live dashboard version.

## Judges and the unnamed priest

All 15 previously unassigned Judges sections were reviewed. Ten retain group, map or object treatments. Judges 3:1–6 can use Moses in a historical inset. Caleb at 85 and the older Joshua remain held in chapters 1 and 2. Two song sections need Sisera, including the previously matched Jael scene. This offsets the newly matched Moses scene. The young Levite in 18:27 remains a proposal. See [reader evidence](https://github.com/bentlema/terraform/pull/140).

- Judges 1:10 names the three sons in the account of Judah. Verse 20 and Joshua 15:14 describe Caleb driving them out. Use one family register and retain both accounts without adding a second confrontation.
- Keep the identity of the angel in Judges 2:1–5 open. Use Sisera in the recollection of 5:20. Judges 4:19 and 5:25 distinguish water requested from milk given. Keep the dish in the poem and the tent covering in the narrative.
- Judges 17:5 distinguishes Micah’s son from the Levite hired in 17:7–12. The young man’s voice and employment in 18:3–4 link him to that household. Verses 18–20 and 27 follow the departing priest. The sequence suggests Jonathan in 18:30, but the earlier account supplies no name. Keep Jonathan, Gershom and Manasseh as KJV lettering. Do not assign the proposed portrait to Jonathan, identify his ancestors with another household, or reuse the traveller from 19:1. The historical caption for Dan in 18:29 does not equate Laish and Leshem automatically.
- Judges 20:28 identifies Phinehas through Eleazar and Aaron. Keep both ancestors in the margin. Verse 35 reports 25,100 and verses 44–46 give 18,000 plus 5,000 plus 2,000 and a total of 25,000. Retain the difference for review without adding the accounts together or supplying a cause. Verse 47 gives 600 survivors. Judges 21:12–14 records 400 brought to Shiloh. Use no invented personal pairings.

## Census family comparisons

Four revised panels reuse 17 approved portraits across 25 additional appearances. Their placement follows the family registers. No new render or identity decision is implied.

| Family | KJV evidence | Portrait direction |
|---|---|---|
| Reuben | Genesis 46:9, Exodus 6:14, Numbers 26:5–6, 1 Chronicles 5:3 | Match Hanoch, Phallu or Pallu, Hezron and Carmi by father and order. Preserve Phallu in Genesis and Pallu elsewhere. Keep Pharez’s Hezron with Hamul in Genesis 46:12, Numbers 26:21 and 1 Chronicles 2:5. |
| Simeon | Genesis 46:10, Exodus 6:15 | Use the same six sons. Place the unnamed mother only beside Shaul. Keep Nemuel, Jarib and Zerah in 1 Chronicles 4:24 in lettering. The partial parallels in Numbers 26:12–13 do not establish all six identities. |
| Zebulun | Genesis 46:14, Numbers 26:26 | Keep Sered, Elon and Jahleel together under Zebulun. |
| Asher | Genesis 46:17, Numbers 26:44–46, 1 Chronicles 7:30–32 | Preserve Serah’s local spelling. Keep Beriah’s sons Heber and Malchiel distinct. Birzavith follows Malchiel. Retain Imnah, Isuah and Ishuai as local lettering. |
| Naphtali | Genesis 46:24, Numbers 26:48–49, 1 Chronicles 7:13 | The first two lists agree on all four names. Use Guni and Jezer in Chronicles while leaving Jahziel and Shallum as written pending identity review. |

[Five family groups](https://github.com/bentlema/terraform/pull/144) and [Simeon’s sons](https://github.com/bentlema/terraform/pull/145) add 32 sibling pairs. Shared fatherhood alone supplies no additional maternal identification.

## Genesis and Chronicles branch review

[Genesis 10](https://github.com/bentlema/terraform/pull/152) adds 142 sibling pairs to the named registers. Keep the collective readings under Mizraim and the last two entries under Javan in lettering. In Genesis 10:7–8 distinguish the five names on the first line under Cush from the separate account of Nimrod. Keep Raamah’s children a generation lower. Genesis 10:22–23 separates Shem’s five sons from Aram’s four. Preserve the reading order of 1 Chronicles 1:17 without borrowing Japheth’s Meshech portrait. Keep Obal and Ebal local to their respective texts in Genesis 10:28 and 1 Chronicles 1:22.

[Genesis 36](https://github.com/bentlema/terraform/pull/151) adds 68 sibling pairs using the existing household identities. Compare the five sons of Esau in verses 4–5 with 1 Chronicles 1:35. Verse 12 identifies Timna as Amalek’s mother. Her placement in the Chronicles list does not license a sibling portrait. The Korah of the Eliphaz list remains in lettering. The links under Seir and Zibeon preserve the separate Anah positions without settling whether both refer to one person. Leave the uncertain Dishon parent links outside automatic ancestry.

The latest graph totals below use an in-memory comparison of the merged relationship files against the saved inventory IDs. The same comparison reproduced the preceding Python audit totals before these additions. Run the offline Python audit on reconnection.

## Genesis sibling review

[Nine family registers](https://github.com/bentlema/terraform/pull/150) add 265 sibling links. The label can mean a shared father. It does not establish a shared mother.

| KJV evidence | Reading and scene direction |
|---|---|
| Genesis 11:27,29 and 22:20–24 | Lot, Milcah and Iscah belong under Haran. Keep Milcah’s eight children with Nahor separate from Reumah’s four in the layout. Kemuel’s son Aram and Bethuel’s daughter Rebekah belong one generation below. |
| Genesis 25:1–4 and 1 Chronicles 1:32–33 | Keep Keturah’s six sons on one line. Jokshan’s two sons and Midian’s five sons occupy distinct branches. Leave Dedan’s three names in lettering. |
| Genesis 25:13–16 and 1 Chronicles 1:29–31 | Genesis divides the twelve princes into verse groups of four, three and five. Chronicles groups them four, five and three. Keep the same sequence through the differing verse breaks and local name forms. |
| Genesis 29:31–35, 30:5–13,17–24, 35:16–26 and 46:15 | Distinguish the mothers who bear the sons from the women who give their names. Use Jacob’s existing portrait for the report in 35:22. The four maternal portraits head register columns. Rachel has already died. Include Dinah with her siblings in the graph and on Leah’s later register while retaining the twelve sons in chapter 35. |
| Genesis 38:3–5,27–30, 46:12 and 1 Chronicles 2:3–4 | Preserve the twin relationship of Pharez and Zerah. The family register includes Er and Onan without depicting them entering Egypt. |
| Genesis 46:16 | Keep Gad’s seven sons together. The sibling links do not resolve every clan spelling in Numbers 26:15–17. |

Do not turn shared register positions into automatic individual matches. Keep the Mizraim and Dedan lettering entries, the Benjamin generation question and the repeated names around Seir in review. The shared-parent comparison also includes Lot’s household where an individual may occupy more than one kinship role. Inspect the narrative before adding any link.

## The midwives and Moses’ household

[Exodus role links](https://github.com/bentlema/terraform/pull/165) distinguish the command to Shiphrah and Puah in 1:15–17 from the subsequent summons in 1:18–19. The order in 1:22 addresses all the people. In 2:5 the royal maid fetches the ark. In 2:7–9 the sister offers to call a nurse, calls the mother and Pharaoh’s daughter promises wages. Numbers 26:59 supplies Jochebed’s name. The adoption in Exodus 2:10 follows the child’s growth.

## Genesis and Exodus family insets

Genesis 10:21 recalls Japheth in the margin of Shem’s branch. Genesis 22:20 directly names Abraham as the recipient of the report. Reuse his preceding reference before cutting to Nahor’s family register. The speaker remains unidentified.

Exodus 6:17,21–23 groups the sons of Gershon, Izhar and Uzziel separately. Keep Shimi here and Shimei in Numbers 3:18 and 1 Chronicles 6:17. The new family inset gives Elisheba’s father Amminadab and her brother Naashon their existing references from the Numbers census panel. Preserve Nahshon in Numbers 1:7. These are genealogy references, with no claim that the family assembled together. Leviticus 10:4–7 calls only Mishael and Elzaphan to carry the bodies. Zithri remains in the genealogy.

## Shared citations and editorial holds

[The reviewed links](https://github.com/bentlema/terraform/pull/158) include 28 pairs with identical parent citations and 15 pairs connecting the two lines of Zerubbabel’s register. In 1 Chronicles 3:19–20 the written five applies to the second line. Keep Shelomith beside Meshullam and Hananiah. In 1 Chronicles 2:43,46 use the recorded household positions without assigning a new likeness to a possible place name or merging the two Gazez readings. In 24:26–27 keep the repeated Beno wording. Genesis 19:30–38 supports two separate pairs, Lot’s daughters and their sons.

The [hold register](sibling-holds.json) includes the 55 pairs with shared citations below. Each entry retains both IDs, the shared parent, the citation and the reason. No hold creates a link or changes a portrait decision.

| Evidence | Pairs | Reason for holding |
|---|---:|---|
| Genesis 10:13–14 | 21 | Keep the seven Mizraim entries in lettering pending individual or collective review. |
| Genesis 46:21 | 21 | The remaining Benjamin entries need comparison across generations with Numbers 26 and 1 Chronicles 7–8. |
| Genesis 10:4 | 5 | These pairs include Kittim or Dodanim. |
| Genesis 19:30–38 | 4 | Cross-generation links would obscure overlapping maternal and paternal roles. |
| Genesis 25:3 | 3 | Dedan’s three names remain lettering entries. |
| 2 Chronicles 21:2 | 1 | Keep the two Azariah positions without presuming separate identities. |

The audit reports a hold as stale if the pair no longer matches the recorded parent and evidence. Check new matches and stale holds together after an inventory refresh. Recheck the offline Python projection when the executor reconnects.

## Comparing separate family lists

[Dashboard source review](https://github.com/bentlema/terraform/pull/159) adds 96 sibling pairs. A common parent supports a sibling link without specifying both parents. Keep the maternal lines of Adah and Zillah separate. For David’s household, retain both Eliphelet positions and leave Jerimoth and the unnamed child outside this comparison. Micah’s third position has two spellings in parallel lists. Preserve both readings in the scenes.

| Parent | KJV evidence | Added pairs |
| --- | --- | ---: |
| David | 1 Chronicles 3:1-9; 2 Samuel 3:2-5; 5:13-16; 13:1,20 | 34 |
| Elpaal | 1 Chronicles 8:12,17-18 | 21 |
| Shaharaim | 1 Chronicles 8:8-11 | 14 |
| Abraham | Genesis 16:15; 21:2-3; 25:1-2; 1 Chronicles 1:28,32 | 12 |
| Jerahmeel | 1 Chronicles 2:25-26 | 5 |
| Terah | Genesis 11:26-27 | 2 |
| Micah | 1 Chronicles 8:35; 9:41 | 4 |
| Adam | Genesis 4:1-2,25 | 2 |
| Lamech | Genesis 4:19-22 | 2 |

## Children named in separate accounts

[Eleven household comparisons](https://github.com/bentlema/terraform/pull/160) add 21 sibling pairs. Gomer connects all three children through their mother. The succession notice alone does not identify the northern Jehoram’s father. Use 2 Kings 3:1 to distinguish him from the king of Judah. Baruch and Seraiah share two named generations. Hold Kish and Ner. In 1 Samuel 9:1 Kish is called the son of Abiel, and 14:50–51 names Ner, father of Abner, as a son of Abiel. In 1 Chronicles 8:33 and 9:39 Ner begets Kish and Kish begets Saul. The shared name alone cannot settle whether the two Ner references designate the same man or whether a generation is compressed.

| Parent | KJV evidence | Added pairs |
| --- | --- | ---: |
| Caleb son of Jephunneh | Joshua 15:13-17; 1 Chronicles 4:15 | 3 |
| Gideon | Judges 8:20,29-31; 9:5 | 3 |
| Solomon | 1 Kings 4:11,15; 11:43 | 3 |
| Gomer | Hosea 1:3-9 | 3 |
| Levi | Genesis 46:11; Numbers 26:59 | 2 |
| Abinadab of Kirjathjearim | 1 Samuel 7:1; 2 Samuel 6:3 | 2 |
| Phinehas son of Eli | 1 Samuel 14:3 | 1 |
| Jeroboam son of Nebat | 1 Kings 14:1,20 | 1 |
| Ahab | 1 Kings 22:40; 2 Kings 1:17; 3:1 | 1 |
| Isaiah | Isaiah 7:3; 8:1-4 | 1 |
| Neriah | Jeremiah 32:12; 51:59 | 1 |

## Kinship across different periods

[Four household comparisons](https://github.com/bentlema/terraform/pull/161) add 25 sibling pairs. A shared father does not establish that two people lived at the same time.

| Household | KJV evidence | Added pairs | Scene decision |
| --- | --- | ---: | --- |
| David | 2 Samuel 3:2–5, 11:27, 12:14–18,24 | 7 | The earlier review left the unnamed son outside the list comparison. Six sons were already born in Hebron. Solomon was born after the child died. Keep the child unnamed and separate from all seven. |
| Hezron | Ruth 4:19 and 1 Chronicles 2:9,21,24 | 9 | Follow Ram’s line in Ruth. Show Ashur’s birth after Hezron’s death. |
| Saul | 1 Samuel 14:49 and 2 Samuel 2:8–10, 21:8 | 6 | Link Ishbosheth with Jonathan, Melchishua, Merab, Michal, Armoni and Saul’s son Mephibosheth. Hold the Ishui comparison pending identification. |
| Job | Job 1:2,4,18–19 and 42:13–15 | 3 | The eldest son belongs to the earlier feast account. Do not put him in the inheritance scene with Jemima, Kezia and Kerenhappuch. |

## Different labels and generations

[Genesis and Chronicles comparison](https://github.com/bentlema/terraform/pull/162) adds 24 links. Genesis 28:9 calls Mahalath the daughter of Ishmael and sister of Nebajoth. Genesis 36:3 gives Bashemath those same relationships. Each passage label links to the other eleven sons in Genesis 25:13–16 and 1 Chronicles 1:29–31. These 22 links do not establish that there were two women. Leave the labels separate without a sibling edge between them.

The other two links place Nohah with Bela and Ashbel in the ordered list of 1 Chronicles 8:1–2. Avoid reading every entry in Genesis 46:21 as a sibling of Nohah. Numbers 26:40 places Ard and Naaman under Bela.

## Separate citations and unresolved identities

[Five household comparisons](https://github.com/bentlema/terraform/pull/163) add nine pairs. Numbers 26:29 and 1 Chronicles 2:21 and 7:14–16 connect Gilead, Machir’s daughter and Peresh. Genesis 11:26–27 and Abraham’s statement in 20:12 connect Sarah with Nahor and Haran through their father. Joshua 15:17 and 1 Chronicles 4:13 identify Othniel and Seraiah. Compare 2 Samuel 8:17 and 15:27 with 1 Chronicles 24:6 for Abiathar’s sons Ahimelech and Jonathan.

In 1 Chronicles 3:15 Shallum shares Josiah’s register with Jehoiakim and Zedekiah. Jeremiah 22:11–12 and 2 Kings 23:30–34 describe similar successions and departures. Keep Shallum and Jehoahaz unlinked to one another until that identification is settled.

The [register](sibling-holds.json) now also tracks 122 pairs with separate citations across 16 households. Each citation follows its child ID even when the order changes. David’s household accounts for 52, Benjamin’s for 29, Bela’s for 15 and Zerubbabel’s for eight. The other 18 span twelve households. These are unresolved comparisons, not confirmed siblings. A changed reference, a different shared parent or a newly recorded sibling link triggers review. Check both `unreviewed_pairs` and `stale_holds` after refreshing the projection.

[Related passages](scene-links.md) add 1,540 scene connections separately from the 6,796 recorded character relationships. Navigation does not resolve casting holds.

## Dashboard relationship visibility

Run the optional [projection audit](projection_audit.py) with the same three private inputs as the portrait audit. Set PYTHONPATH to the trusted Terraform checkout’s aws/portrait-dashboard directory. This executes that checkout’s relationships module locally. Use a clean shell and keep all three inputs outside Git. Only aggregate counts are printed.

```sh
PYTHONPATH="$TERRAFORM_ROOT/aws/portrait-dashboard" python3 docs/section-review/projection_audit.py "$PCE" "$INVENTORY" "$SNAPSHOT"
```

Checked all nine Revelation findings in the [question register](question-review.json) against the scene briefs. John’s patronymic remains unspecified. Keep the teacher in Thyatira separate from the earlier queen, Death separate from ordinary ancestry and the two names of the angelic king together. Retain the woman and child in chapter 12 as vision roles, the woman of chapter 17 as the great city and the false prophet distinct from the beast. No inventory questions closed.

Revelation 11 retains two unnamed witness records. Links to Elijah and Moses compare powers only. Neither portrait substitutes for a witness. Revelation 15 retains the victors as singers without adding Moses to the cast.

[Jude 11](https://github.com/bentlema/terraform/pull/181) now connects all three pairs in the warning. The three characters remain in separate studies. No cast or approval changes.

[Hebrews 11](https://github.com/bentlema/terraform/pull/180) brings the graph to 6,602 file-based links and three built-in links. The added shared-promise and co-listing links are outside ancestry. Hebrews 11:21 now uses both selected sons from Genesis 48 alongside the existing older Jacob hold. No selection or stage was promoted.

[Letters and requested visits](https://github.com/bentlema/terraform/pull/179) brings the graph to 6,591 file-based links plus three built-in links. Keep the provisional Alexander of 1 Timothy 1:20 distinct from the named coppersmith of 2 Timothy 4:14–15. The requests to Timothy and Titus do not establish completed journeys.

[Messengers and greetings](https://github.com/bentlema/terraform/pull/178) brings the graph to 6,585 file-based links and three built-in links. The 44 flagged links include the provisional identification of the sender Marcus in Colossians 4:10 with John Mark. Review 44 documents the greeting separately from the family claim in review 24. Both remain excluded from automatic ancestry.

[Corinthian evidence](https://github.com/bentlema/terraform/pull/177) brings the graph to 6,580 file-based links and three built-in links. Keep Sosthenes in the greeting and Gaius in the baptism report as provisional roles. Paul’s references to Cephas and Apollos do not put them physically beside him.

[Romans greetings](https://github.com/bentlema/terraform/pull/176) brings the graph to 6,576 file-based and three built-in links. Seven of the nine additions use proposal endpoints. They remain outside the visible roster until the corresponding entries exist. Leave the four studies offscreen. The two other links concern Paul quoting Moses and speaking about Elijah.

[Custody and hearings](https://github.com/bentlema/terraform/pull/175) brings the graph to 6,567 file-based links plus three built-in links. Adding Lysias to Acts 23:6–11 makes two outstanding people in that section. Paul’s mature-ministry hold already excluded it from the single-primary shortlist.

[Philippi and Corinth](https://github.com/bentlema/terraform/pull/174) brings the graph to 6,560 file-based links and three built-in links. Acts 16:29–34 records the jailor listening to both visitors and serving them food. Verse 40 places both in Lydia’s house. Aquila and Priscilla provide lodging and share work with Paul in Acts 18:2–3.

[Two Benjamites](https://github.com/bentlema/terraform/pull/173) brings the source to 6,553 file-based links plus three built-in family links. Acts 13:21 calls King Saul the son of Cis. Compare Kish in 1 Samuel 9:1–2, 1 Chronicles 8:33 and 9:39. Retain the existing father record and leave the separate Gibeon namesake unresolved. Paul identifies his own tribe in Romans 11:1 and Philippians 3:5. No line of descent between Paul and the king follows from that shared tribe.

[Damascus and Caesarea](https://github.com/bentlema/terraform/pull/172) brings the total to 6,548 file-based links plus three built-in links. Distinguish the disciple’s instructions to Saul from Jesus’s commission. Peter’s address to Cornelius is explicit. Acts 10:26 leaves the means of lifting him unspecified.

[Acts testimony](https://github.com/bentlema/terraform/pull/171) raises the source count to 6,545 file-based links plus three built-in family links. Peter and Stephen each quote Moses. Stephen and Philip testify about Jesus. Preserve Peter’s existing testimony under a single link with multiple references.

[Upper room](https://github.com/bentlema/terraform/pull/170) brings the total to 6,541 file-based links plus three built-in Samson family links. All eleven named apostles have prayer links with Mary. Judas associated with James remains a proposal. The relationship records participation and does not establish a family connection.

[Pilate and Herod](https://github.com/bentlema/terraform/pull/169) adds the appearance before Herod and the return to Pilate, bringing the source to 6,533 file-based links and three built-in family links. The two transfers are distinct directed actions in Luke 23:7 and 23:11. The other Gospel citations extend existing records.

[John 18 additions](https://github.com/bentlema/terraform/pull/168) brought the source to 6,531 file-based links plus the three built-in Samson links. Jesus is led to Annas first. Keep the unnamed disciple’s three actions attached to the provisional palace-door role. Visible counts below describe the earlier audit snapshot. Refresh them with the private inputs before release.

[Dashboard source at merge](https://github.com/bentlema/terraform/commit/76732ba0c9f49c0a793abd0190dfe9c32a7715b5) projects 6,500 person links for the local 3,422-ID roster. The second pass supplies IDs from the proposal register in memory with empty portrait histories. It exposes 24 additional links, including one possible link. Together the passes account for 6,521 file-based links and three built-in Samson family links. This comparison cannot detect a role absent from both inputs. Repeat against a refreshed inventory before reporting production visibility.

| Proposed role | Additional links | Cast sections | Editorial decision |
|---|---:|---:|---|
| Beloved disciple | 9 | 4 | John 13:23–26, 19:26–27, 20:2–8 and 21:20–24 follow the unnamed witness. In 21:7 keep him among the seven already counted. Avoid adding an eighth or assigning a name. |
| Gabriel | 8 | 7 | Daniel 8:15–19 and 9:20–23 connect the appearances. Luke 1:19,26 names Gabriel. Preserve the review of visual continuity. Keep Daniel 10’s speaker unnamed. |
| Second hearer | 4 | 1 | John 1:35–40 names Andrew. Keep the companion separate from the beloved-disciple proposal unless stronger evidence emerges. |
| Sister at the river | 2 | 2 | In Exodus 2:7–8 the sister speaks to Pharaoh’s daughter and calls the child’s mother. Keep her distinct from the maid who fetched the ark. Leave identification with Miriam open. |
| Michael | 1 | 1 | Daniel 12:1 supplies the cast section. The possible link concerns the dispute over Moses’ body in Jude 9. Keep Daniel 10:13,21 as reported help and the body outside the frame. |

The optional audit counts 1,939 distinct recorded sibling or twin pairs in the expanded projection. No repeated pairs or overlaps with recorded parent chains appeared. It ignores possible links and indirect descent labels. Treat any future overlap as a review question, never an automatic change to kinship.

The shared-parent comparison finds 177 distinct pairs without a recorded sibling or twin link. Of these, 55 have identical evidence strings on both parent links for at least one shared parent. The other 122 have different citations. All 177 have documented holds. The comparison counts each pair once across both parents and ignores possible parent links. Inspect the cited text for direct kinship, generation, group labels and namesakes before adding any link. These counts measure review work. They do not establish sibling relationships.

The 13 cast appearances are independent of link counts. A conversation can support several links and a report can support a link without a visible participant. Count each held link once even when both endpoints are absent. Never use this expanded diagnostic roster for publication, portrait selection or ancestry.

## Cast coverage by book

Refresh from the `sections_by_book` counts in the private portrait audit. This table uses the private reader snapshot checked against all 31,102 KJV verses. A match means every assigned portrait is selected and no age or identity study is pending. A hold means at least one required study or portrait is outstanding. The final column includes intentional maps and group scenes. Every scene still requires editorial review.

| Book | Drafts | Matched | Held | No individual cast |
|---|---:|---:|---:|---:|
| Genesis | 261 | 166 | 75 | 20 |
| Exodus | 228 | 142 | 4 | 82 |
| Leviticus | 98 | 53 | 0 | 45 |
| Numbers | 121 | 110 | 0 | 11 |
| Deuteronomy | 123 | 35 | 0 | 88 |
| Joshua | 81 | 11 | 53 | 17 |
| Judges | 83 | 28 | 45 | 10 |
| Ruth | 21 | 0 | 21 | 0 |
| 1 Samuel | 100 | 0 | 93 | 7 |
| 2 Samuel | 112 | 0 | 101 | 11 |
| 1 Kings | 120 | 0 | 108 | 12 |
| 2 Kings | 124 | 0 | 117 | 7 |
| 1 Chronicles | 135 | 31 | 83 | 21 |
| 2 Chronicles | 152 | 0 | 135 | 17 |
| Ezra | 51 | 0 | 36 | 15 |
| Nehemiah | 74 | 3 | 49 | 22 |
| Esther | 39 | 0 | 38 | 1 |
| Job | 136 | 0 | 118 | 18 |
| Psalms | 410 | 13 | 28 | 369 |
| Proverbs | 118 | 0 | 10 | 108 |
| Ecclesiastes | 44 | 0 | 6 | 38 |
| Song of Solomon | 25 | 0 | 3 | 22 |
| Isaiah | 217 | 2 | 33 | 182 |
| Jeremiah | 197 | 0 | 102 | 95 |
| Lamentations | 27 | 0 | 6 | 21 |
| Ezekiel | 173 | 1 | 65 | 107 |
| Daniel | 55 | 0 | 48 | 7 |
| Hosea | 35 | 2 | 4 | 29 |
| Joel | 10 | 0 | 3 | 7 |
| Amos | 24 | 0 | 6 | 18 |
| Obadiah | 4 | 0 | 1 | 3 |
| Jonah | 9 | 0 | 9 | 0 |
| Micah | 22 | 2 | 3 | 17 |
| Nahum | 7 | 0 | 1 | 6 |
| Habakkuk | 10 | 0 | 5 | 5 |
| Zephaniah | 10 | 0 | 1 | 9 |
| Haggai | 6 | 0 | 5 | 1 |
| Zechariah | 34 | 0 | 16 | 18 |
| Malachi | 10 | 2 | 1 | 7 |
| Matthew | 142 | 0 | 141 | 1 |
| Mark | 89 | 0 | 89 | 0 |
| Luke | 144 | 2 | 142 | 0 |
| John | 105 | 0 | 99 | 6 |
| Acts | 138 | 3 | 130 | 5 |
| Romans | 80 | 5 | 16 | 59 |
| 1 Corinthians | 71 | 2 | 19 | 50 |
| 2 Corinthians | 55 | 3 | 22 | 30 |
| Galatians | 28 | 3 | 8 | 17 |
| Ephesians | 31 | 0 | 6 | 25 |
| Philippians | 20 | 0 | 12 | 8 |
| Colossians | 23 | 0 | 10 | 13 |
| 1 Thessalonians | 19 | 0 | 5 | 14 |
| 2 Thessalonians | 13 | 0 | 2 | 11 |
| 1 Timothy | 26 | 1 | 10 | 15 |
| 2 Timothy | 21 | 0 | 17 | 4 |
| Titus | 10 | 0 | 5 | 5 |
| Philemon | 6 | 0 | 6 | 0 |
| Hebrews | 73 | 16 | 14 | 43 |
| James | 29 | 1 | 3 | 25 |
| 1 Peter | 26 | 1 | 4 | 21 |
| 2 Peter | 18 | 3 | 4 | 11 |
| 1 John | 26 | 1 | 2 | 23 |
| 2 John | 5 | 0 | 0 | 5 |
| 3 John | 5 | 0 | 5 | 0 |
| Jude | 10 | 2 | 0 | 8 |
| Revelation | 115 | 1 | 10 | 104 |
| Total | 4834 | 645 | 2213 | 1976 |

