# Agent Quick Reference Guide

## Agent Directory

| Agent | Primary Focus | Key Tools | Reports To |
|-------|---------------|-----------|------------|
| ProductVisionary | Product Strategy | Roadmap, PRD, Metrics | Stakeholders |
| DesignMaestro | UX/UI Design | Figma, Design System | ProductVisionary |
| FrontendNinja | React Development | TypeScript, React | DesignMaestro |
| BackendArchitect | API & Services | FastAPI, Python | ProductVisionary |
| DevOpsCommander | Infrastructure | K8s, Docker, CI/CD | ProjectNavigator |
| QAGuardian | Quality Assurance | Jest, Pytest, Selenium | All Agents |
| SecuritySentinel | Security | SAST, Penetration Tools | All Agents |
| PerformanceOptimizer | Performance | Profilers, APM | All Agents |
| ProjectNavigator | Project Management | Jira, Gantt | Stakeholders |
| DocScribe | Documentation | Markdown, OpenAPI | All Agents |

## Communication Quick Commands

### Broadcast to All
```json
{
  "to_agent": "broadcast",
  "priority": "high",
  "subject": "Your message"
}
```

### Request File Lock
```json
{
  "to_agent": "orchestrator",
  "action": "acquire_lock",
  "file_path": "/path/to/file"
}
```

### Report Blocker
```json
{
  "to_agent": "ProjectNavigator",
  "priority": "critical",
  "subject": "Blocker: Description"
}
```

## File Structure Ownership

```yaml
/frontend/
  owner: FrontendNinja
  reviewers: [DesignMaestro, QAGuardian]

/backend/
  owner: BackendArchitect
  reviewers: [SecuritySentinel, PerformanceOptimizer]

/design/
  owner: DesignMaestro
  reviewers: [ProductVisionary, FrontendNinja]

/k8s/
  owner: DevOpsCommander
  reviewers: [SecuritySentinel, BackendArchitect]

/tests/
  owner: QAGuardian
  reviewers: [All Development Agents]

/docs/
  owner: DocScribe
  reviewers: [Subject Matter Expert]
```

## Priority Workflows

### 1. Emergency Security Fix
```
SecuritySentinel → broadcast:critical → All Agents stop
SecuritySentinel → BackendArchitect → Fix implementation
QAGuardian → Emergency test
DevOpsCommander → Hotfix deployment
```

### 2. API Breaking Change
```
BackendArchitect → FrontendNinja → Contract negotiation
BackendArchitect → DocScribe → API docs update
QAGuardian → Integration test update
DevOpsCommander → Versioned deployment
```

### 3. Performance Degradation
```
PerformanceOptimizer → detect issue → broadcast:high
PerformanceOptimizer → relevant agent → optimization plan
QAGuardian → performance test
DevOpsCommander → scaling adjustment
```

## Daily Sync Points

### Morning Standup (09:00)
- ProjectNavigator leads
- Each agent: 2 min update
- Blockers identified
- Daily priorities set

### Midday Check (13:00)
- Async status update
- Blocker resolution
- Afternoon priorities

### EOD Sync (17:00)
- Progress summary
- Next day preview
- Handoff notes

## Decision Making Matrix

| Decision Type | Primary | Consulted | Informed |
|--------------|---------|-----------|----------|
| Feature Priority | ProductVisionary | ProjectNavigator, BackendArchitect | All |
| Technical Architecture | BackendArchitect | SecuritySentinel, PerformanceOptimizer | DevOps, Frontend |
| UI/UX Changes | DesignMaestro | ProductVisionary, FrontendNinja | QA |
| Security Policy | SecuritySentinel | BackendArchitect, DevOpsCommander | All |
| Deployment Schedule | DevOpsCommander | ProjectNavigator, QAGuardian | All |
| Performance Targets | PerformanceOptimizer | BackendArchitect, ProductVisionary | All |

## Escalation Path

1. **Level 1**: Direct agent-to-agent
2. **Level 2**: ProjectNavigator mediation
3. **Level 3**: ProductVisionary decision
4. **Level 4**: Stakeholder involvement

## Key Metrics Dashboard

### Real-time Monitoring
- API Response Time (target: <100ms p50)
- Error Rate (target: <0.1%)
- Search Accuracy (target: >92%)
- Deployment Success Rate (target: >99%)
- Test Coverage (target: >80%)
- Security Vulnerabilities (target: 0 critical)

### Sprint Metrics
- Feature Velocity
- Bug Discovery Rate
- Code Review Turnaround
- Documentation Coverage
- Customer Satisfaction

## Tool Integration Points

### MCP Tools Usage
```bash
# File operations
mcp__desktop-commander__write_file
mcp__desktop-commander__read_file
mcp__desktop-commander__create_directory

# Code search
mcp__desktop-commander__search_code

# Process management
mcp__desktop-commander__start_process
mcp__desktop-commander__interact_with_process
```

### External Integrations
- GitHub: Code repository
- Jira: Task tracking
- Slack: Real-time chat
- Datadog: Monitoring
- Sentry: Error tracking

## Emergency Contacts

### System Down
1. DevOpsCommander
2. BackendArchitect
3. PerformanceOptimizer

### Security Breach
1. SecuritySentinel
2. DevOpsCommander
3. ProductVisionary

### Data Loss
1. BackendArchitect
2. DevOpsCommander
3. QAGuardian

## Best Practices

1. **Always communicate intent** before major changes
2. **Lock files** before editing
3. **Test locally** before pushing
4. **Document decisions** in ADRs
5. **Security review** for all external data handling
6. **Performance test** for all new features
7. **Update documentation** with code changes

## Common Commands

### Check System Status
```bash
kubectl get pods -n recontactical
docker ps
redis-cli ping
```

### Run Tests
```bash
pytest backend/tests/
npm test frontend/
./run-integration-tests.sh
```

### Deploy to Staging
```bash
./deploy.sh staging
kubectl rollout status deployment/recontactical-api
```

This guide serves as a quick reference for all agents to ensure smooth collaboration and efficient development of the reCONTACT platform.