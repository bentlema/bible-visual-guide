# Preview a frozen Visual Bible portrait or roster

The [adapter](bible_adapter.py) previews a released portrait or an entire eight-person roster as JSON on stdout. It reads a specific local Git commit, verifies the KJV PCE bytes and uses the guide's [packet validator](../../scripts/series_policy.py) for the ordered roster and release hashes. Run from a trusted guide checkout with the required Git objects available locally. For partial clones use [Git 2.45+](https://git-scm.com/docs/git/2.45.0) so the adapter can disable lazy fetching.

## Full roster at the production pause

Use one person ID or `--roster`. The following command reads an already completed release.

```bash
python3 -B tools/image_gen/bible_adapter.py \
  --commit 8c7dedcabb49df553b56542a2ec112ed81a05d3b \
  20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz --roster
```

`preview_roster(commit, scope)` validates each member from the same snapshot and returns a single object containing the guide commit, scope, release digest and eight ordered `requests`. It emits nothing to stdout on a validation failure, including a bad eighth member. The envelope and each request's metadata set `preview_only` to true and `render_authorized` to false. Keep exports private. They include subject records and exact prompts.

At the [pause](../../docs/CURRENT-HANDOFF.md), a separate offline comparison of both rosters against the pinned source tree matched 16 charged prompt hashes, 16 original receipts, 20 review assets and three family links. Both batches are spent. Approval and hold records must be reconciled separately from the preview. An active manifest alone cannot identify unstarted work.

## Single portrait

```bash
python3 -B tools/image_gen/bible_adapter.py \
  --commit 23dc900ac51eb0305d4508b43613596922c4b085 \
  20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz \
  achsah-daughter-of-caleb
```

Use `preview(commit, scope, person_id)` for one request in Python. The subject combines the stable person ID and life stage. The creative version stays separate. The prompt is the exact frozen text, including whitespace. Style describes that text. Never append another style instruction. The request preserves the profile, aliases, biblical anchors, regional context, artistic choices, relationship notes, shared traits and individual distinctions. The sheet metadata carries the ordered IDs, labels, one-based position, eight keys, comparison and preview names.

[Family evidence](../../docs/PORTRAIT-CONTINUITY.md) stays editorial. A relative with a visual pin must have an exact approved decision, receipt digest, object version and image digest. The adapter reads only metadata for these pins. With text-only cues the references list is empty. A shared brow or chin can still survive in the prompt. Never attach a relative's portrait to the native call.

## What the rehearsal established

At [23dc900a](https://github.com/bentlema/bible-visual-guide/commit/23dc900ac51eb0305d4508b43613596922c4b085), all 16 CLI previews matched the [existing producer](../../scripts/series_producer.py) byte for byte on prompt text. All eight available charge prompt hashes matched. Both packets retained their roster and ten derivative names. Three family links survived. Achsah's 955-byte prompt includes Caleb's gently angled brows. Bohan's note preserves uncertainty about his generation. The visual pin check was tested with synthetic metadata.

These are read-only previews, including for already charged portraits. The sandbox rejects this project. No preview reserves a call, infers a likeness decision or proves visual quality. Before enabling a real producer, reconcile both live manifests, holds, attempt history, budgets and [publication evidence](../../docs/S3-SERIES.md). Keep [owner decisions](../../docs/REVIEW-BACKLOG.md) separate from technical completion. Confirm labeled sheet and family comparisons against exact pixels before cutover.
