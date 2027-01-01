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
| Roster people in tracked cast | 1,252 |
| Selected people in tracked cast | 213 |
| Roster people without a cast token | 2,170 |
| Proposed cast IDs outside the roster | 78 |
| Open inventory questions | 180 |
| Questions explicitly referenced by a study | 67 |
| Questions without that structured reference | 113 |

See [stage and question review](stage-question-review.md) for the reason 90 sections left the initial 740-section shortlist. A matching digest establishes integrity, not suitability. A question reference is not a resolution. Some questions are reviewed in prose only. Do not add all 2,170 people to scenes automatically. The register includes genealogy, people named in speech and other roles that need no visible appearance. Review missing cast before commissioning. Genesis 26:26–33 now includes the approved Ahuzzath beside Abimelech and Phichol. That draft still has two holds.

## All 35 missing prompts

The [study register](family-review.json) now covers the eight held people used in eleven drafts. The eldest servant spans Genesis 24. Abimelech, Phichol, Judith and Bashemath daughter of Elon occur in chapter 26. Mahalath appears in 28:6–9 and the interpreter in 42:18–24. Keep the Hebrew struck in Exodus 2:11 distinct in staging from the next day’s dispute. An identity study cannot authorize a new face.

The other fifteen conditional roles cover the man in Lamech’s speech, Esau’s wife names, the repeated Anah and Dishon listings, Timna, the duke names, Zerah of Bozrah, Hur in Bezaleel’s lineage and Zur of Midian. Compare the proposed alternatives before choosing any individual reference.

Keep these twelve readings in genealogy lettering or group narration until their treatment is settled. No individual portrait is presumed.

- Genesis 10:4 — Kittim, Dodanim.
- Genesis 10:13–14 — Ludim, Anamim, Lehabim, Naphtuhim, Pathrusim, Casluhim, Caphtorim.
- Genesis 25:3 — Asshurim, Letushim, Leummim.

## Which actions could help the most scenes?

Of 4,834 drafts, 565 have matching tracked cast, 2,133 have holds and 2,136 lack individual tokens. Among held drafts, 1,024 have just one outstanding identity. In 650 of those drafts the sole outstanding person has a checked production prompt and no cast member has a pending stage study. Those 650 sections involve 141 distinct people.

| First review candidates | Sections | Check before use |
|---|---:|---|
| Jesus Christ | 207 | Owner review only. Preserve separate newborn and childhood studies. |
| Ezekiel | 35 | Check prophetic signs and appearances within visions. |
| Solomon | 29 | Separate accession from mature reign. |
| Jeremiah | 24 | Check undated scenes before assigning the call or later ministry. |
| Hezekiah | 17 | Distinguish the reign, illness and recovery. |

The section counts identify where to review first. Untracked cast, age, framing or approval requirements can still prevent use. Do not submit jobs, promote studies or change approvals from this report.
