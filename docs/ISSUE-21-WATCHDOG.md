# Watchdog recovery and release tests

## Engineering recovery contract (proposed)

000008 (6b1d5c9b9dfc8190b0fb1323c01c3ac0) is staged and paused. Its first enabled scope, after independent review of an implementation, is recovery of zero-image reviewer and coordinator engineering work. Check hourly. Recovery never delegates writer authority to an image worker.

1. Read the actual latest run ID, terminal status and timestamps, current PR head, review timeline, durable task checkpoint, and active writer lease. A result belongs to the invocation only when its run ID and actual start timestamp match the durable attempt; reused run IDs are not sufficient. A published review for the current SHA satisfies that assignment even after scheduler failure. A changed head needs a fresh assignment.
2. Classify failed runs, overdue runs, and completed runs with eligible backlog separately. An overdue running invocation requires reconciliation and positive proof it can no longer write. Unknown delivery, missing ownership evidence or an active writer blocks restart. Backlog alone does not establish failure.
3. Use one coordinator-owned durable recovery record on a trusted ref that enforces validated forward state progression, not merely ancestry. Key the operation by repository, task, original occurrence, exact head and action. CAS a unique attempt number, writer fence, earliest retry time and expected checkpoint before scheduling. All engineering writes must verify the same fence and use expected-head publication. Competing ticks lose CAS and exit. Record scheduler acknowledgement and run ID. After a crash between scheduling and acknowledgement, reconcile the original attempt; ambiguous delivery opens the circuit. Expiring a timer alone never transfers ownership.
4. Allow at most two automatic retries per operation after the original failure, at least one hour then two hours apart. Only retry idempotent zero-image work after matching remote effects and confirming no concurrent writer. Keep the same operation key across watchdog restarts. On exhaustion or unverifiable state, persist a blocked disposition and alert once with run ID, SHA, attempts and missing evidence. Reopen only after coordinator reconciliation.
5. For image work, distinguish authenticated pre-dispatch zero-call evidence from a consumed or uncertain dispatch. Quarantine ambiguity, retain charge and identity, and accept a verified late result only against its original dispatch. Never resubmit that call. Unrelated eligible work requires independently released fencing and capacity controls.

## Acceptance exercises

| Injection | Required observable result |
| --- | --- |
| Stale successful result following a newer failed run | Attribute failure to latest ID; inspect its checkpoint before retry. |
| Running past deadline; original writer resumes late | No second writer while original authority survives. Reject fenced late writes. |
| Two watchdog ticks; crash before/after schedule acknowledgement | One durable attempt. Reconcile by key or open circuit; no duplicate scheduling. |
| Review published before crash; PR advances during recovery | Skip completed exact-SHA review. Supersede stale work and reconcile new head. |
| Finished occurrence with backlog; repeated failures across restart | Schedule only after writer reconciliation; enforce 1h/2h and two-retry ceiling; alert once. |
| Ambiguous image result, lost acknowledgement and a late original | Count one charge, preserve quarantine, verify and save the late original once. |
| Later three-worker trial | After separate A/B release and reviewed C support, interrupt an engineering invocation deliberately. Prove single recovery, measure calls, saves, quarantines, queue wait and elapsed time. Keep the image-failure injection at a fake seam. |

## Persistence prerequisite

The disposable bare repository's administrator installs the exact executable reference-transaction hook defined in the fixture after initializing its branch. Its prepared phase requires an exact authorized direct parent/successor permit outside client-writable Git objects; the trusted transition service validates ledger progression before issuing it. Missing refs, branch creation, deletion and rewind fail. The fixture resolves Git's effective hook path on head reads. Its trust model excludes writers who can change hook/configuration, edit refs on disk, replace the repository, or restore snapshots. CAS alone cannot prevent replay after a rewind.

Before live use, record dated evidence for the actual repository, exact ledger ref, effective rules, actor permissions and bypass list. Prove denial of force updates, deletion and recreation for every proposed writer through every supported interface using an equivalently protected disposable ref. Verify permitted forward CAS and stale-head rejection. Reject activation on missing evidence, bypass access or a restore that could invalidate consumed history. This fixture supplies no GitHub protection attestation. Also verify authenticated scheduler delivery, private per-invocation authority, trustworthy cap observations and isolation at native entry. Native entry must enforce its own admission deadline if scheduling can pause between the final local check and provider admission.

## Policy implementation slice

`scripts/watchdog_policy.py` implements deterministic zero-image engineering recovery transitions and seven focused fixture tests. It is not a scheduler client or a deployed CAS store. The two retry ceiling and one/two-hour backoff follow this contract. Ambiguous scheduling intent and mismatched invocation evidence block recovery. A persisted alert flag deduplicates alert intent, not delivery. Before activation integrate trusted persistence, authenticated observations, writer enforcement and actual scheduler acknowledgement reconciliation; test competing real CAS writers and lost acknowledgement. Never enable image-worker recovery from this policy.
