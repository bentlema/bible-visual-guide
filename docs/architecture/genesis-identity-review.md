# Nine Genesis relationships in the KJV

December 31, 2026 · [Dashboard work](https://github.com/bentlema/bible-visual-guide/issues/73) · [Reader metadata](https://github.com/bentlema/terraform/blob/1af03368fcf1b32874bac816680bdd32eece4480/aws/portrait-dashboard/identity_review.py)

## Method and decision

Does the text identify the specific people represented by both endpoints? A passage can state a relationship clearly while leaving the identity of one endpoint open. Compare immediate syntax, repeated names, list order, and the parallel account. Repeated wording corroborates the text but may preserve the same ambiguity.

Read the [immutable KJV PCE](../../source/data/TEXT-PCE.txt) as Windows-1252 after verifying its raw SHA-256 against the source pin in [joshua_intake.py](../../tools/image_gen/joshua_intake.py). Verified digest `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`. The working passages are Genesis 24:24, 48, 36:2–30, 39–43, 37:2, 36, 39:1, 20, 40:1–4, 41:1, 9–14, 39–46, 1 Chronicles 1:35–42, 50–54 and Exodus 6:20.

| Case | Proposed mapping | Assessment | Decisive evidence |
|---|---|---|---|
| 1 | Lotan and the Timna who bore Amalek are siblings | Unresolved | Genesis 36:12, 22 and 1 Chronicles 1:36, 39 give the name in two contexts |
| 2 | Anah, child of Zibeon → Aholibamah, Esau’s wife | Probable | Genesis 36:2, 14, 18 explicitly associates her family with Zibeon |
| 3 | Anah, child of Zibeon → Dishon, child of Anah | Unresolved | Genesis 36:20–25 and 1 Chronicles 1:38–41 allow competing antecedents |
| 4 | Dishon, son of Seir → Hemdan | Probable | First place in the group, with a name difference at 1 Chronicles 1:41 |
| 5 | Dishon, son of Seir → Eshban | Probable | Second place in both lists |
| 6 | Dishon, son of Seir → Ithran | Probable | Third place in both lists |
| 7 | Dishon, son of Seir → Cheran | Probable | Fourth place in both lists |
| 8 | Mezahab → Matred | Probable | Genesis 36:39 and 1 Chronicles 1:50 most naturally give three generations |
| 9 | Potiphar served the Pharaoh who promoted Joseph | Unresolved | The office is explicit, personal continuity of the king is inferred |

## 1 · Timna

Genesis 36:22 and 1 Chronicles 1:39 both explicitly name Lotan’s sister. Genesis 36:12 names Eliphaz’s concubine and identifies her son Amalek. The compressed Eliphaz list in 1 Chronicles 1:36 places Timna and Amalek together but does not call this Timna Lotan’s sister. The shared setting makes the identification plausible. Neither passage gives both roles to a single named individual in an identifying clause. Keep the existing portrait association tentative. Do not conflate the duke Timnah of Genesis 36:40 with either mention.

## 2–3 · Two Anah records and two different questions

Genesis 36:20 and 1 Chronicles 1:38 list Anah alongside Zibeon among Seir’s sons. Genesis 36:24 and 1 Chronicles 1:40 also name an Anah among Zibeon’s children. Genesis 36:24 identifies Zibeon as that Anah’s father. Preserve both IDs.

For case 2 the marriage notices in Genesis 36:2 and 14 give a second clue beyond the name Anah. They also name Zibeon. Verse 18 repeats Anah. A broader use of daughter for a female descendant fits the KJV’s own usage. Compare Rebekah’s precise parentage in Genesis 24:24 with the compressed kinship expression in 24:48. This explains how Aholibamah can be related to both generations without changing the KJV wording. The Hivite designation in 36:2 and Horite context in 36:20 counsel restraint. Chronicles omits Aholibamah from 1:41. A duke bearing that name in 1:52 does not settle her identity.

For case 3 the proximity of 36:24 to 36:25 and the association of Dishon and Aholibamah in verse 25 support the proposed Zibeon line. But both lists also have a structural reason to return to Anah son of Seir after listing Zibeon’s children. Chronicles names Dishon under Anah without repeating Zibeon as his grandfather. Unlike case 2, no independent marriage notice identifies Dishon’s grandfather. Keep the choice open. Do not create a second father or assume that case 2 settles case 3.

## 4–7 · Which Dishon heads the four-person list?

Genesis 36:20–21 and 1 Chronicles 1:38 give seven family heads. Both accounts then work through those heads in the same order.

| Head | Genesis 36 | 1 Chronicles 1 |
|---|---|---|
| Lotan | 22 | 39 |
| Shobal | 23 | 40 |
| Zibeon | 24 | 40 |
| Anah | 25 | 41 |
| Dishon | 26 | 41 |
| Ezer | 27 | 42 |
| Dishan | 28 | 42 |

Taking the nearer Dishon, Anah’s child, as the next head would interrupt the sequence at precisely the fifth position and leave Seir’s son without his own list. The repeated order favors Seir’s son. The proximity of the younger namesake and lack of a repeated father’s name keep this a probable reading. These are four edges supported by one structural argument, not four independent arguments.

Genesis 36:26 has Hemdan where the project KJV has Amram in 1 Chronicles 1:41. The next three names correspond in order. Preserve the Genesis spelling, note the parallel position and do not merge this figure with the Levite Amram in Exodus 6:20. Keep Dishan, the seventh head, separate as well.

## 8 · Mezahab, Matred and Mehetabel

Genesis 36:39 names Hadar and Pau. The parallel in 1 Chronicles 1:50 reads Hadad and Pai. Both passages identify the king’s wife as Mehetabel and repeat the same two daughter clauses in the same order. The nearest attachment makes Matred the daughter of Mezahab, with Mehetabel one generation lower. A second description of Mehetabel herself remains grammatically possible, especially given compressed kinship language elsewhere. Chronicles repeats the construction instead of supplying an independent list of Mezahab’s children. Represent the proposed parent link without inferring Mezahab’s sex.

## 9 · Potiphar and the royal title

Genesis 37:36 and 39:1 establish Potiphar’s office and his purchase of Joseph. Genesis 39:20 connects Joseph to the royal prison. Genesis 40:2–4 places the royal officers under the captain of the guard. The butler’s recollection in 41:9–13 gives substantial narrative continuity with the court that summoned and promoted Joseph in 41:14, 39–46. But the later captain is identified by office, and the ruler by title. Joseph’s ages in 37:2 and 41:46 show the larger interval. Neither a change of ruler nor uninterrupted tenure is explicitly asserted. The Seir genealogy supplies no parallel for this question. Keep the specific court assignment unresolved without inventing an additional Pharaoh.

## Reader policy

Use Genesis review to inspect the references and follow either endpoint. Preview probable links is off initially. Only cases 2 and 4–8 can extend generation lists in the preview. A dagger follows a person reached by a shortest path dependent on a probable edge. The three unresolved links never extend those lists. Sibling and co-parent calculations remain based on recorded parentage. No artwork, portrait approvals, identity merges or source text were changed.
