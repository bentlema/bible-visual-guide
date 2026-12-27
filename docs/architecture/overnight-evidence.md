# Overnight capacity evidence and robustness checks

[Study and options](overnight-capacity.md) · [Current production procedure](../S3-SERIES.md)

Research snapshot on December 26, 2026 Mountain time. UTC observations extend into December 27. [Guide 78c5590](https://github.com/bentlema/bible-visual-guide/tree/78c5590a68dc4781b4fe74cd57a598d2391bf428) and [private publisher b893b2e](https://github.com/bentlema/bible-visual-guide-publisher/tree/b893b2e9fc66567062c8602d7b784d72b4deccae). The second link and private run evidence require existing access. This study made no production requests. Normal scheduled work continued independently.

## Reliability before speed

**Evidence supports safe stops and recovery for specific cases. Sustained unattended delivery is still unproven.** Separate safety, availability and artistic acceptance.

| Observation | What it shows | What remains open |
|---|---|---|
| [Evi–Ammihud receipt](../../production/portraits/keys/20261226-numbers-evi-ammihud/receipt.json) and [owner record](../../production/portraits/keys/20261226-numbers-evi-ammihud/owner-decisions.json) | Offline replay matched eight originals and all ten ordered derived requests. All 18 had distinct request IDs, keys, hashes, version IDs, issuer runs and verifier runs. The 36 referenced Actions runs matched their recorded commits and successful first-attempt owner pushes to main. | Checks recorded at publication time. No new storage read, pixel inspection or proof of today's object availability. A selected success does not estimate a population failure rate. |
| [Original loss and overlap history](https://github.com/bentlema/bible-visual-guide/blob/78c5590a68dc4781b4fe74cd57a598d2391bf428/docs/CURRENT-HANDOFF.md) | Two spent Evi/Rekem charges required explicit replacement decisions. An overlapping occurrence skipped safely. | Locks prevent a competing writer but cannot recover a lost render or guarantee progress. A scheduler label alone cannot prove a writer stopped. |
| [Recovery after a successful PUT](https://github.com/bentlema/bible-visual-guide/commit/0145a6708e4d7b655e5fba26de44cdcba3198c56) | Ammihud guide tree submission failed. The writer reconciled heads, retained the PUT receipt and resumed metadata publication with no second upload. | A lost PUT response before its receipt is durable remains a manual reconciliation case. |
| [Private transfer preflight](https://github.com/bentlema/bible-visual-guide/commit/ca22c6998e3b505d999eff142fd0dbdadbe2db6d) | Oversized command stopped before charging. The next scheduled occurrence reported successful transfer, artifact and regional probes. | Runner capability must still be established on each occurrence. Never use a real render as a transport test. |
| [Release validation](https://github.com/bentlema/bible-visual-guide/actions/runs/52034999602) | The two-roster activation became green. The scheduled writer reported stopping at its five-minute polling limit with zero charges. GitHub elapsed time was 322 seconds. | A slot can be lost to a healthy but slow job. Measure waits separately from actual failures. Consider a final status read or later reconciliation of the same run, never redispatch. |

**Supply check.** At the pinned guide head, subtract the 16 active IDs and the set from [numbers_packet.excluded](../../scripts/numbers_packet.py) using a fresh candidate base, from each of the Numbers and Deuteronomy registries. The residual IDs were `zur-king-of-midian` and `adam` respectively. The former was held and the latter lacked a new profile. This is a candidate screen, not release authority or a claim that later books lack people. The deployed manifest has two scopes and neither was a completed sheet at this observation.

## Pair and sheet timing evidence

For each pair take the guide charge commit's committer time through the later successful main guard or validation update for the second saved original. This includes intervening native work, signing and both saves. It excludes setup before that first commit. Use the charge's first introduction and preserve exceptions.

| Pair starting with | Charge | Second save | Last main check | Seconds |
|---|---|---|---|---:|
| Nemuel | 1b45755 | d4787f4 | [51224924266](https://github.com/bentlema/bible-visual-guide/actions/runs/51224924266) | 485 |
| Noah | 185477c | 107d0c6 | [51226243799](https://github.com/bentlema/bible-visual-guide/actions/runs/51226243799) | 474 |
| Milcah | cf8bf32 | e9a9e95 | [51234487871](https://github.com/bentlema/bible-visual-guide/actions/runs/51234487871) | 473 |
| Eran | 2855c17 | c42b94c | [51235675713](https://github.com/bentlema/bible-visual-guide/actions/runs/51235675713) | 434 |
| Evi, exceptional recovery | 4f93582 | 997e996 | [51986289026](https://github.com/bentlema/bible-visual-guide/actions/runs/51986289026) | 1,392 |
| Hur | b88e25f | 45dc68c | [51987314216](https://github.com/bentlema/bible-visual-guide/actions/runs/51987314216) | 490 |
| Jair | 65d1a65 | e739a99 | [52001675154](https://github.com/bentlema/bible-visual-guide/actions/runs/52001675154) | 524 |
| Shemuel | 66a5213 | 06ca175 | [52002661486](https://github.com/bentlema/bible-visual-guide/actions/runs/52002661486) | 471 |

Median of the seven routine pairs is 474 seconds. The [Jair and Shemuel report](https://github.com/bentlema/bible-visual-guide/commit/94f87e1) records capture in 53 and 50 seconds. These are not eight independent observations of future overnight runs.

For the five final Evi–Ammihud transactions after [PR 57](https://github.com/bentlema/bible-visual-guide/pull/57), use [Coordinator full durations](https://github.com/bentlema/bible-visual-guide/commit/0145a6708e4d7b655e5fba26de44cdcba3198c56). Other columns use GitHub Actions run timestamps in seconds, from creation to last update. The GET column is the verifier job's entire exact-version step, including its other checks. It is not network-only time.

| Output | Full | Issuer | Verifier | GET step | Guide validation | Guide guard | Extra wait for verifier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nobah | 162 | 53 | [21](https://github.com/bentlema/bible-visual-guide/actions/runs/52021872678) | 7 | 11 | 16 | 5 |
| Shemuel | 167 | 49 | [22](https://github.com/bentlema/bible-visual-guide/actions/runs/52022180543) | 7 | 27 | 14 | 0 |
| Ammihud | 192 | 51 | [24](https://github.com/bentlema/bible-visual-guide/actions/runs/52022562844) | 5 | 14 | 27 | 0 |
| Comparison | 162 | 50 | [25](https://github.com/bentlema/bible-visual-guide/actions/runs/52022863896) | 8 | 12 | 13 | 12 |
| Preview | 166 | 63 | [20](https://github.com/bentlema/bible-visual-guide/actions/runs/52023210668) | 5 | 14 | 12 | 6 |

For each guide commit take the maximum completion time of the concurrent checks. Extra wait is the positive part of verifier finish minus the later of guard and validation finish. The verifier averaged 22.4 seconds, the exact-version step 6.4, and only 4.6 were exposed on the critical path. No proposal relies on removing any of those checks.

| Serial portion in these five observations | Mean seconds |
|---|---:|
| Private staging guard and gap to issuer start | 16.0 + 10.6 |
| Private issuer including staging proof and signing | 53.2 |
| Issuer finish to guide stage, including transfer, PUT and orchestration | 24.2 |
| Guide staging guard and gap to main checks | 13.8 + 11.2 |
| Slowest of concurrent guide checks | 24.0 |
| Remaining time outside those intervals | 16.8 |
| **Total** | **169.8** |

Example trace for comparison, December 26 UTC. Private [staging](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/52022643291) began 23:07:54. The [issuer](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/52022690048) ran 23:08:19–23:09:09. [Guide staging](https://github.com/bentlema/bible-visual-guide/actions/runs/52022816120) preceded the 23:09:53 main checks. [Validation](https://github.com/bentlema/bible-visual-guide/actions/runs/52022863889) finished 23:10:05, [guard](https://github.com/bentlema/bible-visual-guide/actions/runs/52022863916) at 23:10:06 and [readback](https://github.com/bentlema/bible-visual-guide/actions/runs/52022863896) at 23:10:18. Durations are elapsed proxies, not billed compute. Concurrent checks cannot be added together.

Full CI remains material. The [plan](https://github.com/bentlema/bible-visual-guide/actions/runs/52003247941) and [receipt](https://github.com/bentlema/bible-visual-guide/actions/runs/52028275201) workflows took 285 and 387 seconds, or 317 and 414 from candidate commit time through main check completion. The latter numbers include staging time. The [handoff](https://github.com/bentlema/bible-visual-guide/actions/runs/52023364429) took another 263 seconds of workflow time. A wait may end at a polling cutoff or overlap work, so do not charge all of this to every sheet.

## Slot model

This is a deterministic sensitivity exercise, not a production scheduler or a forecast. Use 1,200 seconds per hourly start after four assumed minutes of setup and a three-minute closeout reserve within 27 minutes. Fill slots in order, no splitting a transaction, no already-started sheets, enough identities and no failures. The 120-second release allocation is an optimistic allowance per sheet. The 480-second private block allows for a probe, a single read, retrieval and verification within five minutes, build and checkpoint. Neither allowance is a measured distribution. Longer release, parent, startup, closeout, or unavailable-slot costs lower capacity. The model omits the stricter generation subdeadline, initial conservative admission estimates and scheduler jitter. It also omits possible gains from filling otherwise stranded time with another ready scope.

| Case | Seconds per pair | Derived groups × seconds | Plan + final receipt | Minutes/sheet | 8 starts | 12 starts | 13 starts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Observed components + allowances | 474 | 10 × 169.8 | 317 + 414 | 82.1 | 1 | 2 | 2 |
| Focused CI hypothesis | 474 | 10 × 169.8 | 60 + 60 | 71.9 | 1 | 2 | 3 |
| Also group derived 4/4/2 | 474 | 3 × 210 | 60 + 60 | 54.1 | 2 | 3 | 4 |
| Also consolidate pair transactions | 210 | 3 × 210 | 60 + 60 | 36.5 | 3 | 5 | 6 |
| Aggressive target, no measured proof | 150 | 3 × 150 | 60 + 60 | 29.5 | 5 | 8 | 8 |

The last row requires publishing **two originals or up to four derived assets faster than a single current derived asset**. If setup instead costs six minutes each run, that row drops from eight sheets to six in 13 starts. In the five-save occurrence, 849 seconds were spent on derived transactions in 1,463 seconds elapsed. Using only 849 productive seconds per occurrence would leave just 184 minutes over 13 starts. These examples explain why raw per-call limits are poor predictors.

Reproduce without a checkout, network or credentials using Python 3. Each row repeats the same sequence. Time units are seconds.

```python
def capacity(pair, groups, group_time, plan, receipt, window=1200):
    steps = [120] + [pair] * 4 + [480, plan] + [group_time] * groups + [receipt]
    assert 0 < min(steps) and max(steps) <= window
    completed = position = 0
    counts = []
    for slot in range(1, 14):
        left = window
        while steps[position] <= left:
            left -= steps[position]
            position += 1
            if position == len(steps):
                position = 0
                completed += 1
        if slot in (8, 12, 13):
            counts.append(completed)
    return round(sum(steps) / 60, 1), counts

for case in [(474, 10, 169.8, 317, 414), (474, 10, 169.8, 60, 60),
             (474, 3, 210, 60, 60), (210, 3, 210, 60, 60), (150, 3, 150, 60, 60)]:
    print(capacity(*case))
print(capacity(150, 3, 150, 60, 60, window=1080))
```

## How to establish an unattended baseline

Use existing task history, GitHub timestamps and receipts. Record controlled and unattended sessions separately. Do not increase the roster, run new probes, purchase compute or modify the task for this measurement.

1. Observe three ordinary windows where possible. Report **every** scheduled opportunity, including skipped locks, no supply, preflight stops and pending CI. Use one row per occurrence with actual start, phase, both heads, charge count, safe saves, first and last completed scope, CI wait, recovery, closeout and whether a person intervened. Store no signed URLs, private paths, prompts or raw job logs. Mark unavailable metrics unknown.
2. Record time from first charge to a reviewable packet, native capture, wait by phase, longest transaction, verified originals per charged call, unresolved operations, backlog age, and time lost to release setup or missing supply. Separate work completed from opening inventory. Record usage or cost only where the provider exposes it. Track quality independently via later owner revision rates.
3. Count all nights for the service result. For throughput comparisons separately flag nights constrained by editorial supply or quota. A two-sheet release cannot validate a six-sheet target by itself. Report individual times and medians, avoid tail claims from a handful of clean successes.
4. Reconcile expected to actual records on each completed sheet. Require exactly eight authorized originals, ten derived versions, no unaccounted charges or conditional writes, all corresponding issuer and independent verifier evidence, final receipt and privately displayable comparison. Disclose any failure needing manual intervention even if the packet eventually closed.
5. Proposed future decision rule, subject to approval. Require no safety regression, complete reconciliation after every injected failure and no higher corrections or usage per completed sheet before comparing speed. Demonstrate at least six newly ready sheets on each of three supplied 13-start windows from a cold start without rescue before calling six sustainable. Measure eight separately. No automated change follows from this report.

## Offline checks and failure cases

At the pinned guide head 39 targeted tests passed. From a disposable full-history checkout with the repository dependencies, run the following local test suites. They do not exercise live IAM, the scheduler, native generation or network transfers.

```bash
set -e
for suite in coordinator_lock review_backlog sheet_push sheet_checkpoint production_packet_history production_series portrait_continuity verify_production_asset production_asset_protocol
do
  python3 -B -m unittest discover -s tests -p "test_${suite}.py"
done
```

These tests cover lock exclusion, three active rosters, partial owner decisions, incorrect identity and source metadata, pair barriers, duplicate and interrupted prefixes, and exact checkpoint restoration. They do not establish the safety of a future grouped protocol.

| Future synthetic fault, no live credentials | Required result |
|---|---|
| Two claims, moved parent, stale manifest, missing prior approval, changed plan or deleted earlier ticket | Reject before signing. No added authority. |
| One request omitted, duplicated, reordered or assigned to another group | Reject entire proposal. Preserve earlier records. |
| Group partly signed, artifact lost, expiry after first success, 409/412 or connection loss after sending | Quarantine unknown outcomes. No automatic retry, new ticket, upload or redraw. |
| Crash immediately before or after receipt persistence | Restart only from authenticated evidence. Match exact version or stop. |
| Verifier finishes out of order, one version missing, denial fails, digest/MIME/AES256 mismatch or cancelled job | Keep individual evidence, fail aggregate, no new finalized slot past a gap. |
| Crash after staging or after main moves | Read back the actual SHA and first-attempt checks before any next action. No duplicate promotion. |
| Receipt written, review pending, restart across release rotation | One durable inbox entry, no implicit approval, eligible independent work continues. |
