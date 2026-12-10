# Finite Phase 4 preflight

The local preflight checks the audited Test 03 closure archive, ten independent pixel acceptances, the two distinct Genesis 7:6–10 attempts, saved image fingerprints and each attempt's scene/run receipts. It checks the independent editorial receipt against the exact 48-row Genesis manifest, rehashes its three inputs per row and rejects occupied, blocked, out-of-order or overlapping catalogue entries. It prints the worker scheduler result IDs for coordinator reconciliation. Its output never authorizes dispatch or modifies the queue.

After publishing a ready manifest review, run from an exact live checkout:

```sh
python3 scripts/phase4_preflight.py \
  --manifest-review production/editorial/phase4-genesis-48-v1-review.json \
  --platform-day-cap 48
```

The review file records `reviewer` (000006), `decision` (ready) and `manifest` (path, SHA-256 and bytes). The editorial review covers all 48 rows, their exact inputs and semantic nonduplication against inherited artwork, recovery gaps and queued scenes. Use the lower actual platform day limit when reported. A 19-reservation baseline yields a lifetime ceiling of 67, at most 48 additional reservations and one call per invocation. With thirteen earlier reservations that Boise day, at most 35 remain available that day under a daily ceiling of 48. The preflight counts reservations spanning midnight on both affected days conservatively.

The coordinator must reconcile returned scheduler IDs with terminal results, receipt identity and timestamps; verify that both worker slots are now terminal, successful push CI on the exact closure head and no later worker, dispatch or unresolved request. Read the live main ref again before the eventual guarded transaction. These facts are external to the checkout.

The production `rollover` command still rejects Test 03 as a predecessor. Implement and test the queue transaction on the final correction and manifest contracts before activation: retain the closure archive, append new scenes once, save the exact manifest and verified release evidence, bind the 48 ordered assignments to the existing two slots, and land the new batch disabled. The runtime claim/begin/authorize checks must enforce its exact published allowlist, reviewed text inputs, lifetime and inclusive day caps, per-run one, safe publication and no retries. An independent code review, successful CI and expected-head publication are required before use.
