# Native image worker

**The old Git artwork procedure below is retired.** Follow [the handoff](CURRENT-HANDOFF.md), [the S3 publication protocol](PRODUCTION-PUBLICATION-PROTOCOL.md) and [metadata admission](OFF-GIT-MEDIA-GUARD.md). Keep originals and derived files in private scratch and versioned S3. Never upload media to GitHub, even to a temporary branch. No active dispatch is authorized by this document.

## Historical procedure

Read `AGENTS.md`, `production/queue.json`, the assigned scene brief and prompt, and `docs/AUTOMATION.md`. Start from a fresh checkout of the live `main` branch. Preserve the old study-guide repository and all accepted or recovered paintings. The owner authorized a three-call pilot and chose to pause afterward.

## Before claiming work

1. Verify that the built-in image tool, a shell, image inspection, and GitHub publication are actually available in this run. Do not substitute API billing.
2. Read the queue with `python3 scripts/queue.py status`. Any pre-existing `generating`, `dispatched`, or `needs_reconciliation` attempt is recovery work: do not replay its generation. A failed tool call can still have created an image.
3. Run `python3 scripts/queue.py validate`. The immutable PCE source is Windows-1252; preserve its bytes. Scene briefs contain the exact assigned verses, and their source is `source/data/TEXT-PCE.txt`.
4. Inspect the actual reference paintings listed by the scene. Keep the established watercolor and engraved-pen style. Read only the relevant chapter/brief; do not reconstruct the whole project history.

## One painting transaction

Use a real distinct run ID, and use the execution kind that actually occurred. `background_automation` or `scheduled` requires an actual scheduled run. A subagent is `subagent`; an inline schedule execution is `inline_automation`.

The first foreground run claims one scene. The bounded scheduled assignment can claim at most the two remaining pilot scenes. Perform these commands one scene at a time, substituting the actual scene and run IDs. Prompt files have a `.txt` extension.

```bash
python3 scripts/queue.py claim --run-id YOUR_RUN_ID --kind foreground --count 1
```

**Publish the claim**, then:

```bash
python3 scripts/queue.py begin --run-id YOUR_RUN_ID --scene SCENE_ID --prompt-file production/prompts/SCENE_ID.txt
```

**Publish the reserved attempt**, then:

```bash
python3 scripts/queue.py authorize --run-id YOUR_RUN_ID --scene SCENE_ID
```

This writes a one-time dispatch intent. It does not yet authorize an unpublished image call. **Publish this dispatch marker**, synchronize the working copy to that exact published commit, then:

```bash
python3 scripts/queue.py verify-publication
```

Only the same uninterrupted worker that created this new dispatch may now call the built-in image tool **once** with the saved prompt. This publication check does not authorize reuse of a previous dispatch. Record the actual tool call identity and observed result when available.

### Save before advancing

Copy the exact generated original into `assets/originals/SCENE_ID.png` (or `.jpg` if the actual original is JPEG). Use the actual returned local file or data bytes. Never infer a generated file from a filename, substitute a reference picture, redraw a placeholder, or re-encode the original. Keep any display derivative separate. Built-in tools may save under the current environment's generated-image directory; inspect the actual result and directory rather than assuming an old machine's path exists.

If the image tool returns a data URL without a local file, save those exact decoded bytes. If neither a file nor transferable original bytes are available, record the blocker and stop without calling the generator again. Preserve the returned image in the tool's output, and do not call it durably published in this repository until the bytes are actually committed and read back.

```bash
python3 scripts/queue.py record --run-id YOUR_RUN_ID --scene SCENE_ID --image assets/originals/SCENE_ID.png
```

Run `python3 scripts/build_gallery.py` to include the saved image with its pending-review label, then publish the original, queue, and gallery immediately, before a second generation. Obtain an actual independent pixel review against the brief and references. Save substantive notes under `production/reviews/SCENE_ID.md`, then:

```bash
python3 scripts/queue.py review --scene SCENE_ID --reviewer ACTUAL_REVIEWER_ID --decision accept --notes-file production/reviews/SCENE_ID.md --inspected-image
python3 scripts/build_gallery.py
python3 scripts/queue.py validate
python3 scripts/verify_collection.py
```

Use `--decision needs_revision` when warranted; do not spend another call automatically. Publish the review, updated queue, and gallery. Budget counters are reserved attempts, including uncertain outcomes, and are not measured billable credits.

## Publishing and checkout identity

Normal Git push is preferred when credentials are available. Use a normal fast-forward update; never force-push. The supported GitHub connection can also create blobs, a tree, a commit, and an expected-head branch update. See [publishing](PUBLISHING.md). This route does not require asking for a new token.

After a connector-created commit, your local commit with identical files may still have a different SHA. Fetch and use the exact remote commit. Retain the local draft; if a fast-forward is impossible, use a fresh checkout instead of resetting or discarding it. The queue intentionally rejects a dirty working tree or a local HEAD different from live `main`.

No generation may follow a rejected push, uncertain ref update, or concurrent head change. Re-read live state and reconcile first.

## Recovery and finish

For an uncertain in-flight result:

```bash
python3 scripts/queue.py block --run-id ORIGINAL_RUN_ID --scene SCENE_ID --reason 'Describe the exact uncertain result or preservation failure'
```

Publish that state. If the original is subsequently recovered, `reconcile --help` shows how to attach its bytes to the existing attempt without allocating another call. Never clear an attempt or return it to pending to retry.

At the end, save `python3 scripts/queue.py receipt --run-id YOUR_RUN_ID` under `production/runs/`. Include real scheduler/task metadata in the run report when available. Report the actual source/result commits, original hashes, review scope, remaining budget, and next unfinished scene. Record usage as unavailable unless a real counter is exposed.

After the pilot, select Genesis 6:1–4 only to demonstrate continuation; do not illustrate it. The owner chose to review the three-scene pilot before any further production. The CLI pauses automatically when all three pilot scenes are accepted, and its call cap prevents extra generation even if fewer are accepted.
