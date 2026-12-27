# Character registry

[Genesis](genesis-v1.json) · [Exodus](exodus-v1.json) · [Leviticus](leviticus-v1.json) · [Numbers](numbers-v1.json) · [Deuteronomy](deuteronomy-v1.json) · [Joshua](joshua-v1.json)

Each book records the chapters reviewed, returning people and new written profiles. A returning profile reference points to the original stable identity. Leviticus, Numbers and Deuteronomy cover every chapter of their respective books. Numbered citations in each record support the facts stated there.

## Old Testament targets

[Target inventory](portrait-targets.json) · [Coordinator procedure](../../docs/S3-SERIES.md#old-testament-portrait-intake) · [Character approval gate](../../docs/CHARACTER-APPROVAL-GATE.md)

Use `python3 -B scripts/portrait_targets.py` to see all 39 books and the first unreviewed chapter. The 929 chapters and 23,145 verses come from the pinned KJV PCE. Study completion in the source index is independent of portrait intake. A chapter count records an editorial pass. It implies neither artwork nor owner approval.

For each new book use the exact display name in citations and the single lowercase token in file paths, packet IDs and continuity keys. For example, `1 Samuel 1:1` uses code `1Sa` and file `1samuel-v1.json`. `Song of Solomon 1:1` uses `Song` and `songofsolomon-v1.json`. Start a registry only after checking actual chapters. Use the Joshua structure and record the entire book’s verse count in the source block. Keep chapters contiguous from 1, with verse counts and substantive review notes. For partial coverage set `through_chapter` and `next_chapter`. On completing the last chapter set status to `complete` and omit the next chapter.

Check every identifiable person, including unnamed and genealogy-only mentions. Preserve ambiguous identifications as explicit questions. Reuse the earliest stable ID and its original `profile_ref` across books. Give a new person a distinct ID, precise verse anchors, relationships and a proposed v1 profile that separates appearance choices from Scripture. Record paired or collective occurrences and depiction holds in the chapter and identity notes. Maintain the [family catalog](../../docs/PORTRAIT-CONTINUITY.md) before release. Keep each registry and continuity file within the publisher’s 512 KiB read limit and allow four characters for `-key` in the 120-character asset ID. If a large genealogy approaches the limit, plan a reviewed storage change before freezing it. Never discard evidence to fit.

## Identity claims

[Version 1 schema](identity-claims-v1.schema.json) · [Checked claims and occurrences](identity-claims-v1.json) · [Cross-project links](../../docs/PASSAGE-IDENTITY-LINKS.md)

The sidecar records an editorial assessment of whether two references identify the same person. Each claim has a stable ID and one lexicographically sorted pair. A `person:` endpoint names a registry ID. An `occ:` endpoint anchors exact wording to a single KJV verse, useful for an alias or a person awaiting a registry entry. Keep the occurrence stable after assignment. A claim alone never merges people, suppresses a candidate, selects a likeness or changes a hold.

Assess confidence in an identification or distinction as **high** for explicit or strongly convergent evidence, **moderate** for substantial indirect evidence, **low** for weak evidence, or **undetermined** when the evidence cannot settle the question. Record why. Each item identifies its stance toward the assessment and whether it identifies the person or supplies background. Supply an exact source locator, provenance and date when known. For archaeology, identify the object or excavation record and publication. For tradition or historical writing, identify the witness and passage. For inference, identify the editorial reasoning and its source. General archaeological setting or a late tradition by itself cannot establish an identification.

Run `python3 scripts/identity_claims.py` from the checkout. Add `--cutoff 'Ex 40:38'` to export only assessments supported by that point in the KJV. Mark the evidence used for the relation, confidence and rationale with `assessment_basis: true`. The assessment becomes visible only when every basis item is visible. Add later corroboration or outside context with `assessment_basis: false` and keep it out of the earlier rationale. The exporter hides optional items beyond the cutoff while retaining the original assessment. External or inferred evidence is hidden unless the caller explicitly selects `--include-external`. Use the exact source spelling at each cutoff. Numbers 13:8 has Oshea and 13:16 supplies Jehoshua. Hoshea occurs in Deuteronomy 32:44 and belongs to that later snapshot.


Read the relation within its scope. Existing unscoped records assess personal identity. A high-confidence shared named literary tradition assesses correspondence between texts only. A witness endpoint has the form `witness:<underlying-witness-id>:<figure>`. Its external basis identifies a dated witness and an exact locator. Editions of one inscription and sections of one work share their witness ID. External endpoints disappear from Scripture-only snapshots. Consume individual assessments directly without transitive merging or portrait assignment.

After canonical profile intake, an occurrence may include an explicit `person_id`. The profile must already be anchored by that verse. For example, `occ:nu-12-1-ethiopian-wife` points to `ethiopian-wife-of-moses`. This records the subject of the occurrence. Claims involving Zipporah or Tharbis retain their separate assessments. Keep the occurrence ID in references and export only bindings on occurrences visible at the selected cutoff.
