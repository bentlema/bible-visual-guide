# Source inventory and recovery boundaries

Inspected December 9, 2026. This records the source baseline for the new Visual Bible Guide. It does not report new painting production, new visual acceptance, or a completed recovery of the historical gallery.

## Pinned source

The source repository is [bentlema/bible-study-guide](https://github.com/bentlema/bible-study-guide). Its inspected main commit is [`7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0`](https://github.com/bentlema/bible-study-guide/commit/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0), tree `d0cd352fccddab9b3c7dd29aed8effbf837b700c`. These are provenance references, never reset targets. No changes to the source repository are part of this migration.

The pinned [source instructions](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/AGENTS.md) require preservation of accepted artwork and immutable Scripture. The [asset credits](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/ASSET-CREDITS.md) distinguish artistic interpretation, release JPEGs, generated masters, and third-party material.

## Existing artwork available for exact import

The pinned tree contains **195 JPEGs / 112,557,373 bytes** under `assets/paintings/`:

| Artwork group | Files |
|---|---:|
| Book covers | 66 |
| Genesis chapter openings | 50 |
| Exodus chapter openings | 40 |
| Leviticus chapter openings | 27 |
| Numbers chapter openings | 4 |
| Deuteronomy chapter openings | 4 |
| Joshua chapter openings | 4 |
| **Total** | **195** |

These are existing source JPEGs with historical review records. Import preserves their bytes and prior review scope; it is not a new visual review. The JPEGs are not the original generated PNG masters. A cover or chapter opening does not automatically satisfy subsection coverage.

The [main artwork plan](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/data/artwork-plan.json) has 183 records. The pinned `source/data/artwork-plan-numbers-01-04.json`, `artwork-plan-deuteronomy-01-04.json`, and `artwork-plan-joshua-01-04.json` add four records each. Together these map one-to-one to all 195 JPEG filenames. The later chapter-expansion plans are not evidence of finished paintings and must not be imported as accepted assets.

Preserve the corresponding `source/data/artwork-validation.json`, `artwork-validation-exodus.json`, `artwork-validation-leviticus.json`, `artwork-provenance-leviticus.json`, and the three `artwork-validation-<book>-01-04.json` records. Their review methods and limits differ. In particular, legacy original-PNG hashes do not identify the release JPEGs; verify JPEG hashes separately.

## Metadata mapping

Each plan is an object with `style` and an `artworks` array; some also contain `edition`, `book`, or `scope`. Preserve each artwork's original `id`, `book`, `chapter`, `kind`, `title`, `biblical_basis`, `scene`, and `prompt`. Also preserve any `caption_note`, correction prompts/history, interpretive `limits`, generation provenance, and review references.

Use `planned_reader_path` or `eventual_reader_asset` when supplied. Otherwise the existing JPEG is `assets/paintings/` plus `filename` with its `.png` suffix replaced by `.jpg`. The PNG filename is historical generation metadata, not proof that a PNG is present.

Prefer an explicit `caption` and `alt_text`. Older records lack those fields: a caption assembled from title, Scripture basis, and `caption_note`, or alternative text derived from `scene`, must be identified as derived display metadata. Keep the original record intact. Never replace original book IDs such as `book-01` with new identifiers just to match filenames.

## Scripture and scene boundaries

The pinned [KJV PCE corpus](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/data/TEXT-PCE.txt) is 4,492,936 bytes, Windows-1252, Git blob `6d599524ddd617893056b37e66894ac87430d06d`. Its verified SHA-256 is:

```text
ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5
```

Copy it without normalization or re-encoding. Derive working passage text separately. Book names, numbers, and slugs come from the pinned [books.json](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/data/books.json); its study-completion fields describe the source study guide, not Visual Bible completion.

The existing [Genesis 5 Reading map](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/genesis-chapters/05.md) supplies the three proposed pilot ranges: **5:18–24**, **5:25–27**, and **5:28–32**. The next source range is **Genesis 6:1–4**. These are assignment recommendations, not produced-image claims. Range-based production IDs must retain a future mapping to recovered historical section IDs.

## Existing candidates and historical recovery gaps

The remote main tree does not contain the old separate Visual Bible gallery, builder, canonical section manifests, or shared Visual Bible handoff. The historical `visual-bible/collection-01` at `5decd300fa710bf9cbf8ca39f6987da44c99cf70` was reported to contain 221 paintings, including 26 accepted Genesis 1–4 subsection paintings. Those **26 subsection images and the historical gallery/IDs remain recovery gaps**. This inventory does not claim they were restored. Their absence does not authorize regeneration.

Retained scoped branches hold additional evidence:

| Source branch | Pinned head | Relevant state |
|---|---|---|
| `visual-bible/01-genesis` | `fe4e410b89faf5182616017880c99a3a4f230ba0` | Genesis 5:1–5 saved candidate; 5:6–17 published viewing candidate; neither independently accepted or registered |
| `visual-bible/02-exodus` | `6a33da2585bac5bcfc4f312f2af7f71bfa387742` | Three scoped reuse assignments; no new painting |
| `visual-bible/03-leviticus` | `f030af18721321b6ae28bea66e6760925206d0ff` | Separate book handoff |
| `visual-bible/04-numbers` | `d52dff8d2b8946dbfdb7183ae04335e6bdf7907d` | Scene inventory and handoff |
| `visual-bible/05-deuteronomy` | `3e08cd942177269bb2c4f1927bed7f5117b96166` | Producer-reviewed 1:6–8 candidate, original PNG parts, viewing JPEG, staged records |

The pinned [Genesis handoff](https://raw.githubusercontent.com/bentlema/bible-study-guide/fe4e410b89faf5182616017880c99a3a4f230ba0/docs/handoffs/visual-bible-01-genesis.md) identifies 5:18–24 as the next unproduced passage. Preserve 5:1–5 and 5:6–17 candidates without generating replacements; the exact 5:6–17 original remains unresolved. The pinned [Deuteronomy handoff](https://raw.githubusercontent.com/bentlema/bible-study-guide/3e08cd942177269bb2c4f1927bed7f5117b96166/docs/handoffs/visual-bible-05-deuteronomy.md) records how to reconstruct its candidate original and its limited review status. Keep candidates outside accepted-art counts until the appropriate review and registration occur.

## Notices and attribution

No repository-wide license or painting-specific license file appears in the inspected source tree. Preserve the source's asset-provenance notices; this inventory does not assign a new license to imported works. The original records attribute these paintings to built-in image generation, with an explicitly identified vidIQ candidate on the Genesis branch. Do not generalize that candidate's provider to the accepted legacy collection.

The source [PCE provenance entry](https://raw.githubusercontent.com/bentlema/bible-study-guide/7e8e1f7ca0a569e583c6b1322b6cbfb3c459fac0/source/data/research-root.json) identifies Mark's supplied corpus and links Bible Protector's publishing-permission statement. Retain that attribution. No teacher articles, video frames, audio, logos, or private research copies are needed for this artwork import.

The source includes DejaVu notices at `assets/fonts/LICENSE.txt` and `source/maps/painted-atlas-v1/fonts/LICENSE_DEJAVU`. If those fonts are copied, their notices must accompany them. Painted Atlas assets have separate source credits and are outside this painting migration.

## Completed import into this repository

The initial published setup preserved all 195 accepted JPEGs and the PCE corpus byte-for-byte. It also retained five recovered candidate files, totaling 9,181,944 bytes, in `catalog/recovered-candidates.json`: the Genesis 5:1–5 original PNG and viewing JPEG recovered from the saved December 5 checkpoint; the Genesis 5:6–17 viewing JPEG; and the Deuteronomy 1:6–8 original PNG reconstructed from its published parts with its viewing JPEG. These are candidates, not newly accepted artwork. The Genesis 5:6–17 original and the 26 historical Genesis 1–4 subsection originals remain unresolved.
