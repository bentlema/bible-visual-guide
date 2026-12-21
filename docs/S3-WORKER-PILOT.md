# Testing Amazon S3 uploads from Visual Bible workers

## December 20, 2026 · Private publisher automatic trigger and artifact delivery verified

Mark created and granted connector access to the private `bentlema/bible-visual-guide-publisher` repo (ID 1505070437; verified private, owner ID 4292450). Bootstrapped a harmless transport probe; five local tests passed and checkout/upload-artifact use verified Node.js 24 full SHA pins. The connector pushed one metadata-only request at `b3812682b46e18a006909810492bed1b65bc2c7e`, which automatically triggered [private run 50718493722](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/50718493722) with observed actor bentlema ID 4292450, no owner manual dispatch. Job 156505060747 passed, artifact 17403181900 (514 bytes, one-day retention) downloaded via GitHub connector into ordinary ChatGPT. Verified exact ZIP and runner receipt SHA-256, request UUID/nonce, commit, repo ID, owner, actor, run and previously unprinted random runner challenge. No AWS credentials or access, no image calls, no binary Git commits and no production changes. This proves foreground automation and private artifact delivery; scheduled worker still requires independent proof.

[Terraform draft PR #6](https://github.com/bentlema/terraform/pull/6), `bf07cbd9886644554ebe2b688914009f20d07d87`, proposes a separate admin-only root and test-only VisualBibleAssetTicketSigner role, using existing GitHub OIDC provider and exact private repo/owner/actor IDs/main/legacy and immutable subject/reusable `asset-ticket-issue.yml` identity. Scoped conditional SigV4 query-authenticated PutObject to only `system/worker-tests/chat-intake/*/image.png`, max 10-minute signature age; no reads/deletes/list/production/state permissions. Plan-only helper bash syntax passed; Terraform binary not available in this foreground environment. Mark must run local Terraform init/validate/plan before any apply (expected 2 additions, 0 changes, 0 destroy). No AWS changes or signed artifacts issued. The reusable signer workflow does not yet exist and will be implemented after role review. Preserve existing worker role, production scopes, schedules, authorization and artwork receipts. Private repo README retains private run evidence.

## December 20, 2026 · Off-Git ChatGPT intake and runner-generated round trips independently verified

Mark installed and authenticated GitHub CLI as bentlema (refreshable token in keyring) and manually dispatched both test modes. Independently inspected the workflow logs; the credential action assumed VisualBibleAssetWorker using OIDC and every step passed.

- [Chat-intake run 50717740196](https://github.com/bentlema/bible-visual-guide/actions/runs/50717740196), [job 156502666707](https://github.com/bentlema/bible-visual-guide/actions/runs/50717740196/job/156502666707), 19:57:26 Boise: exact version `Hdu441Wf3euBAhTdFNfgtTS.EzZL5eVK` of `system/worker-tests/chat-intake/8a067247-aea4-4d26-8653-19e03c5d9522/image.png` verified: size 4,725,729, SHA-256 `e8f5338ee4b9246d3eb85525dc2ddca76aa22f754b6141216b0b954732181a2f`, AES256 and production HEAD denial. No binary committed to Git.
- [Runner-generated run 50717771898](https://github.com/bentlema/bible-visual-guide/actions/runs/50717771898), [job 156502770494](https://github.com/bentlema/bible-visual-guide/actions/runs/50717771898/job/156502770494), 19:57:57 Boise: fresh PNG generated in runner memory and conditionally uploaded, key `system/worker-tests/a0dc8f58-9e51-4c7b-b2e2-44a49aaf8ca6/generated-chart.png`, version `n7Jr4WUBStlW.InRNmoQkGyJ5fRfkeSB`, 964 bytes, SHA-256 `f487a96ac47c72789b802f486d30aff2bb6d411247a3b85bd1a49461108a49bf`. Exact version readback and byte comparison, AES256, duplicate PUT denied (412), unconditional replacement denied (403), latest version unchanged, production HEAD denied. No binary committed to Git. Both use the deployed private assets bucket and test prefix.

Both transport legs and scoped overwrite protection are now verified in interactive/admin-signed intake and manually dispatched Actions. Remaining production prerequisites: select/verify authenticated automatic short-lived ticket issuance and private delivery, verify actual scheduled ordinary ChatGPT native ImageGen output survives upload and independent receipt verification, reconcile migration receipts (including new originals generated since inventory), update catalog/gallery retrieval, enable scoped production policy and no-new-binary guard at verified cutover. Do not infer scheduled execution, native image transfer or production permission from synthetic tests. Proposed private publishing control repository is an option, not yet authorized or created. Preserve current production and review policy; no Codex or separate image API billing; no role changes made. No signed tickets committed or recorded in project docs.

## December 20, 2026 · Direct ordinary ChatGPT-to-S3 upload succeeded

Mark supplied a corrected ten-minute presigned PUT ticket signed for the actual us-west-2 regional virtual-host endpoint. Chat session independently rechecked source size 4,725,729 bytes and SHA-256 `e8f5338ee4b9246d3eb85525dc2ddca76aa22f754b6141216b0b954732181a2f` then conditionally uploaded the exact scratch-generated synthetic PNG with signed checksum, length, type, expected owner and If-None-Match. Result HTTP 200; S3 request ID `FN1AZNE4CQAJ313X`, returned SHA-256 base64 `6PUzjuS5JG0+uFUl3C3cp2qiL3VLYUEhawuVRzIYGi8=`, SSE `AES256`, object version `Hdu441Wf3euBAhTdFNfgtTS.EzZL5eVK`, key `system/worker-tests/chat-intake/8a067247-aea4-4d26-8653-19e03c5d9522/image.png` in the private assets bucket. No binary Git object/commit, no Codex, no actual image generation API call. Ticket not recorded. This verifies interactive ordinary ChatGPT signed upload of generated bytes, not unattended task execution or production authorization.

[PR #34](https://github.com/bentlema/bible-visual-guide/pull/34) passed [PR CI 50716379557](https://github.com/bentlema/bible-visual-guide/actions/runs/50716379557) and was merged at [8695c850](https://github.com/bentlema/bible-visual-guide/commit/8695c850e29abe7f3adf40959814d8f93cc10b18). Next owner dispatches the same manually restricted workflow from main in chat-intake mode with only the nonsecret key, version, SHA-256 and size above; independently verify exact version/size/hash/SSE and production HEAD denial. Also dispatch runner-generated mode to prove fresh procedural image creation and overwrite denials. No production changes; keep existing production policy pending independent verification and authenticated automated ticket issuer/delivery plus fresh scheduled native output test. Do not put tickets in public Actions logs or Git; the administrator signing was a disposable pilot only.

## December 20, 2026 · Chat-intake PUT reached S3; regional signature needed

Mark supplied the ten-minute scoped PUT ticket. At 19:48 Boise, the temporary synthetic PNG still matched 4,725,729 bytes and SHA-256 `e8f5338ee4b9246d3eb85525dc2ddca76aa22f754b6141216b0b954732181a2f`. The conditional PUT with all signed headers reached S3, but returned HTTP 307 TemporaryRedirect, request ID `W1KWHXNRD4G4PZ6Y`, destination region us-west-2. The URL was signed with the legacy global bucket hostname. No successful write/version ID, no accepted upload. Do not follow or rewrite a signed host; reissue the ticket with explicit regional endpoint `https://s3.us-west-2.amazonaws.com` and virtual addressing and validate the resulting hostname. Mark has been asked for a replacement URL. Do not retain the signed URL in project records. The exact test PNG survives in scratch; no image call or binary Git commit occurred. PR #34 validation still in progress at check. No production permission, budget, schedule or deployment changes.

## December 20, 2026 · Off-Git new-asset verification pilot underway

Mark asked to test generating new assets in the pipeline and writing them to S3 without a binary Git commit. [PR #34](https://github.com/bentlema/bible-visual-guide/pull/34) at `9e3ff2dba1b22fcbc62882400309c4e6f0fa1dda` adds two owner-only manual pilot modes to the existing trusted reusable workflow: runner-generated unique synthetic PNG (temporary file, conditional PUT, duplicate 412, unconditional replacement 403, exact latest version and byte comparison), and read-only chat-intake verification (exact staged key/version, size and checksum). Seven local unit tests passed; generated PNG decoded, workflow YAML and shell syntax checked. PR CI [50716379557](https://github.com/bentlema/bible-visual-guide/actions/runs/50716379557) pending at preparation. No new artwork generation calls or binary Git objects; no changes to production job, role or schedule.

Ordinary ChatGPT scratch environment returned an unauthenticated HTTP 403 with an x-amz-request-id for the actual regional S3 endpoint on HEAD; this suggests endpoint reachability but does not prove authenticated PUT or scheduled-worker connectivity. A fresh 1086×1448 RGB synthetic PNG was generated in scratch (Pillow, Python Random seeded with UUID integer), not Git or production, byte count 4,725,729, SHA-256 `e8f5338ee4b9246d3eb85525dc2ddca76aa22f754b6141216b0b954732181a2f`, disposable key `system/worker-tests/chat-intake/8a067247-aea4-4d26-8653-19e03c5d9522/image.png`. Mark was given a command for a 10-minute signed PUT using admin, with exact key, owner header, PNG media type, byte size, checksum and If-None-Match:*. No URL or AWS credentials are recorded here; never post presigned URL in Git/Actions logs. If file unavailable or hash differs, mint a fresh fixture and ticket rather than pretending the original survives. Once uploaded, confirm HTTP status and returned version ID, then dispatch chat-intake mode with only nonsecret key/version/SHA/size in input.

This is a disposable transport pilot, not approval for a production admin signer or new image-API billing. Public Visual Bible repository is unsuitable for publicly logging upload tickets; if successful, evaluate a dedicated authenticated private ticket channel (e.g. a private publishing control repo and restricted GitHub OIDC signing workflow with private, short-lived artifact delivery) before automating. The GitHub runner can create procedural images locally, but native ChatGPT generation remains on ChatGPT, not in Actions. No cutover, permission expansion or production schedule change pending both transport and recovery verification.

## Current result — December 20 GitHub Actions S3 round trip verified

Mark manually dispatched [run 50715391056](https://github.com/bentlema/bible-visual-guide/actions/runs/50715391056) from main at `a3a79e4a3e038a997f668f6b7ceed194ccc913bc`. The run and every step in [job 156495255903](https://github.com/bentlema/bible-visual-guide/actions/runs/50715391056/job/156495255903) succeeded. At 19:36 Boise, AWS credential action logged OIDC role assumption; the verifier checked account 123082034440 and VisualBibleAssetWorker, confirmed production HEAD denial, conditionally uploaded only the existing Isaac fixture to the test prefix, read the exact S3 version, checked AES256 and compared byte-for-byte. Evidence from job logs:

- Bucket `bible-visual-guide-assets-123082034440-us-west-2-an`, key `system/worker-tests/ee7244ce-22c3-4f7c-a6ad-a909cf36fcf2/isaac.png`, version `zKEO94Q.mCciMvWzNzlz6DmGnbJ.CKW8`.
- Pinned Git source `351d64478f35c287cb4ab43b6a97183c6f032aef:production/portraits/originals/isaac.png`, 3,652,784 bytes, SHA-256 `d14e6caac11842b9a22aa19d31d7cced7c53c9f07d2a28206ac7b01de0745630`.
- Production HEAD denied: true. No new artwork, production write, credential disclosure, or schedule changes.

The job emitted a non-fatal warning because pinned checkout v4 targets retired Node.js 20 and ran on Node.js 24. Backlog: upgrade checkout pins to a supported Node 24 release after verifying exact upstream commit/action metadata and CI; no dependency bump made in this checkpoint. See [GitHub's runtime deprecation](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/).

GitHub Actions-to-S3 fixture transport is now verified. Duplicate/unconditional replacement denial checks and native ChatGPT non-Git intake are not yet verified; production permissions unchanged. Next evaluate a supported off-Git intake mechanism without Codex or new image API billing, then test it and enforce cutover only after owner-approved verification. Continue already authorized production unchanged. Initial migration and receipt reconciliation are separate; do not delete Git assets yet.

## December 20 deployment checkpoint — GitHub Actions (supersedes hosted-worker setup below)

Owner confirmed the Terraform trust-only apply at `bf7f3bd51aa7402cab433ea0330dca580e73bcd7`: 0 add, 1 change, 0 destroy, and no drift. The role now trusts the existing GitHub provider, restricted to the exact repository, owner/actor IDs, main ref, both subject variants and reusable verification workflow. OpenAI trust is removed; the OpenAI provider remains managed and S3 test permissions unchanged. [PR #33](https://github.com/bentlema/bible-visual-guide/pull/33) passed PR validation and was merged at `fb6c12053f86f811d3d1447f6b8f1ecc595511b1`. Owner must dispatch [the verification workflow](https://github.com/bentlema/bible-visual-guide/actions/workflows/asset-worker-pilot.yml) on main. No GitHub-to-S3 runtime proof yet. The historical Codex instructions below are retained only as evidence, not a current action plan. Native off-Git transfer and cutover remain unverified. 

**Storage update.** The [approved asset layout](ASSET-LAYOUT.md) governs production objects. The separate worker test remains pending.

**December 15, 2026 · Earlier proposal.** Mark asked to retain this proposal for future reference. Continue publishing originals as ordinary Git blobs under the [existing storage decision](STORAGE-ARCHITECTURE-OPTIONS.md). No AWS resources, billing, worker changes, image calls or migration are authorized by this note.

**First question when work resumes:** Can an unattended worker read the exact PNG in its workspace, upload it to a private bucket and recover identical bytes in a fresh run? Test that before building a storage adapter or moving any artwork.

**Terraform repository decision, December 15, 2026.** Mark will create a separate GitHub repository for Terraform configuration and deployment workflows. Keep worker integration and artwork receipts here. The proposed artwork worker role needs no access to Terraform state or deployments.

## What we know

| Context | Evidence and limits |
| --- | --- |
| Codex Cloud | OpenAI [documents AWS OIDC support](https://learn.chatgpt.com/docs/environments/cloud-environments#access-cloud-resources-with-oidc), including AWS CLI and boto3 credential renewal, S3 reads, uploads and presigned requests. A direct upload runs from the cloud environment, independent of Mark’s Mac. No fixed source IP was established. |
| ChatGPT Work | The research session’s network allowlist did not include a customer bucket or regional STS endpoint. Where available, [Settings → Data controls → Work network access](https://learn.chatgpt.com/docs/enterprise/chatgpt-work-overview#network-access-and-external-destinations) controls public access for commands. AWS permissions are separate. |
| Scheduled Coordinator `000003` | The saved task reported an inherited environment with no configuration details. Its actual network access and ability to use a Codex OIDC connection remain unverified. An interactive Codex upload alone would leave this question open. |

## Preferred design to evaluate

Keep the queue, identifiers, profiles, exact prompts, approvals, manifests, checksums and receipts in GitHub. Store full-resolution originals in private S3. Use the catalog key for each logical version, for example `people/individuals/isaac/adult/v001/original.png`. Keep previews separate. Record the bucket, key, S3 version ID, SHA-256, byte count, media type, dimensions and attempt ID in the Git receipt.

1. **Identity.** If available to the intended worker, choose **Work in → Cloud → Create environment** for this repository. In the saved environment select **Advanced → OIDC → Add**. Configure an [AWS IAM OIDC provider and role](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html) using the displayed issuer, audience and subject conditions. Restrict trust to the intended workload. AWS STS supplies short-lived credentials. Keep long-lived keys out of tasks, Git and logs.
2. **Network.** Allow the required identity and service endpoints separately. Oregon examples are `sts.us-west-2.amazonaws.com` and `<bucket>.s3.us-west-2.amazonaws.com`. Save and publish the environment, then check a fresh task. Confirm which environment the scheduled worker actually uses.
3. **Storage.** Proposed Terraform settings include `us-west-2`, S3 Standard, Block Public Access, SSE-S3, versioning and a budget alert. `bentlema-bible-visual-guide` and `OpenAIVisualBibleWorker` are example production names. Use a separate disposable test bucket for the pilot.
4. **Access.** Grant only `s3:GetObject` and `s3:PutObject` on `arn:aws:s3:::<test-bucket>/system/worker-tests/*`. Keep deletion and production paths outside the role. [Enforce conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes-enforce.html) on the test prefix. A client flag alone cannot prevent another writer from overwriting an object. [S3 server-side copies](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) generally need source read and destination write access. AWS documents limitations for `CopyObject` on prefixes enforcing conditional writes, so use `PutObject` for this test.

## Pilot after Mark approves scope and costs

Use the existing [Naaman v1 PNG](https://github.com/bentlema/bible-visual-guide/blob/f03be2a80bf02c76c12b3694c67ba126590e7ea4/production/portraits/originals/naaman.png) and its [pinned receipt](https://github.com/bentlema/bible-visual-guide/blob/f03be2a80bf02c76c12b3694c67ba126590e7ea4/production/portraits/receipts/naaman-849d04e063997c7357e9bb536aa25ab1.json). The receipt records **3,330,174 bytes** and SHA-256 `e9bf727dab8fe3e73afa690aaff4d31fc2e1cebf8f3213a2305e846872355135`. Verify the local input against both values before uploading. No generation is needed.

Example with AWS CLI v2, the isolated test bucket in `TEST_BUCKET`, and a unique `RUN_ID` for the trial. Reuse the same key for the duplicate check.

```bash
key="system/worker-tests/${RUN_ID}/naaman-v1.png"
aws s3api put-object --bucket "$TEST_BUCKET" --key "$key" \
  --body production/portraits/originals/naaman.png \
  --content-type image/png --checksum-algorithm SHA256 --if-none-match '*'
aws s3api get-object --bucket "$TEST_BUCKET" --key "$key" naaman-readback.png
```

- Compare the downloaded byte count and SHA-256 with the pinned receipt. An ETag cannot substitute for this check.
- Repeat the conditional PUT against the same key and expect [HTTP 412](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html). Check that unconditional replacement, deletion and out-of-prefix writes are denied using disposable test objects. Verify the first object is unchanged.
- Repeat the round trip unattended in a fresh run with the intended worker configuration and a new key. Record run IDs, environment, object version, hashes, sizes, latency, denials and costs. Omit credentials and signed URLs.
- Before switching production, verify the same path can receive exact native output before scratch cleanup during separately authorized work. A test with a Git fixture proves transport only.

## Fallbacks and recovery

If direct OIDC is unavailable, evaluate an authenticated API Gateway/Lambda service issuing a [short-lived presigned PUT](https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html) for one key. Treat URLs as bearer credentials. The worker still needs network access to the signer and bucket. Alternatively, a [GitHub Actions OIDC uploader](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) can transfer existing Git assets. New originals would need a secure way to reach that runner without committing each binary to Git first.

For a future rollout, verify uploaded bytes before publishing a manifest update against the expected Git head. If publication fails, reconcile the saved object by key and hash. Never regenerate an image to retry a transfer. Preserve existing originals, Git history, backup and restore capability, and the [offline gallery requirements](STORAGE-ARCHITECTURE-OPTIONS.md#provider-neutral-design-and-future-acceptance). Review pilot evidence and costs with Mark before any migration.

## Current hosted-worker round trip

Mark deferred bulk receipt reconciliation while upload runs and asked to continue production. This does not change the requirement to reconcile before deleting sources or cutting over. The earlier disposable bucket proposal is superseded for this small test by a separate prefix of the deployed private versioned bucket. Use no production keys for writes. Do not change the active image worker environment until the attachment is verified.

**Current checkpoint:** Mark applied the three resources in [Terraform PR #5](https://github.com/bentlema/terraform/pull/5) successfully; the post-apply plan showed no changes. The exact connection-only subject is configured and [interactive cloud fixture transport passed](#december-16-interactive-cloud-verification). Scheduled execution, duplicate/unconditional-write checks and native generation transfer remain unverified.

1. Create or select a saved Codex Cloud environment for bentlema/bible-visual-guide. In Advanced → OIDC → Add, choose AWS and create/select the connection. Provide the displayed issuer, audience, subject or other exact workload claim conditions, and alias so Terraform can define scoped trust. Never share a JWT, session token, or key. If AWS OIDC is unavailable, report that before selecting a different transport.
2. Terraform should manage a separate VisualBibleAssetWorker role under the administrator-only global IAM configuration. Require the exact connection claims. Initially allow only conditional PutObject, GetObject and GetObjectVersion to `arn:aws:s3:::bible-visual-guide-assets-123082034440-us-west-2-an/system/worker-tests/*`. No access to state buckets, production artwork, deletes, IAM changes or bucket-wide listing. Enforce If-None-Match on the test write grant. No static credentials.
3. Attach/save/publish the verified connection and permit the AWS STS and regional bucket destinations in the environment network configuration. Confirm the intended scheduled task can use that environment. An interactive environment is not proof of scheduled execution.
4. In a fresh job with the worker identity, run `python3 scripts/verify_asset_worker.py .` (or select the attached named worker profile with --profile). This requires the exact worker STS role, checks the pinned Isaac source bytes, checks that a production object HEAD is forbidden, and uses conditional creation of a unique test key. It reads the exact version back and compares bytes and encryption. Preserve the small JSON result and run identity, never credentials. The test is independent of bulk upload, and generates no image. Run its offline tests with `cd scripts && python3 -m unittest test_verify_asset_worker`.
5. Repeat in the actual scheduled execution context. After transport succeeds, review access for new originals and verify a native generation save path independently. Do not mark the migration complete or retire Git assets on the basis of the fixture test.

## December 16 interactive cloud verification

Owner-provided Codex Cloud report (December 16, 2026, Boise):

| Field | Reported result |
| --- | --- |
| Cloud context | Interactive Codex Cloud with attached AWS profile |
| AWS CLI | 2.44.1 |
| AWS role | VisualBibleAssetWorker |
| Checkout | `b5a27282c518f19ec409260aa205feef637ca9bc` |
| Bucket | `bible-visual-guide-assets-123082034440-us-west-2-an` |
| Object | `system/worker-tests/4ea2d8b3-2043-4e55-85ad-3b714a9d8f86/isaac.png` |
| S3 version | `zvsHEU3tjttMYxpCv48PH_tluT9e46nR` |
| Size | 3,652,784 bytes |
| SHA-256 | `d14e6caac11842b9a22aa19d31d7cced7c53c9f07d2a28206ac7b01de0745630` |
| Result | Version-specific byte-for-byte download verified; production HeadObject denied |

The verifier's fixture matches the pinned Isaac original. The reported checkout is a valid repository commit. This report was transcribed from Mark's screenshot, not independently fetched from S3. No artwork generation, production write or other bucket change was reported. Keep the test object for comparison. Verify rejection of a duplicate conditional write and an unconditional write only against a disposable test object, then read its exact version back again; repeat the fixture round trip in a fresh scheduled execution. Do not grant broader access on the strength of this interactive test alone.

## Scheduled verification blocker — December 16

The owner reported the one-time task could not be scheduled from the Codex Cloud chat (no scheduling connector/interface). Existing portrait automations report inherited environment configuration with details unavailable, and the available scheduling connector has no saved cloud environment selection input. No task was created or changed during this attempt. Check the actual Scheduled UI for a cloud environment selector; only count a fresh run with the verified worker identity as scheduled transport evidence. If cloud selection is unavailable, evaluate a distinct unattended transfer architecture rather than granting broader permissions or relying on interactive success.

## GitHub Actions fallback options raised by Mark — December 16

The one-time scheduled worker probe is scheduled for December 16, 12:30 a.m. Boise time; execution result remains pending. Mark proposed two independent alternatives if saved cloud identity inheritance is unavailable:

- A GitHub Actions workflow could investigate triggering a fresh Codex Cloud task with the intended published environment. The interactive cloud session reported CLI flag availability but failed to connect to the task service; supported unattended cloud-launch authentication, execution, native image availability and cost remain to be verified. OpenAI's documented Codex GitHub Action runs noninteractive Codex on the runner using API authentication; it is not evidence of the same ChatGPT subscription-backed cloud task or native image workflow. No authentication tokens or secrets are to be copied from interactive sessions.
- A separate, deterministic GitHub Actions publisher could upload already committed Git originals to S3, validate catalog destination, digest, conditional creation and exact S3 version readback, then record a receipt. Use GitHub OIDC and a dedicated asset publication role limited to the repository, trusted workflow and appropriate S3 prefix; never reuse administrator or Terraform roles. This makes off-Mac delivery practical for existing Git-based production, but does not remove new originals from Git history. Long-term off-Git publication needs an actual transfer of the generated bytes into the publisher or direct scoped S3 access in the generation environment.

Preferred evaluation: wait for the actual scheduled probe; preserve verified Git production. If direct scheduled S3 access is blocked, evaluate deterministic GitHub publication as an interim stage and separately prove a supported off-Git native-output transport. These are design options only: no new workflow, role permissions, scheduler, API billing, or production cutover approved or implemented.

## Owner decision — no Git staging for new assets after cutover

Mark rejected a permanent Git-commit-then-GitHub-Actions-upload workflow. The hard no-asset-binaries-in-Git requirement begins at S3 cutover after direct upload has been verified; the current explicitly authorized Git-based production can continue during that transition only. The alternatives above are viable only if the new asset bytes can arrive in S3 or a supported non-Git staging path without committing them to a Git branch. No asset binaries, comparison keys, previews or Git LFS workarounds after cutover. Preserve existing Git originals pending recovery checks. See [storage boundary](ASSET-LAYOUT.md#hard-post-cutover-storage-boundary-accepted-december-16-2026).

## December 20 owner decision — GitHub Actions instead of Codex

Mark explicitly rejected Codex as the ongoing production mechanism, citing increased usage. He selects GitHub Actions for the S3 publication pipeline, reusing the already deployed VisualBibleAssetWorker IAM role and account-wide GitHub OIDC provider. No static AWS credentials or external ID. The Dec 16 one-time scheduled probe completed without verifying the named environment or identity and stopped before any AWS call (run `b45e921f-4b04-832c-9792-d97d15e98bf1`). Interactive Codex success is historical evidence only.

[Terraform PR #5](https://github.com/bentlema/terraform/pull/5) branch at `bf7f3bd51aa7402cab433ea0330dca580e73bcd7` replaces the OpenAI trust with the exact GitHub repository/owner IDs, main ref, owner actor, subject variants and reusable workflow path while leaving the already deployed test-prefix permissions and original state unchanged. The OpenAI provider remains managed but would no longer be trusted by this role after apply. Mac validation and plan review pending; expected 0 add, 1 trust change, 0 destroy. [Visual Bible PR #33](https://github.com/bentlema/bible-visual-guide/pull/33) adds owner-only manual dispatch and an isolated GitHub Actions fixture test with the existing Isaac source, versioned readback and production HEAD denial. Neither draft PR is merged or applied; no new images or AWS permissions changed.

The hard off-Git binary requirement remains effective at verified cutover. An Actions runner cannot publish new native ChatGPT bytes unless they arrive by a supported non-Git transport. The fixture test proves the AWS leg only; select and test the intake leg before broadening permissions or enabling publication. Preserve active authorized portrait production and its review/charge limits during transition; no new API billing, schedules, or role privileges authorized by this checkpoint.

