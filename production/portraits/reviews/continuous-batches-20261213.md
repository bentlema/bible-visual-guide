# Independent review: portrait batches continue while likeness decisions wait

Reviewer: active-session agent `/root/independent_review`, separate from implementing agent `/root/review_decoupling` and foreground Coordinator. December 13, 2026, Boise. This records an implementation/integrity review and fixture tests, not a new unattended worker run, production image call or owner likeness approval.

Source production checkpoint: `6fda0b4968da91c476adbd9f2058cffc217bee75`. Owner authority: [issue #21 direction](https://github.com/bentlema/bible-visual-guide/issues/21#issuecomment-7688875119).

**Disposition: no remaining blocking findings; ready for normal publication and CI.**

The reviewer independently ran 12 driver tests and 3 comparison-key tests. A backlog of 12 pending-review portraits plus a revision request allows independent first candidates. Exact ordered IDs, finite count, session, claimant secret and implementation pins bind a fresh batch. Existing canonical/versioned assignments, spent/uncertain attempts and previously saved identities cannot become new first attempts. A used admission cannot be reused. An uncertain second call preserves the first saved original and second charge, leaves the unused suffix unassigned, and allows another independently admitted identity. Saved originals remain pending for Mark; no automatic approval is introduced.

The reviewer found an existing-original-without-ledger gap. The implementation was corrected before publication: selector and runner both exclude an existing `originals/<person>.*` before charging. A regression verifies zero image calls, zero charge publications and an unchanged ledger. The reviewer reran the focused suite after this fix. `git diff --check` passed.

The current manifest/profile/prompt fingerprints were checked independently. Levi, Judah, Dan, Naphtali, Gad, Asher, Issachar, Zebulun, Dinah and Joseph were unassigned and had no original. The manifest had 334 remaining first candidates at the source checkpoint. Reuben v1 and Simeon v2's new owner-decision record matched their exact originals, receipts, profiles and prompts; the human decision was transcribed, not inferred.

| Reviewed implementation | SHA-256 |
| --- | --- |
| scripts/jacob_trial.py | cb38c9ca4aa729e01cc2c12ec347a43a63b83ea2905efce96fe30319e93fe946 |
| scripts/portrait_batch.py | 12d978cd487bb7ee6c232fc669d6a7a488fad3adef2059f9e33b40e19d605f00 |
| scripts/portrait_key.py | cf99ff3820b05efb5d25dc816fb922107d814a7014c0c455f0268c31a2375ae6 |

The shared portrait adapter, immutable manifest and manifest-review pins are unchanged. Existing original/receipt publication, provider restriction checks and finite narrative hold remain. PR #26 concurrency qualification and pending likeness decisions are not prerequisites for this serial path. A fresh execution admission is still required before a new batch, under standing owner authorization.
