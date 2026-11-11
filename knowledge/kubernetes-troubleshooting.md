# Kubernetes (EKS) troubleshooting

## CrashLoopBackOff
Run `kubectl logs <pod> --previous` and `kubectl describe pod <pod>`. Common causes: missing env var or secret, failing readiness probe, OOMKilled.

## ImagePullBackOff
Check image tag exists in ECR and the node role has `ecr:GetAuthorizationToken` and `ecr:BatchGetImage`.

## Pod access to AWS services
Use IRSA (IAM Roles for Service Accounts): create an IAM role with an OIDC trust policy and annotate the service account with `eks.amazonaws.com/role-arn`. Never put access keys in pods.
