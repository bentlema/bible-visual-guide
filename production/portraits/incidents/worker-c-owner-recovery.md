# Bilhah first attempt and outstanding portrait recovery

Decision record for [issue 21](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7675840092), checked December 13, 2026 against main `324e951cf8bf5c0149f2cd1b800d2a53c8ac1274`. This packet does not assign a portrait or authorize a provider call. Use this same record to track each incident through evidence received, reviewed, imported or closed.

## What Mark can do now

In the foreground Coordinator chat, supply a current time-stamped native-service allowance showing room for two calls (Tubalcain outstanding plus one Bilhah), or a current limit with accounting for other use and the outstanding charge. If the service shows no count, report exactly what it displays. An elapsed reset timer or availability of the image button does not establish headroom. There is no additional creative approval needed for the one Bilhah pilot. No manual replacement for Tubalcain has been authorized. If an original or originating run trace already exists, send that now.

## One foreground Bilhah first attempt · waiting for capacity and admission

Keep C paused and check its saved scheduler record and live ledger again at admission. The foreground Coordinator must first publish and verify a fresh single-owner assignment and one attempt on live main, binding the exact prompt, person, accountable foreground session and budget. Require independently reviewed foreground admission that excludes concurrent claims and rejects repeated entry before generation. Record the real foreground execution kind. If either publication or the one-time binding cannot be verified, stop before asking Mark to generate. Provide a single explicit go-ahead to the identified foreground chat for exactly one invocation. Never issue both a C assignment and a foreground assignment. Record the actual result and stop on a timeout or ambiguous result. The normal C scheduler receipt would be `production/portraits/receipts/bilhah-<actual-occurrence-UUID>.json`; a foreground import uses distinct provenance. A/B release is independent of this pilot.

## Bilhah

First attempt pending. No scheduled or foreground assignment.

Stable ID `bilhah`, Genesis 29:29, Genesis profile v1, pointer `/people/bilhah/profile_v1`, profile record SHA-256 `27ad72c65a377a7aab281efa16e0945aac23209f3ca6f4518de7f278693481da`. [Pinned prompt file](https://github.com/bentlema/bible-visual-guide/blob/324e951cf8bf5c0149f2cd1b800d2a53c8ac1274/production/portraits/prompts/bilhah-v1.txt), 1230 bytes, SHA-256 `b41d838ea52b1be72bb6d6fd0e4e315002739df3fc9bd612e12ecf279eb62a47`. The exact UTF-8 text ends at the final period.

```text
Bilhah. Identity in Genesis 29:29: Handmaid given to Rachel. Physical details below are proposed artistic choices unless the passage states them. Adult study as an artistic convention; the citation supplies no numerical age for this view. Face: long oval, gently rounded chin. Eyes: wide-set amber-brown eyes, gently arched brows. Nose: long nose with a slightly downturned tip. Hair: brown tight curls, high temples. Complexion: sun-browned tan. Build: slight frame, straight shoulders. Garment: undyed flax tunic with a narrow dark hem. No family likeness established in the cited description. Do not borrow the face of another person. Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. Let the structure of the face, hairline and eye spacing carry the identity. Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, rich natural pigments, luminous daylight and clear separation between lit and shaded planes. Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. Show only this person in the stated reference stage, wearing period-appropriate woven clothing. No narrative action, lettering, modern accessories, borders or halo.
```

### Return an existing exact download

Either attach the original download in the Coordinator chat with its source chat/run, timestamp, exact submitted prompt and known provider outcome, or use the following from your local repository. Put the downloaded PNG at `~/Downloads/bilhah.png`. For a native JPEG, use `~/Downloads/bilhah.jpg` and set `ext=jpg` below. For another format, attach the unchanged file for inspection. Copying or renaming a file preserves its bytes. Do not export, convert or screenshot it. The commands stage the original on the dedicated branch only. If the branch already exists, give the Coordinator its link and checksum instead of creating another.

```bash
(
  set -eu
  person=bilhah
  branch=recovery/bilhah-first-attempt
  ext=png
  src="$HOME/Downloads/$person.$ext"
  test -f "$src"
  git fetch origin main
  tmp=$(mktemp -d)
  git worktree add -b "$branch" "$tmp/portrait" origin/main
  cd "$tmp/portrait"
  dest="production/portraits/originals/$person.$ext"
  test ! -e "$dest"
  cp "$src" "$dest"
  cmp "$src" "$dest"
  shasum -a 256 "$dest"
  git add -- "$dest"
  git commit -m "Stage exact owner-supplied $person original for review"
  git push origin "HEAD:refs/heads/$branch"
  git rev-parse HEAD
)
```

Return the branch, commit and SHA-256 with the originating evidence. The Coordinator owns review and integration.

## Tubalcain

Recover existing output only. A assignment bbd70effe3b04c0da2c29157e89a6799, attempt 89a6acff3ce444948be393dea6c039d5, dispatch ee38f1e43dbf4e0c8414b6f5bb41e28f. Original and receipt missing on main. Outcome uncertain, charge held.

Stable ID `tubalcain`, Genesis 4:22, Genesis profile v1, pointer `/people/tubalcain/profile_v1`, profile record SHA-256 `ca0dc0522dfac1358c196ed7f5034e87b7728809b220c3376414b958a2204007`. [Pinned prompt file](https://github.com/bentlema/bible-visual-guide/blob/324e951cf8bf5c0149f2cd1b800d2a53c8ac1274/production/portraits/prompts/tubalcain-v1.txt), 1233 bytes, SHA-256 `4fc21fbbfae2599517ea5df2f05482548fb5f358e8b402c7a701a3b1d965d22e`. The exact UTF-8 text ends at the final period.

```text
Tubalcain. Identity in Genesis 4:22: Son of Zillah. Physical details below are proposed artistic choices unless the passage states them. Adult study as an artistic convention; the citation supplies no numerical age for this view. Face: short oval, full cheeks. Eyes: hooded brown eyes, level brows. Nose: straight bridge, rounded tip. Hair: deep brown straight hair, angled hairline. Complexion: medium brown with copper undertones. Build: compact torso, broad shoulders. Garment: undyed flax tunic with a narrow dark hem. Suggested subtle family trait: a short upper lip with a pronounced central bow. Keep the rest of the face individual. Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. Let the structure of the face, hairline and eye spacing carry the identity. Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, rich natural pigments, luminous daylight and clear separation between lit and shaded planes. Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. Show only this person in the stated reference stage, wearing period-appropriate woven clothing. No narrative action, lettering, modern accessories, borders or halo.
```

### Return an existing exact download

Either attach the original download in the Coordinator chat with its source chat/run, timestamp, exact submitted prompt and known provider outcome, or use the following from your local repository. Put the downloaded PNG at `~/Downloads/tubalcain.png`. For a native JPEG, use `~/Downloads/tubalcain.jpg` and set `ext=jpg` below. For another format, attach the unchanged file for inspection. Copying or renaming a file preserves its bytes. Do not export, convert or screenshot it. The commands stage the original on the dedicated branch only. If the branch already exists, give the Coordinator its link and checksum instead of creating another.

```bash
(
  set -eu
  person=tubalcain
  branch=recovery/tubalcain-ee38f1e4
  ext=png
  src="$HOME/Downloads/$person.$ext"
  test -f "$src"
  git fetch origin main
  tmp=$(mktemp -d)
  git worktree add -b "$branch" "$tmp/portrait" origin/main
  cd "$tmp/portrait"
  dest="production/portraits/originals/$person.$ext"
  test ! -e "$dest"
  cp "$src" "$dest"
  cmp "$src" "$dest"
  shasum -a 256 "$dest"
  git add -- "$dest"
  git commit -m "Stage exact owner-supplied $person original for review"
  git push origin "HEAD:refs/heads/$branch"
  git rev-parse HEAD
)
```

Return the branch, commit and SHA-256 with the originating evidence. The Coordinator owns review and integration.

## Lamech, son of Methusael

Trace only. B dispatch 868ceff0bf4e4fa2a7136fe46ba41edd. Original already published, SHA-256 ca059d35af76a3f2761db4d4da37e67d1424fcf20523818f257a18ef456ba9a1. Receipt SHA-256 6c7ca21886e606ae5f91a29796fc714a116fa00863aea55a8909c7f4490538d2. Send originating terminal report or authenticated trace tying the dispatch to the save. No generation or upload needed.

Stable ID `lamech-son-of-methusael`, Genesis 4:18, Genesis profile v1, pointer `/people/lamech-son-of-methusael/profile_v1`, profile record SHA-256 `7524a3cad6c1c7acc124255ce9a355a035ad5c5c7d8bab0774d8b8169b9cd7a2`. [Pinned prompt file](https://github.com/bentlema/bible-visual-guide/blob/324e951cf8bf5c0149f2cd1b800d2a53c8ac1274/production/portraits/prompts/lamech-son-of-methusael-v1.txt), 1331 bytes, SHA-256 `480d2b6fabeb13fd1910c53ffdeb8bd9601ae1502e6b7dad43705a2989214c2e`. The exact UTF-8 text ends at the final period.

```text
Lamech. Identity in Genesis 4:18: Son of Methusael. Physical details below are proposed artistic choices unless the passage states them. Adult study as an artistic convention; the citation supplies no numerical age for this view. Face: Long narrow lower face, projecting chin and hollow temples. Eyes: Close almond-shaped hazel-brown eyes under dense, low brows. Nose: Low nasal root, broad nostrils and a level tip. Hair: Black compact curls, hairline set high above a narrow forehead. Complexion: sun-browned tan. Build: slight frame, straight shoulders. Garment: oatmeal-colored woven tunic with muted rust edging. Suggested subtle family trait: a clean diagonal from the ear toward the jaw angle. Keep the rest of the face individual. Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. Let the structure of the face, hairline and eye spacing carry the identity. Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, rich natural pigments, luminous daylight and clear separation between lit and shaded planes. Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. Show only this person in the stated reference stage, wearing period-appropriate woven clothing. No narrative action, lettering, modern accessories, borders or halo.
```

## Import and continuation

A staged branch alone is not evidence of generation or owner acceptance. Verify the source checkout, prompt and image digests, native format, complete strict decode, duplicate check and the owner's decision on that exact image. Collect independent visual and provenance review. A guarded import modeled on Isaac must bind this person's incident and digest, retain the historical ledger row and charge, publish an attributed recovery receipt and candidate status, then update appropriate labeled keys. Publish with a non-force expected-head update and read back the original, receipt and CI. The Isaac importer is hard-coded to Isaac. Never fabricate a scheduler run or consumed dispatch proof.

On demonstrably unstarted work, allow fresh requeue only after retirement and fencing review. For a confirmed failure, preserve charges and incident evidence, then obtain separate authorization and capacity before any new manual call. For uncertain work, recover the original or trace first. Release a worker only when stale invocations are fenced and a reviewer has cleared the slot. After one verified Bilhah original, receipt and independent review, resume staged batch testing with a new finite assignment per portrait and verified save before advancing. Keep narrative production and Watchdog held. Walter monitors.
