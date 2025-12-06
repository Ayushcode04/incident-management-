# Deployment Failure Runbook

## Severity: P1-P2

## Symptoms
- Deployment pipeline failures
- Application not starting after deployment
- Health check failures
- Increased error rates post-deployment

## Immediate Actions
1. Check deployment logs and error messages
2. Verify application health checks
3. Check for configuration changes
4. Review resource availability (CPU, memory, disk)
5. Verify database migrations completed successfully

## Investigation Steps
1. Compare current deployment with previous successful deployment
2. Check for dependency version conflicts
3. Review environment variable changes
4. Verify secrets and credentials are accessible
5. Check for breaking API changes
6. Review container/pod logs for startup errors

## Resolution Steps
1. If configuration issue: Correct configuration and redeploy
2. If migration failure: Rollback migration, fix, and retry
3. If resource issue: Increase resource limits
4. If dependency issue: Pin to working versions
5. If critical: Rollback to previous stable version

## Prevention
- Implement blue-green or canary deployments
- Automated rollback on health check failures
- Comprehensive pre-deployment testing
- Configuration validation before deployment
- Maintain deployment runbooks and checklists
