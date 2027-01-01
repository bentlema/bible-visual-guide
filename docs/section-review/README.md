# Section review through Revelation

## Deuteronomy and 2 Samuel 2

[123 Deuteronomy studies](deuteronomy.txt) cover 34 chapters. The 13 entries in the [reader](https://github.com/bentlema/terraform/pull/31) derive from relationship evidence. The inventory has no Deuteronomy-prefixed identities. Keep Hoshea son of Nun with Joshua per Numbers 13:8,16 and Deuteronomy 31:14–19 and 32:44. Preserve Pallu between Reuben and Eliab despite the abbreviated wording of Deuteronomy 11:6, comparing Numbers 26:5–9 and 1 Chronicles 5:3. Show the succession in Deuteronomy 10:6 without conflating the geography with Numbers 20. Verify Moses' age-specific likeness before rendering any scene from his last address.

[2 Samuel](2-samuel.txt) now covers 59 verses in 14 studies. The [family supplement](family-review.json) is pending inventory reconciliation. Resolve tokens with coverage.py CAST plus the JSON people map. It proposes one Zeruiah identity for two questions. The maternal role is explicit in 2 Samuel 17:25 and the three sons match 1 Chronicles 2:16. Preserve the separate Nahash question. The woman travelling with David is Abigail the Carmelitess, distinct from his sister. Use Ahinoam of Jezreel per 1 Samuel 25:42–43. Keep the adult David proposal separate from his youth and check for existing age versions. Ishbosheth is forty at accession. Asahel's speed is explicit, his precise age is unknown.

The inventory lists Eshbaal as an alias of Ishbosheth. Saul's lists in 1 Chronicles 8:33 and 9:39 support the comparison but do not directly equate the names. Retain the original alias as a review item and do not derive another automatic family link from it. Reported parentage stays outside automatic ancestry. No profile, historical record or approval has been overwritten.

The audit checks verse coverage, cast tokens, profile evidence bounds and link endpoints. Negative tests rejected an unknown person, a self-link and 2 Samuel 2:33. Next work is Joshua and 2 Samuel 3. Earlier checkpoints below describe their respective snapshots.

Working register for [Guide issue 96](https://github.com/bentlema/bible-visual-guide/issues/96). Preserve existing proposals and IDs. These text studies are additive. They grant no rendering, approval or release. A verse may call for a sequence of panels. The ranges are editorial divisions, subject to refinement. Each line contains the passage, visible individual cast tokens and a staging brief. A dash means there is no individually identified foreground likeness in that treatment. Unnamed legal examples are illustrative. Keep the difference between prescriptions, reported speech and narrated events visible.

Run `python3 docs/section-review/coverage.py source/data/TEXT-PCE.txt /path/to/private/bible.json` against the private full inventory. Keep that inventory outside Git. The script checks the source digest, canonical totals, unique IDs, present frontal prompt hashes, ordered verse coverage and visible cast. Refresh approved revision pins from production before any render. This does not establish historical accuracy, completeness of identification or owner approval.

## December 31 baseline

3,422 rows, 3,387 verified frontal prompt hashes, 35 holds. Of all rows 611 are approved, 2,664 provisional, 96 draft, 9 escalated, 6 deferred and one restricted to owner review, in addition to the holds. Alternate age prompts are outside this count. Review every provisional identification. Never substitute a matching name alone.

## Leviticus

[98 studies](leviticus.txt) span 1:1–27:34, all 859 verses exactly once. All ten named cast tokens resolve to approved inventory rows. Legal illustrations do not assert a particular historical performance.

[Reader source](https://github.com/bentlema/terraform/pull/29) adds 16 direct connections. Leviticus 8:12 records Moses anointing Aaron. Leviticus 10:1–7 establishes who carried the bodies and whom Moses addressed. Exodus 6:18,22–23 supplies the existing family links. Use Mishael and Elzaphan as Uzziel's sons. Do not turn “brethren” into another sibling pair across the two households. Numbers 3:30 uses Elizaphan. Keep the spelling comparison open for Numbers since 1 Chronicles 15:8 names a house without repeating the father.

Leviticus 24:10–11 identifies both parents, Dibri as Shelomith's father and the Israelite opponent. The maternal tribal affiliation supplies no immediate parent link to Dan. No marriage or personal names for the Egyptian, the son or the opponent are supplied. Keep the hearing separate from ancestry. No new disputed identity needed. Reader tested against both snapshots. Production rollout pending Terraform verification.

## 2 Samuel 1

[Seven studies](2-samuel.txt) span all 27 verses. Three existing proposed prompts correspond to the messenger (v. 2), his father (v. 13, mentioned only) and David's attendant (v. 15). Retain distinct identities. Dust and torn clothing are grounded in v. 2. Facial features, beard, dyes and adult age for the father are design choices. Carry forward ruth/david, 1-samuel/saul-son-of-kish and 1-samuel/jonathan-son-of-saul. No new likeness approved. Hold scenes needing David, the messenger or the attendant.

Record the messenger's testimony to David (vv. 3–10), his stated father (v. 13), the attendant acting at David's command (vv. 15–16), and David lamenting Saul and Jonathan (vv. 17–27). The reported killing in v. 10 remains attributed speech. Compare 1 Samuel 31:4–5 and 1 Chronicles 10:4–5. Do not create an established killer link or infer a biological brother from v. 26. These findings await graph encoding and complete chapter reconciliation.

## Continue

Next graph pass is Deuteronomy. Next detailed character work is 2 Samuel 2 after reconciling chapter 1 to the private registry. Reconcile earlier Genesis and Exodus proposals before assigning new scene IDs. Track unreviewed ranges separately, including non-narrative passages. Record unresolved design and identification questions here for morning review.

## Numbers

[Numbers studies](numbers.txt) add 121 sections spanning all 1,288 verses. Combined coverage is 226 drafts across 2,174 verses, including Leviticus and 2 Samuel 1. All listed Numbers cast tokens resolved to approved inventory rows. No new artwork approvals. [Numbers reader change](https://github.com/bentlema/terraform/pull/30) merged with 138 connections following 16 for Leviticus. Deployment is pending Terraform management. Continue Deuteronomy, older proposal reconciliation and 2 Samuel inventory review.

Before illustration bind the full roster in Numbers 13, review the angel treatment in chapter 22 and resolve any additional foreground individuals in group studies. Tokens cover selected figures, not every mention. Keep the chapter 3 clan counts and stated aggregate distinct. Preserve the service ages in 4 and 8 in their own contexts. Do not force a modern location for every camp.

The reader links 120 of 123 Numbers entries. Arad's king, the dead man of 9:6 and Nobah await appropriate collective, event or location targets. The two Zur records stay separate. Keep the royal entry on hold. See [cross-book evidence and open readings](https://github.com/bentlema/terraform/blob/fe1980fc762711a97f5b30608bf60276a156a3ce/docs/ARCHITECTURE.md) for Reuel/Deuel, the three Ammihuds, Moses' wife, Raguel, Jair, Nahshon and Pallu. Preserve Numbers 3:30 as a spelling question beside Exodus 6:22 and Leviticus 10:4. The son of Parnach in 34:25 has a different father.

Overnight operations check, December 31 Mountain time. Queues and dead letters were empty. The shared budget had zero remaining and the Guide feed had expired December 30 at 19:50 Mountain time. No new feed, purchases or votes. Record future batches separately. The existing reader runbook still describes CloudFormation. Keep deployment pending Terraform ownership and a reviewed plan.