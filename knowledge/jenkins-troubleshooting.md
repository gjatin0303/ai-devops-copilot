# Jenkins troubleshooting

## Docker permission denied on agent
Error `permission denied while trying to connect to the Docker daemon socket`.
Cause: the jenkins user is not in the docker group on the agent. Fix: use the `docker-agent` label, or add the user to the group and restart the agent.

## ECR push denied
Error `denied: Your authorization token has expired` or `no basic auth credentials`.
Fix: run `aws ecr get-login-password | docker login ...` in the same stage as the push; tokens last 12 hours.

## Tests failing only in CI
Usually missing environment variables or a different Python/Node version. Pin versions in the Dockerfile used as the agent image.

## Out of disk on agent
Error `No space left on device`. Run `docker system prune -af` via the nightly cleanup job; check `/var/lib/docker`.
