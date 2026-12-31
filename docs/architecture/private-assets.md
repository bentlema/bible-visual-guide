# Private artwork access

Implementation checkpoint for #76. The [private operator and MCP rehearsal](https://github.com/bentlema/terraform/blob/660a925d7b3ce3444d620612fa4ecfca762a0889/aws/family/README.md) now exercises the actual render ledger schema through an HTTP MCP tool with signed fixture tokens. Use visual-bible/review as the exact scope. The operator can export a local comparison and a private candidate allowlist. It verifies complete source sheets, so sibling reads must be reviewed before permitting service access. Only the three named portraits are returned. The earlier Guide reader remains a separate storage contract test. Live AWS access, Cognito, hosting and ChatGPT delivery remain pending.

[Roadmap #76](https://github.com/bentlema/bible-visual-guide/issues/76) extends the owner dashboard (#73). The first implementation is a Python reader only. No endpoint, identity provider, AWS change or connector is deployed here.

## Proposed request path

```mermaid
flowchart TD
    M[ChatGPT MCP app] --> A[API Gateway]
    D[Owner dashboard] --> A
    C[Cognito OAuth] -->|Validate access token| A
    A --> L[Read-only Lambda]
    L --> R[Ledger and verified receipts]
    L -->|GetObjectVersion| S[Private S3]
    L --> T[Redacted audit events]
```

Authenticate both clients. Verify signature, issuer, token use, audience or client binding, expiry and scopes. Bind the owner subject and project server-side on every call. Never accept caller-supplied scopes, receipts, bucket names, object keys or URLs. Resolve only authorized logical IDs against current inspection permissions. Fail closed on revocation, uncertainty or missing evidence. Keep inspection separate from permission to send references to a provider (#74, #75).

Keep S3 Block Public Access enabled. Limit the role to version reads under the allowed artwork prefixes and required ledger reads. No listing, mutation, signing service or provider credentials. Disable SDK retries for transfers. Limit requests and bytes per owner. Record request ID, logical ID, outcome and byte count without tokens, payloads, signed links or exception bodies. Disable shared caching. Prefer authenticated previews. Reauthorize each bounded original download separately. Test client and gateway size limits before selecting a transport. Do not return a three-original payload through API Gateway.

## First case and acceptance

Run `python3 -m unittest discover -s tests -p test_private_family.py` from the checkout root. The [reader](../../tools/image_gen/private_family.py) takes a server-owned S3 client, bucket, source-indexed verified receipts and verified scope set. It checks all three pins before reading. The initial private in-memory check assumes AES256 PNG originals up to 16 MiB each. Confirm these assumptions against live receipts. A successful result is for inspection only.

1. Sign in as the owner in a fresh chat. Ask for Samson and both parents. Confirm rejection without login, with expired credentials and for a different project before any object read.
2. Resolve adult primary v001 for Manoah, Samson and Manoah’s wife in that order. Check live decisions. At design time both parents were approved and Samson escalated. Preserve the mother’s exact original. Reject a missing digest, substituted painting or unpinned latest version. Never use the provisional family sheet to fill a gap.
3. Compare each retrieved digest with independent receipt evidence. Test stale or revoked access and confirm no partial family is displayed. Verify the uploaded pillar reference separately against its archived receipt before reuse.
4. Show the three portraits privately. Verify MCP image display and image tool input separately. Record only sanitized results. Stop before generation, approval or publication. Retain the two-input worker limit and the existing Manoah-first revision order.

Next implement the ledger adapter and restricted AWS integration in Terraform, then qualify the remote MCP client. Add search, versions, reference lookup, pending reviews and comparison views only after the access tests pass.
