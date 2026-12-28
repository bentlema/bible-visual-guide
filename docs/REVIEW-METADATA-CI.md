# Targeted review metadata validation

The existing guide validation job recognizes three exact subjects on first-attempt owner pushes to `main`. Replace `<scope>` with the active eight-person packet ID. Each commit adds one regular file below `production/portraits/keys/<scope>/`.

| Subject | Addition | Required evidence |
| --- | --- | --- |
| `S3 review - plan <scope>` | `asset-plan.json` | All eight originals saved in order, exact charge and receipt bytes, pinned roster and prompts, ten distinct planned outputs and no prior publication |
| `S3 review - receipt <scope>` | `receipt.json` | Immutable plan, all ten matching requests and independent version results, pending owner review |
| `S3 review - approve <scope>` | `owner-decisions.json` | Explicit direct owner approval of all eight, exact comparison, preview, receipt and roster, no hold or earlier decision |

Keep [the media guard](OFF-GIT-MEDIA-GUARD.md), owner staging check, single writer and [live evidence checks](RELEASE-PREFLIGHT.md). Use the normal full-history checkout with historical blobs filtered. CI verifies the authenticated event context, sole parent equal to the push base, complete diff and exact metadata proposal before replaying the release. A mixed commit, unexpected subject suffix, stale pin or missing result fails this route. Use ordinary full CI for partial decisions, rotated rosters, older formats, holds, corrections, implementation changes and pull requests. Preserve every earlier decision. Investigate any unexpected failure before continuing.

## Procedure

1. Publish plans and receipts through the pinned series procedures. The plan source must be the immediately preceding guide commit. The original request route uses eight separately verified saves. The derived route replays ten individual requests or, only with the matching release pins, three complete groups of four, four and two. Each member still has its own request, upload and version evidence.
2. Only after the owner has reviewed the matching sheet and explicitly approved every likeness, copy their exact quote, date and channel into the established decision record. Set `scope` to the packet ID and both `verified_against` and `evidence.review_commit` to the clean reviewed parent SHA. Identify Mark Bentley, list the eight people in roster order, include both sheet hashes and pin the final packet receipt path and digest. Use each unchanged charge's identity, profile and prompt fields and each original's complete versioned record and receipt path, digest and byte count.
3. The abbreviated route accepts an explicit approval of all eight or of the first through last displayed names. For different wording, preserve the exact reply and use normal review. Never rewrite a quote to qualify. The validator checks the recorded evidence and authenticated GitHub push. Only the owner can supply the decision. CI does not authenticate a private conversation, retrieve images or establish external workflow success.
4. Inspect the passing metadata step, guard and refreshed owner inbox. Leave the immutable packet receipt's pending flag in place. A plan, passing validator or pending sheet grants no likeness rights.

Exercise both transaction modes and failure cases offline with `python3 -B -m unittest discover -s tests -p test_validate_review_metadata.py`. No AWS credentials are required.
