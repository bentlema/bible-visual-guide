# Historical S3 restore verified on December 21, 2026

Mark ran the owner-local historical restore from [13c5185d](https://github.com/bentlema/bible-visual-guide/commit/13c5185dc4f6cb1d921e93fca7149cc0276b6d8a) with the receipts at [4b458714](https://github.com/bentlema/bible-visual-guide/commit/4b458714bdddceaa1847b5c3b45dcd0b5a696b40). The restore exported supporting text from 082f19aa, checked the immutable Scripture file in its original encoding and retrieved the artwork by exact S3 version. Each download passed version, byte count, SHA-256, content type and AES256 checks before use. The owner supplied these results and confirmed that the private gallery opened in a browser.

| Check | Result |
| --- | --- |
| Distinct versions restored | 1,236 of 1,236 |
| Artwork paths including aliases | 1,247 of 1,247 |
| Collection validator | Passed |
| Accepted assets | 195 files, 112,557,373 bytes |
| Recovered candidates | 5 files, 9,181,944 bytes |
| KJV PCE SHA-256 | `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5` |
| Genesis coverage | 261 primary scenes, 50 chapters, 1,533 verses each covered once |
| Static gallery checks | 207 local resource files, 208 local hyperlink files, 0 same-page anchors, 0 remote resource requests |

Opening the gallery was a separate owner observation. The validator checked offline references and byte identity. Candidate review states remain unchanged. This exercise establishes recoverability of archived artwork. New-object publication, worker access, branch enforcement and current-tree removal are separate milestones.
