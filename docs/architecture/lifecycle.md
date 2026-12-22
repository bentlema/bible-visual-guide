# From Scripture to an approved likeness

[Engineering guide](README.md) · [Series commands](../S3-SERIES.md) · [Recovery](operations.md)

## Editorial inputs

Read [source provenance](../SOURCE-INVENTORY.md) before editing. Preserve `source/data/TEXT-PCE.txt` byte for byte in Windows-1252. Its SHA-256 is `ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5`. Decode for reading without rewriting line endings or encoding.

Trace each person to the passage and a stable [registry identity](../../art-direction/character-registry/numbers-v1.json). Resolve aliases across books, record uncertain matches and keep namesakes distinct. For example, distinguish Shechem son of Gilead from a place name. Check age stage, kinship and prior depictions. Separate textual facts from inferred face, clothing and apparent age. Follow the [art direction](../ART-DIRECTION-DECISION.md) and [editable profile workflow](../../art-direction/README.md) for transparent watercolor, engraved-pen detail and distinctive likenesses.

## Release contract

A scope is one ordered sheet of eight, such as [Asriel–Tahan](../../production/portraits/20261222-numbers-asriel-tahan). Use `YYYYMMDD-book-slug` with an alphanumeric book token. Check passage order, duplicate identities, aliases, prior attempts, holds and owner decisions before selecting eight. Never pad a partial group. Review prompts, distinguishing features and labels before freezing them.

| Path relative to guide root | Meaning |
| --- | --- |
| `docs/portrait-authorizations/<scope>.json` and `<scope>-inputs.json` in the same directory | Authorized people, call bounds and source pins |
| `production/portraits/<scope>/{review,storage-plan,batch-release}.json` | Review, destinations and release digests |
| `production/portraits/active-s3.json` | Ordered packets and release hashes. Must match private `releases/batch-reader.json` byte for byte |
| `production/portraits/<scope>/charges/<person>.json` | Durable attempt and dispatch prompt before a call |
| `publication/production-verification-requests/<uuid>.json` | Public binding of request, issuer and returned S3 version |
| `production/portraits/<scope>/receipts/<person>.json` | Verified original for one member |
| `production/portraits/keys/<scope>/{asset-plan,receipt}.json` | Ten planned outputs and their final ordered evidence |

In a clean preparation checkout follow [further releases](../S3-SERIES.md#further-releases). Run `python3 -B scripts/series_release.py REVIEWER SCOPE [SCOPE ...]` with the actual reviewer after review. Inspect the generated files and manifest on stdout. Verify code and input hashes against both repositories. Preserve past packets. Stage matching manifests separately from requests. During the gap between updates, admission stops. Resume only when both current heads pass and the manifests agree. Generating JSON cannot establish that review occurred.

## State transitions

```mermaid
flowchart TD
    A["Reviewed release"] --> B["Admit next pair"]
    B --> C["Publish two charges together"]
    C --> D["One native PNG per identity"]
    D --> E["Issue, upload and verify each in order"]
    E --> F{"Eight verified originals?"}
    F -->|No, both saves confirmed| B
    F -->|Yes| G["Read pinned versions privately"]
    G --> H["Reconstruct pixels and publish plan"]
    H --> I["Verify eight keys, comparison and preview"]
    I --> J["Packet receipt and private review"]
    J --> K["Record individual decisions"]
```

[Producer](../../scripts/series_producer.py) checks the [release policy](../../scripts/series_policy.py), [protocol](../../scripts/series_protocol.py) and [history](../../scripts/packet_history.py). The charge reserves an attempt even if output is missing. Render the exact prompt. Preserve each original privately without transcoding. Publish each through the [same transaction](../PRODUCTION-PUBLICATION-PROTOCOL.md), then check actual workflow evidence and both receipts on main before advancing.

[Sheet builder](../../scripts/series_sheet.py) consumes the verified originals in roster order. Independently [verify pixels and labels](../../scripts/verify_s3_sheet.py) before committing the isolated plan. Publish ten derived assets in plan order, each with its own ticket and independent verification. Finalize the packet only after all ten pass. Derived work uses zero native calls.

## Distinguish the identifiers

- Git commit SHA locates a snapshot. The file SHA-256 binds exact bytes. Reformatting pinned JSON can break a release.
- Creative version `v001` identifies the first rendition. The opaque S3 VersionId selects an exact stored object. Preserve punctuation and case. Never substitute the latest version.
- A request UUID identifies one transaction. An Actions run ID and attempt identify the evidence. Neither substitutes for the other.
- Original key pattern is `people/individuals/<person>/<stage>/v001/original.png`. Under `people/comparison-keys/<book>/<scope>/` use `<person>-key/v001/original.png`, `comparison/v001/original.jpg` and `preview/v001/original.png`. Derive targets through the contract.

## Acceptance and downstream use

Open the [private packet gallery](../PRIVATE-PACKET-GALLERY.md). Confirm eight labels, distinct faces, plausible age, reference consistency and correspondence with the passage. Record explicit decisions against the exact versions. Preserve original receipts including their initial pending fields. See the closed [Sheth decision](../../production/portraits/keys/20261221-numbers-sheth-helek/owner-decisions.json) and [seven subsequent approvals](../../production/portraits/keys/20261221-numbers-sheth-helek/owner-decisions-zimri-helek.json).

A correction requires separate authority and retained provenance. Pending decisions can coexist with unrelated eligible portraits. Dependent scenes wait for approved profiles and resolved prompt pins. The finite 100-scene release also needs its own review, checks and explicit release. Scene acceptance is a separate decision.
