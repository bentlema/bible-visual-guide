# Current handoff — Visual Bible Guide

## December 19, 2026 · Numbers packet recovery

Occurrence `4efe0e10-d3b0-832a-b4fe-3949bc46ffd2` matched preceding completed occurrence `6d710ddd-9428-8333-af29-47c5796b3789` to its result, [published handoff](https://github.com/bentlema/bible-visual-guide/commit/a7d6827f4b22b372b8745364bde24798884fe283) and [successful push validation](https://github.com/bentlema/bible-visual-guide/actions/runs/50562215489). Two read-only workers checked roster eligibility and recovery sources. The Coordinator rehashed all six saved originals against their receipts, matched their charges and verified the eight Gamaliel–Ocran decision records against the original files and review materials. Zero painters, dispatches, saves, retries or new interruptions this run. Provider outcomes for the two spent assignments and numerical capacity remain unknown.

- [Six verified originals and receipts](https://github.com/bentlema/bible-visual-guide/tree/f541f11a29c5a2e8d8fba1be3520f63545a0cf74/production/portraits/20261217-numbers-eliasaph-abihail) cover Eliasaph son of Deuel, Deuel, Ahira, Enan, Eliasaph son of Lael and Lael. Each receipt matched its charge and the exact original bytes. Those six await completion of the eight-person review.
- The [two remaining charges](https://github.com/bentlema/bible-visual-guide/commit/b5a842e962f56df8db7b731b5d2055f90a986f8b) belong to Zuriel and Abihail. Their [worker bindings](https://github.com/bentlema/bible-visual-guide/blob/b5a842e962f56df8db7b731b5d2055f90a986f8b/production/portraits/20261217-numbers-eliasaph-abihail/resume-review.json) expired December 17. Neither exact dispatch ID occurs among the advertised Git refs. All 312 advertised branches were checked. The packet tree, available worker history, workspace and saved-file search yielded no attributable original or receipt for either. The nine local native image outputs found predate both charges. Eight charges are spent, six calls have verified returns, and the other two provider outcomes remain unknown.
- [Gamaliel–Ocran owner decisions](https://github.com/bentlema/bible-visual-guide/blob/ff4596228e06fc60a029c03721bb037e64fd6e2e/production/portraits/keys/20261217-numbers-gamaliel-ocran/owner-decisions.json) and [successful CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50167391889) supersede the older review request. All eight were recorded once. The owner records cover **410 distinct approved people**. The preceding run verified all 410 original hashes and 379 accompanying receipt hashes on the pinned tree, including the distinct Isaac recovery and Bilhah acceptance records. Matred v1 remains held and v2 approved.
- At **6:59 p.m. Boise, December 19**, `python3 scripts/portrait_throughput.py` on a full checkout of `a7d6827` reported zero originals in one hour, six hours, since local midnight and in 24 hours. Zero distinct people in 24 hours is 100 below the first daily target and 300 below the second.
- The hourly Coordinator remains active. Written intake covers all 97 chapters of Leviticus, Numbers and Deuteronomy and includes 128 new profiles and 21 identity claims. The next independent roster begins with the unnamed Passover petitioner and Hobab. The [Numbers admission validator](https://github.com/bentlema/bible-visual-guide/blob/f541f11a29c5a2e8d8fba1be3520f63545a0cf74/scripts/numbers_packet.py) requires all eight receipts from this packet before accepting a successor. Preserve the packet, its six originals and its two spent assignments. Do not substitute, retry, or seek partial approval. A/B remain held, C and Watchdog paused, and narrative release held.

### Recover either original independently

- **Zuriel v1**, Numbers 3:35. [Exact prompt and dispatch](https://github.com/bentlema/bible-visual-guide/blob/b5a842e962f56df8db7b731b5d2055f90a986f8b/production/portraits/20261217-numbers-eliasaph-abihail/charges/zuriel-son-of-abihail.json). Original basename `zuriel-son-of-abihail`, prompt SHA-256 `8aabd66257b12305b736c9000e3eba8b3f53363246075a72326b14d25d481daa`.
- **Abihail v1**, Numbers 3:35. [Exact prompt and dispatch](https://github.com/bentlema/bible-visual-guide/blob/b5a842e962f56df8db7b731b5d2055f90a986f8b/production/portraits/20261217-numbers-eliasaph-abihail/charges/abihail-father-of-zuriel.json). Original basename `abihail-father-of-zuriel`, prompt SHA-256 `9d2d97f11c20087f59caa13c4eb60a41a61d1685bbefa7112a2db62387605188`.

Retrieve the untouched file from the original worker output, preserving its native PNG, JPEG or WebP bytes and the evidence tying it to that worker and dispatch. Transfer the original as a file. A preview or a newly generated likeness cannot settle the existing charge. Run from a clean full checkout of current main. Set `PORTRAIT_ID` to one of the two basenames above and `ORIGINAL_FILE` to that worker’s recovered file. The adapter detects the extension and writes the canonical filename. Repeat independently if both originals return.

```bash
git switch main
git pull --ff-only origin main
scope=20261217-numbers-eliasaph-abihail
charge=b5a842e962f56df8db7b731b5d2055f90a986f8b
: "${PORTRAIT_ID:?set the recovered identity}" "${ORIGINAL_FILE:?set the path to the exact returned image}"
git show "$charge:production/portraits/20261217-numbers-eliasaph-abihail/charges/$PORTRAIT_ID.json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["prompt"])'
python3 scripts/numbers_packet.py --scope "$scope" save "$PORTRAIT_ID" "$ORIGINAL_FILE" "$charge"
python3 scripts/numbers_packet.py --scope "$scope" status
git add -- "production/portraits/20261217-numbers-eliasaph-abihail/originals/$PORTRAIT_ID".* "production/portraits/20261217-numbers-eliasaph-abihail/receipts/$PORTRAIT_ID.json"
git commit -m "Preserve recovered Numbers original for $PORTRAIT_ID"
git push origin HEAD:main
```

Verify the exact pushed commit and its successful push CI. Once all eight receipts match their originals, publish the full-resolution individual keys and single eight-person comparison from that save. Recheck eligibility on live main before admitting the next eight.

## December 17, 2026 · Six of eight Numbers portraits saved

Three foreground painters dispatched six initial calls. All six returned originals were checkpointed privately, matched to Git recovery blobs, decoded and saved with matching charges and receipts. Zero interruptions, retries or isolated failures. Numerical provider capacity is unknown.

| Published charge | Verified portraits |
| --- | --- |
| [First three](https://github.com/bentlema/bible-visual-guide/commit/84a59a559b0949e40f1f5cc7f5c586b058439dfa) | [Eliasaph son of Deuel, Deuel father of Eliasaph, Ahira son of Enan](https://github.com/bentlema/bible-visual-guide/commit/b87b2e9fb9f4bd7f72fc8bd9b5fba3dfc33dd943) · [Save CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50157706130) |
| [Second three](https://github.com/bentlema/bible-visual-guide/commit/7047575abf5b694393d8d085a19ede04bcb8640b) | [Enan father of Ahira](../production/portraits/20261217-numbers-eliasaph-abihail/receipts/enan-father-of-ahira.json) · [Eliasaph son of Lael](../production/portraits/20261217-numbers-eliasaph-abihail/receipts/eliasaph-son-of-lael.json) · [Lael](../production/portraits/20261217-numbers-eliasaph-abihail/receipts/lael.json) |

The [admission](https://github.com/bentlema/bible-visual-guide/commit/b42376d57018551c08fbe9984b6f928ca02b8276) and both charges passed checks [50156104573](https://github.com/bentlema/bible-visual-guide/actions/runs/50156104573), [50156789800](https://github.com/bentlema/bible-visual-guide/actions/runs/50156789800) and [50158460027](https://github.com/bentlema/bible-visual-guide/actions/runs/50158460027). Independent visual review found six distinguishable portraits. Eliasaph son of Deuel has a broad jaw, short beard and rust headwrap. Eliasaph son of Lael has a narrow face, uncovered tight curls and a green mantle. Enan has silver curls and a moustache; Lael has longer grey waves and a lightly stubbled chin.

The preceding Gamaliel–Ocran packet is the only complete packet awaiting Mark. Six further v1 likenesses await completion of their eight-person sheet. Historical audit confirmed 402 distinct approvals, including Simeon v2 and Matred v2. Matred v1 remains held. Current occurrence 43d673c5-d434-8324-b755-911336e5d136 reconciled preceding completed occurrence/result 13f80997-ae14-832d-8b05-e34b4dc2acd2 to [its published packet](https://github.com/bentlema/bible-visual-guide/commit/69330049975c87256c8d66764d49d38e2bc7f6a9), all 24 charge/receipt/original files and [successful packet CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50147182805).

At 2026-12-17T21:15:37.289853+00:00, python3 scripts/portrait_throughput.py on the full tree with these saves verified 6 in one hour, 14 in six hours, 14 since Boise midnight and 14 across 14 people in 24 hours. The daily count was 86 below 100 and 286 below 300.

Resume this same finite packet with fresh bindings for **Zuriel son of Abihail and Abihail father of Zuriel**, both uncharged. Verify this save on main and its push check before dispatch. With full checks taking roughly three to four minutes each, the two remaining calls and final keys carry into the next invocation. Publish one comparison after all eight verify. The hourly Coordinator remains active.

## December 17, 2026 · 01:11 PM Boise · eight Numbers portraits ready for owner review

Gamaliel through Ocran are saved. All eight versions await Mark’s decision. Walter can deliver the [labeled preview](../production/portraits/keys/20261217-numbers-gamaliel-ocran/preview.png), [full comparison and individual keys](../production/portraits/keys/20261217-numbers-gamaliel-ocran/), and [receipt index](../production/portraits/keys/20261217-numbers-gamaliel-ocran/receipt.json) together. The index binds every charge, original, receipt and labeled key to [the complete save](https://github.com/bentlema/bible-visual-guide/commit/15ca722d22840cb98bb8afaa38bc733f67b3b691). Independent visual review found that Pagiel’s narrow moustache and clean cheeks distinguish him from Ocran’s arched nose, grey waves and short chin beard. All eight are ready for owner review.

Two directly addressed painters and one independent reviewer finished the partial packet. The [fresh bindings](https://github.com/bentlema/bible-visual-guide/commit/b230f2ecd8b01f5824b7a66aac4241734bf83300) and [two charges](https://github.com/bentlema/bible-visual-guide/commit/2c82f2c97fcdb0495cdcb19960bb2f2fb7647fcd) passed checks [50144340625](https://github.com/bentlema/bible-visual-guide/actions/runs/50144340625) and [50145932065](https://github.com/bentlema/bible-visual-guide/actions/runs/50145932065). Two dispatches, two verified saves, zero interruptions and zero isolated failures. Packet total: eight saved from eight dispatched. Historical audit confirmed 402 distinct approvals; Matred v1 stays held and v2 approved. Numerical provider capacity unknown.

Occurrence `13f80997-ae14-832d-8b05-e34b4dc2acd2` matched preceding completed occurrence and result `521a0e6b-7cfc-8320-936e-42ded2219bc8` to the six saved receipts, [save CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50136161163) and [handoff CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50136528977). On full main at 01:11 PM Boise, `python3 scripts/portrait_throughput.py` verified 5 in one hour, 8 in six hours, 8 since Boise midnight and 8 in 24 hours. The 24-hour total is 92 below 100 and 292 below 300.

The [next finite eight](../docs/portrait-authorizations/20261217-numbers-eliasaph-abihail.json) are pinned to the completed save. Begin with Eliasaph son of Deuel, Deuel father of Eliasaph and Ahira son of Enan. Review [inputs](../docs/portrait-authorizations/20261217-numbers-eliasaph-abihail-inputs.json) and fresh worker bindings before charge. All eight are uncharged. Continue independently of the preceding review. Hourly Coordinator active.

## December 17, 2026 · 12:16 PM Boise · Numbers packet, six of eight saved

Mark authorized successive Numbers packets of eight at 11:47 a.m. Boise. The [finite authorization](../docs/portrait-authorizations/20261217-numbers-gamaliel-ocran.json) and [reviewed roster](../production/portraits/20261217-numbers-gamaliel-ocran/review.json) bind this packet to Gamaliel through Ocran. Six exact v1 originals await the complete eight-person review. Previously approved coverage is 402 distinct people. Matred v1 remains held and v2 approved.

| Published charge | Verified original and receipt evidence |
| --- | --- |
| [Gamaliel, Pedahzur, Abidan](https://github.com/bentlema/bible-visual-guide/commit/9dd793f3ca414ff193c4a1ad83284458a197014c) | [Three-original save](https://github.com/bentlema/bible-visual-guide/commit/38c0476b67397b406a9b89d33dfced7d24195d7c) · [Passing check](https://github.com/bentlema/bible-visual-guide/actions/runs/50134473084) |
| [Gideoni, Ahiezer, Ammishaddai](https://github.com/bentlema/bible-visual-guide/commit/427a235f85bc7d987f65d1e3b22facb4759a8267) | [Gideoni](../production/portraits/20261217-numbers-gamaliel-ocran/receipts/gideoni-father-of-abidan.json) · [Ahiezer](../production/portraits/20261217-numbers-gamaliel-ocran/receipts/ahiezer-son-of-ammishaddai.json) · [Ammishaddai](../production/portraits/20261217-numbers-gamaliel-ocran/receipts/ammishaddai-father-of-ahiezer.json) |

Three directly addressed painters and one independent reviewer. Six native dispatches, six private checkpoints and six matching Git recovery blobs. Zero interruptions or isolated failures. Numerical provider capacity unknown. Each full push check took about four minutes. Carry the remaining two uncharged identities, **Pagiel son of Ocran and Ocran father of Pagiel**, into the next invocation to preserve time for exact saves and review keys.

The independent reviewer inspected all six [published originals](https://github.com/bentlema/bible-visual-guide/tree/f67be21e4bedb3344bf506c4cdf9fbe4ac363373/production/portraits/20261217-numbers-gamaliel-ocran/originals) and matched their receipts. Gamaliel and Ahiezer are the closest pair. Gamaliel’s exposed cleft chin and Ahiezer’s rounded, bearded jaw distinguish them. Gamaliel and Pedahzur have similar poses. All six can proceed to the eight-person owner review.

Resume the same finite packet. Verify live receipts and successful save CI, bind two fresh worker sessions to these remaining slots and review the new bindings. Run `python3 scripts/numbers_packet.py --scope 20261217-numbers-gamaliel-ocran status` before charging. After all eight verify, build the full-size keys and one comparison with `scripts/new_book_portrait_keys.py --scope 20261217-numbers-gamaliel-ocran --batch 20261217-numbers-gamaliel-ocran --source <save-SHA>` followed by the eight IDs in authorization order. Deliver that single pinned review. Then select the next eight live eligible Numbers IDs.

Occurrence `521a0e6b-7cfc-8320-936e-42ded2219bc8` reconciled completed occurrence and result `485420de-99c8-8329-872f-29139090850f` to its [handoff](https://github.com/bentlema/bible-visual-guide/commit/8127408e9853316643b89f4bbd2b2c2895690233) and [passing CI](https://github.com/bentlema/bible-visual-guide/actions/runs/50120264916). At 12:16 PM Boise, `python3 scripts/portrait_throughput.py` verified 6 in one hour, 6 in six hours, 6 since Boise midnight and 6 in 24 hours. This is 94 below 100/day and 294 below 300/day. Hourly Coordinator active.

## December 17, 2026 · 10:57 a.m. Boise

All 402 authorized people have approved likenesses. Pending owner reviews: zero. The live Genesis/Exodus selector returned an empty list on [intake main](https://github.com/bentlema/bible-visual-guide/commit/51b9dc9b96355d4979d12d8c052f98ffce1f8e93). All 15 Leviticus and Numbers originals matched their charges and receipts. All three packets’ individual keys, previews and comparisons passed SHA-256 verification. An independent reviewer matched the 15 distinct v1 approvals to the authorized roster and pinned packets, including the [Zuar–Ammihud decision](../production/portraits/keys/20261216-numbers-zuar-ammihud/owner-decisions.json). Matred v1 remains held and v2 approved. Written inventory covers 97 chapters and 128 new profiles. The registry test and validation of 21 identity claims passed. Further painting requires a new finite allocation.

Occurrence `485420de-99c8-8329-872f-29139090850f` matched preceding completed result `c1ab536c-6e70-8332-bf79-a94efd9b1722` to its published handoff and [passing GitHub check](https://github.com/bentlema/bible-visual-guide/actions/runs/50107912262). One roster reviewer, zero painters, zero dispatches, zero saves, zero interruptions and zero new recovery cases. At 10:57 a.m. Boise, `python3 scripts/portrait_throughput.py` on full intake main counted zero originals in the last hour, six hours, since Boise midnight and in 24 hours. The daily count was 100 below 100/day and 300 below 300/day. Numerical provider capacity is unknown. The hourly Coordinator is active.

## December 16, 2026 · 9:58 AM Boise · Zuar through Ammihud approved

Mark approved the five displayed v1 likenesses at 9:28:16 a.m. Boise. The [owner decision](../production/portraits/keys/20261216-numbers-zuar-ammihud/owner-decisions.json) binds Zuar, Eliab, Helon, Elishama and Ammihud to the reviewed preview, full comparison, individual keys, charges, originals, receipts and versioned profiles. Their bytes matched [the reviewed commit](https://github.com/bentlema/bible-visual-guide/commit/9ab4d15d57c21ff156a25cbe6843f963cc261d28) at [intake main](https://github.com/bentlema/bible-visual-guide/commit/4b91e43c693b7d4a9558a489960c17e292a8dc6d).

All 15 authorized Leviticus and Numbers originals are saved and approved. Distinct approved coverage is 402 people (387 Genesis/Exodus, five Leviticus, ten Numbers). Pending reviews in this allocation: zero. Matred v1 remains held separately from her approved v2. All 97 chapters have written inventory, with 128 new profiles and 21 identity claims. The next painting requires another finite owner authorization. The hourly Coordinator remains active.

Occurrence `83e1d565-dbc0-832c-8c91-eab5b7681e26` matched completed occurrence `246541b4-dbbc-8321-82ae-22f6b71a3fea` and its result to the intake handoff and saved receipts. One independent roster reviewer. Zero painters, dispatches, new saves, interruptions or new recovery cases. Numerical provider capacity is unknown.

At 9:58 AM Boise, `python3 scripts/portrait_throughput.py` verified 0 originals in one hour, 0 in six hours, 10 since local midnight and 83 across 83 people in 24 hours (17 below 100, 217 below 300).

## December 16, 2026 · 8:58 a.m. Boise reconciliation

At [intake main](https://github.com/bentlema/bible-visual-guide/commit/b97e79a6e55dfb8c812cd129e68595d3e3d641fd), all 15 authorized new-book originals matched their charges and receipts. One independent reviewer confirmed the roster order and the ten recorded v1 approvals. Approved coverage is 397 people. [Zuar, Eliab, Helon, Elishama and Ammihud](../production/portraits/keys/20261216-numbers-zuar-ammihud/README.md) await a likeness decision. New painting requires another finite authorization. The written inventory covers all 97 chapters, with 128 new profiles and 21 identity claims. All nine transaction, registry and identity-claim tests passed.

Occurrence `246541b4-dbbc-8321-82ae-22f6b71a3fea` matched the preceding completed result `2d052baa-4944-832a-a219-9a524f5220b4` to the intake commit and its [passing push check](https://github.com/bentlema/bible-visual-guide/actions/runs/49826324024). One reviewer, zero painters, zero dispatches, zero new saves, zero interruptions and zero new recovery cases. Numerical provider capacity remains unknown. The hourly Coordinator is active.

At 8:58 a.m. Boise, `python3 scripts/portrait_throughput.py` verified 0 originals in one hour, 0 in six hours, 10 since Boise midnight and 92 across 92 people in 24 hours. The daily count is 8 below 100 and 208 below 300.

## December 16, 2026 · Ten owner approvals recorded

Mark approved the five [Leviticus v1 likenesses](../production/portraits/keys/20261215-leviticus-first-five/owner-decisions.json) and the five [Elizur–Nethaneel v1 likenesses](../production/portraits/keys/20261216-numbers-elizur-nethaneel/owner-decisions.json) in separate replies at 1:07 a.m. Boise. Each decision pins the displayed comparison, individual key, charge, exact original, receipt and profile. Intake main was [9ab4d15](https://github.com/bentlema/bible-visual-guide/commit/9ab4d15d57c21ff156a25cbe6843f963cc261d28). Both receipt-index blobs matched Mark’s pins.

**Five pending.** [Zuar, Eliab, Helon, Elishama and Ammihud](../production/portraits/keys/20261216-numbers-zuar-ammihud/README.md) remain available for review. All 15 authorized first portraits have distinct charges and saved originals. Ten are approved. Genesis/Exodus has 387 approved identities, bringing the total to 397. The Matred v1 hold remains separate from her approved v2. The 97-chapter inventory, 128 written profiles and 21 identity claims are complete. The next production step requires a new finite portrait authorization. The hourly Coordinator remains active for owner decisions and future admissions.

Occurrence `ffd3bad3-00ec-8322-ba22-7d71857e5e59` matched the preceding result `476ffd43-8ebc-832b-9ea1-24457da9eb8c` to its [three-original save](https://github.com/bentlema/bible-visual-guide/commit/8a5ecfb8ea22346870abfadf27c8eaff4e965716) and [two-original save](https://github.com/bentlema/bible-visual-guide/commit/d3ce29a288c427f22e413b0ee578643e06d7bd3b). Previous width three, five dispatched and five saved. This reconciliation used one independent reviewer, zero painters, zero dispatches and zero new originals. No interruptions or new recovery cases. Numerical provider capacity unknown.

At 1:58 AM Boise, `python3 scripts/portrait_throughput.py` on the full intake tree verified 5 originals in one hour, 15 in six hours, 10 since Boise midnight and 155 originals across 155 people in 24 hours (55 above 100/day, 145 below 300/day).

## December 16, 2026 · Final five authorized Numbers portraits ready for review

The [Zuar–Ammihud review packet](../production/portraits/keys/20261216-numbers-zuar-ammihud/README.md) contains Zuar, Eliab, Helon, Elishama and Ammihud, with exact original links, full-resolution labeled keys and comparisons. All five key crops matched the decoded originals pixel for pixel. The independent reviewer flagged Zuar and Helon as the closest pair. Both have gray curls, a similar pose and striped mantles. Zuar has a heavier brow and a longer, fuller beard. The reviewer flagged no anatomy or composition correction.

Three directly addressed painters used [fresh reviewed assignments](https://github.com/bentlema/bible-visual-guide/commit/bceaa1cfa047c04d1b4cddac33145cff36e1acf7). Five native dispatches produced five verified originals in rounds of three and two. Every returned original had a private checkpoint and matching Git recovery blob. Zero interruptions, ambiguous calls or retries. Numerical provider capacity unknown.

| Round | Charge and passing push check | Exact originals and receipts |
| --- | --- | --- |
| Zuar, Eliab, Helon | [Charge](https://github.com/bentlema/bible-visual-guide/commit/461773ba1a96ff466f4270a29b705a9e86450d09) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49749020017) | [Save](https://github.com/bentlema/bible-visual-guide/commit/8a5ecfb8ea22346870abfadf27c8eaff4e965716) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49749807423) |
| Elishama, Ammihud | [Charge](https://github.com/bentlema/bible-visual-guide/commit/d717d45c1ee137e8856a0fb258fb482d4463490d) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49750356255) | [Save](https://github.com/bentlema/bible-visual-guide/commit/d3ce29a288c427f22e413b0ee578643e06d7bd3b) · [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49751022132) |

At 1:13 a.m. Boise, `python3 scripts/portrait_throughput.py` on the full two-original save checkpoint verified 5 originals in one hour, 16 in six hours, 10 since Boise midnight and 155 originals across 155 people in 24 hours. That is 55 above the 100/day target and 145 below 300/day.

Occurrence `476ffd43-8ebc-832b-9ea1-24457da9eb8c` reconciled the preceding completed result `94825477-636c-8320-a551-1d8346ae7e05` to its five Numbers receipts. All 15 authorized initial portraits are now saved and pending owner likeness review across three packets. Both this admission and the allocation are spent. The 97-chapter inventory, 128 new profiles and 21 identity claims are complete; Genesis/Exodus remains 387/387 approved. No new isolated failure. Matred v1 remains held. The hourly Coordinator continues reconciling owner decisions and checking for newly authorized work. Historical workers and narrative release remain held.

## December 16, 2026 · Initial bulk S3 migration completed

Mark reported the final Mac migration result: `PASS: 1056 versioned objects verified byte-for-byte for 1067 paths`. This exactly matches the initial pinned source snapshot at `351d64478f35c287cb4ab43b6a97183c6f032aef` and complete catalog of 1,067 source paths, 1,056 unique objects, and 11 duplicate-path aliases. The pinned catalog lists 2,468,958,822 unique bytes. The bulk tool verifies exact bytes on a version-specific S3 download for every distinct object. Evidence is the owner-reported completion line, not an independent receipt/bucket audit.

Next: preserve the migration report's private inventory.json and verified.jsonl, then reconcile source/catalog commits, paths, hashes, keys, sizes and S3 version IDs. Read-only bucket placement review and later-asset reconciliation remain pending. Actual scheduled worker access, native output transfer, production permission scope, off-Git enforcement, gallery and recovery checks are not implied by bulk completion. Existing Git originals/history remain untouched, and approved interim portrait production can continue until the verified S3 cutover. No further AWS or scheduler changes in this checkpoint.

## December 16, 2026 · Hard requirement: no new asset binaries in Git after S3 cutover

Mark confirmed that artwork and rendered asset files must not be committed to Git after the verified S3 cutover, even temporarily as an upload staging mechanism. This includes full-resolution originals, preview/thumbnail files, composite and comparison sheets, and rendered book/chapter artwork, maps, charts and other media; no LFS workaround or temporary Git asset branch. Git remains the control plane for textual profiles, prompts, source code, specifications, catalog keys, manifests, checksums, approval ledgers and S3 versioned receipts. Use existing S3 layout and verified content-preserving transfer; no loss of exact generated bytes, approvals or provenance.

Mark explicitly chose the effective point: **at S3 cutover, after direct upload is verified**, so the already authorized Git-based production may continue temporarily with unchanged image allocation while the new storage route is proven. Do not publish further asset binaries to Git after cutover; enforce with CI/worker admission checks, not just prompts. If a post-cutover off-Git transfer fails, preserve exact original bytes and reconcile/retry transfer or hold the work; never regenerate to compensate or fall back to committing media. Preserve existing Git originals and history until migration, exact-byte restore, and offline gallery checks are complete; no history rewrite, deletion, new budget or worker privilege change authorized. GitHub Actions may trigger work or verify/publish metadata, and may transfer bytes obtained from a supported non-Git staging path, but committing new assets first is disqualified as a permanent architecture.

## December 16, 2026 · Scheduled cloud verification blocked by environment selection

Mark reports the interactive Codex Cloud chat could not create the requested one-time scheduled verification because no scheduling connector or interface was available. No scheduled task or S3 result exists from that attempt. Existing Coordinator/worker/Reviewer/Watchdog schedules report inherited environment selection with unavailable environment details. The scheduling connector in this chat does not expose a saved cloud environment selector, so creating a generic task here would not establish use of the intended cloud configuration or OIDC attachment. No schedules changed.

Mark inspected the desktop Schedule a task dialog, including advanced settings, and confirmed no saved cloud environment selector is present. Run on this computer can be disabled. Mark proposed stating the environment name in the prompt; try an isolated one-time fresh-chat probe with local execution disabled, expressly requesting bible-visual-guide and its bible-visual-guide-assets AWS connection. The prompt is not proof of attachment: require the dedicated role and actual verification result, otherwise stop without local or administrator fallback. No task creation or execution had yet been confirmed when this note was written. If the probe cannot select the environment, evaluate a distinct unattended transfer architecture. The duplicate conditional and unconditional write rejection tests can run in the working foreground cloud environment while scheduling is investigated. Keep portrait production in Git and the bulk migration independent; do not broaden permissions or assume the successful interactive fixture transfer proves scheduled worker access.

## December 16, 2026 · 12:12 a.m. Boise · Five Numbers portraits ready for review

The [Numbers 1 review packet](../production/portraits/keys/20261216-numbers-elizur-nethaneel/README.md) includes Elizur, Shedeur, Shelumiel, Zurishaddai and Nethaneel. Each labeled key retains the original portrait pixels. Three foreground painters dispatched and saved five originals in rounds of three and two. All five verified against their receipts. An independent reviewer inspected all five and flagged no correction. No interruption, ambiguous call, retry or new recovery. These five and the [five Leviticus portraits](../production/portraits/keys/20261215-leviticus-first-five/README.md) await Mark’s likeness review.

| Published charges | Exact originals and receipts | Push checks (charge / save) |
| --- | --- | --- |
| [Elizur–Shelumiel](https://github.com/bentlema/bible-visual-guide/commit/b5a27282c518f19ec409260aa205feef637ca9bc) | [Three originals](https://github.com/bentlema/bible-visual-guide/commit/d634dd68b16a387fdf04dbd4b806354440126626) | [Charge](https://github.com/bentlema/bible-visual-guide/actions/runs/49739860702) / [Save](https://github.com/bentlema/bible-visual-guide/actions/runs/49740504324) |
| [Zurishaddai and Nethaneel](https://github.com/bentlema/bible-visual-guide/commit/c6bd986cfc7a1a40f94f1a5a81788dab0bdbd4ff) | [Two originals](https://github.com/bentlema/bible-visual-guide/commit/73560e3779d82d40eb6013f6942f17aef38bdc19) | [Charge](https://github.com/bentlema/bible-visual-guide/actions/runs/49740937728) / [Save](https://github.com/bentlema/bible-visual-guide/actions/runs/49741509429) |

**Next authorized work.** Five of the 15 calls remain, in order: Zuar father of Nethaneel, Eliab son of Helon, Helon father of Eliab, Elishama son of Ammihud and Ammihud father of Elishama. All five were uncharged at the two-original checkpoint above. Begin the next occurrence with fresh direct worker holds and a fresh admission. The [rosters for this occurrence](https://github.com/bentlema/bible-visual-guide/commit/30d39e95a9dd43a4a5e66f913f4f4482703e1662) close here. The observed charge and save checks leave insufficient time for another full five and its keys within the 25-minute target. Continue Git production independently of S3 and owner review.

Occurrence `94825477-636c-8320-a551-1d8346ae7e05` followed completed occurrence `02d079c0-df38-8329-be64-42cd5c55228f`; its matching prior result and five Leviticus receipts agreed. The hourly schedule is active. At 12:12 a.m. Boise, `python3 scripts/portrait_throughput.py` on the full two-original checkpoint verified 7 originals in one hour, 20 in six hours, 5 since Boise midnight, and 159 originals covering 158 people in 24 hours (58 above 100 and 142 below 300). Provider numerical capacity is unknown. Genesis/Exodus remains 387/387 approved, including the 59 reverified exact originals and receipts. Matred v1 and the historical holds remain recorded.

## December 16, 2026 · Interactive Codex Cloud S3 round trip passed

Mark supplied the Codex Cloud verifier report. AWS CLI 2.44.1 used the attached named AWS profile and confirmed the dedicated VisualBibleAssetWorker role. It uploaded the pinned Isaac fixture and read the exact S3 version back byte-for-byte. Production HeadObject was denied as expected. The report says its only S3 write was the worker-test object. [Evidence and receipt details](S3-WORKER-PILOT.md#december-16-interactive-cloud-verification). This is owner-supplied interactive evidence, not a scheduled execution result or a native image-generation transfer result.

Next: confirm conditional overwrite protection on the isolated test prefix and repeat the fixture test in a fresh **actual scheduled execution** with the saved cloud identity attachment before any production permissions change. A standalone scheduled probe avoids disturbing the active portrait Coordinator. Do not replace existing schedules or assume they inherit the newly configured environment. No migration cutover, new image allocation, or production access was granted. Mark also confirmed the suspected migration output was likely portrait comparison sheets; the [post-migration layout audit](ASSET-LAYOUT-AUDIT.md) remains pending.

## December 16, 2026 · Asset layout audit requested

Mark noticed overview images during bulk upload and asked to audit every asset against the agreed 16-category layout. [Initial routing audit](ASSET-LAYOUT-AUDIT.md) compares all 1,067 source paths and digests with the pinned catalog: 836 distinct people objects, 212 books objects (66 covers, 129 chapter overviews, 17 passage assets) and eight reference objects. All 212 book assets have the expected book/verse routes; the 11 portrait overview keys are verified comparison sheets with Genesis member references, not book or chapter paintings. Actual bucket placement, final receipt reconciliation and visual review remain pending. Keep the active upload and portrait production independent; preserve all source and S3 versions. Do not change the pinned catalog or delete anything on the basis of this check.

## December 15, 2026 · Hosted worker IAM deployed and drift-free

Mark ran the reviewed Terraform plan from [PR #5](https://github.com/bentlema/terraform/pull/5), commit `20493ded0ea2e8ddc9b43273eb8e2bd961ab4a82`, in his separate Mac worktree. The plan added three resources: OpenAI IAM OIDC provider, `VisualBibleAssetWorker` role, and `VisualBibleWorkerTestObjects` policy. Apply reported 3 added, 0 changed, 0 destroyed; the subsequent verification plan reported no changes. The output role ARN is `arn:aws:iam::123082034440:role/VisualBibleAssetWorker` and trusted subject is `oai:v1:oic:oic_6b223195944c8198a29e88a93aef0772`, with exact audience `sts.amazonaws.com` and issuer `https://auth.openai.com`. The connection-only subject does not separately encode an environment ID; keep the connection attached only to the intended environment. No production permissions were granted. Source: owner-provided plan, apply and drift-check output.

Next: finish saving/approving the intended Codex Cloud environment and attachment; run the [hosted-worker verification](S3-WORKER-PILOT.md#current-hosted-worker-round-trip) in a fresh interactive cloud job using `python3 scripts/verify_asset_worker.py .` (or the attached worker profile). Preserve the receipt, not credentials. Interactive and actual scheduled job tests, overwrite protection verification, native output transfer and production authorization remain pending. Do not change image allocation, cut over storage or interrupt the bulk migration. Continue authorized portrait production in Git independently.

## December 15, 2026 23:25 Boise · Production and storage in parallel

Mark reports the bulk snapshot upload is running from his Mac and asks to defer migration receipt reconciliation while image production resumes. Keep the eventual verification logs and Git originals; reconciliation and cutover remain deferred, and do not block new portrait calls or the hosted-worker test. The five Leviticus portraits are saved and reviewable. Continue with the ten already authorized Numbers first renders, in disjoint reviewed batches, without waiting for Leviticus review or S3. Do not repeat saved or charged identities. No expanded image allocation in this decision.

The [hosted-worker transport procedure](S3-WORKER-PILOT.md#current-hosted-worker-round-trip) and script are prepared. The scheduled task still reports inherited environment details as unavailable. The actual connection issuer/audience/subject and environment attachment need confirmation in the OpenAI UI before AWS trust can be configured. No new AWS role or object created by this update. Keep active production on Git while testing a narrowly scoped worker identity independently.

## Asset migration checkpoint · December 15, 2026

Mark verified all 1,067 mapped paths in the pinned inventory (1,056 unique files, 2,468,958,822 bytes) and the live versioned Isaac round trip at `people/individuals/isaac/adult/v001/original.png`. Tested catalog: [27fdc79](https://github.com/bentlema/bible-visual-guide/commit/27fdc792c13f4058f2afbb2caefae6d910b533a6). [Terraform PR #4](https://github.com/bentlema/terraform/pull/4) contains the resumable bulk copy. The remaining snapshot copy, receipt reconciliation, scheduled worker access and gallery cutover are pending. The snapshot does not include the five newer Leviticus portraits. Continue publishing in Git and retain all originals.

## December 15, 2026 · 11:14 p.m. Boise · Five Leviticus portraits ready for review

The [five-person packet](../production/portraits/keys/20261215-leviticus-first-five/README.md) contains a labeled comparison, five full-resolution individual keys and an index of the exact originals and receipts. All five first versions await Mark’s likeness decision. The three foreground painters made five native calls in two rounds (three, then two). Five exact originals were saved. No image call was interrupted or retried, and no new identity needs recovery.

| Charge | Verified originals |
| --- | --- |
| [First three](https://github.com/bentlema/bible-visual-guide/commit/3afe333c0581a51a2fe9357882adaae82c2809ee) | [Shelomith daughter of Dibri, Dibri, and Shelomith’s son](https://github.com/bentlema/bible-visual-guide/commit/5c273db317bc26b6ab03f5a85e8b0b119cea5e01) |
| [Last two](https://github.com/bentlema/bible-visual-guide/commit/08b4c35ad71dc54b89bc6a00974577fce99b7eab) | [The son’s Egyptian father and the Israelite who strove with him](https://github.com/bentlema/bible-visual-guide/commit/c3fed85d9599e03423879629af18439098aed3da) |

The [reviewed admission](https://github.com/bentlema/bible-visual-guide/commit/8a773e750ba51a4cf9c808defca84c2da32af2bd) binds the exact 15 inputs and a disjoint five-person Leviticus roster. Charge push checks [49731237432](https://github.com/bentlema/bible-visual-guide/actions/runs/49731237432) and [49732298241](https://github.com/bentlema/bible-visual-guide/actions/runs/49732298241) passed before release. Storage documentation advanced twice during those checks. Each worker verified its unchanged charge before its one call. Original-save push checks are [49731842923](https://github.com/bentlema/bible-visual-guide/actions/runs/49731842923) and [49732981829](https://github.com/bentlema/bible-visual-guide/actions/runs/49732981829). Independent editorial inspection of all five found no correction to flag.

**Next authorized group.** Ten Numbers calls remain unused. Start a fresh five-person admission for Elizur son of Shedeur, Shedeur father of Elizur, Shelumiel son of Zurishaddai, Zurishaddai father of Shelumiel and Nethaneel son of Zuar. Use `python3 scripts/new_book_portraits.py status` on current main, fresh worker holds, and the [finite authorization](portrait-authorizations/20261215-leviticus-numbers-first-15.json). Generate each eligible ID once after publishing its charge and verifying its push check. The previous Leviticus roster is spent. Owner review of the five can proceed independently.

Coordinator occurrence `02d079c0-df38-8329-be64-42cd5c55228f` followed completed occurrence `ef0e5495-1efc-8332-88d0-9f0528c5caa9`, whose result matched the verified project state. The hourly schedule is active. On full main at the [five-original checkpoint](https://github.com/bentlema/bible-visual-guide/commit/c3fed85d9599e03423879629af18439098aed3da), `python3 scripts/portrait_throughput.py` verified 5 originals in one hour, 18 in six hours, 154 since Boise midnight and 154 in 24 hours at 11:14 p.m. Boise. The 153 distinct people in 24 hours were 53 above 100 and 147 below 300. Numerical provider capacity is unknown. Genesis/Exodus remains 387 of 387 approved. Matred v1 and the previous worker and narrative holds remain in force.

## December 15, 2026 23:10 Boise · Asset inventory

[Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/08b4c35ad71dc54b89bc6a00974577fce99b7eab). [Classification report](ASSET-LAYOUT.md) and [catalog](asset-layout.json) route every path in the 351d644 snapshot. 1,067 paths, 1,056 unique objects, 11 review-key aliases and six unidentified early studies retained separately. No uploads or new approvals. Next verify the pinned inventory and Isaac on the Mac before bulk copy. Continue publishing in Git. No scheduling, admissions or portrait budget changes in this update.

## December 15, 2026 23:02 Boise · Storage decision

[Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/3afe333c0581a51a2fe9357882adaae82c2809ee). Mark adopted the [16-category asset layout](ASSET-LAYOUT.md). The [catalog](asset-layout.json) pins 12 initial portrait routes. The [updated migration check](https://github.com/bentlema/terraform/commit/e6675b6203b99f6d88ef6d75176e1b7c88dbc3a9) uses people/individuals/isaac/adult/v001/original.png. Next verify the inventory, then a versioned single-object round trip. No live writes or changes to worker scheduling, portrait authorization or Git publication in this decision.

## December 15, 2026 · 10:46 p.m. Boise · Input preparation

[Source](https://github.com/bentlema/bible-visual-guide/commit/31a4a1f445766583eb655bb18c6e8588264ca1ae). The [candidate input packet](portrait-authorizations/20261215-leviticus-numbers-inputs.json) contains three groups of five unique prompts with exact registry blob references. Coordinator 000003 has the finite authorization in its saved instructions and remains enabled hourly. The immediate foreground pass prepared inputs only. The existing portrait_queue.py restricts its reviewed manifest to Genesis and Exodus and binds its review to the adapter. Prepare a separately reviewed new-book admission without invalidating the historical manifest or its review. No charge, rendering or publication of originals yet.

## December 15, 2026 · 10:45 p.m. Boise · Next portrait authorization

[Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/5ed270a78bb3e71bc6ae679d7679f29072111bbf). Mark explicitly authorized “Start with five Leviticus and ten Numbers portraits, one initial render each” in the Terraform discussion. [Exact 15 stable IDs](portrait-authorizations/20261215-leviticus-numbers-first-15.json) selected in registry order excluding returning people. This supersedes the previous no-allocation status only for those IDs. No substitutions, automatic retries, rerenders, narrative calls or implied likeness approvals. Preserve prior ledgers.

Coordinator 000003 is enabled. The last checked run ef0e5495-1efc-8332-88d0-9f0528c5caa9 completed. Next scheduled check 11:18 p.m. Boise. Prepare the finite new-book manifest and ledger support as needed, run the established independent review and charge/save process, and publish three batches of five with individual portraits and labeled comparison keys. Reconcile existing assignments before each charge. No calls made by this authorization. Continue via Git without waiting for S3.

[Terraform PR #4](https://github.com/bentlema/terraform/pull/4) prepares a private Oregon asset bucket. **December 15, 2026 22:54 Boise update** ([source](https://github.com/bentlema/bible-visual-guide/commit/bb9db789dd622559a772676a8ccea239bb64432c)). Mark confirmed deployed storage, two IAM policies, six S3 resources and zero drift. [Inventory and single-original verification](https://github.com/bentlema/terraform/commit/6d6f4edaac905c1ba735722f832cb5145880f2ca) prepared. Actual uploads, scheduled worker round trip and migration remain pending. Portrait scope and schedule unchanged. Keep Git originals, review history and source files intact. Prove a byte-identical round trip and scheduled worker access separately before switching storage. No AWS changes by image workers.

## December 15, 2026 · 9:56 p.m. Boise

**All 387 Genesis and Exodus people have an approved likeness.** Mark’s 7:37 p.m. decision covered the final 59 originals across nine packets. The [decision commit](https://github.com/bentlema/bible-visual-guide/commit/78cf6b0296eaaed30fbfe37348921a1655a2bad9) binds each version to its original, receipt, comparison index and owner evidence. All 59 matched the pinned packets and saved ledger slots at intake `c97603d34bda48869aaee1c258260f7cc47cb2a8`. The 59 are distinct from the 328 already approved. Zero Genesis/Exodus owner reviews remain open.

[Genesis recovery decisions](../production/portraits/keys/20261215-genesis-recovery/owner-decisions.json) approve Sabtah v1, Aram son of Shem v1, the Tubalcain replacement v1 and Matred v2. Preserve the [Matred v1 hold](../production/portraits/keys/20261215-hadad-son-of-bedad-matred/owner-hold.json), Simeon v1 history and earlier isolated charges, including the uncertain Tubalcain dispatch. The earlier [handoff and recovery links](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) preserve all incident records and image transaction evidence.

## Written character inventory

All 97 chapters and 3,106 verses of the three requested books have been inventoried against the pinned KJV PCE. Returning totals are counted per book.

| Registry | Chapters | Verses | Returning IDs | New written profiles |
| --- | ---: | ---: | ---: | ---: |
| [Leviticus](../art-direction/character-registry/leviticus-v1.json) | 27 | 859 | 12 | 5 |
| [Numbers](../art-direction/character-registry/numbers-v1.json) | 36 | 1,288 | 83 | 123 |
| [Deuteronomy](../art-direction/character-registry/deuteronomy-v1.json) | 34 | 959 | 29 | 0 |

The 128 written profiles are available for review and finite admission. Each book registry lists the returning stable IDs and their original profiles. Chapters distinguish actual unnamed people, hypothetical legal participants, collective references and genealogical occurrences. The [Numbers 1–15 checkpoint](https://github.com/bentlema/bible-visual-guide/commit/ef84d2a7417e378f24d6d1a6e89a66d07e383b0d) passed [CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49714516906). Subsequent intake completed Numbers 16–36 and Deuteronomy 1–34.

The [21 identity assessments](../art-direction/character-registry/identity-claims-v1.json) include ten unresolved comparisons between Numbers 26 and Genesis 46. Sarah in Numbers 26:46 links to Serah daughter of Asher. Oshea, Jehoshua and Hoshea point to Joshua with book-specific wording. The registry distinguishes the two Hurs and leaves Moses’ Ethiopian wife unnamed. The Deir ‘Alla assessment records strong evidence of a shared Balaam literary tradition. Josephus’s Tharbis episode leaves identification with the woman in Numbers 12:1 unresolved. The [registry guide](../art-direction/character-registry/README.md) and [cross-project link design](PASSAGE-IDENTITY-LINKS.md) document witness IDs, scope, passage cutoffs and explicit external-source selection.

**Next eligible work.** Reconcile incoming owner decisions and any newly authorized finite admissions on subsequent runs. The requested written inventory is complete. The Genesis/Exodus selector returned no eligible first candidates. At that checkpoint the 128 profiles had no allocation. See the newer 15-person decision above. Keep current Git storage while Mark handles S3.

## Terraform repository decision

December 15, 2026 · 8:30 p.m. Boise · [Source checkpoint](https://github.com/bentlema/bible-visual-guide/commit/5b033e75181dee3dc558f85af88e3deb353b5151). Mark will create a dedicated GitHub repository for Terraform. Start with local AWS access, then add GitHub Actions there. Hosted Terraform access remains an option. The [S3 worker pilot](S3-WORKER-PILOT.md) remains deferred. Continue publishing artwork in Git.

## Portrait operations

000003 remains active hourly. Occurrence `ef0e5495-1efc-8332-88d0-9f0528c5caa9` was in progress at intake. The preceding completed occurrence and its result both identified `88d93267-aaf8-8327-b716-9628dabb79b4`. Its [published inventory](https://github.com/bentlema/bible-visual-guide/commit/1044a85e4bdd960baa4da6d8edb788db72641385) matched live main and [passed push CI](https://github.com/bentlema/bible-visual-guide/actions/runs/49715063997).

On that checkout the first-candidate selector returned an empty list. All nine final packet indices matched their pinned revisions. All 59 decisions matched saved ledger slots and verified original and receipt bytes. The individual keys and sheets also matched. The identity validator passed all 21 claims, and all eight identity and inventory tests passed. No new-book image allocation was present. Worker width, dispatches, saves and interruptions were all zero. Numerical provider capacity remains unknown. A/B remain held, C and Watchdog paused, and narrative release held.

At 9:56 p.m. Boise, `python3 scripts/portrait_throughput.py` verified 0 originals in one hour, 25 in six hours, 149 since Boise midnight and 167 in 24 hours. The 166 distinct people in 24 hours were 66 above 100 and 134 below 300.

## Continuity and validation

All 21 assessments passed Draft 2020-12 and the identity validator. Seven identity tests and the book-inventory test passed locally, including cutoff visibility, explicit occurrence bindings, witness scope, and duplicate-pair rejection. Chapter totals and verse anchors match the pinned PCE. The preserved collection, offline gallery and scene queue validated. The [intake handoff](https://github.com/bentlema/bible-visual-guide/blob/9cdf99373e9df6cf881155286d8c74c16e12fc88/docs/CURRENT-HANDOFF.md) records the preceding completed run.

The [previous handoff](https://github.com/bentlema/bible-visual-guide/blob/c97603d34bda48869aaee1c258260f7cc47cb2a8/docs/CURRENT-HANDOFF.md) retains prior approval history, recovery instructions, worker trials, Eden and Bathsheba art direction and storage planning. Retain the immutable KJV PCE and use GitHub as the project record. Run `python3 scripts/identity_claims.py` and the registry tests when adding profiles or identity notes. Reconcile live main, actual results and current owner decisions at each handoff.
