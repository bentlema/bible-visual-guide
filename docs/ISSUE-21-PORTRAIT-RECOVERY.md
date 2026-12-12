# Issue 21 — staged recovery and continuous portrait production

Status: draft, no production activation. Owner approved work on issue 21 on December 11, 2026. Existing finite allowlist, budgets, image provider, narrative hold, and exact-byte/owner-review requirements remain unchanged.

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
