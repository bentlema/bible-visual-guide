# Biblical relationship editorial standard

Adopted by the owner on December 31, 2026. This standing rule applies to all books, including corrections to existing work. Use the [Genesis review](genesis-identity-review.md) as the worked example. The standard applies equally to genealogy and narrative relationships.

## Before adding a link

1. Verify the raw bytes of the [KJV PCE](../../source/data/TEXT-PCE.txt) against the [project checksum](../../tools/image_gen/joshua_intake.py). Read the surrounding passage and check relevant parallel accounts, including 1 Chronicles for genealogies. Record what each passage establishes and what it leaves open.
2. Look up both canonical IDs across books. Distinguish names, titles, households, tribes and individuals. Keep namesakes separate until the evidence supports identifying them. Never use portrait resemblance as identity evidence.
3. Choose the precise type and direction. Record a fact once, with book, chapter and verse. Adoption, marriage, tribal affiliation, service and succession cannot establish biological descent. A gap in a genealogy does not establish an immediate parent.
4. Assess the exact mapping, even when the verse itself clearly states a relationship. When no candidate is supported, leave the link absent and record the open question.

## Confidence and graph behavior

| Judgment | Evidence threshold | Effect |
|---|---|---|
| Recorded | The text and context establish this relationship for these specific endpoints. | Only recorded parent links drive ordinary ancestry, siblings and co-parents. |
| Probable | Evidence favors one mapping, with a credible alternative or residual ambiguity. | Display the reason. Only an explicit preview can extend generation lists, with dependent paths marked †. |
| Unresolved | The evidence does not adequately distinguish the candidates. | Display for review. Exclude from default and preview ancestry. |

The reader retains the compatibility flag `certainty=possible` for both uncertain classes. Its assessment is `probable` or `possible` (unresolved). Keep `automatic_ancestry=false` for both. Never promote a link because an illustration, scene or later chapter would benefit from it.

## Required review record

Keep the analysis in GitHub with a durable review number and a matching dashboard record. Use one ID per proposed edge. Related cases may share an argument if each affected edge is identified.

| Field | What to record |
|---|---|
| Case and scope | Stable review number, source ID, type, target ID, book and review date |
| Evidence | Exact KJV references, immediate context, relevant parallels and meaningful wording differences |
| Alternatives | Plausible readings, evidence for and against each, or why no competing reading applies |
| Decision | Confidence, rationale, remaining uncertainty and what could change the decision |
| Graph effect | Default and preview behavior, affected paths and regression checks |
| Revision history | Prior judgment, new evidence, date and link to the superseded record when applicable |

## Before merging

- Check the text and reasoning separately from automated validation. Confirm that a parallel passage actually distinguishes the candidates. Repeated ambiguity is still ambiguity.
- Test both catalogs, repeated names, cross-book continuity, cycles and missing endpoints. Check preview on and off for uncertain parent links. Confirm that uncertain edges do not generate siblings or co-parents.
- Run the private reader’s relationship tests. Check every flagged relationship against a unique review record and confirm its evidence, assessment, rationale and ancestry settings. Keep detailed competing interpretations in the Guide.
- Record coverage, unresolved questions and the next book in the handoff. Link the review in the decision register. If a judgment changes, preserve its predecessor and explain the change. An editorial decision does not grant artwork approval or publication authority.
