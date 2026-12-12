# Issue 21 — staged recovery and continuous portrait production

Status: draft, no production activation. Owner approved work on issue 21 on December 11, 2026. Existing finite allowlist, budgets, image provider, narrative hold, and exact-byte/owner-review requirements remain unchanged.

## December 12 · Duplicate-delivery exercise

**Keep A and B held.** With the unchanged v1 adapter, a second invocation using the same occurrence UUID advanced another invocation's published claim or reservation and reached the counted fake provider. A private proof protects a published dispatch when its staging directory is inaccessible to the other invocation. It does not establish who was entitled to obtain that proof.

Tested draft `a42495594eec2433e27ee68174f5b50e798bd502` against the decision in [Reviewer 000006’s rejection](https://github.com/bentlema/bible-visual-guide/pull/22#pullrequestreview-6310988532). Live main read back at `51bf8596ed3fe0cd7675d63f824a576b21bbfe89`. Reproduce with `python -m unittest discover -s tests -p 'test_portrait*.py' -v` with Pillow installed. All 21 tests passed locally in 2.345 s, including ten new characterization tests. A pass on a takeover case means the unsafe behavior was reproduced.

| Delivery boundary | Observed outcome | Fake calls |
| --- | --- | ---: |
| Delayed old assignment after reassignment | Old assignment ID, previously used occurrence, inconsistent capability and stale checkout each rejected. The delayed actor adopting the current assignment **and** current UUID successfully published a claim. | 0 |
| Two contenders before claim, after claim, after reservation | At each boundary both prepared a transition from the same base. A barrier released concurrent non-force pushes. Exactly one of two published at each boundary, and each stale losing checkout failed the publication check. | 0 |
| Duplicate after origin published claim | Duplicate reserved, authorized, consumed its proof and called. | 1 |
| Duplicate after origin published reservation | Duplicate authorized, consumed its proof and called. | 1 |
| Duplicate after authorization, separate staging | Duplicate could not verify. Origin consumed and called. Both failed re-verification. Wrong dispatch and non-owner staging failed record. Correct late fixture bytes saved once and overwrite failed. | 1 |
| Duplicate with readable origin staging | Duplicate consumed the origin proof. Fake provider raised an ambiguous timeout. Both subsequent verifications failed. | 1 |
| Concurrent consumption with shared proof, then simultaneous replay | One of two verifications reached the fake on first contention. Zero of two reached it after consumption. | 1 |
| Interruption after consumption, before provider entry | Both subsequent verifications failed. A consumed proof alone cannot distinguish zero calls from one ambiguous call. | 0 |

The ten new tests counted **five fake calls**, zero native calls. All new assignments, capabilities, transitions and receipts existed only in temporary fixtures. Each test compared the 35 prior assignment rows and the retirement archive for equality after the exercise. Two checkout directories pushed to a temporary bare Git remote using the actual adapter publication check. Initial fixture preparation used the existing test helper with synthetic pins and fixed time. Network delivery, provider execution, GitHub CI timing and cross-host staging isolation were outside this experiment. The read-only classifier returned 338 unassigned, Naamah first, and authorization false.

**Scheduler evidence.** Read-only task and recent-run lookups showed both workers finished, disabled, with no next occurrence. Each current task prompt names the person, assignment and Git publication. The run records expose occurrence UUID, times, status and chat reference. Each history had one visible row for its incident UUID. B’s `43ee0c46-a254-832d-a521-69002cc5eeaf` observer reported stopping at an existing reservation. A’s `c20c1cb1-5574-8323-8e3f-afba0ed9d6ed` observer reported stopping at an existing authorization. Each reported zero calls for itself. Neither readback provided a per-execution authenticated delivery containing assignment, immutable prompt version and occurrence, or a separate originating terminal result. Whether the scheduler has stronger internal records is unknown. Shared staging was a deliberate fault injection. Its accessibility across real invocations is unknown.

**Independent review requested.** Reproduce the negative controls and takeover cases, verify history preservation and the scheduler evidence, and assess whether any exposed delivery contract can authenticate the invocation. Pending such evidence, pursue a separately reviewed design binding immutable delivery and a unique claimant to every transition, with isolated proof storage. Preserve Lamech and Isaac’s charges, Sarah’s retirement and Tubalcain’s unresolved dispatch. Actual service headroom remains unverified. No release or pilot follows from these tests.

## December 11 review disposition and engineering sequence

Reviewer 000006 explicitly rejected receipt-only release on the original PR head. Both slots are held. The first recovery proposal below is conditional and has not been adopted.

1. Exercise the read-only classifier on the real manifest and ledger as well as the fixture with Isaac charged and Sarah's retired assignment archived.
2. Demonstrate how a scheduled invocation receives an immutable assignment and occurrence before consulting mutable task settings. Capture evidence from the actual delivery interface. A caller-supplied UUID, the latest task prompt, and a lease expiry each fail to establish this binding. If the interface lacks it, record the limitation and propose a separately reviewed guarded migration.
3. In a no-image simulation, race two invocations sharing an occurrence before claim and after claim, reservation, authorization and proof consumption. Delay an old invocation until after reassignment. Assert that only the published winner may advance, every loser stops, a late original can attach only to its own dispatch, and all prior rows, charges and archives survive. Use a counted fake provider and verify zero additional calls after an ambiguous result.
4. Before activation, independently review those results, verify capacity for the outstanding Tubalcain dispatch plus the pilot, and obtain a fresh assignment and occurrence. Keep one first attempt per pilot. An hourly wake-up can later perform bounded pulls only within the verified per-run limits.

## Incident and first recovery

The scheduler exposes one result per occurrence UUID, not one per actual invocation. Lamech's consumed-proof save and independent review establish the completed transaction, even though the visible terminal report belongs to a duplicate observer. Tubalcain has only a dispatched row; neither actual call disposition nor original is known. Never repeat that call or discard its authorization.

The existing adapter already permits another assignment on a slot if all of its previous rows are saved. It rejects operations against saved rows and rejects reused occurrence UUIDs. The first recovery candidate is Worker B only. The read-only checker in this branch classifies ledger evidence; it grants no authority. Before activation an independent reviewer must verify the exact saved original (strict decode), receipt, consumed-proof transaction, prior independent/owner approvals, exact live main and successful CI, and scheduler no-next-run readback. Review that an old invocation cannot authorize a different assignment or overwrite its saved row, including stale checkout and delayed execution. Coordinator must explicitly accept a reviewed receipt-based terminal criterion and update the worker instructions/handoff; do not infer an actual call count from an observer's report. If accepted, use the existing adapter and a new assignment ID and fresh occurrence for one eligible first attempt (Naamah unless priorities changed). Stop if any prerequisite fails. Do not modify Worker A or the existing ledger to make it pass.

## Phase 2: isolate uncertain work

Design a reviewed versioned migration rather than editing schema v1 in place. Preserve all existing rows, exact manifest/review fingerprints and charged calls; the old adapter is pinned by manifest-review and ledger, so changing it alone blocks transitions. Preserve old approval artifacts and verify migrated state against immutable old snapshots. Keep historical unresolved dispatches charged and never requeue them automatically. Distinguish job state from slot state. A quarantined job may accept a verified late original through a dedicated guarded recovery transaction. Expiry is not proof of zero calls. A lease cannot revoke a tool invocation already in flight. If provider concurrency or remaining capacity is unknown, conservatively account for unresolved dispatches and require evidence that any proposed capacity change is authorized; no replacement call for the same person.

## Phase 3: continuous pull

Use a bounded task invocation as a consumer. Prevalidate the immutable manifest and prompts once for a release, then claim the next unassigned job atomically using expected-head publication. Use a unique per-invocation token stored outside the checkout (different even when scheduler UUID repeats), bind assignment, token, attempt, dispatch and prompt fingerprint, and enforce a one-use proof before native invocation. Never share or re-create a proof. Preserve returned original immediately and publish original+receipt+state atomically. A late publication may only apply to its own dispatch. No new image call before verified durable authorization. Batch deterministic key building and independent reviews asynchronously; no owner acceptance inferred. Avoid waiting on unrelated CI where a reviewed equivalent check is sufficient; do not drop publication verification.

The supported automation update interface documents a maximum cadence of once per hour per task. Do not configure a faster recurrence or assume a persistent native image process exists. Test whether bounded multi-job consumption is available in fresh scheduled chats, within explicit per-run and provider limits. If not, use the supported cadence and quantify the ceiling; investigate other owner-approved architectures separately. Coordinator runs a recurring health check at a supported cadence only after a reviewed implementation is ready, reconciles stalled jobs and emits no-progress alerts. Never silently switch to the API, billing provider, or narrative production.

## Acceptance gates

1. Read-only incident classifier and tests; independent review of the proposed Worker B criterion.
2. One existing-slot recovery pilot with pinned input, exact authorization, one native call maximum, receipt, verified original and independent review; no ambiguous retries.
3. Migration tests: duplicate scheduler UUID, stale expected head, simultaneous claims, expired lease before/after dispatch, late original, crash before/after consumption, budget carryover, invalid manifest/review, existing original and old adapter compatibility.
4. Bounded pull pilot with actual scheduler evidence and measured wall-clock, image-call time, CI time, queue wait and idle time; prove no duplicate dispatches and accurate limits before expansion.
5. Compare measured throughput against 100/day target and 300/day stretch. No guarantee until demonstrated.

This branch does not change the live queue, existing task configuration or production budget.
