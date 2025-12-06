# API Latency Runbook

## Severity: P1-P2

## Symptoms
- Increased API response times
- Timeout errors from clients
- High CPU or memory usage on API servers
- Increased error rates

## Immediate Actions
1. Check API server health and resource utilization
2. Review recent deployments
3. Check downstream service dependencies
4. Review API gateway metrics
5. Check for DDoS or unusual traffic patterns

## Investigation Steps
1. Analyze API logs for slow endpoints
2. Review database query performance
3. Check external service dependencies
4. Analyze network latency
5. Review caching layer performance
6. Check for memory leaks or resource exhaustion

## Resolution Steps
1. If resource exhaustion: Scale up API servers
2. If database slow: Optimize queries, add indexes
3. If external service slow: Implement circuit breakers, increase timeouts
4. If cache miss: Warm up cache, increase cache TTL
5. If code issue: Rollback recent deployment

## Prevention
- Implement proper load testing
- Set up performance monitoring and SLOs
- Use caching strategies effectively
- Implement rate limiting and throttling
- Regular performance profiling
