# Related passages in the scene reader

[The register](scene-links.json) connects 80 reviewed section anchors with 85 editorial links. These are selective reading paths. They neither assign portraits nor change identity, ancestry, age holds or approvals.

Each row gives a source, a type and a target. Use the complete KJV book name and exact section boundaries, repeating the verse for a single verse. Store a pair once. The reader supplies reverse navigation. Validation rejects unknown endpoints, self-links, unsupported types and repeated pairs in either direction.

| Type | Direction | Evidence |
| --- | --- | --- |
| continues | Later episode to earlier episode | Judges 13 follows Manoah and his wife from the announcement through Samson’s birth. Links may skip intervening episodes. |
| recalls | Retelling or allusion to narrative | Judges 16:17 recalls the lifelong separation in 13:5. Hebrews 11:32 names Samson. The link to the end of his account is a reading aid and attributes no specific deed to that verse. |
| parallel | Corresponding accounts | Compare Genesis 46:26–27 with Exodus 1:1–7. Keep the counting frames of Genesis and Acts 7:14 distinct. |
| fulfills_oath | Action to oath | Exodus 13:19 records Moses taking Joseph’s bones under the oath in Genesis 50:25. Joshua 24:32 records burial. |
| route | Itinerary to narrative detail | Numbers 33:1–15 supplies the sequence for comparison with Exodus 12–17. |

## Departure and travel

Exodus 12:3–6 distinguishes selection on the tenth and killing on the fourteenth. Numbers 33:3 dates departure from Rameses to the fifteenth. Follow Succoth, Etham, Pihahiroth, the crossing, Marah and Elim. Preserve Shur in Exodus 15:22 and the wilderness of Etham in Numbers 33:8 for the three days after crossing. Leave their geographic boundaries open. The twelve wells in Exodus 15:27 correspond to twelve fountains in Numbers 33:9, with seventy palms in both accounts. The itinerary continues by the Red sea, the wilderness of Sin, Dophkah, Alush, Rephidim and the wilderness of Sinai. Do not invent scenes at intermediate stops to fill gaps in Exodus.

Psalms 105, 106, 114 and 136 supply poetic recollections. Acts 7 and Hebrews 11 offer later testimony. Keep each passage’s voice and cast separate. Numbers 9 describes a later observance of the Passover.

## Gospel comparisons

A parallel connects the overlapping episode within each section. Read the cited verses before borrowing any visual detail.

| Episode | KJV evidence | Continuity direction |
| --- | --- | --- |
| Five thousand | Matthew 14:13–21, Mark 6:35–44, Luke 9:10–17, John 6:1–15 | Five loaves, two fishes and twelve baskets. John supplies the lad and barley. Preserve the seating groups in Mark and Luke. |
| Four thousand | Matthew 15:32–39, Mark 8:1–9 | Three days, seven loaves, a few small fishes and seven baskets. Keep the earlier healings in Matthew separate. |
| Recollection | Matthew 16:9–10, Mark 8:19–20 | Jesus distinguishes the meals. The two links from each recollection lead to its own Gospel’s accounts. John 6:26 points back to the first meal. |
| Crossing | Matthew 14:22–33, Mark 6:45–52, John 6:16–21 | Peter steps out in Matthew. Compare the healings on arrival in Matthew 14:34–36 and Mark 6:53–56. |
| Confession and cost | Matthew 16:13–28, Mark 8:27–38, Luke 9:18–27 | Mark’s first section includes Peter’s objection. Luke keeps confession and discipleship together. |
| Mountain | Matthew 17:1–13, Mark 9:2–13, Luke 9:28–36, 2 Peter 1:16–18 | Retain six days in Matthew and Mark and about eight days in Luke. Peter recalls hearing the voice. Leave the mountain unnamed. |
| Descent | Matthew 17:14–21, Mark 9:14–29, Luke 9:37–45 | The descent, the father’s petition, the disciples’ inability and the son’s restoration support the same unnamed pair. Use FatherMr and SonMr in all three. Only Luke specifies an only child. |
| Greatness | Matthew 18:1–5, Mark 9:33–41, Luke 9:46–50 | Distinguish the child used to teach humility from the son just restored. John’s report about another worker connects Mark and Luke. |

## Release check

Use [dashboard reader #167](https://github.com/bentlema/terraform/pull/167) or newer for exports with links. The updated reader accepts earlier exports. Older validators reject the extra field. Package the authenticated reader and register together after infrastructure adoption.

An in-memory simulation used the reader’s index and navigation functions with simulated DOM elements. A second pass ran drawScenes with actual section ranges and empty cast fixtures, clicking each rendered related-scene button. All 170 directions reached the expected section, requested focus and scrolling, and loading an older register cleared the index. Verify real browser focus and private inventory access after deployment.
