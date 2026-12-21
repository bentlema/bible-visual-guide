# Open artwork from private S3

Use a trusted guide checkout with the AWS CLI, Python 3 and the owner's configured `admin` profile. Start at the repository root and run `git fetch origin main`. The recovery scripts read exact commits and versions. Use a full checkout with history for the archive, or ensure all pinned text objects are present in a filtered clone. A ZIP or shallow download lacks the required provenance.

## Historical artwork

If you have already restored the gallery, keep that directory. Open its `index.html` locally or follow an old review path from its root. The directory is separate from Git. Its index includes the preserved reading gallery. Other artwork, including portraits and keys, is available by path.

To recover just one item, supply its exact repository-relative path from the [historical catalog](asset-layout.json). For example, to open Isaac on a Mac, run this in the guide checkout.

```bash
(
  set -e
  result=$(python3 -B scripts/recover_artwork.py --profile admin production/portraits/originals/isaac.png)
  printf '%s\n' "$result"
  open "${result##*Private file: }"
)
```

To rebuild the whole historical gallery in a new private directory, allow at least 3.1 GB plus working space and run the following only when you need a new copy.

```bash
python3 -B scripts/restore_historical_gallery.py --profile admin --commit 4b458714bdddceaa1847b5c3b45dcd0b5a696b40
```

Wait for PASS and open the printed index. The restore uses 1,236 exact versions for 1,247 paths and preserves the immutable Scripture text. Original Markdown links in checksum-pinned reviews resolve inside this export. The following historical evidence is preserved byte-for-byte.

- [Tubalcain and Lamech incident](../production/portraits/incidents/tubalcain-lamech-review.md)
- [Genesis 7:1–5](../production/reviews/genesis-007-v001-v005.md)
- [Genesis 8:6–12](../production/reviews/genesis-008-v006-v012.md)

## New originals

Sheth was published directly to S3 after the archive snapshot. The [receipt](../production/portraits/20261221-numbers-sheth-helek/receipts/sheth-in-balaams-parable.json) records the upload. The [owner decision](../production/portraits/keys/20261221-numbers-sheth-helek/owner-decisions.json) supersedes the pending review state captured at upload.

```bash
python3 -B scripts/recover_s3_version.py --profile admin \
  --commit ee929b5f18beba45336af467b10e217dffb89adb \
  --receipt production/portraits/20261221-numbers-sheth-helek/receipts/sheth-in-balaams-parable.json \
  --key people/individuals/sheth-in-balaams-parable/adult/v001/original.png
```

Only open the private file after PASS. Verification covers the version ID, byte count, SHA-256, MIME type and AES256. Stop on a mismatch. Preserve the exact source and reconcile its receipt. Keep credentials, signed URLs, files and private logs out of Git. Recovery is read-only and grants no permission to produce new images.
