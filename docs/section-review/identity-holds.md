# Held identities and portrait decisions

January 1, 2027 · [Canonical audit](canonical-audit.md) · [Character approval gate](../CHARACTER-APPROVAL-GATE.md)

A read-only check against the versioned Bible inventory verified 3,387 nonblank frontal prompts by SHA-256 among 3,422 rows. All 35 other rows were held. Twenty have open individual identifications, twelve may represent peoples, two are possible duplicate encounters or roles and one requires a separate royal identity decision. This is a review of those rows only. It does not resolve the wider intake questions, establish a complete biblical census or change any ledger decision.

Eight held records occur in eleven distinct assigned sections. The following priorities reflect overlap, not authority to dispatch. Start with the eldest servant, then the Gerar pair. Those decisions touch seven distinct Genesis sections. The interpreter and Esau’s wife records account for three more. Exodus 2:11–15 still needs the age-forty Moses study even if the Hebrew is resolved.

## Passage review

### 1. Abraham's eldest servant

Genesis 15:2; Genesis 24:2-4; Genesis 24:34

Abraham’s servant identifies himself by service. Household authority makes Eliezer a candidate, but chapter 24 does not give his name. Retain the role key. Decide continuity with Eliezer before assigning a separate face.

- `genesis/abrahams-eldest-servant` · genesis 24:1–9, genesis 24:10–27, genesis 24:28–49, genesis 24:50–61, genesis 24:62–67

### 2. Abimelech in Isaac's account / Phichol in Isaac's account

Genesis 21:22-24; Genesis 26:1; Genesis 26:26-31

The same royal and military names recur in the same region with matching offices, now with Ahuzzath present. The text does not establish ages, succession or identity across both visits. Review each office independently before reusing or separating the faces.

- `genesis/abimelech-isaac` · genesis 26:7–11, genesis 26:26–33
- `genesis/phichol-isaac` · genesis 26:26–33

### 3. Bashemath / Adah

Genesis 26:34; Genesis 36:2; Genesis 36:10; 1 Chronicles 1:35

Bashemath and Adah both have Elon the Hittite as father. A shared father permits sisters as well as alternate names. Use Adah for the Eliphaz relationship in chapter 36. Do not transfer it to the other name automatically.

- `genesis/bashemath-daughter-of-elon` · genesis 26:34–35
- `genesis/adah-daughter-of-elon` · No assigned scene token

### 4. Judith / Aholibamah

Genesis 26:34; Genesis 36:2; Genesis 36:14; Genesis 36:25

Judith has Beeri the Hittite as father. Aholibamah is attached to Anah and Zibeon. There is no explicit equation. Prefer separate source records and require independent evidence before merging.

- `genesis/judith` · genesis 26:34–35
- `genesis/aholibamah-wife-of-esau` · No assigned scene token

### 5. Mahalath / Bashemath

Genesis 28:9; Genesis 36:3; Genesis 36:13

Both Mahalath and Bashemath are daughters of Ishmael and sisters of Nebajoth married to Esau. The unusually close correspondence favours reviewing one possible likeness first. The text supplies no explicit alias. Preserve both labels and withhold automatic parent propagation.

- `genesis/mahalath-daughter-of-ishmael` · genesis 28:6–9
- `genesis/bashemath-daughter-of-ishmael` · No assigned scene token

### 6. Hebrew struck by the Egyptian

Exodus 2:11-14; Acts 7:23-28

The first encounter concerns a Hebrew beaten by an Egyptian. The next day two Hebrews quarrel. Neither account states that either man is the earlier victim. Preserve the incident key without a forced match.

- `exodus/hebrew-struck-by-egyptian` · exodus 2:11–15

### 7. Joseph's interpreter

Genesis 42:23-24; Genesis 43:19-23; Genesis 44:1-6

The interpreter mediates speech while the steward manages the house and sacks. One person could serve in both roles, but no clause joins them. Retain a distinct interpreter role pending a face decision.

- `genesis/josephs-interpreter` · genesis 42:18–24

### 8. Hur grandfather of Bezaleel

Exodus 17:10-12; Exodus 24:14; Exodus 31:2; Exodus 35:30; Exodus 38:22; 1 Chronicles 2:19-20

The Uri to Bezaleel line identifies Hur as grandfather. The supporting companion of Moses has no stated father in the battle account. Retain the explicit line and hold the proposed match to the companion.

- `exodus/hur-grandfather-of-bezaleel` · No assigned scene token

### 9. Anah / Anah / Dishon / Dishon

Genesis 36:20-21; Genesis 36:24-26; 1 Chronicles 1:38-41

Anah appears in the Seir and Zibeon lists. Dishon appears in the Seir and Anah lists. Chronicles repeats these contexts. Preserve all four slots and do not construct a collapsed generation or a cycle. Keep Dishan separate.

- `genesis/anah-child-of-zibeon` · No assigned scene token
- `genesis/anah-son-of-seir` · No assigned scene token
- `genesis/dishon-child-of-anah` · No assigned scene token
- `genesis/dishon-son-of-seir` · No assigned scene token

### 10. Timna / Timnah

Genesis 36:12; Genesis 36:22; Genesis 36:40; 1 Chronicles 1:36; 1 Chronicles 1:39; 1 Chronicles 1:51

Distinguish Timna as concubine and mother, Timna as Lotan’s sister, and the Timnah chief heading. The compressed list in Chronicles cannot by itself make the concubine a son of Eliphaz. Do not give the chief a borrowed face.

- `genesis/timna` · No assigned scene token
- `genesis/duke-timnah` · No assigned scene token

### 11. Aholibamah

Genesis 36:14; Genesis 36:40-43; 1 Chronicles 1:51-54

The final chief list is arranged by families and places. Sharing Aholibamah’s name does not establish that the wife and the heading represent one individual. Keep the heading in the territorial register.

- `genesis/duke-aholibamah` · No assigned scene token

### 12. Korah of the Eliphaz list

Genesis 36:11-12; Genesis 36:14-18; 1 Chronicles 1:35-36

Korah occurs among the chiefs associated with Eliphaz and also in Aholibamah’s branch. Chronicles names Korah among Esau’s sons and omits him in the Eliphaz list. Preserve the variant listing without assigning a second father.

- `genesis/korah-eliphaz-list` · No assigned scene token

### 13. Man in Lamech's speech

Genesis 4:23-24

The man and young man appear in parallel lines of Lamech’s speech. Retain a speech reference, with neither a second victim nor a reconstructed encounter. The scene can remain on Lamech and his listeners.

- `genesis/lamech-victim` · No assigned scene token

### 14. Zerah

Genesis 36:13; Genesis 36:33; 1 Chronicles 1:37; 1 Chronicles 1:44

The patronymic of Jobab identifies Zerah of Bozrah. Reuel’s son has no matching place or son given in the parallel lists. Preserve the two contexts.

- `genesis/zerah-of-bozrah` · No assigned scene token

### 15. Zur

Numbers 25:15; Numbers 31:8; Joshua 13:21

The list of five Midianite rulers recurs in Joshua. Cozbi’s father has a compatible leadership role, but neither list names her. Use one royal reference across the two lists and keep the father identification uncertain.

- `numbers/zur-king-of-midian` · No assigned scene token

### 16. Kittim / Dodanim

Genesis 10:4-5; 1 Chronicles 1:7

Kittim and Dodanim occur under Javan in both lists. The following division by territories, languages and nations leaves collective readings open. Use register labels without inventing individual ancestors.

- `genesis/kittim` · No assigned scene token
- `genesis/dodanim` · No assigned scene token

### 17. Ludim / Anamim / Lehabim / Naphtuhim / Pathrusim / Casluhim / Caphtorim

Genesis 10:13-14; 1 Chronicles 1:11-12

The Mizraim lists agree in sequence, including the parenthetical Philistine origin and the Caphtorim or Caphthorim spelling. Neither provides individual biographies. Keep seven separate labels and defer individual faces.

- `genesis/ludim` · No assigned scene token
- `genesis/anamim` · No assigned scene token
- `genesis/lehabim` · No assigned scene token
- `genesis/naphtuhim` · No assigned scene token
- `genesis/pathrusim` · No assigned scene token
- `genesis/casluhim` · No assigned scene token
- `genesis/caphtorim` · No assigned scene token

### 18. Asshurim / Letushim / Leummim

Genesis 25:3; 1 Chronicles 1:32-33

Genesis lists three names under Dedan through Jokshan. Chronicles stops this branch at Dedan. The shorter account supplies no evidence to resolve person versus group. Keep the three entries separate from other Dedan lines.

- `genesis/asshurim` · No assigned scene token
- `genesis/letushim` · No assigned scene token
- `genesis/leummim` · No assigned scene token

## Review controls

The names above identify the original keys. References are checked against the [pinned KJV text](../SOURCE-INVENTORY.md). Absence from assigned cast does not imply absence from Scripture. Preserve an unresolved name as written. Before a new portrait, record any accepted alias decision and check the existing visual references and age. A distinct role key alone is insufficient evidence for a distinct face. Group headings do not receive invented individual portraits. None of the proposed readings adds automatic ancestry, allocates a portrait version or permits a render.
