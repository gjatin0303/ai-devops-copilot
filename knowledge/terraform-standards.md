# Terraform standards

## Tagging
Every resource must have tags: `Environment`, `Owner`, `CostCenter`, `ManagedBy = "terraform"`.
Use a `local.common_tags` map and merge it into each resource.

## Naming
Resources are named `<team>-<env>-<service>-<purpose>`, for example `payments-prod-api-logs`.

## State
Remote state in S3 with DynamoDB locking. One state file per environment per stack.

## Security defaults
- S3 buckets: block all public access, versioning enabled, SSE-KMS encryption.
- Security groups: no `0.0.0.0/0` ingress except on ALB 443.
- IAM: no `*` actions in production policies.

## Modules
Pin module versions (`version = "~> 5.0"`). Approved regions: us-east-1, us-west-2.
