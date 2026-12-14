# Sabtah v1 · Genesis 10:7

The unique [published charge](https://github.com/bentlema/bible-visual-guide/commit/05d2bf40ef85c0458e2c910c9f224aff56efc672) has attempt `e7d52415a82709233efa31289949aec4`. The receiving process exited during charge-CI exchange, before it requested native generation. Zero image calls were made for this identity in this invocation. No returned original exists. Keep the charge. Exclude Sabtah from automated selection.

## Optional owner-operated manual replacement

For one manual replacement use the [exact pinned prompt](https://github.com/bentlema/bible-visual-guide/blob/05d2bf40ef85c0458e2c910c9f224aff56efc672/production/portraits/prompts/sabtah-v1.txt) below. Save the original PNG download as `sabtah.png`. Upload the original file, without resizing or conversion. If the tool returns another format, preserve those original bytes and report the actual extension. Identify the upload as a manual replacement for this attempt.

> Sabtah. Identity in Genesis 10:7: Son of Cush. Physical details below are proposed artistic choices unless the passage states them. Adult study as an artistic convention; the citation supplies no numerical age for this view. Face: rectangular face, low cheekbones. Eyes: rounded dark eyes, high outer brow. Nose: high bridge, blunt tip. Hair: brown tight curls, high temples. Complexion: umber with a neutral undertone. Build: slight frame, straight shoulders. Garment: pale woven tunic beneath a brown mantle. Suggested subtle family trait: a slight lift at the outer corner of each eye. Keep the rest of the face individual. Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. Let the structure of the face, hairline and eye spacing carry the identity. Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, rich natural pigments, luminous daylight and clear separation between lit and shaded planes. Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. Show only this person in the stated reference stage, wearing period-appropriate woven clothing. No narrative action, lettering, modern accessories, borders or halo.

To deliver a PNG from a local clone, put the original in Downloads, then run from the repository root:

```bash
git fetch origin main
git switch -c recovery/sabtah-v1 origin/main
test ! -e production/portraits/originals/sabtah.png && cp -n ~/Downloads/sabtah.png production/portraits/originals/sabtah.png
sha256sum production/portraits/originals/sabtah.png
git add -- production/portraits/originals/sabtah.png
git commit -m "Supply original manual Sabtah v1 replacement for reconciliation"
git push -u origin recovery/sabtah-v1
```

Send the original SHA-256 and branch name for coordinator verification against the retained charge before incorporating it on main.
