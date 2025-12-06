# Database Outage Runbook

## Severity: P0-P1

## Symptoms
- Database connection timeouts
- Application errors related to database connectivity
- High database CPU or memory usage
- Replication lag

## Immediate Actions
1. Check database server status and connectivity
2. Review database logs for errors
3. Check disk space on database server
4. Verify network connectivity between app and database
5. Check for long-running queries blocking operations

## Investigation Steps
1. Review monitoring dashboards for anomalies
2. Check recent deployments or configuration changes
3. Analyze slow query logs
4. Review connection pool metrics
5. Check for deadlocks or lock contention

## Resolution Steps
1. If disk full: Clear old logs, expand storage
2. If connection pool exhausted: Restart application servers
3. If query blocking: Kill long-running queries
4. If replication lag: Check replication status, restart replica
5. If hardware failure: Failover to standby database

## Prevention
- Set up proper monitoring and alerting
- Regular database maintenance and optimization
- Implement connection pooling best practices
- Regular backup and disaster recovery testing
