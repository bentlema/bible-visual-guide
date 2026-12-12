# Current handoff — Visual Bible Guide

**Purpose:** This is the living entry point for every new conversation and coordinator run. The repository is `bentlema/bible-visual-guide`, NOT `bentlema/bible-study-guide`. It is a rolling, verified checkpoint, not a replacement for the live queue or scheduler. Historical hashes are references, never reset targets.

## December 12 · Read-only observation and protected checkpoint fixture

Coordinator 000003 sampled scheduler history at approximately 23:36 UTC and rechecked PR #22 at 23:37 UTC. Branch `engineering/issue-21-continuous-portrait-recovery` was at `7498398bc75e7b74eee4e2b460aecca148967e24` on both reads. Reviewer 000006 occurrence `776094ee-e62c-8331-89ab-b8a257f56ae0` started 23:03:36.244636Z and completed 23:07:03.875076Z. Its result had the same ID and completion timestamp and linked the [exact-head scoped disposition](https://github.com/bentlema/bible-visual-guide/pull/22#pullrequestreview-6316091474) posted at 23:06:38Z. [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49022574073/job/150787483564) succeeded (133 tests on the merge with the same tree). The notification delivery field was unknown. The review accepted the disposable fixture and proposed a capability-restricted observation run.

Only 000003 reported current work (occurrence `26d35c11-9f28-8329-887a-f5ddc62fda3c`, actual start 23:35:45.067971Z). Its latest result belonged to an earlier occurrence. Its historical occurrence `541dc866-78c4-8327-8fb5-4644fffbe00b` was recorded failed at 01:28:43.607069Z. That record describes only that execution. A/B were finished, C and 000008 paused with empty histories; tasks 000001/2 paused. No idle task was classified as a failure. Readback is bounded and does not exclude hidden or late deliveries. The scheduler reports an inherited environment and no environment detail for 000008. Its update interface supplies no tool allowlist. Coordinator performed the read-only sample; 000008 remains paused. See [pinned observation instructions and restore procedure](ISSUE-21-WATCHDOG.md#one-shot-observation-instructions).

This successor adds a disposable witnessed Git recovery backend. The 37 focused tests passed locally. Independent review should reproduce recovery-only and coordinated DB rollback, death after scheduler acceptance and a privileged rewind around acknowledgement. Check witness selection, bypass and residual permits, then publish a scoped exact-head disposition. Live witness isolation, scheduler correlation, authenticated invocation and writer/bypass enforcement remain open. The PR timeline records this successor and its CI. A/B held, C paused; image release and automatic restart remain gated.

## December 12 · Publication admission and process-death recovery

At 13:26 Boise, Coordinator 000003 was the only active scheduled project writer. The scheduler recorded Reviewer 000006 occurrence `55f72cd7-4790-8333-8a09-23b240b07c4a` completed after a later actual start at 19:23:23 UTC. Its [review](https://github.com/bentlema/bible-visual-guide/pull/22#pullrequestreview-6314898567) requested two fixes on `acd1543b12e2d9efc6da89502c3416629dd29972`. [Parent CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49015189287) passed 126 tests. A/B had finished, C and 000008 were paused.

The draft now serializes scheduler revocation and terminal status with durable admission. A service-owned Git lock replaces the prepared subprocess. Disposable tests check the transaction boundary, service SIGKILL after scheduler acceptance, foreign lock preservation, same-tip restore and privileged rewind before acknowledgement. See the [fixture protocol](ISSUE-21-WATCHDOG.md#disposable-git-publication) and [PR timeline](https://github.com/bentlema/bible-visual-guide/pull/22) for successor and CI. Next reviewer should independently exercise lock ownership, scheduler ordering, restore and bypass on this successor. Live dispatch correlation, writer isolation, bypass inventory and an independently retained restore checkpoint remain open. Keep 000008 and C paused and A/B held.

## December 12 · Disposable Git publication

At 12:10 p.m. Boise, draft PR #22 was at `12a9ec2a88815fff298e7d2868c173cd91014aa4`, with base `51bf8596ed3fe0cd7675d63f824a576b21bbfe89`. [Parent validation and the separate read-only review disposition](https://github.com/bentlema/bible-visual-guide/pull/22#issuecomment-7657032532) recorded 118 passing CI tests. The latest formal Reviewer 000006 submission was on the preceding SHA. Only Coordinator 000003 reported an active occurrence. A and B had finished, and C and 000008 were paused.

The Git fixture now exercises a locked branch read at admission and a durable exact-child intent before publication. Eight new tests cover competing branch movement, process death on either side of the Git update, divergent recovery, privileged rollback and a late writer after fence replacement. All 26 watchdog tests passed locally. See [the protocol and restore assumptions](ISSUE-21-WATCHDOG.md#disposable-git-publication) and [PR #22](https://github.com/bentlema/bible-visual-guide/pull/22) for the published SHA, CI and independent review. The next engineering writer must resolve any findings on that SHA first. Live dispatch correlation, writer isolation, ref protection, bypass actors and restore guarantees still require evidence. Keep 000008 and C paused and A/B held.

## December 12 · Watchdog recovery fixture and scheduler verification

At 10:59 Boise, main was `51bf8596ed3fe0cd7675d63f824a576b21bbfe89`. Reviewer 000006 finished and [requested changes on the exact PR parent](https://github.com/bentlema/bible-visual-guide/pull/22#pullrequestreview-6314310519), `3204151463975dd43e70f043de14d181a1735a50`. The coordinator continued on that branch. A and B were finished, C and 000008 paused. This change exercises an append-only recovery record, authenticated occurrences, counted scheduler effects, persistent retries, alert reconciliation and a fenced simulated writer. Independent working-tree probes identified stale head readbacks and cached ownership evidence. Regression tests cover both. The [scheduler capability check](ISSUE-21-WATCHDOG.md) identifies missing live dispatch correlation and writer isolation.

Use the [PR timeline](https://github.com/bentlema/bible-visual-guide/pull/22) for the published successor, exact-head CI and independent disposition. The next coordinator must reconcile the actual review result and current SHA before writing. Follow up on review findings first, then exercise the recovery authority against a protected disposable Git ref and document any live scheduler dependency that remains unsupported. Watchdog activation, image work and worker release remain on hold.

## December 12 · Fixture authority and migration baseline

At 08:46 Boise the previous coordinator and Reviewer 000006 had finished. The scheduler showed no other active project writer. Main was `51bf8596ed3fe0cd7675d63f824a576b21bbfe89`. [Independent findings on the parent](https://github.com/bentlema/bible-visual-guide/pull/22#issuecomment-7653609530) identified a forward ledger rollback and an incomplete historical source. The draft fixture now accepts only exact parent/successor pairs authorized outside the Git client, on its dedicated ref. The trusted fixture service owns the bare directory and permit files. Migration requires the independently inventoried SHA-256 of the full v1 ledger before validating individual evidence. A changed historical baseline requires fresh independent inventory.

All 28 focused local tests passed, including rejection of an unauthorized forward commit and an omitted saved row with intact artifacts. See the [PR timeline](https://github.com/bentlema/bible-visual-guide/pull/22) for successor SHA, CI, and independent disposition. The next engineering step requires exact-head review before watchdog implementation. A/B finished, C and the watchdog are paused. Durable watchdog progression, live write enforcement, authenticated isolated invocation, provider capacity and the originating worker traces remain open.

## December 12 · Four review findings addressed in the draft fixture

At the December 12 engineering checkpoint, main was `51bf8596ed3fe0cd7675d63f824a576b21bbfe89` and the reviewed PR parent was `8d3624969b2663a7cd138546741dd33eb924661e`. The owner approved [engineering follow-up](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7653376129). The disposable adapter checks entry time after capacity and Git readback, serializes a queue-wide time floor, verifies saved receipts, decoded originals and incident evidence before migration, and requires a forward-only Git transaction hook. The local run passed 27 portrait fixture, fencing and v1 adapter tests. The added read-only repository-v1 preflight runs against the full checkout in CI. See the [PR timeline](https://github.com/bentlema/bible-visual-guide/pull/22) for exact successor, CI and independent disposition.

Reviewer 000006 is assigned exact-head zero-image validation. A/B finished their prior occurrences. Worker C and Watchdog 000008 were verified paused. The [watchdog recovery design and test plan](ISSUE-21-WATCHDOG.md) is staged for independent review. GitHub ref protection and native release prerequisites still require evidence. Live v1 remains authoritative with 33 saved rows, Isaac spent, Tubalcain dispatched and 338 unassigned. No production trials are authorized by the fixture results. The next engineering writer must reconcile the exact-head review, CI and any newer commits before making changes.

## December 12 · Draft-only engineering checkpoint

At 12:05 a.m. Boise, both workers were finished and disabled, with no next occurrence. Live main was `51bf8596ed3fe0cd7675d63f824a576b21bbfe89`. The [issue #21 exercise](ISSUE-21-PORTRAIT-RECOVERY.md) reproduced same-UUID takeover after claim and reservation against the unchanged adapter. Ten new tests made five fake calls and zero native calls. Only one contender published at each of three Git races. Scheduler readback supplied no authenticated assignment-to-invocation binding. Keep both workers held. Next action is independent reproduction on draft PR #22. Originating traces and provider headroom remain unresolved.

<!-- issue18-runtime -->

## December 11 · Issue #21 recovery decision

At 10:58 p.m. Boise time, Coordinator 000003 reconciled main `95b8b4d0306a3919243d221a7d0c9e2866eff2d1` ([successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/48925445183)). Reviewer 000006 completed occurrence `7964ed65-1c38-8322-b60d-6663a694d102` and **rejected Worker B reassignment** in a [COMMENTED review](https://github.com/bentlema/bible-visual-guide/pull/22#pullrequestreview-6310988532) on `67577163fc5c4f9011684192e8b21632da80903c`. [PR validation](https://github.com/bentlema/bible-visual-guide/actions/runs/48934836606) succeeded on that commit. Lamech’s saved original and receipt are verified. The observer’s result cannot identify the originating invocation. A delayed or duplicate execution could adopt intermediate work, and available service capacity remains unknown. Both workers are finished with no next occurrence. Tubalcain stays charged and held on A. B stays held. Naamah remains first of 338 unassigned. Coverage remains 48/387 approved.

[Draft PR #22](https://github.com/bentlema/bible-visual-guide/pull/22) now contains a read-only diagnostic fix at `a42495594eec2433e27ee68174f5b50e798bd502` and a no-image test plan. All five focused tests passed. The CLI read the published manifest and ledger and returned zero authorization. The regression covers Isaac’s spent row and Sarah’s retirement archive. [Revised-head CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48938943996) is a separate validation. The revised head awaits independent review. No production adapter, ledger or authorization changed.

Measured intervals: Lamech’s ledger reservation to authorization was 3m31s. GitHub observed authorization to atomic save in 4m04s, followed by a 3m04s save-validation job. The original PR validation job took 2m49s and the reviewer execution took 7m13s. Native call duration, originating idle time and provider headroom remain unknown. The scheduler supports at most hourly recurrence per task. A single worker limited to one portrait per hourly occurrence would have a theoretical ceiling of 24/day. The project has not demonstrated a sustained production rate.

**Next action.** The existing coordinator has one verified engineering-only occurrence at 11:58 p.m. Boise time on December 11. Simulate late and same-UUID duplicate invocations with a counted fake provider, and document the actual scheduler’s assignment binding. Independent review must cover the revised head, simulation evidence and any proposed guarded migration before activation. Hold the pilot until the originating trace or a reviewed substitute and independently established capacity cover the outstanding dispatch plus one first attempt. [Issue #21](https://github.com/bentlema/bible-visual-guide/issues/21)

## December 11 · Independent reconciliation complete; both worker slots held

At the 8:25 p.m. Boise coordinator checkpoint, live main was `0e00519fc20042e77e386dcdd48fa517640c23d5`. Reviewer 000006’s completed occurrence `0d132bc4-2a48-8323-a588-5a2f19babf70` names the same [published findings](../production/portraits/reviews/0d132bc4-2a48-8323-a588-5a2f19babf70.json) and [successful push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48920600746). Each worker’s latest result still belongs to the execution that observed the other execution under its UUID. Both one-time worker slots finished with no next occurrence. The reviewer also finished. All seven open PR heads had successful workflow results.

| Slot | Verified outcome | Evidence needed to resume |
| --- | --- | --- |
| A · Tubalcain | Published dispatch; no authenticated original or receipt. Its originating call outcome remains unknown. | Recover the originating execution trace for the dispatch and reconcile any returned original. Preserve the authorization and proof. |
| B · Lamech, son of Methusael | Published original, consumed-proof save and receipt agree. The save followed the observing execution’s completion. | Recover the originating terminal report or authenticated trace linking the invocation to the saved dispatch, then verify it against the receipt. |

The coordinator issued no assignment, retry or image call. Naamah remains first among 338 unassigned entries. Resume the first slot whose originating evidence is reconciled, using a new, published assignment and verified CI before scheduling. Rechecking the same two duplicate results provides no new evidence. The narrative queue remains disabled.

The two book registries cover 90 chapters and 2,746 verses. The 421 registry records cover 387 identified people, with 409 proposed profiles including 22 unresolved identities. Of 373 finite manifest entries, 33 worker rows are saved, Isaac's spent row has a separately recovered original, and Tubalcain is dispatched. Including the 14 historical originals, **48 of 387 people (12.4%)** have published, independently reviewed and owner-approved portraits. 339 await published originals. Nothing new awaits owner approval. [Exact originals, profiles, available prompts and receipts](../production/portraits/keys/overview-48/README.md) · [48-person composite](../production/portraits/keys/overview-48/key.jpg).

**Jacob’s household · written continuity review.** Compared face, eyes, nose, hair, build and complexion across the fifteen pending v1 designs (105 pairs). Two pairs share the same face, eye and complexion wording. For Reuben and Levi, verify the nose in three-quarter view: Reuben has a gently convex bridge and narrow tip; Levi has an angular bridge and broad rounded base. For Gad and Asher, verify Gad’s low bridge and broad nostrils against Asher’s short, softly upturned nose. Use the [prepared individual prompts](../production/portraits/keys/overview-48/README.md#jacobs-household-at-this-checkpoint) when these entries reach their turn. These are proposed artistic distinctions. Compare the actual pixels side by side during review.

## December 11 · All 48 published portraits independently reviewed

At 7:22 p.m. Boise time, the coordinator reconciled main at `1f56c21946704ba82cebcc73222d6de4aa016288` and the actual terminal records. [Jubal’s published independent review](../production/portraits/reviews/dd0c7f81-6444-8325-8bea-b5489a0715ac.json) matches Reviewer 000006’s terminal result. The reviewer reproduced all three Jubal keys and the ordered manifest, and verified the thirteen owner decisions. The coordinator decoded all 48 originals and verified their original, profile and available prompt/receipt fingerprints. [Portrait index with individual links](../production/portraits/keys/overview-48/README.md) · [Master comparison key](../production/portraits/keys/overview-48/key.jpg).

All 90 chapters and 2,746 verses are inventoried. There are 421 registry records, 387 identified people and 409 proposed profiles including 22 unresolved identities. The finite manifest validates at 373 entries. The ledger has 33 saved worker portraits, one spent Isaac row (separate owner original recovered) and one outstanding Tubalcain dispatch. With 14 historical originals and Isaac, 48 of 387 people (12.4%) have published, owner-approved, independently reviewed portraits. 339 still lack originals, including Tubalcain; 338 allowlisted identities have never been assigned. No owner likeness decision is due. The narrative queue is disabled; seven open PR heads have successful CI.

Worker A and Worker B have finished one-time schedules. Both terminal reports came from executions that observed another execution under the same UUID. B’s Lamech is saved and verified. A’s Tubalcain is authorized with no published original or receipt at this checkpoint. A duplicate execution’s zero-call result cannot release either slot. [Independent reconciliation assignment and evidence](../production/portraits/incidents/tubalcain-lamech-review.md). Next action is independent reconciliation, then coordinator verification against actual reviewer publication and terminal result. Neither worker has a new assignment. Naamah is the first unassigned manifest entry.

The assignment was published at [5383e25](https://github.com/bentlema/bible-visual-guide/commit/5383e25ab604d859181bd260994614d0742c7b3e). The fetched tree matched the coordinator draft and [push CI passed](https://github.com/bentlema/bible-visual-guide/actions/runs/48918914154). Separate scheduler readbacks confirmed the existing Reviewer 000006 for December 11 at 7:40 p.m. Boise time and Coordinator 000003 for 8:25 p.m. Both are enabled one-time continuations. Both retained model, effort, thread mode, time zone, prior occurrence and prior result. The next coordinator should read the new independent findings and check the actual terminal result before any worker reassignment. The [portrait index](../production/portraits/keys/overview-48/README.md) also identifies written inputs and portrait status for Jacob, his four wives and thirteen named children.



## December 11 · Jubal and the 48-person master

At 6:19 p.m. MST, Worker A’s completed Jubal result matched the ledger, receipt, original and exact prompt on main at d385dcf7b9a31c893d49f2654d246d5a9d8c1427. [Worker push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48908305398) · [Jubal’s original, profile, prompt and receipt](../production/portraits/keys/jubal/README.md) · [Full-resolution label](../production/portraits/keys/jubal/full-resolution.jpg) · [48-person master key](../production/portraits/keys/overview-48/key.jpg).

The registry covers 90 chapters and 2,746 verses, with 421 records, 387 identified people, and 409 proposed profiles including 22 unresolved identities. The compiler reproduced the finite 373-entry allowlist. All 33 saved worker receipts passed verification. Fourteen historical originals and the owner-supplied Isaac bring the published count to 48 (12.4%); 339 identified people await originals. The previous 47-person master reproduced byte for byte. Historical native prompts remain unavailable for 14 recoveries.

Mark approved the latest 13 displayed likenesses. The [individual decisions](../production/portraits/keys/overview-48/owner-decisions.json) bind his [issue comment](https://github.com/bentlema/bible-visual-guide/issues/18#issuecomment-7640833013) to exact original fingerprints and versioned inputs. All 48 published likenesses have owner approval. The [terminal Jabal review](../production/portraits/reviews/82b99489-2e28-8333-a762-9f1675db785a.json) brings the independently reviewed total to 47. Only Jubal awaits independent review. No new owner decision is due.

Worker A's terminal Jubal occurrence was 95a4677e-dcc4-8325-aba5-aae74408e4ff. Worker B remains held for the conflicting Lamech reports under one UUID. The narrative queue is disabled. All seven open PR heads passed CI. The adapter assigned Tubalcain (Genesis 4:22) to Worker A, assignment bbd70effe3b04c0da2c29157e89a6799. The [reviewer assignment](../production/portraits/keys/overview-48/reviewer-assignment.md) covers Jubal and the approval fingerprints. The published assignment tree at 090355f55c8e01aa08f639725cd0ed13c53be06d matched the verified draft. [Exact push CI passed](https://github.com/bentlema/bible-visual-guide/actions/runs/48912230087). Separate scheduler readbacks confirmed three one-time starts on December 11, Boise time: Reviewer 000006 at 6:35 p.m. for Jubal, Worker A 000004 at 6:40 p.m. for Tubalcain, and Coordinator 000003 at 7:20 p.m. for reconciliation and the next eligible assignment. Each retained its prompt as assigned, fresh-chat mode, saved model and effort, and prior occurrence and result. These are scheduled starts. Confirm the actual worker receipt and reviewer report against terminal readbacks before reassigning. If Tubalcain is saved, publish his individual and master keys and assign independent review. Worker B remains held.


## December 11 · Jabal is the 47th published portrait

[47-person master key](../production/portraits/keys/overview-47/key.jpg) · [Ordered source fingerprints](../production/portraits/keys/overview-47/members.json) · [Jabal’s original, profile, prompt and receipt](../production/portraits/keys/jabal/README.md) · [Full-resolution labeled Jabal](../production/portraits/keys/jabal/full-resolution.jpg).

| Genesis and Exodus | Verified count |
| --- | ---: |
| Chapters / verses inventoried | 90 / 2,746 |
| Registry records / identified people | 421 / 387 |
| Proposed profiles | 409, including 22 unresolved identities |
| Authorized first attempts | 373 |
| People with originals rendered and published | 47 (14 historical, 32 workers, one owner-supplied Isaac) |
| Owner-approved and independently reviewed | 35 |
| Independently inspected and awaiting Mark | 11 |
| Awaiting first independent visual review | 1 (Jabal) |
| Identified people awaiting originals / unspent first attempts | 340 / 340 |

**Ready for Mark.** [Zillah](../production/portraits/keys/zillah/full-resolution.jpg) joins [Adah](../production/portraits/keys/adah-wife-of-lamech/full-resolution.jpg), [Jacob and Esau](../production/portraits/keys/esau-jacob/README.md), [Ahuzzath and Leah](../production/portraits/keys/ahuzzath-leah/README.md), [Irad](../production/portraits/keys/irad/README.md), [Rachel and Mehujael](../production/portraits/keys/rachel-mehujael/README.md), and [Methusael and Lamech](../production/portraits/keys/methusael-lamech/README.md). The [independent Zillah report](../production/portraits/reviews/c6499e4e-29c0-832a-aa81-f5fe06aefa8b.json) distinguishes her from Adah by her hooded eyes and angular jaw. Her skin reads more golden and her brows more arched than proposed. The reviewer reproduced the keys and the matching terminal occurrence completed December 11. [Review push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48898494758).

**Worker evidence.** Jabal’s completed Worker A occurrence `19fc3faf-e894-8330-9013-09ff0f4272ff` reported one native call. Its 1,086 × 1,448 PNG contains 3,577,704 bytes and has SHA-256 `3b3ac6342eed40c15ee81fa60851d9b4770ccac1193baa2cf558f21a77ef8254`. [Result push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48901623442). All 32 saved worker receipts matched their ledger records, exact prompts and originals. The finite registry compiler reproduced its published inputs. The 47-person key verified all source fingerprints and reproduced the previous 46-person JPEG byte for byte. Source and assignment checkpoint `7694453eb216ea0b64d1bc8aef90ae4dffce597f`. The actual narrative queue is disabled. All seven open PR heads passed CI. Revised Seth and Enos, the eight ark occupants and Isaac are in the approved set. Jacob’s twelve sons and Dinah have profiles and prompts and await originals. Fourteen historical native prompts remain unavailable.

**Worker B.** Lamech’s verified original remains published. The terminal report for occurrence `43ee0c46-a254-832d-a521-69002cc5eeaf` is from a duplicate execution that stopped before the originating execution saved the portrait. Keep Worker B idle until the originating execution can be reconciled. Preserve the spent dispatch.

**Verified one-time starts, December 11 (Boise).** The [assignment and keys push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48904428343) passed before scheduling. The published tree matched the locally verified tree, and the live ledger confirmed Jubal’s assignment. Scheduler readbacks at 5:19 PM MST confirmed exact prompts, one-time starts, fresh-chat mode, saved model and effort, and prior occurrence/result identities.

| Time | Existing slot | Published assignment |
| --- | --- | --- |
| 5:30 p.m. | Reviewer 000006, Sol / extra high | [Independent Jabal review](../production/portraits/keys/overview-47/reviewer-assignment.md). |
| 5:35 p.m. | Worker A 000004, Sol / low | Jubal, Genesis 4:21, assignment `0b3bd8c8331a4175a288613f99f24630`. The ledger shows assigned. |
| 6:15 p.m. | Coordinator 000003, Astra / extra high | Reconcile terminal results, verify publication, and advance the next eligible first attempt. |

These are verified scheduled occurrences. Read actual results before attributing any call, completion or review. If Jubal is saved, verify his worker receipt and source bytes, publish individual and master keys, and assign independent review. Retain Worker B’s hold and preserve newer work.

## December 11 · 40 originals published; four likeness decisions are ready

The [40-person master](../production/portraits/keys/overview-40/key.jpg) adds Mark’s exact approved Isaac as panel 39 and Irad as panel 40. The prior 38 panels reproduce byte for byte when encoded as the earlier master. All 40 individual source fingerprints and all 25 worker receipt/input sets were checked. [Ordered sources](../production/portraits/keys/overview-40/members.json) · [Integration commit](https://github.com/bentlema/bible-visual-guide/commit/2b068d0b6cea8da64df9ac108f3dca8d4e371a10) · [Push checks](https://github.com/bentlema/bible-visual-guide/actions/runs/48845888143).

| Genesis and Exodus | Count |
| --- | ---: |
| Inventoried chapters / verses | 90 / 2,746 |
| Unique registry records / individually identified candidates | 421 / 387 |
| Proposed profiles, including unresolved identifications | 409 (22 unresolved) |
| Finite portrait allowlist | 373 |
| Distinct people with originals rendered and published on main | 40 (14 historical recoveries, 25 worker results, 1 separate owner supply) |
| Owner-approved with independent visual review | 35 |
| Independently reviewed and ready for Mark | 4 |
| Awaiting first independent visual review | 1 (Irad) |
| People awaiting a first original / unspent authorized first attempts | 347 / 347 |

**For Mark:** [Esau and Jacob](../production/portraits/keys/esau-jacob/README.md) and [Ahuzzath and Leah](../production/portraits/keys/ahuzzath-leah/README.md) await individual likeness decisions. [Independent review of Leah, Ahuzzath and the supplied Isaac](../production/portraits/reviews/af7e6f1b-4f70-832d-9747-4c66a541592a.json). Revised Seth and Enos and all eight ark occupants are among the approved references. Jacob’s twelve sons and Dinah have proposed profiles and pinned prompts; all thirteen await originals. [Cumulative family tree backlog](https://github.com/bentlema/bible-visual-guide/issues/20).

**Isaac.** The [guarded import](../scripts/import_isaac_recovery.py) binds the original PNG from PR #19 to Mark’s decision and the independent visual review. SHA-256 `d14e6caac11842b9a22aa19d31d7cced7c53c9f07d2a28206ac7b01de0745630`, 3,652,784 bytes, 1,086 × 1,448. The original worker dispatch remains spent, with its prior incident and charge. The separate recovery receipt documents prompt provenance. [Exact original](../production/portraits/originals/isaac.png) · [Receipt](../production/portraits/recoveries/isaac.json) · [Six-person family comparison](../production/portraits/keys/isaac-family/full-resolution.jpg). Reviewer 000006 will check the integrated recovery and composites against the earlier visual findings. The fourteen earlier recovered references still lack exact native prompt bytes.

**Irad.** Worker B occurrence `906ed378-8674-832f-b06d-f6a2d3e54310` completed with one native call. Original SHA-256 `b0f158acf9e9ce3a6c5796f421a514f96a740648b006e768f5943ea0e04a4f92`, 3,528,457 bytes, 1,086 × 1,448. [Original, profile, prompt and receipt](../production/portraits/keys/irad/README.md) · [Full-resolution labeled key](../production/portraits/keys/irad/full-resolution.jpg) · [Worker result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48841322061).

**Dispatch and next action.** Rachel’s 10:19 slot ended before claim because that occurrence lacked a managed shell. It made zero calls. The same Worker A assignment remains eligible. Worker B’s next canonical person is Mehujael. The serialized ledger shows both assigned, neither reserved. Seven open PRs (#2, #9, #11, #13, #16, #17, #19) had successful workflow runs on their exact heads. The live narrative queue is disabled.

The existing one-time slots read back active on December 11 in new-chat mode, with their prior occurrences and reasoning/model settings preserved. These are scheduled start times in Boise.

| Time | Existing slot | Verified assignment |
| --- | --- | --- |
| 11:35 a.m. | Reviewer 000006 | [Irad and Isaac integration](../production/portraits/keys/overview-40/reviewer-assignment.md) at 2b068d0; [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48845888143). |
| 11:45 a.m. | Worker A 000004 | Rachel, `0cf393819bb84f3092f26284b005a6bc` at 09b96f1; [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48831883314). Fresh preclaim capability check required. |
| Noon | Worker B 000005 | Mehujael, `74c298673ed144c8a8ed506ec48a9e3a` at f4f2714; [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48845182197). |
| 12:45 p.m. | Coordinator 000003 | Match terminal occurrences and results to receipts and exact push checks. Advance independently verified work and the next eligible first attempts. |

Full-history tests passed (62), the offline gallery matched, and the collection verifier checked 195 accepted assets and the immutable PCE digest. Keep each claimed or spent attempt attached to its originating occurrence. If Rachel again stops before claim, inspect slot capability before scheduling and continue eligible work on the other slot.

## December 11 · Leah and Ahuzzath published; Esau and Jacob ready for Mark

Worker A published Ahuzzath in occurrence `3862e143-e1b4-8321-9aa0-417b558a4169` ([push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48824701241)). Worker B published Leah in occurrence `b3c14f14-6468-832c-b532-8450fef0e5a7` ([push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48827947300)). Each terminal result reports one native call. Source main was `f202750267840dc91be620ef9ad909e4d5cb5fc4`. The coordinator checked the PCE checksum, recompiled the finite manifest, verified 38 original fingerprints, matched 24 worker receipts and reproduced the prior master byte for byte. [Full-resolution comparison](../production/portraits/keys/ahuzzath-leah/full-resolution.jpg) · [38-person master](../production/portraits/keys/overview-38/key.jpg) · [Originals, exact inputs and receipts](../production/portraits/keys/ahuzzath-leah/README.md).

| Scope | Verified count |
| --- | ---: |
| Chapters / verses inventoried | 90 / 2,746 |
| Registry records / individual candidates | 421 / 387 |
| Proposed profiles, including 22 unresolved identifications | 409 |
| Finite manifest | 373 |
| Published individual portraits on main | 38 (14 recovered and 24 worker originals) |
| Independently reviewed and approved by Mark on main | 34 |
| Independently reviewed and awaiting Mark | 2 (Esau and Jacob) |
| Published on main, awaiting independent review | 2 (Ahuzzath and Leah) |
| Unspent first attempts | 348 |

[Esau and Jacob’s independent review](../production/portraits/reviews/4d953ae5-b800-832a-b7bd-04101a48058b.json) verified both portrait receipts and their comparison keys. [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48820852084). Revised Seth and Enos and all eight ark occupants are in the 34 approved portraits on main. The 14 historical recovered portraits lack exact native prompt bytes.

**Isaac** is the 39th distinct person with an exact published original across main and the recovery branch. Mark approved the supplied PNG. The coordinator decoded the 1,086 × 1,448 original and matched 3,652,784 bytes and SHA-256 `d14e6caac11842b9a22aa19d31d7cced7c53c9f07d2a28206ac7b01de0745630` at PR head `1222b451f1ba7f3029e325ed5a7768eb524821f4`. [Owner evidence](https://github.com/bentlema/bible-visual-guide/issues/18#issuecomment-7626578343) · [Draft PR #19](https://github.com/bentlema/bible-visual-guide/pull/19). Preserve the historical spent HTTP 400 dispatch and keep the owner's separate original identifiable. Following independent review, complete the guarded recovery transaction and verify family and master keys against the original before counting Isaac on main. No image call or owner upload is needed.

**Jacob’s family.** The registry and finite manifest include his twelve named sons and Dinah. All thirteen have proposed profiles and pinned prompts and await first originals. The requested cumulative family trees are tracked in [issue #20](https://github.com/bentlema/bible-visual-guide/issues/20). The finite narrative release remains held; the live narrative queue is disabled. Seven open PR heads (#2, #9, #11, #13, #16, #17, #19) had successful workflow results at reconciliation.

### Confirmed assignments and next action

On December 11 at 10:07 MST, the coordinator re-read all four existing slots after each scheduling change. The fresh-chat settings, models, reasoning settings and previous occurrences were preserved. Each new assignment is a single scheduled occurrence. The reported times below are scheduled starts.

| Slot | Mountain time | Published work |
| --- | --- | --- |
| Reviewer 000006 | 10:15 | [Ahuzzath, Leah and separate Isaac PR review](../production/portraits/keys/ahuzzath-leah/reviewer-assignment.md), commit 0d4e8564ca0c423f2388992e036e503a18b5e0ba, [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48831818067). |
| Worker 000004 | 10:19 | Rachel, assignment 0cf393819bb84f3092f26284b005a6bc at [09b96f1](https://github.com/bentlema/bible-visual-guide/commit/09b96f162fc8f6bf41500696a2225238278a1719), [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48831883314). |
| Worker 000005 | 10:35 | Irad, assignment 0a25baf606c64ef9aca75d63f662f695 at [7f7dbb8](https://github.com/bentlema/bible-visual-guide/commit/7f7dbb83ada4cea67650eaf906d9b0ea33306a2c), [passing push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48831945051). |
| Coordinator 000003 | 11:10 | Reconcile actual fresh occurrences, reviewer findings and exact published results. Integrate Isaac with guarded recovery after review, refresh keys and continue eligible first attempts on terminal slots. |

At ledger head 7f7dbb83ada4cea67650eaf906d9b0ea33306a2c, Rachel and Irad are assigned and still included in the 348 unspent attempts. Review the exact Esau and Jacob versions with Mark independently of upcoming work.

## December 11 · Esau and Jacob published, four more likeness approvals recorded

Mark approved the four portraits in panels 31–34 of the previous overview. [Owner’s decision](https://github.com/bentlema/bible-visual-guide/issues/18#issuecomment-7625847576) · [Exact versions and original hashes](../production/portraits/keys/overview-34/owner-decisions-four.json). Independent reviews cover all four: [Rebekah and Ephron](../production/portraits/reviews/e82dbfb6-7068-832b-b10e-50b2782539e7.json) and [Rebekah’s mother and Laban](../production/portraits/reviews/c31487f3-040c-8321-a7cb-8fed8e8ee1e4.json).

| Genesis and Exodus | Total |
| --- | ---: |
| Chapters / verses inventoried | 90 / 2,746 |
| Registry records / individually identified candidates | 421 / 387 |
| Proposed written profiles, including 22 unresolved identifications | 409 |
| Requests on the finite allowlist | 373 |
| Individual originals rendered and published | 36 (14 recovered + 22 worker originals) |
| Independently reviewed and owner-approved | 34 |
| Published and awaiting independent likeness review | 2 |
| People awaiting an original / unspent first attempts | 351 / 350 |

Worker 000004 completed Esau in occurrence 089fc6c7-3d7c-832f-869c-873ce0568a6f. Worker 000005 completed Jacob in occurrence a88530fc-ad28-8321-881a-2a76ef60f883. Each reported one native call. [Esau result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48809714840) · [Jacob result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48813777638). Source main was `09a8dc4fba770a2ccc3888ecbf72839f9c5800a3`. The coordinator verified the PCE digest, recompiled and validated the manifest, verified all 36 originals, checked all 22 worker receipts against exact inputs and rebuilt the lossless worker keys. The 34-person overview rebuilt byte for byte before the final two panels were appended. [36-person overview](../production/portraits/keys/overview-36/key.jpg) · [Full-resolution comparison](../production/portraits/keys/esau-jacob/full-resolution.jpg) · [Originals, profiles, prompts and receipts](../production/portraits/keys/esau-jacob/README.md).

Revised Seth and Enos and all eight ark occupants are included in the 34 approved likenesses. The 14 recovered portraits still lack historical native prompt bytes. [Isaac’s single spent attempt](../production/portraits/incidents/isaac-spent.json) returned HTTP 400, output moderation, without an original. The cause within the output is unknown. Keep the spent entry intact. The narrative queue is disabled and the finite-100 release remains held. Six open PRs (#2, #9, #11, #13, #16 and #17) had passing head workflow results.

### Confirmed next work, December 11 Mountain time

All four slots were read individually after each change. Each preserved its previous run, prompt scope, fresh-chat execution, model and reasoning settings. Worker and reviewer assignments were published, fetched back and passed exact push CI before scheduling.

| Slot | Scheduled start | Assignment |
| --- | --- | --- |
| 000006 | 09:03 MST | [Inspect Esau and Jacob](../production/portraits/keys/esau-jacob/reviewer-assignment.md), comparison commit 34030a715e16b8d41ef24888a4ec3a143b813357. [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48818103333) |
| 000004 | 09:07 MST | Ahuzzath, assignment 7866e44ab7c04d03a2fd0b7ecbfcb61f. [Publication](https://github.com/bentlema/bible-visual-guide/commit/95d6cc458c2413072d343dc55ea8f59512e39a1b) · [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48818198141) |
| 000005 | 09:23 MST | Leah, assignment f949b45c75104754900ea87eb1f4d925. [Publication](https://github.com/bentlema/bible-visual-guide/commit/69595c554cacb01d10acc928a8468b7c9bfd3fe8) · [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48818258904) |
| 000003 | 10:00 MST | Reconcile actual runs, receipts and live main. Verify each saved result, extend both labeled keys and reuse terminal slots only. |

Checked at 08:55 MST against ledger head 69595c554cacb01d10acc928a8468b7c9bfd3fe8. Ahuzzath and Leah are assigned. Each still counts among the 350 unspent attempts until its worker publishes a dispatch. Historical checkpoints follow.


## December 11 · Two portraits ready for Mark, two more published

Reconciled live main, [issue #18 and Mark’s decision](https://github.com/bentlema/bible-visual-guide/issues/18), the portrait ledger, narrative queue, six open PR heads and the actual last runs of the four existing slots. No new owner decision was recorded. The independent reviewer’s [Rebekah and Ephron report](../production/portraits/reviews/e82dbfb6-7068-832b-b10e-50b2782539e7.json) passed [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48797996783). Both await Mark’s individual likeness decisions. Ephron’s beard obscures his jaw taper, and his curls and brows resemble Abimelech’s.

| Genesis and Exodus | Verified total |
| --- | ---: |
| Chapters / verses inventoried | 90 / 2,746 |
| Registry records / individually identified candidates | 421 / 387 |
| Versioned profiles including 22 unresolved identifications | 409 |
| Finite manifest entries after 14 recovered originals | 373 |
| Individual originals rendered and published | 34 (14 recovered, 20 worker originals) |
| Owner-approved likenesses / ready for Mark / awaiting independent review | 30 / 2 / 2 |
| People missing originals / unspent first attempts | 353 / 352 |

The revised Seth and Enos originals and all eight ark occupants are included in [Mark’s 30 exact decisions](../production/portraits/keys/overview-32/owner-decisions-30.json). Isaac’s [spent dispatch](../production/portraits/incidents/isaac-spent.json) returned an HTTP 400 output moderation block and no original. Historical native prompt bytes for the 14 recovered portraits remain unavailable. The narrative queue is disabled.

[34-person overview and ordered sources](../production/portraits/keys/overview-34/README.md) · [Rebekah household comparison, full-resolution image, profiles, prompts and receipts](../production/portraits/keys/rebekah-household/README.md). Worker A completed Rebekah’s mother in occurrence 18a3da0d-fa38-8329-8111-658564440317 ([result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48798345043)). Worker B completed Laban in occurrence 80f89bb7-5e98-8325-ab5c-a45f39773dd4 ([result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48801264730)). Both reported one native call. The coordinator revalidated the manifest, checked the immutable PCE digest, original and input fingerprints, rebuilt all 13 worker batch keys and both recovery keys byte for byte, and reproduced the full-resolution household JPEG. The ordered first 32 master entries match the previous overview.

### Confirmed continuations on December 11 (Mountain time)

Source main `c8c9b638fe4f4d5f3c7113dd6d6187bfc5362e34`. The ledger has 20 saved rows, Isaac’s spent row and two published assignments. Both assignment commits were fetched from GitHub and matched the intended trees. All four existing slots retain their prior results, models, reasoning settings and fresh-chat execution. Six PRs (#2, #9, #11, #13, #16 and #17) remain open with successful head workflow results.

| Slot | Confirmed start | Published assignment |
| --- | --- | --- |
| 000004 | 07:55:36 | Esau, `4e4d48b1fbba4513bdc6ac996e98aeec`. [Publication](https://github.com/bentlema/bible-visual-guide/commit/2691f9be3b699982ef8a6abb77d739546e5e1258) · [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48804803391) |
| 000005 | 08:10:51 | Jacob, `862b7d5391ad468d81abdfc5148dd893`. [Publication](https://github.com/bentlema/bible-visual-guide/commit/3a6e8aad88669286597444033605bfb12c7b8a67) · [Passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48804963686) |
| 000006 | 07:58:48 | [Inspect Rebekah’s mother and Laban](../production/portraits/keys/rebekah-household/reviewer-assignment.md), including the [full-resolution comparison](../production/portraits/keys/rebekah-household/full-resolution.jpg). [Full-resolution publication CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48805289039) |
| 000003 | 08:44:00 | Reconcile actual results and original bytes on live main. Build and verify new keys for saved portraits. Continue only from terminal worker slots and eligible first attempts. |

Verified at 07:46 MST using an individual scheduler readback after each update. These times are scheduled starts. Esau and Jacob count toward the 352 unspent first attempts until dispatch is recorded. Both the 32-person and 34-person master images reproduced byte for byte from the lossless labeled panels.

Prior sections below are historical.


## December 11 · Lot’s younger daughter is ready for Mark

Reviewer 000006 inspected the younger daughter at full resolution and verified the original and three-person key. Her shorter lower face, narrower chin and blunter nose tip distinguish her from her sister. Loose curls obscure her earlobes. [Independent decision](../production/portraits/reviews/15e206c5-73cc-8325-bf1e-d24998df2956.json) · [Review CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48777221826)

| Genesis and Exodus | Verified |
| --- | ---: |
| Chapters inventoried / verses covered | 90 / 2,746 |
| Registry entries / individually identified candidates | 421 / 387 |
| Written profiles including 22 unresolved identifications | 409 |
| Finite requests after excluding 14 recovered individual originals | 373 |
| Individual originals rendered and published | 30 (14 recovered + 16 worker originals) |
| Prior owner decisions / ready for Mark / pending independent pixel review | 8 / 20 / 2 |
| Individuals without an original / eligible first attempts remaining | 357 / 356 |
| Labeled keys reproduced from exact originals | 13 |

Both prior workers completed with one native call each. Lot’s wife (000004, 29fcf557-01cc-8327-84b5-9afcd57e630a) and Abimelech of Genesis 20 (000005, 8b232249-3508-832e-a850-d53c99bc7f41) are published. The coordinator verified their originals, receipts and exact inputs on main and reproduced both new keys. [Lot and his household](../production/portraits/keys/lot-household/README.md) · [Abimelech and Pharaoh](../production/portraits/keys/gerar-and-egypt/README.md) · [Worker A result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48777997880) · [Worker B result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48781776483)

Coordinator e2db8066-97f4-8322-92d7-990fe367c5e7 reconciled source main 381854504fc8eae3062218259f9a5c30f989b207 with the three terminal scheduler results. The manifest recompiled, the pinned PCE checksum matched, all 16 worker originals matched their receipts and inputs, and the two recovery keys verified all 14 recovered individual originals. Isaac’s attempt remains spent. Historical prompt bytes remain unavailable for the recovered originals. The narrative queue is disabled. Open PRs #2, #9, #11, #13, #16 and #17 remain separate. [Seth and Enos](../production/portraits/keys/early-family-revisions/README.md) · [Eight ark decisions](../art-direction/reference-batches/noah-household-01/owner-decisions.json) · [Registry and exclusions](../production/portraits/README.md)

### Individual portraits ready for Mark

| Person | Scripture | Original and profile | Labeled key |
| --- | --- | --- | --- |
| Adam | Genesis 5:1–5 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/adam.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/adam/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Eve | Genesis 3:20 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/eve.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/eve/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Cain | Genesis 4:1–2 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/cain.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/cain/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Abel | Genesis 4:2 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/abel.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/abel/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Cain’s wife | Genesis 4:17 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/cains-wife.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/cains-wife/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Enoch, son of Cain | Genesis 4:17 | [Portrait](../art-direction/reference-recovery/early-family/rich-color/enoch-son-of-cain.png) · [Profile](https://github.com/bentlema/bible-visual-guide/blob/a851587f23349a1ee162e8141232a7ae9548507b/art-direction/characters/enoch-son-of-cain/v1.json) | [Key](../art-direction/reference-recovery/early-family-six-key.png) |
| Seth | Genesis 4:25 | [Portrait](../production/portraits/originals/seth.png) · [Profile](../art-direction/characters/seth/v1.json) | [Key](../production/portraits/keys/early-family-revisions/key-001.png) |
| Enos | Genesis 4:26 | [Portrait](../production/portraits/originals/enos.png) · [Profile](../art-direction/characters/enos/v1.json) | [Key](../production/portraits/keys/early-family-revisions/key-001.png) |
| Nimrod | Genesis 10:8 | [Portrait](../production/portraits/originals/nimrod.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/nimrod-terah/key-001.png) |
| Terah | Genesis 11:24 | [Portrait](../production/portraits/originals/terah.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/nimrod-terah/key-001.png) |
| Abraham | Genesis 11:26 | [Portrait](../production/portraits/originals/abraham.png) · [Profile](../art-direction/characters/abraham/v1.json) | [Key](../production/portraits/keys/abraham-lot/key-001.png) |
| Lot | Genesis 11:27 | [Portrait](../production/portraits/originals/lot.png) · [Profile](../art-direction/characters/lot/v1.json) | [Key](../production/portraits/keys/abraham-lot/key-001.png) |
| Pharaoh in Abram's day | Genesis 12:15 | [Portrait](../production/portraits/originals/pharaoh-abram.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/genesis-12-ruler-and-patriarch/key-001.png) |
| Sarah | Genesis 11:29 | [Portrait](../production/portraits/originals/sarah.png) · [Profile](../art-direction/characters/sarah/v1.json) | [Key](../production/portraits/keys/sarah-bera/key-001.png) |
| Bera | Genesis 14:2 | [Portrait](../production/portraits/originals/bera.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/sarah-bera/key-001.png) |
| Melchizedek | Genesis 14:18 | [Portrait](../production/portraits/originals/melchizedek.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/melchizedek-hagar/key-001.png) |
| Hagar | Genesis 16:1 | [Portrait](../production/portraits/originals/hagar.png) · [Profile](../art-direction/characters/hagar/v1.json) | [Key](../production/portraits/keys/melchizedek-hagar/key-001.png) |
| Ishmael | Genesis 16:11 | [Portrait](../production/portraits/originals/ishmael.png) · [Profile](../art-direction/characters/ishmael/v1.json) | [Key](../production/portraits/keys/hagar-ishmael/key-001.png) |
| Lot's elder daughter | Genesis 19:8 | [Portrait](../production/portraits/originals/lots-elder-daughter.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/lot-and-daughters/key-001.png) |
| Lot's younger daughter | Genesis 19:8 | [Portrait](../production/portraits/originals/lots-younger-daughter.png) · [Profile](../art-direction/character-registry/genesis-v1.json) | [Key](../production/portraits/keys/lot-and-daughters/key-001.png) |

### Published assignments and one-time scheduler readbacks

Verified at 05:45 MST on December 11 against main 603a54dfee039eba225cc61a9670d62cd88486a0. Each existing task retained its model, reasoning setting, fresh-chat mode and prior result. Each one-time start below is a scheduler confirmation. Reconcile the actual occurrence before counting work.

| Slot | December 11 start (MST) | Assignment |
| --- | --- | --- |
| Worker A 000004 | 05:50:39 | Rebekah, assignment 0e5725a9cc004492bf23f154d825e93c. [Publication](https://github.com/bentlema/bible-visual-guide/commit/d12db5546c7eeb92cfb48001ff74bbd9d4cc88aa) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48784749883) |
| Reviewer 000006 | 05:53:48 | [Lot’s wife and Abimelech review brief](../production/portraits/keys/lot-household/reviewer-assignment.md), same publication and successful CI as Rebekah. |
| Worker B 000005 | 06:09:56 | Ephron, assignment cd4f941023e84f399d7bb7f3f43294e0. [Publication](https://github.com/bentlema/bible-visual-guide/commit/603a54dfee039eba225cc61a9670d62cd88486a0) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48784821273) |
| Coordinator 000003 | 06:40:58 | Verify terminal receipts, exact original and input hashes, reviewer decisions and successful publication CI before reusing a terminal slot. If either worker saves its original, publish a deterministic key and arrange independent review. |

## December 11 · Ishmael ready for Mark; Lot’s elder daughter published

The two book audits cover all 50 Genesis chapters and all 40 Exodus chapters, totaling 2,746 verses. The registry contains 421 records, of which 387 identify individual candidates, 22 have proposed profiles with unresolved identifications and 12 are collective queries. There are 409 written profiles. The verified finite manifest contains 373 requests after 14 recovered originals were excluded. [Registry, exclusions and individual designs](../production/portraits/README.md)

**27 individual originals published**: 14 recovered and 13 saved through the portrait workers. Eight ark portraits have version-specific owner decisions. Eighteen candidates are ready for Mark. One awaits independent pixel review. Of 360 identities without originals, Isaac has spent his attempt and 359 retain first-attempt eligibility. Exact historical native prompt bytes remain unavailable for the recovered portraits.

| Status | Review material |
| --- | --- |
| Ishmael, newly ready | [Individual original, profile, prompt, receipt and Hagar comparison](../production/portraits/keys/hagar-ishmael/README.md) · [Independent decision](../production/portraits/reviews/4669e47f-1f80-832d-aba1-1650af506e76.json). His defined jaw and long neck can read older than thirteen; assess the curls partly covering his forehead. |
| Seventeen other candidates ready | [Six early Genesis individuals](../art-direction/reference-recovery/README.md) · [Seth and Enos](../production/portraits/keys/early-family-revisions/README.md) · [Nimrod and Terah](../production/portraits/keys/nimrod-terah/README.md) · [Abraham and Lot](../production/portraits/keys/abraham-lot/README.md) · [Pharaoh](../production/portraits/keys/genesis-12-ruler-and-patriarch/README.md) · [Sarah and Bera](../production/portraits/keys/sarah-bera/README.md) · [Melchizedek and Hagar](../production/portraits/keys/melchizedek-hagar/README.md). |
| Lot’s elder daughter, pending independent review | [Original, inputs, receipt and key with Lot](../production/portraits/keys/lot-and-elder-daughter/README.md). Worker A completed occurrence 0d821720-5688-832f-9fb2-c8f877a0383a with one native call. Its 1,086 × 1,448 PNG contains 3,521,259 bytes, SHA-256 fe0d4e0394e20363402ff5c1a5d376e100bc1a1f29c98cd613c216ca8e30a3ac. [Result CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48760150903) |
| Isaac, spent without an original | Worker B occurrence ff24d992-39bc-832c-a862-b69f73dd4708 completed with one call. [Incident](../production/portraits/incidents/isaac-spent.json) · [Independent tests and decision](../production/portraits/incidents/isaac-spent-review.json) · [Closure](https://github.com/bentlema/bible-visual-guide/commit/695dbbb1eb1c20ee962edf664d3537020e72e56c). The terminal row retains the dispatch, charge and owner history; Isaac cannot be reassigned. |

Coordinator occurrence d88fb4d8-2d6c-8324-84b5-4a4cfe7704c8 verified the worker and reviewer terminal reports against the durable evidence, the immutable Scripture checksum, registry compiler and manifest, all thirteen saved receipt/original/input sets and all eight receipt-backed key PNGs by byte-for-byte recomposition. The two recovery keys also reproduced byte for byte and verified the fourteen recovered original hashes, bringing the total to ten keys. Reviewer 4669e47f-1f80-832d-aba1-1650af506e76 published Ishmael and Isaac decisions in d8852486 with [passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48758998058). The disabled narrative queue and open PRs #2, #9, #11, #13, #16 and #17 were inspected.

Verified December 11 at 03:27 MST against source main `ba4dd6aaa68e635bc66d2952c33e8e057958f994`. After [closure CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48762633658), both new assignment rows were produced by the portrait adapter. Each fresh one-time schedule was read back after publication and successful push CI. The saved models, reasoning settings, new-chat mode and previous terminal results were preserved.

| Slot | December 11 start (MST) | Published assignment |
| --- | --- | --- |
| Worker 000005 | 03:34:51 | Lot’s younger daughter, assignment `9e786292f79948de90097cfadb035fe3`, [commit](https://github.com/bentlema/bible-visual-guide/commit/c0b1ca47a5677d3f302fff0c06fa9f8d66a9fbb0), [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48763192809). |
| Worker 000004 | 03:55:55 | Lot’s wife, assignment `bc0526099884489f82da538c3fe279eb`, [commit](https://github.com/bentlema/bible-visual-guide/commit/ba4dd6aaa68e635bc66d2952c33e8e057958f994), [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48763233962). |
| Reviewer 000006 | 03:55:59 | [Lot’s elder daughter and the key with Lot](../production/portraits/keys/lot-and-elder-daughter/reviewer-assignment.md), [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48762740009). |
| Coordinator 000003 | 04:26:59 | Reconcile actual worker and reviewer run IDs, results, receipts, queue state and exact-head CI. |

The three downstream starts are scheduling confirmations only. After verified originals, build the exact-pixel family comparison, publish the bounded reviewer assignment, and reuse terminal slots for the next eligible identities in manifest order. Preserve Isaac’s spent attempt, Sarah’s archived incident and narrative holds. Only Mark approves individual likenesses.

<!-- end-issue18-runtime -->

## Earlier issue 18 checkpoint • Genesis and Exodus reference candidates

December 10, 22:01 MST. The [recovery commit](https://github.com/bentlema/bible-visual-guide/commit/8099c81d26ce2d3a2bacac3f3645244f1fde9468) contains 32 historical PNGs and two deterministically composited keys. A full independent checkout matched all 32 to source bytes, both keys rebuilt byte-for-byte, and a second reviewer checked all 14 portrait panels against resized original pixels. [Individual images, names and source links](../art-direction/reference-recovery/README.md) · [Verification](../art-direction/reference-recovery/independent-verification.md). Exact historical native prompt bytes could not be recovered; retained earlier draft prompts are labeled. Two early generic historical files remain inaccessible. The eight Flood-era decisions are preserved under their original hashes. Mark can review the six revised early Genesis individuals. The two specifically requested standalone revisions are pending.

The [census](../production/portraits/README.md) covers 90 chapters and 2,746 verses, 421 deduplicated records, 409 profiled records (including 24 with unresolved identities), 12 additional collective queries and 14 recovered individual candidates. The proposed finite manifest contains 371 eligible requests (319 Genesis, 52 Exodus), starting with Seth and Enos. Exact manifest SHA-256: `ac1bebe9d2c2d6690aadc6b963146fc72aea3bac0298d34161ae3b81c67cb85f`. [Individual designs](../production/portraits/individual-designs.md) · [Scope and exclusions](../production/portraits/exclusions.json) · [Full cast audit](../art-direction/character-registry/cast-audit.md).

Coordinator occurrence `a7bc3ef1-5358-8328-ace3-10faf9d88259` reconciled both terminal worker results and Reviewer 000006's terminal result. A, B, and reviewer had no next occurrence at initial readback. No portrait reservation, worker assignment or native call in this checkpoint. Narrative control is disabled, with 14 historical reservations and an 18 lifetime / 18 per Boise day / 1 per-run ceiling. Open PRs #2, #9, #11, #13, #16 and #17 were retained. Starting main e91020e passed CI 48716408254. First review candidate: verify successful push CI for this full input publication, then schedule the existing terminal Reviewer 000006 against its [bounded assignment](../production/portraits/reviewer-assignment.md). Only after its verified receipt and terminal result can the Coordinator prepare the ledger and publish the two named assignments. Preserve each slot's one-time fresh occurrence and prior receipts.

**Last verified:** December 10, 14:52 MST, source main `a81f81c1beee535fcc6dea70edd59f62891e6cfd`. This checkpoint supersedes the historical queue and scheduler table below. Four of ten continuation paintings are independently accepted, one needs revision, one stopped before generation and four remain untouched. Both pilots remain accepted. Test 03 remains paused at 14/18 lifetime, 8/18 Boise day and one reservation per invocation.

**Additional profile audit:** inspected pre-update main `eb9475ecc801a2fc7c30a1bd4d543f920fee60a6` (tree `5c13c7409120e89c8ed54ffd7907324d79525df3`); the new owner prerequisite below was added after this operational checkpoint. No queue, image-call or scheduler mutation in this profile audit.

- **VBG-000012, Genesis 7:17–20.** Worker A `1c4f1186-49a8-8329-a396-d489bc2ac3dd` completed at 21:38:30 UTC with the matching stop result. Both receipts and the timing supplement preserve its report of zero native calls. Provider history is unknown. The verification wrapper misread valid CLI output; [PR #12](https://github.com/bentlema/bible-visual-guide/pull/12) documents and regression-tests the fields. The separately reviewed [PR #15](https://github.com/bentlema/bible-visual-guide/pull/15) passed [implementation push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48655112084). The guarded [retirement transaction](https://github.com/bentlema/bible-visual-guide/commit/e7ed13fb9c507b26e8ee26894835a2f67e96b878) is on main: original claim, attempt, dispatch and receipts retained, one reservation spent, no replacement assignment. Do not replay. Any future first native attempt is a separate decision under the later direction below.
- **VBG-000018 · Genesis 8:20–22 accepted.** Reviewer `000006/2e506d85-9be0-8324-a859-41d41e247147` inspected the exact 1,672 × 941 PNG from `73bafe7`, hash `103515ec219f88803f48135ed8595588570a18894d3b3ecad232c0afd4f1ff14` and 3,362,637 bytes. Both receipts at `d373943` and successful push CI 48652492438 match. Worker B occurrence `86b87cb4-dac4-8330-8b47-1988aca01426` completed at 21:35:24 UTC with a matching result. The visual decision, observed-output record and gallery are included in this checkpoint update. [Visual review](../production/reviews/genesis-008-v020-v022.md) Worker interval was 19.573 seconds, with provider usage unavailable.
- **Next work.** Keep Worker A/B idle. The next eligible ordered first attempts are 000013 and 000019; both depict Noah's household. The 000010 correction also depicts that household. Reconcile the approved likenesses, exact inputs and independent editorial review before assigning them. The single authorized correction remains unspent. No new allocation or appearance approval is implied by retirement. Check the current [character approval requirements](CHARACTER-APPROVAL-GATE.md) and newer finite-100 handoff below. Preserve open #9/#13; integrate and retest their successor against the merged retirement code. No capacity-test dispatch. The review of the original 48 exact inputs and [tested 48-only baseline](https://github.com/bentlema/bible-visual-guide/pull/9#pullrequestreview-6288618108) remain historical evidence.

- **PR #11 needs editorial revisions.** The 52 KJV excerpts, 156 new input fingerprints and 100 disjoint ranges verified at `b084281e58d6fa9d7677423c04865f079cc0ca74`. Findings cover the dream/waking beat, Rebekah's veil, Jacob's disguise, incomplete identifiable cast and stage pins, and profile differentiation. The accepted first 48 remain unchanged. No ready receipt. [Independent editorial review](https://github.com/bentlema/bible-visual-guide/pull/11#pullrequestreview-6288917665)
- **PR #13 needs engineering revisions.** The whole-roster approval guard is present at `b209290cf09ad6c05b1417592ac5a379d888801d`. The Test 03 rollover must handle the retained zero-call reservation before a freshly authorized first original for 000012, and the multi-save fixture needs matching occurrence IDs and coverage through the second rollover. PR #13 is stacked on open PR #9. Preserve newer merged work and recheck exact integrated CI. [Independent engineering review](https://github.com/bentlema/bible-visual-guide/pull/13#pullrequestreview-6288917426)
- **Scheduler checkpoint.** Workers A and B are terminal with no later occurrence. Coordinator 000003 finished `4ae87819-723c-832c-b0eb-79d8190bec9b` at 21:40:15 UTC with a matching result and no later scheduled occurrence. Reviewer 000006 made zero image calls. The 100-image continuation remains unscheduled while the owner likeness prerequisite and the editorial and engineering findings are open.

**100-image engineering checkpoint (December 10, 14:44 MST).** Verified current project handoff at `4fbc98dc1b8893174702386e3c4f7d389de71d1e`. [PR #13](https://github.com/bentlema/bible-visual-guide/pull/13) adds a whole-roster approval check. It requires the independent inventory of all 100 visible casts, per-person owner decisions bound to exact profile, stage and visual reference, and approved appearance text in the exact prompts. The current author drafts failed this preflight as expected because the cast approval receipt is absent. The earlier 48-scene review remains useful for unchanged editorial content. Both tranches remain unarmed. Review the latest PR #13 head together with its #9 base, preserve the individual approval hold, and verify CI before integration. No calls from the new test have been dispatched. [Editorial handoff](https://github.com/bentlema/bible-visual-guide/pull/11#issuecomment-7601486579)

## Overnight owner assignment — Genesis and Exodus character references (December 10, 2026, 21:51 MST)

Live source main inspected at `d6173d5aed34dce98dc0245ae0fa9bea6f145587`; narrative queue remains disabled with existing 18 lifetime/18 Boise day/1 per run caps and retirement stop. [Issue #18](https://github.com/bentlema/bible-visual-guide/issues/18) records Mark's new explicit authorization for the finite book-wide character reference assignment, candidate profile and portrait work without interim approvals, and reuse of the existing coordinator/workers/reviewer. This does not release narrative production or supersede issue #14's individual final likeness approval requirement. Derive a separate finite portrait allowlist/count from the reconciled roster; no calls from the narrative budget, no uncertain retries. Existing worker and reviewer tasks were verified terminal with no upcoming occurrence. Coordinator 000003 (`6b19dc5206308190830b9d8105f9201a`) has been re-enabled with issue #18 instructions in a fresh-chat one-time occurrence scheduled for 2026-12-10T21:56:31-07:00; this is scheduling evidence, NOT proof of execution. No worker assignments or portrait dispatches were made by this handoff. The coordinator reconciles prior unverified portrait assets, prioritizes missing Seth/Enos and Noah's household, prepares the tested portrait-only path, and arranges worker/reviewer continuations. Morning report: actual counts, exact links, blocked work and individual owner-review items. Keep Walter's existing monitor read-only. No changes to existing artwork, queue or narrative release gates. CI for this documentation update must be checked by the coordinator.

## New owner prerequisite — individual character likeness approval (December 10, 2026)

**Expanded owner scope:** Define and obtain Mark's individual approval of character profiles for every identifiable person in the KJV PCE, book by book, including one-time mentions, genealogy-only people and individually identifiable unnamed people. Begin with Genesis; retain a cumulative registry with stable cross-book identities, separate namesakes, aliases, biblical evidence and event-linked ages. Mark will communicate likeness approvals and revisions in the **03 — Visual Bible — Art Direction** conversation. Art Direction records the exact individual decisions, approved profile/reference fingerprints and approval history in GitHub for all roles. Do not omit someone because they are absent from a narrative painting. Do not invent identities for undifferentiated groups. See the expanded [character continuity gate](CHARACTER-APPROVAL-GATE.md). The 100-image run remains held for the existing relevant-cast approval and release requirements; do not make completion of all 66 books a prerequisite to Genesis production. No new calls, scheduling or budget changes from this handoff.

**HOLD the finite 100-image run.** Mark observed near-identical men and women in the ark paintings and explicitly requires individual character profiles, owner-approved looks, and consistent identities across biblical history before the 100-image run. See [character continuity gate](CHARACTER-APPROVAL-GATE.md). Main has six text profiles; PR #11 adds seven, but no formal owner-approved individual visual likeness records were found. Noah's household currently has only Noah individually pinned. Prioritize the eight ark occupants and the full 100-scene cast inventory; complete individual approvals and revise affected exact prompts/specs, implement and test a fail-closed release guard and obtain independent review before arming/dispatch. Preserve all prior artwork and allow active Test 03 work to settle/reconcile; do not interrupt healthy tasks. Text/profile work may proceed immediately. Separate portrait-generation calls need a finite owner-approved allocation outside the 100 narrative calls. No 100-image activation until this gate is satisfied. This supersedes the earlier start-now instruction below; the finite 100 first-attempt authorization otherwise remains intact.

## Owner authorization — finite 100-image test, December 10, 2026

Mark requested: “Let's raise any artificial limits we've set for ourselves. I want to get started on the full test of 100 images.” Use **100 new distinct scene first attempts** as the finite test. The 48 already independently reviewed Genesis scenes (VBG-000021–000068) are the first 48 of the 100. Add 52 new subsections (VBG-000069–000120). Report attempted, saved and visually accepted separately. Preserve the separately approved Genesis 7:6–10 redo.

Historical owner direction was to start the test now; the later character-approval hold above supersedes immediate activation. The former requirement for ten Test 03 acceptances and the former 48-call batch and daily ceilings no longer govern the new test. Keep the historical counters. At transfer use the observed prior count plus 100 for the finite first-attempt budget. Honor real service limits and any lower reported allowance. Do not impose a 48/day cutoff. The later character approval gate requires all 100 scene cast inventories and relevant owner-approved looks before first dispatch; independently review the new or changed inputs. Existing workers retain ownership of in-flight requests. Reconcile their calls before changing the active ledger or reassigning a slot. Preserve outstanding Test 03 assignments and the approved correction.

[PR #11](https://github.com/bentlema/bible-visual-guide/pull/11) contains all 52 additional authored subsections, their 156 exact inputs and a combined 100-scene roster. PR CI passed at `b084281e58d6fa9d7677423c04865f079cc0ca74`. The existing 14:40 MST reviewer assignment includes both the VBG-000018 pixel decision and independent review of those 52 new inputs. The review of the 48 still applies.

[PR #13](https://github.com/bentlema/bible-visual-guide/pull/13), stacked on [PR #9](https://github.com/bentlema/bible-visual-guide/pull/9), implements the 48 + 52 release. It replaces the fixed 19 historical calls and 48/day assumptions with the observed ledger and actual allowance. Sequential worker calls can be set to 1–3 when supported by the native tool and scheduler. Each scene keeps its own claim, dispatch, original and receipts. Coordinator 000003 owns reconciliation, integration and the first dispatch. Verify both PRs and successful checks before activation. Preserve paused and uncertain work.

The owner's direction to raise self-imposed limits covers a fresh **accounting reservation** for the already authorized first native call on VBG-000012 if its scheduler occurrence is terminal, its exact dispatch is independently reconciled as zero calls and no original exists. Preserve the consumed bookkeeping entry, stop receipts and all earlier history. Use a fresh audited assignment. Never replay the published dispatch. Keep the authorized VBG-000010 redo and 100 new scene calls separate. If any evidence of a real or ambiguous native call emerges, keep that scene on hold and identify it explicitly. No additional owner decision is needed solely for this internal counter.

## Resume procedure

1. Read this file, AGENTS.md, and live main. Inspect relevant branches/PRs, commits, CI, queue, receipts, reviews, and the actual latest runs and saved settings of the existing tasks. Match scheduler run IDs to their results; do not infer completion from a scheduled time or a prior run's result.
2. Reconcile this snapshot with actual live state. Preserve newer work, do not reset or duplicate work, and do not interrupt healthy active tasks. Report verified completions, active work, blockers and owner decisions needed.
3. Continue already authorized work only. Read the specific current task/scene instructions. Refresh this handoff at each material milestone, including blocked/partial completions and changes in authorization, and before ending a coordinator session. See the maintenance rule below.

## Current milestone — Test 03 production
The two pilots, VBG-000009 and VBG-000015, are independently accepted. Both published original PNGs match their worker receipts. Ten additional exact scenes have independently approved text inputs. Production uses the existing two ordered slots with at most one call per fresh invocation. See the [continuation workflow](TEST-03-TEXT-CONTINUATION.md), current assignments below and the live queue.

Preserve the 195 inherited paintings, historical archives, accepted originals, blocked VBG-000004, deferred VBG-000007/000008 and historical recovery gaps. Eight lifetime reservations preceded this continuation, including one historical validation rejection. Do not retry a dispatched or uncertain call. The single explicitly authorized correction to the saved, reviewed 000010 original is distinct from replaying an uncertain call. Prior owner authorization is recorded at `3499116ffd168c2310112e37dafaf7c0ed278e0d`.

## Completed milestone — editable art direction

The [accepted decision](ART-DIRECTION-DECISION.md) and initial metadata at `570fc96d3aabcebd31a222133215758f10af7d40` now have a working [preview, impact query and validator](../scripts/art_direction.py). The [metadata guide](../art-direction/README.md) covers the production workflow, scene overrides, exact request preservation and incremental backfill.

The coordinator directly inspected the hash-verified PNGs for VBG-000009 and VBG-000015 and completed both output records with observations, uncertainty and the existing independent acceptance receipts. A third observation records the earlier accepted Noah in Genesis 6:9–12, with its historical prompt and attempt. That initial milestone had two indexed scene specifications and three inspected outputs. The current index has 12 specifications and seven inspected outputs. All 45 standard-library tests, metadata validation, queue validation, gallery check and collection verification passed at the latest review checkpoint. This milestone used zero image-generation calls.

Next metadata work can begin with the remaining earlier Noah original in Genesis 6:5–8 and then the other generated originals. The 195 inherited paintings still need incremental indexing. Proposed appearance revisions can be previewed in text. The ten assignments now have published author inputs and independent editorial decisions.

## Current production and independent review

- The ten continuation scenes have four saved originals. VBG-000011, VBG-000016 and VBG-000017 are accepted. VBG-000010 needs revision because the threshold and ark read as separate structures. Six first attempts remain pending. Including the pilots, Test 03 has five accepted, one needing revision and six pending. The collection has 195 inherited accepted paintings and ten accepted generated originals. VBG-000004 remains outside the Test 03 allowlist.
- The queue is enabled for the existing Test 03 allowlist. No unresolved dispatches or in-flight attempts at inspection. Test 03 has used six reservations including the pilots; 12 of 18 lifetime and 6 of 18 on December 10 America/Boise are used. The six unused reservations cover the six untouched first attempts. Owner has authorized one extra correction reservation solely for VBG-000010 (proposed lifetime cap 19, batch cap 13 new reservations from baseline six; retain daily cap 18 and one call/run). Queue caps are unchanged until a tested, audited correction transition is published. Provider usage and actual rendering concurrency remain unavailable.
- Fresh worker occurrences scheduled for 11:35 MST produced matching terminal results. The result creation time followed the matching run start in both cases. Both scheduler-specific receipts per worker, exact artwork commit, full PNG SHA-256, byte size and decoded dimensions (1,672 × 941 each) were verified. [Worker A receipt push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48621365442) and [Worker B receipt push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48619764034) succeeded.
- The previous pre-claim stops used zero reservations. [Worker A stop](../production/runs/worker-a-test03-cont-000010-01-vbg-000010.json) and [Worker B stop](../production/runs/worker-b-test03-cont-000016-01-vbg-000016.json) remain preserved. All ten exact author inputs were independently approved before activation. [PR #6](https://github.com/bentlema/bible-visual-guide/pull/6) preserves the period-terminated bytes without appending LF. Guard and author work in PRs #3–#5 remains integrated.

| Scene / worker | Queue invocation / scheduler run | Run start / result created / completed (UTC, Dec 10) | Evidence |
|---|---|---|---|
| VBG-000010 / 000004 | `test03-cont-000010-01` / `d2ae594c-65a8-832d-a07a-a447dee1804d` | 18:37:50.047570 / 18:54:39.924136 / 18:54:40.299853 | [Scene receipt](../production/runs/worker-a-test03-cont-000010-01-d2ae594c-65a8-832d-a07a-a447dee1804d-vbg-000010.json) · [Run receipt](../production/runs/worker-a-test03-cont-000010-01-d2ae594c-65a8-832d-a07a-a447dee1804d.json) · [PNG commit](https://github.com/bentlema/bible-visual-guide/commit/473f5d5f1e1b36cdfb503dd724617fbe2c33d439) · [Review](../production/reviews/genesis-007-v006-v010.md) |
| VBG-000016 / 000005 | `test03-cont-000016-01` / `22694652-aa78-8320-b481-92905d5f656d` | 18:31:27.325108 / 18:47:06.884590 / 18:47:07.157555 | [Scene receipt](../production/runs/worker-b-test03-cont-000016-01-22694652-aa78-8320-b481-92905d5f656d-vbg-000016.json) · [Run receipt](../production/runs/worker-b-test03-cont-000016-01-22694652-aa78-8320-b481-92905d5f656d.json) · [PNG commit](https://github.com/bentlema/bible-visual-guide/commit/3e59b15c33ecc3de691fb5e8ece281fe353bb4c7) · [Review](../production/reviews/genesis-008-v013-v014.md) |

Worker A's observed tool interval was 18:49:12.436–18:49:35.936 UTC (23.499 s as recorded). Worker B's was 18:41:36.507–18:41:56.552 UTC (20.045 s). The worker runs overlapped by 9 min 17 s, and their tool intervals did not overlap. From the earliest worker start to the last worker's original readback was 18 min 39 s for two originals (3,762,934 and 3,549,297 bytes). This is a two-scene timing sample.

The December 10 12:45 MST worker occurrences both completed. The scheduler result timestamps follow their matching run starts. The reviewer verified both exact originals on the artwork commits and live main against both fresh receipts per scene and inspected each image against the exact authored inputs, KJV PCE and pinned references.

| Scene / worker | Queue invocation / scheduler run | Run start / result created / completed (UTC, Dec 10) | Evidence |
|---|---|---|---|
| VBG-000011 / 000004 | `test03-cont-000011-01` / `779e047c-a204-8326-a42d-ee3f96eba9b0` | 19:48:57.802922 / 20:05:26.876073 / 20:05:27.136593 | [Artwork commit](https://github.com/bentlema/bible-visual-guide/commit/4411f9f3e7a9701766fcd3eafc5640d41b20ddab) · [Two receipts](https://github.com/bentlema/bible-visual-guide/commit/68a92a05e73e978ee389141faf8b835b3f8a5bc6) · [Receipt CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48635356802) · [Review](../production/reviews/genesis-007-v011-v016.md) |
| VBG-000017 / 000005 | `test03-cont-000017-01` / `aaf4c1c2-7848-832d-a315-804c5c1d736e` | 19:40:12.073373 / 19:56:00.802804 / 19:56:01.296669 | [Artwork commit](https://github.com/bentlema/bible-visual-guide/commit/1c10a35f4264bc121e99a547921b809bc68d73bb) · [Two receipts](https://github.com/bentlema/bible-visual-guide/commit/8452f56bffd03ee952faa23e923e43c58dfd4e08) · [Receipt CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48633512301) · [Review](../production/reviews/genesis-008-v015-v019.md) |

Worker A spent one reservation. Its tool interval was 19:59:42.383–20:00:02.065 UTC (19.682 s), and its original was 4,033,954 bytes. Worker B spent one reservation. Its interval was 19:50:04.007–19:50:30.995 UTC (26.988 s), and its original was 3,800,006 bytes. Both PNGs are 1,672 × 941. Scheduler runs overlapped by 7 min 3.5 s. The observed tool intervals were disjoint. The first worker start through final original readback took 22 min 42 s. Provider usage and internal rendering concurrency were unavailable. The reviewer made zero native calls.

## Existing reusable scheduled tasks

| Task | ID | Model / effort | Verified state |
|---|---|---|---|
| 000003 Coordinator | `6b19dc5206308190830b9d8105f9201a` | gpt-6.2-astra / xhigh | The 12:25 MST occurrence `92a3c53d-8e78-8331-a097-be073933cb60` completed at 19:38:02 UTC with a matching result. Two earlier one-time reschedule requests returned “Unable to complete task request. Try again.” Foreground coordinator successfully restored one bounded occurrence for Dec 10 14:06 MST with refreshed prompt and verified enabled/active state, exact next occurrence, Astra/xhigh/new_chat. New coordinator run `4ae87819-723c-832c-b0eb-79d8190bec9b` began at 21:03:08 UTC. |
| 000004 Worker A | `6b19dccb73c08190a5c4f655a10a4de5` | gpt-6.2-sol / low | Finished VBG-000011, Genesis 7:11–16; scheduler `779e047c-a204-8326-a42d-ee3f96eba9b0` completed 20:05:27 UTC, matching result. Queue `test03-cont-000011-01`; [receipts and CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48635356802). Independently accepted. Next one-time first attempt scheduled for Dec 10 at 14:14 MST. Exact prompt, active schedule, Sol/low and new chat verified by scheduler readback. |
| 000005 Worker B | `6b19dd04b8408190a57e7d6e2403287e` | gpt-6.2-sol / low | Finished VBG-000017, Genesis 8:15–19; scheduler `aaf4c1c2-7848-832d-a315-804c5c1d736e` completed 19:56:01 UTC, matching result. Queue `test03-cont-000017-01`; [receipt CI](https://github.com/bentlema/bible-visual-guide/actions/runs/48633512301). Independently accepted. Next one-time first attempt scheduled for Dec 10 at 14:14 MST. Exact prompt, active schedule, Sol/low and new chat verified by scheduler readback. |
| 000006 Reviewer | `6b19dd4a9fb48190a3b0ed8424844ca6` | gpt-6.2-sol / xhigh | The 13:10 MST occurrence `f27e3547-a9ac-8327-a561-1d4410e6819e` published two independent visual acceptances and the PR #7 editorial decision. Completed at 20:24:02 UTC, matching result created 20:24:01 UTC; no later review scheduled. |

**VBG-000010 recovery.** The first prompt requested both an interior viewpoint and a visible grounded hull. The generated frame separated the family’s threshold from the ark. [PR #7](https://github.com/bentlema/bible-visual-guide/pull/7), head `a93d6456e703d69667ee6949bcf6564a669be043`, proposes a close exterior view of one planked hull with Noah crossing its own sill. Reviewer 000006 found the three changed v2 inputs editorially ready at that exact head. The [review and exact file fingerprints](https://github.com/bentlema/bible-visual-guide/pull/7#issuecomment-7599175590) reference successful PR CI. The exact reviewed head was merged on December 10. The first original retains its needs-revision decision. The original, v1 inputs and pixel decision remain preserved. No replacement has been dispatched. **Owner explicitly approved one redo on Dec 10 at 13:09 MST: "I approve re-do of Genesis 7:6–10".** This authorizes exactly one additional native call for VBG-000010, not other retries, replacements or a broad cap increase. Preserve v1 bytes, original, review, attempt and claim history. [PR #8](https://github.com/bentlema/bible-visual-guide/pull/8) implements the audited transition. Independent [code review](https://github.com/bentlema/bible-visual-guide/pull/8#pullrequestreview-6288348229) covered both output records and a synthetic closure at 19 reservations; 46 tests passed. The exact reviewed head was merged. Wait for Worker A ownership to clear and merge push CI to succeed, then use the documented arm-000010-correction transition. Use a unique second attempt/output path, versioned prompt and independent review; retain original and prior review even if correction is accepted. No automatic retries.

**Next handoff.** A owns VBG-000012 (Genesis 7:17–20), queue invocation `test03-cont-000012-01`, assignment `27bf68b07b8a4fc79e1a166017de605b`, resume `14d00ff721c27172c7ad5acaa6669b3cbe995018`. B owns VBG-000018 (Genesis 8:20–22), queue invocation `test03-cont-000018-01`, assignment `2184df7f06434e71a94c31240f40692e`, resume `9998a4a0aa3c6fd924fd04af7523753fe0b43df7`. Check exact scheduler results, originals and receipts before requesting independent review. The authorized correction implementation is integrated. Do not assign another first attempt to Worker A until the single correction can be coordinated. All 48 Genesis subsections (9:12–18:21; VBG-000021–000068) and 144 pinned inputs are independently editorially ready. Three findings were corrected on [PR #10](https://github.com/bentlema/bible-visual-guide/pull/10). [Final review](https://github.com/bentlema/bible-visual-guide/pull/10#pullrequestreview-6288380845) covers exact head `01b0d2781a8b22196a9d9bbecc606c8fbc0f263a` and manifest SHA-256 `d1fa8d1fce78312d38be51876d3dcfa40045a1fb5f6188ea4e507593f5ccbc27`. [PR CI passed](https://github.com/bentlema/bible-visual-guide/actions/runs/48648792209). [Draft PR #9](https://github.com/bentlema/bible-visual-guide/pull/9) implements a read-only release check; production rollover is still in preparation, with zero dispatch authority pending all Test 03 gates.

## Durable decisions and owner priorities

- Complete a comprehensive illustrated KJV Bible for books, chapters and meaningful subsections; start with Genesis and Exodus. Target 100 images/day, eventually 300+ only if demonstrated capacity and actual allowances permit.
- Production progress over procedural perfection. Automate handoffs and bounded safe bookkeeping recovery; missing nonessential metadata is unavailable, not a stop condition. Keep genuine ownership, call limits, exact-original preservation and actual platform restrictions.
- Immutable KJV PCE source `source/data/TEXT-PCE.txt`, SHA-256 `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`. Distinguish scriptural fact from artistic staging.
- Maintain established watercolor and engraved-pen style. Every painting should retain versioned intended visual descriptions, shared character/style/subject profiles, exact prompt bytes, original and checksum, observed descriptions after actual pixel inspection, and review/revision history. Track biblical chronological ages separately from apparent ages; preserve age uncertainty and avoid imposing modern aging on long-lived patriarchs. Profile changes identify affected indexed scenes before separately authorized regeneration. Noah's long white flowing hair is an illustrative potential revision, not an approved change to existing paintings.
- Ordinary GitHub image blobs for now. No Git LFS, external storage, provider/billing changes or unrelated study-repo edits without approval. No automatic native image-call retry or replacement of accepted originals.
- Keep production finite and within actual authorization. Prefer verified completion-triggered review and handoffs, not arbitrary waiting. Preserve actual tool constraints. Do not claim unattended progress or schedules without tool verification.

## Key repository reading

- [AGENTS.md](../AGENTS.md), [README.md](../README.md)
- [Art direction decision](ART-DIRECTION-DECISION.md), [metadata contract](../art-direction/README.md)
- [Text-only pilot](TEST-03-TEXT-PILOT.md), [Test 03](PARALLEL-TEST-03.md), [parallel production](PARALLEL-PRODUCTION.md)
- [Publishing](PUBLISHING.md), [Genesis/Exodus trial](GENESIS-EXODUS-PRODUCTION-TRIAL.md), [storage decision](STORAGE-ARCHITECTURE-OPTIONS.md)
- [Queue](../production/queue.json), [task instructions](../production/tasks/), [run receipts](../production/runs/), [reviews](../production/reviews/), [gallery](../index.html)

## Maintenance rule (owner-approved)

The Coordinator owns this rolling document. Any foreground agent acting as coordinator must refresh it after material project changes or before handing off/ending a work session: new owner decisions, architecture or workflow implementation, completed/blocked production or review, activation/closure, scheduling/configuration changes, and next assignment. Workers publish their ordinary receipts; they do not compete for the handoff file on every scene. The reviewer may refresh it when acting as the handoff coordinator. The next coordinator reconciles receipts and actual scheduled-task readbacks before refreshing.

Record a verified timestamp, the inspected main SHA (the content checkpoint immediately before the handoff commit, not a self-referential hash), CI evidence/status, actual queue/budget/coverage, active task IDs and settings, newly approved decisions, remaining blockers/owner decisions, and the next safe action. Update the snapshot in place, preserving history in Git and durable ADRs/receipts rather than accumulating a transcript. Clearly distinguish scheduled/running, generated, reviewed/accepted, and pending states. Do not invent test/usage evidence. If a task is already running, don't interrupt it or claim its future changes are reflected; note its run and reconcile once it finishes. Read latest main, use non-force expected-head publication, and merge/reapply only the intended handoff changes on ordinary races. If publishing fails, report the actual failure and keep the draft. Do not introduce per-scene documentation gates, recurring monitoring or duplicate tasks just to update this file.

A new chat can begin with: "Resume the Visual Bible Guide project at https://github.com/bentlema/bible-visual-guide. Read docs/CURRENT-HANDOFF.md and AGENTS.md, verify live main and existing scheduled tasks, and continue from the latest authorized checkpoint. Keep the handoff current."
