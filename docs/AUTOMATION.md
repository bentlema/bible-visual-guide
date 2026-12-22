# Automated painting production

> **Historical scope.** Limits and commands below describe an earlier phase. For current portraits follow the [S3 series](S3-SERIES.md) and [live handoff](CURRENT-HANDOFF.md). See the [archive index](archive/README.md) for replacements.

The production queue in `production/queue.json` is the durable record of eligible scenes, completed work, reservations, and image-call limits. Workers start from GitHub's live `main`, not from a previous conversation. The owner chose to **pause after the pilot to review quality and usage**. This assignment authorizes no recurring production or images beyond the finite pilot.

## Initial pilot

Use one image worker. The initial allowance is **three image-tool calls in total, including corrections and retries**, for these scenes:

| Scene | Passage | Initial purpose |
| --- | --- | --- |
| Enoch and his walk with God | Genesis 5:18–24 | First foreground production and preservation test |
| Methuselah and his descendants | Genesis 5:25–27 | Eligible for the bounded background run |
| Lamech names Noah | Genesis 5:28–32 | Eligible for the bounded background run |

Use the existing scene IDs and briefs in the queue. This table does not replace them. Genesis 6:1–4 is the next-selection test only: identify it when appropriate, but do not generate it unless the owner subsequently authorizes it in the queue controls.

The intended proof has three stages:

1. Produce, preserve, inspect, and publish one foreground painting.
2. Run a one-shot background task against the published queue for the remaining eligible work, with at most two further image calls and always within the remaining total budget.
3. In a fresh run, demonstrate that published work is recognized and that the next unfinished scene can be selected without generating it.

A correction consumes an image call, so the allowance may produce fewer than three accepted paintings. Reaching a limit is a successful stop condition, not permission to increase the budget. Honor the queue's allowlist, total, per-run, and daily limits in addition to the three-call pilot ceiling. After the pilot, pause for the owner's quality and usage review. Any later production requires a separate owner instruction and updated controls; it is not part of this scheduled assignment.

## Capabilities and evidence

OpenAI documents [standalone scheduled tasks](https://learn.chatgpt.com/docs/automations.md) that start independent chats and [dot coordination](https://learn.chatgpt.com/docs/dots/tasks-and-memory.md) across background tasks. These product descriptions do not establish that a particular task can generate images, transport its outputs, or publish to this repository.

The scheduling connector inspected during setup exposes a prompt, schedule, timezone, timing mode, and supported event triggers. It reports `thread_mode`, environment, model, and reasoning settings when available, but its create/update inputs do not expose selectors for those settings. Inspect the actual saved configuration. A prompt asking for a fresh chat does not prove that `thread_mode` is `new_chat`.

`run_now` may return an `inline_run` instruction. Executing it in the current conversation is an inline test, not a background or fresh-chat test. An active-session subagent also does not establish unattended operation. Do not describe Walter as the task owner unless the saved task or run evidence establishes that ownership.

Background image generation, exact-output preservation, and continuation are **acceptance checks to perform**, not capabilities established by this document. Record the observed execution kind and real task/run identifiers. If an identifier or usage counter is unavailable, say so.

## Worker transaction

Read `AGENTS.md`, `docs/WORKER.md`, the queue, and the assigned brief. Use the queue tool's actual `--help`; do not invent command arguments or edit state to bypass a check.

1. **Claim:** select an eligible scene and create its reservation. Commit and publish the claim with a normal non-force push or expected-head ref update.
2. **Begin:** verify live `main` and reserve one image call using the queue tool. Commit and publish the attempt record.
3. **Authorize once:** verify the exact published attempt against live `main` and persist its one-time dispatch intent using the queue tool. Repeated authorization must fail. Commit and publish this dispatch intent before calling the image tool.
4. **Verify dispatch:** synchronize the checkout to the actual published commit, then use the queue tool's read-only dispatch check to verify the exact live head and published intent. Only the current worker that created this intent may proceed to its one image call. A fresh worker encountering an unfinished dispatch must reconcile it instead of replaying it.
5. **Preserve:** immediately save the exact returned original and actual prompt in the repository. Record the output path, dimensions, byte size, and SHA-256 hash. A message saying that an image was created is not a saved image.
6. **Inspect and publish:** examine actual pixels against the passage, brief, and reference paintings; record the reviewer and real review scope. Publish the generated result and review state before another job. If review must wait, publish the generated output first and leave acceptance pending.

Serialize shared queue and gallery updates. A rejected push or changed remote head requires rereading and reconciliation before further work. Never force-push or overwrite newer state. Do not modify `bentlema/bible-study-guide`.

### Publication through the GitHub connector

A normal Git push and publication through the existing GitHub connector are both permitted. When CLI push credentials are unavailable, the connector can create the required Git blobs, tree, and commit, then update `main` with the expected previous head. Preserve the exact parent relationship and stop on an expected-head mismatch; do not force an update. This path does not require a new CLI credential or an image API key.

After connector publication, synchronize local `HEAD` to the **actual connector-created commit** before a publication check. A local commit with the same tree but a different SHA is insufficient. Fetch and fast-forward only when possible. If the local draft cannot fast-forward, retain it and use a fresh checkout of published `main` for the next operation. Do not force-reset or discard the original working copy. Verify the clean checkout and exact live commit, not just the matching file contents.

## Stop and recovery rules

- A pre-existing `generating` attempt, unfinished dispatch intent, or otherwise uncertain attempt requires reconciliation before more generation. A recorded dispatch is not a replay token. Do not expire its claim, reauthorize it, or regenerate automatically.
- A missing image tool, unavailable original-output transport, inaccessible repository, failed publication, or exhausted limit stops the run. Report the specific blocker without retrying generation or substituting a placeholder.
- A generation call with an ambiguous outcome must be recorded as uncertain. Preserve any returned evidence and stop; a retry could create a duplicate image and charge.
- Use only the built-in image-generation path. An API key, different provider, or different billing path requires the owner's explicit choice.
- Keep actual originals and accepted artwork. Missing historical artwork is a recovery problem, not an instruction to recreate it.

## Acceptance and usage report

Keep a durable per-run report recording the source commit, actual execution kind, available task/run IDs, observed tool access, scene IDs, claim and attempt records, output hashes and paths, review results, remaining budget, and next eligible scene. Record the published image/result commit in a subsequent completion receipt; do not require a commit to contain its own hash. Include actual usage only when exposed; otherwise record `unavailable` or `null`, never estimated credits presented as measured usage.

A scheduler's completed status alone does not establish acceptance. Verify the published files and queue changes, then use actual run metadata to establish whether execution was unattended and fresh. The pilot passes only to the extent these checks have real evidence.

Parallel workers can be considered after that proof. [Subagents consume additional model and tool work](https://learn.chatgpt.com/docs/agent-configuration/subagents.md); greater concurrency is a speed choice, not an established usage saving. [Image availability and usage depend on the execution surface and plan](https://learn.chatgpt.com/docs/image-generation.md).

The bounded assignment is in `production/task-prompt.txt`. Schedule it only as a finite pilot task. Do not create an ongoing production cadence after it finishes.

## Observed pilot result — December 9, 2026

The foreground painting completed and was independently reviewed. One actual scheduled background run then accessed the repository, read the queue and references, recognized that first painting, selected Genesis 5:25–27 next, and published a report through the GitHub connector. It stopped before claiming a scene or making another image call: shell Git could not resolve GitHub, and its advertised image tool did not establish exact-byte transfer followed by repository publication. The scheduled task is finished/disabled and the queue is paused with `background_environment_blocked`. One of three image calls is used; two remain unspent.

The image tool available in this foreground Work execution returned both exact PNG bytes and a local original path and permitted subsequent saving/publication. Do not assume a scheduled task inherits that contract. Select and verify a capable execution environment before re-enabling the queue. A connector-backed checkout implementation alone would not establish image-output transport. Preserve the live-head and original-preservation checks. See [the result and next step](PILOT-RESULT.md).

## Task-creation controls observed after the pilot

The owner's December 9 screenshot of **Scheduled → New task**, with Advanced expanded, shows **Start each run in new chat**, **Model**, and **Effort**, together with repetition and timezone controls. The screenshot shows the new-chat switch off, GPT-6.2 Sol selected, and Light effort. No execution-environment selector is visible. These observed controls do not establish a saved configuration or working background capabilities.

The next bounded check uses [the capability-check assignment](../production/capability-check-prompt.txt), with Repeat off, Start each run in new chat on, and a future one-time start. Leave the displayed Sol/Light selection for this small check; do not infer tool access from the model name. Read back the saved configuration and inspect the actual run afterward. The assignment allows only read-only remote access and a disposable scratch checkout, makes zero image calls, and leaves production paused. It can test connectivity and inspect the image tool's documented contract; actual image generation and original preservation require a later authorized pilot call.

Once a task has been configured through that form, the scheduling connector can update its prompt and schedule while omitting unrelated fields. Verify that the desired thread mode, model, and effort are retained before further execution. Do not recreate tasks merely to change their prompts.
