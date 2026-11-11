# AWS networking standards

## VPC layout
Each environment has one VPC with 3 public and 3 private subnets across AZs. Workloads run in private subnets; only ALBs and NAT gateways sit in public subnets.

## Egress
Private subnets reach the internet through a NAT gateway per AZ in prod (one shared NAT in dev to save cost). Use VPC endpoints for S3, ECR and DynamoDB.
