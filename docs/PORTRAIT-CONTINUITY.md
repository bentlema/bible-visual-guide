# Family resemblance and historical setting

Mark approved this prospective art direction on December 26, 2026. Apply it at preparation of each **new** roster. Keep every frozen roster, charge, decision and original intact. The Evi–Ammihud release continues verbatim. The examples for earlier people are design studies only. There is no second-pass authorization.

## How to review a person

1. Work from the checked KJV Pure Cambridge Edition passage and the registry ID, including its book and identity qualifiers. Verify family links in context. Check direct parents first, then siblings and grandparents. Keep uncertain, adoptive, household, tribal and genealogically distant links distinct. For example, do not assume every “son of” names the immediate biological father. Never resolve a disputed identity by visual similarity.
2. Maintain the [catalog](../art-direction/continuity) for the book before freezing inputs. Each person needs a Scripture anchor, an individual feature and a region entry. Each direct parent link names the two canonical keys, relation, Scripture reference and one subtle shared feature. Check both parents when known. If no reliable link is available, document the reason in family_note. Record sibling or grandparent observations in that note and carry a selected subtle cue into the individual description where appropriate. Never fabricate a parent to satisfy the tool.
3. Look first at approved portraits. Keep one or two recognizable details, for instance the arc of a brow or a small hollow in the chin. Vary the rest of the face, including jaw, eye spacing, hairline and apparent age. Vary the prominence of shared details between siblings. The same cue can be planned before either relative is painted. No fixed rule assigns a feature by the sex of parent or child. Check for contradictions with the base description. Never give the model a copied face or make clothing the only distinction.
4. Review the place, period, role, migration and ancestry independently. Record passage or historical sources under regions. Give the prompt concrete direction for clothing, hair, complexion and setting as supported. Explicit Scripture controls. All other appearance choices are artistic. Consult several modern references when useful for the range of variation. Never derive a fixed face or skin tone from a country, ethnic label, surname, residence, or a proposed mapping of a biblical ancestor to a modern nation. Leave uncertain origins open.
5. Review the complete compiled text for the entire sheet before dispatch. The checks detect missing inputs, inconsistent identifiers and changed text. They cannot judge historical accuracy or visual resemblance. After rendering inspect the actual portraits for plausible family resemblance, natural age differences, distinct identity and regional variety. Report conflicts for owner review. No automatic replacement.

## Examples and sources

- **Numbers 34:21–24.** Elidad and Chislon share a small central hollow in the chin. Bukki and Jogli share the tilt of the outer eyes. Hanniel and Ephod share the curve of the nose bridge. Kemuel and Shiphtan share a shallow dip in the upper lip. All eight are individual designs. See the [Numbers catalog](../art-direction/continuity/numbers.json).
- **Genesis 41:45–52.** The [family example](../art-direction/continuity/genesis.json) shows two different sons with a subtle contribution from both Joseph and Asenath. Residence in Egypt does not replace Joseph's family history.
- **Numbers 12:1.** Preserve “Ethiopian” and the unnamed wife's distinct record. A Northeast African interpretation is reasonable. Do not equate biblical terminology with one modern nationality or assume every descendant of Cush shares one appearance. Compare [UCL on Nubians in Egypt](https://www.ucl.ac.uk/museums-static/digitalegypt/nubia/nubians.html) and [modern Ethiopian diversity](https://doi.org/10.1038/s41467-021-23712-w).
- **Exodus 2:11–12.** Consult Nile Valley material evidence and distinguish work clothing from royal imagery. [UCL's Petrie Museum](https://www.ucl.ac.uk/3dpetriemuseum/stories/ancient-life/arts-and-craft/egyptians-in-art.html) explains idealized figures and conventional painted colours. Use natural skin tones and individualized faces.

## Automatic parent reads before a new release

Mark authorized this use on December 26. [Publisher instructions](https://github.com/bentlema/bible-visual-guide-publisher/blob/70b78f9e56ffbedccde5b6d69e1ce58d4b98e5c7/docs/ARCHITECTURE.md) and [qualification](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/51996356963). Never change frozen work or replay qualification.

1. After ordinary roster and Scripture review but before freezing, run `python3 -B scripts/portrait_continuity.py parents "$DRAFT"`. This identifies direct parents outside the roster. A candidate is not evidence of approval. Check the actual decision and receipt against the current guide, including legacy migration evidence if applicable. If none are eligible, proceed with shared text cues. Never sign an unapproved reference.
2. Reuse verified private bytes first. If remote retrieval is needed, publish only the returned roster object to `docs/portrait-authorizations/SCOPE-parents.json` and the reviewed catalog through normal metadata admission. The eight ordered IDs must match at freeze. Wait for green main. Check prior requests, holds, current lock, time, private probe and regional connectivity. No simultaneous sheet read. Use private scratch outside **every** Git ancestor, including the runner workspace. Check curl, TLS and the private artifact channel before signing.
3. Follow the publisher contract for one exact request per distinct eligible parent, shared across siblings. Stage at media-stage/parent-UUID using create_branch, verify guard, delay and promote non-force with expected head. Validate fresh heads, signer, ZIP and log digest. Consume once with the private publisher consumer. Complete inside 300 seconds of signing. Never repeat a request, rerun, GET or ambiguous transfer. Preserve evidence privately and reconcile uncertainty. No raw image, signed URL, credential or bundle in Git.
4. Inspect verified pixels, record observed family cues as artistic choices, use visual pins only for supported series decisions and the text route for migrated references. Never attach a parental image to a new native call. Use reviewed text when unavailable, and report the gap. The separate eight-person sheet budget is unchanged.

## Coordinator commands

Run at the guide root. DRAFT is a private ordinary series inputs JSON before compilation. PRIVATE is a separate owner-only directory outside Git. The commands assume these shell variables, SCOPE and REVIEWER have been set.

```bash
python3 -B scripts/portrait_continuity.py references "$DRAFT" "$PRIVATE"
python3 -B scripts/portrait_continuity.py prepare "$DRAFT" > "$PRIVATE/review-inputs.json"
```

The lookup checks supported series owner decisions against the exact portrait receipt and version. If an approved relative is already available privately, stage the verified original under its SHA-256 plus .png in PRIVATE. Rerun references, inspect the verified pixels, copy the selected visual object into its catalog link and record the observed cue in trait. Resolve conflicting approvals manually. Use the existing authorized recovery path where available. The automated eight-member reader cannot request unrelated originals. Never reuse a read, broaden IAM, or attach an unverified image. Without accessible bytes, use reviewed text, note the limitation and omit visual. For new images dispatch the exact compiled prompt alone.

Review the output, then install it only as the new docs/portrait-authorizations/SCOPE-inputs.json beside the normal new authorization. Review and stage metadata under the existing guard. Never redirect into a prior packet. The continuity block snapshots the sources and cues inside the inputs already covered by the release hash. Use this entry point in place of calling series_release directly.

```bash
python3 -B scripts/portrait_continuity.py check "$SCOPE"
python3 -B scripts/portrait_continuity.py freeze "$REVIEWER" "$SCOPE" > "$PRIVATE/manifest.json"
```

Freeze accepts one to three scopes and checks each before delegating to the existing release builder. Keep the existing mirrored release, review, charge and publication procedures. Do not recompile a frozen release when the catalog changes.

After the normal single-use private read, verification and durable sheet checkpoint, use the same verified member directory, with PERSON.png originals, to run:

```bash
python3 -B scripts/portrait_continuity.py gallery "$SCOPE" "$PRIVATE"
```

For linked rosters open family-review.html locally beside the files. It labels parent and child, shared cue and reference. Review alongside the usual eight-person comparison. A text-only relative stays labeled as such. This optional private view never enters Git, the ten published derivatives or a new reader request. Do not interrupt mandatory verification to produce it. If scratch has expired, keep the normal packet and report the missing family view.

Run focused tests with python3 -B -m unittest discover -s tests -p test_portrait_continuity.py.
