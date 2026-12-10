# Test 02 reference validation incident

Live incident checkpoint `cd7bbe110e30ebe7fdb7e0e62e6fe7404dc75f44` passed push CI [48453160844](https://github.com/bentlema/bible-visual-guide/actions/runs/48453160844). The full checkout and queue agree with both original published worker receipts. The [independent scheduler readback](../production/runs/parallel-test-02-scheduler-completion.json) verifies both fresh-chat runs ended.

| Evidence | Worker A | Worker B |
| --- | --- | --- |
| Scene | VBG-000007, Genesis 6:13–17 | VBG-000008, Genesis 6:18–22 |
| Scheduler run | `21381f2d-52ec-8323-a80f-344e038b014a` | `61a129e1-c9e4-832a-8681-cd67c4dba9bf` |
| Scheduler window UTC | Dec 10 01:56:38.483635 to 02:01:12.017443 | Dec 10 01:58:15.517877 to 02:01:48.064404 |
| Queue run | `worker-a-21381f2d-52ec-8323-a80f-344e038b014a` | `worker-b-0ca143fb-0b87-499a-ba8e-02041ca190dd` |
| Image calls attempted | 1, tool input rejected | 0 |
| Original | None | None |
| Receipt | [Worker A](../production/runs/worker-a-21381f2d-52ec-8323-a80f-344e038b014a.json) | [Worker B](../production/runs/worker-b-0ca143fb-0b87-499a-ba8e-02041ca190dd.json) |

A reserved attempt `5a90b5397e6448a5acb41d8c03c6db90`, dispatch `570568cb181d45eebc4ce821de5f29d6`. The native tool received the exact six approved paths at 02:00:14.188 UTC and returned `"referenced_image_paths" must contain at most 5 paths` at 02:00:14.190 UTC. The receipt has null provider request ID, provider timing, original and measured usage. B had published its claim and stopped before reservation after the reconciliation pause. Scheduler overlap was 176.499566 seconds. The evidence contains no pair of valid in-flight image intervals and establishes neither provider rendering nor an account or billing limit.

The CLI recognizes this specific incident with pinned original receipt fingerprints, published completion evidence, exact live head, original ledger and ownership checks. `resolve-test02 --expected-head LIVE_SHA` records prior/new states and evidence fingerprints, closing A as `validation_rejected` and B as `claim_cancelled`. The transition preserves all original inputs, attempts, claims, reviews and artwork. It retains A’s internal reservation. The accounting remains five saved originals plus one validation rejection, six lifetime reservations, and one unused Test 02 slot. Verify and publish that transition before `close-batch --batch-id parallel-test-02 --expected-head LIVE_SHA`. Archive verification reads the exact closure checkpoint and checks the original receipts and the preserved scene/run ledger.

Both passages remain deferred artwork gaps with their existing IDs and sequences. Neither is eligible for Test 03 or automatic retry. Keep VBG-000004 blocked.
