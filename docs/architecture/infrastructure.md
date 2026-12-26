# AWS inventory and deployment boundaries

[Engineering guide](README.md) · [Security](security.md) · [Terraform ledger](https://github.com/bentlema/terraform/blob/main/docs/ARCHITECTURE.md) · [Bootstrap](https://github.com/bentlema/terraform/blob/main/aws/README.md)

## Find the deployed resources

The production account is `123082034440`. Artwork lives in the private versioned bucket `bible-visual-guide-assets-123082034440-us-west-2-an` in Oregon. The connectivity probe targets `https://bible-visual-guide-assets-123082034440-us-west-2-an.s3.us-west-2.amazonaws.com/`. Keep public access blocked. Require HTTPS, expected bucket owner, AES256 server-side encryption and exact version recovery. [Layout](../ASSET-LAYOUT.md) and [receipt semantics](lifecycle.md) explain object names and aliases.

**Use Terraform main for all seven roots.** [Terraform PR #12](https://github.com/bentlema/terraform/pull/12) consolidated the deployed configuration. The branch links below document its history. Use the [audit ledger](https://github.com/bentlema/terraform/blob/main/docs/ARCHITECTURE.md) for root ownership and the repeatable check.

On December 22, 2026, Mark ran [the audit](https://github.com/bentlema/terraform/blob/2df042751aa9c64d114ed0f26e5d61a083a95b8b/aws/audit-deployed.sh) on [2df0427](https://github.com/bentlema/terraform/commit/2df042751aa9c64d114ed0f26e5d61a083a95b8b) with guide [881ea3c](https://github.com/bentlema/bible-visual-guide/commit/881ea3c306323423384a94ecf678535af7a9d4b6). Historical reader inputs verified. All seven refreshed plans returned exit code 0 with no changes. No apply ran. The [merge commit](https://github.com/bentlema/terraform/commit/dfc53ad57fe2e1f315a1193e4d5119aaeea0a862) has the identical Git tree. This result covers that snapshot. Repeat the audit before future changes.

| Root and state key | Backend region | Ownership and evidence |
| --- | --- | --- |
| `aws/us-east-1/bootstrap/terraform.tfstate` | us-east-1 | Administrator, eastern state bucket |
| `aws/us-west-2/bootstrap/terraform.tfstate` | us-west-2 | Administrator, western state bucket |
| `aws/global/iam/terraform.tfstate` | us-east-1 | Administrator, execution roles and GitHub trust |
| `aws/global/bible-visual-guide-access/terraform.tfstate` | us-east-1 | Administrator grants for project roles, [storage PR #4](https://github.com/bentlema/terraform/pull/4) |
| `aws/us-west-2/projects/bible-visual-guide/terraform.tfstate` | us-west-2 | Regional project bucket and controls, [storage source](https://github.com/bentlema/terraform/tree/4872505d15bd2b9032139528215e2a5609195fb2/aws/us-west-2/projects/bible-visual-guide) |
| `aws/global/visual-bible-worker/terraform.tfstate` | us-east-1 | Legacy test worker trust, [PR #5](https://github.com/bentlema/terraform/pull/5) |
| `aws/global/visual-bible-ticket-signer/terraform.tfstate` | us-east-1 | Shared role root, [reviewed batch reader snapshot](https://github.com/bentlema/terraform/tree/21fb821b4023aebf533c56f0cc563d5bdbbfd6f1/aws/global/visual-bible-ticket-signer) |

Each root directory is the key without `/terraform.tfstate`. State uses `tfstate-123082034440-<region>-an` with encryption, versioning and native S3 locking. Keep state separate from artwork. Preserve [GitHub federation](https://github.com/bentlema/terraform/pull/2), the bootstrap resources and named role boundaries. The owner uses `admin` for administrator roots and `tf-plan` / `tf-apply` for delegated project work. Confirm the caller identity and root-specific instructions before any operation.

## Evolution of the shared root

[Ticket test #6](https://github.com/bentlema/terraform/pull/6), [production #7](https://github.com/bentlema/terraform/pull/7), [fixed reader #10](https://github.com/bentlema/terraform/pull/10) and [reusable reader #11](https://github.com/bentlema/terraform/pull/11) share state. Retain the test signer, production signer and verifier, fixed reader and reusable reader together. The [migration helper #8](https://github.com/bentlema/terraform/pull/8) was a bounded transfer tool. Routine roster changes use reviewed manifests without an IAM deployment.

The owner reported a clean follow-up plan after applying the reusable reader. [Live reader qualification](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/51087051093) tested access separately. Those are point-in-time observations. A clean plan cannot prove a running workflow can assume its role.

## Change and recovery procedure

1. Identify the affected state and latest deployed revision. Compare the combined configuration with state inventory and the provider lock file. The signer root uses Terraform 1.17.x and AWS provider 6.75.x. Check the actual constraints for each root.
2. On the trusted workstation verify account, backend bucket ownership, region, lock and profile. Run the reviewed root procedure for initialization, validation and a fresh plan. Keep state, binary plans, credentials and diagnostics private.
3. Inspect refresh drift and proposed actions separately. The reader rollout showed empty tags and an inline policy already managed separately. That case required equality against the unchanged policy and a no-op role. Investigate any new drift, changed trust, unexpected resource omission, replacement or delete.
4. Obtain owner deployment approval for the reviewed changes. Apply only that reviewed plan. If it becomes stale, replan. Verify a clean subsequent plan and the affected workflow's positive and negative access tests. Record evidence in both ledgers.
5. For a bad change, stop affected publication, preserve state versions and reconcile actual resources. Prepare a reviewed correction from the full root. Never roll back by destroying a bucket, restoring stale state over active resources or dropping roles used by other releases.

## Parent references · December 26, 2026

[Terraform #14](https://github.com/bentlema/terraform/pull/14) added VisualBibleParentVersionReader and its policy in the existing signer root. Mark reported two creates, no updates or deletes, and a clean refreshed plan. [Live qualification](https://github.com/bentlema/bible-visual-guide-publisher/actions/runs/51996356963) verified an approved migrated portrait, four denials and a five-minute private transfer. The private workflow validates approval and direct lineage before limiting the session to one key and version. [Coordinator instructions](../PORTRAIT-CONTINUITY.md#automatic-parent-reads-before-a-new-release) govern prospective use. Existing batch reader permissions are unchanged.
