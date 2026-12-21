# Private Numbers review

From a clean full checkout after a complete S3 packet has passed independent verification, use the owner's local admin profile. Substitute the published scope and reviewed commit.

```bash
git fetch origin main
python3 -B scripts/private_packet_gallery.py --profile admin --commit "$REVIEWED_SHA" --receipt "production/portraits/keys/$SCOPE/receipt.json"
```

Open the reported index locally. Select the preview to open the full comparison or a labeled image to inspect it. All ten image files reside in a new private folder outside Git. The gallery uses local relative links only. Keep the folder private and out of the checkout. Confirm the eight identities before recording decisions. A failed read stops the build. Reconcile the pinned receipt before another attempt.

This tool covers new Numbers S3 comparison packets. Historical Git gallery checks remain in place. It does not issue tickets or grant workers AWS access.
