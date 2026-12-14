# Aram son of Shem v1 · Genesis 10:22

The unique [published charge](https://github.com/bentlema/bible-visual-guide/commit/c7afe071722da9a48b976f1b8dd87f7bfc540fb8) has attempt `8160fa7fdff8b92587960d217c6c40dd`. The receiving process exited during charge-CI exchange, before it requested native generation. Zero image calls were made for this identity in this invocation. No returned original exists. Keep the charge. Exclude Aram son of Shem from automated selection.

## Optional owner-operated manual replacement

For one manual replacement use the [exact pinned prompt](https://github.com/bentlema/bible-visual-guide/blob/c7afe071722da9a48b976f1b8dd87f7bfc540fb8/production/portraits/prompts/aram-son-of-shem-v1.txt) below. Save the original PNG download as `aram-son-of-shem.png`. Upload the original file, without resizing or conversion. If the tool returns another format, preserve those original bytes and report the actual extension. Identify the upload as a manual replacement for this attempt.

> Aram. Identity in Genesis 10:22: Son of Shem. Physical details below are proposed artistic choices unless the passage states them. Adult study as an artistic convention; the citation supplies no numerical age for this view. Face: broad square jaw, narrow temples. Eyes: wide-set amber-brown eyes, gently arched brows. Nose: straight bridge, rounded tip. Hair: thick coarse black waves, even hairline. Complexion: umber with a neutral undertone. Build: tall, sloping shoulders. Garment: smoke-blue woven wrap over a plain tunic. Suggested subtle family trait: a rounded outer ear with a small attached lobe. Keep the rest of the face individual. Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. Let the structure of the face, hairline and eye spacing carry the identity. Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, rich natural pigments, luminous daylight and clear separation between lit and shaded planes. Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. Show only this person in the stated reference stage, wearing period-appropriate woven clothing. No narrative action, lettering, modern accessories, borders or halo.

To deliver a PNG from a local clone, put the original in Downloads, then run from the repository root:

```bash
git fetch origin main
git switch -c recovery/aram-son-of-shem-v1 origin/main
test ! -e production/portraits/originals/aram-son-of-shem.png && cp -n ~/Downloads/aram-son-of-shem.png production/portraits/originals/aram-son-of-shem.png
sha256sum production/portraits/originals/aram-son-of-shem.png
git add -- production/portraits/originals/aram-son-of-shem.png
git commit -m "Supply original manual Aram son of Shem v1 replacement for reconciliation"
git push -u origin recovery/aram-son-of-shem-v1
```

Send the original SHA-256 and branch name for coordinator verification against the retained charge before incorporating it on main.
