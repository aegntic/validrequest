# Agent Communication Protocol

## Message Format Specification

### Standard Message Structure
```json
{
  "message_id": "uuid-v4",
  "timestamp": "2025-01-25T10:30:00Z",
  "from_agent": "AgentName",
  "to_agent": "AgentName|broadcast|channel_name",
  "message_type": "request|response|notification|broadcast",
  "priority": "critical|high|normal|low",
  "subject": "Brief description",
  "payload": {
    "action": "specific_action",
    "data": {},
    "context": {}
  },
  "requires_response": true,
  "timeout_ms": 5000,
  "correlation_id": "uuid-v4"
}
```

## Communication Channels

### 1. System Broadcast Channel
- **Purpose**: System-wide announcements
- **Subscribers**: All agents
- **Message Types**: 
  - deployment_status
  - critical_security_alert
  - system_maintenance
  - feature_freeze

### 2. Development Pipeline Channel
- **Purpose**: Code and feature updates
- **Subscribers**: Development agents
- **Message Types**:
  - code_change_notification
  - api_contract_update
  - merge_request
  - build_status

### 3. Quality Assurance Channel
- **Purpose**: Testing and quality updates
- **Subscribers**: QA, Security, Performance agents
- **Message Types**:
  - test_results
  - security_scan_results
  - performance_metrics
  - bug_report

### 4. Direct Message Protocol
- **Purpose**: Agent-to-agent communication
- **Format**: Point-to-point encrypted
- **Use Cases**:
  - Design handoff to Frontend
  - API contract negotiation
  - Security review requests

## Message Types and Examples

### 1. Feature Request Message
```json
{
  "message_type": "request",
  "from_agent": "ProductVisionary",
  "to_agent": "broadcast:development_pipeline",
  "subject": "New Feature: Advanced Email Pattern Detection",
  "payload": {
    "action": "implement_feature",
    "data": {
      "feature_id": "FEAT-2024-001",
      "priority": "high",
      "requirements": {
        "description": "ML-based email pattern detection",
        "acceptance_criteria": [
          "95% accuracy on test dataset",
          "Sub-100ms inference time",
          "Support for 50+ email formats"
        ]
      },
      "deadline": "2025-02-15"
    }
  }
}
```

### 2. API Contract Update
```json
{
  "message_type": "notification",
  "from_agent": "BackendArchitect",
  "to_agent": "FrontendNinja",
  "subject": "API Contract Updated: Search Endpoint v2",
  "payload": {
    "action": "contract_update",
    "data": {
      "endpoint": "/api/v2/search",
      "changes": {
        "added_fields": ["confidence_breakdown", "source_metadata"],
        "deprecated_fields": ["legacy_score"],
        "breaking_changes": false
      },
      "swagger_url": "/docs/api/v2/search"
    }
  }
}
```

### 3. Security Alert
```json
{
  "message_type": "broadcast",
  "from_agent": "SecuritySentinel",
  "to_agent": "broadcast",
  "priority": "critical",
  "subject": "Security Vulnerability Detected",
  "payload": {
    "action": "security_alert",
    "data": {
      "vulnerability": "SQL Injection Risk",
      "severity": "critical",
      "affected_files": [
        "/backend/api/v1/search/handlers.py"
      ],
      "recommended_action": "immediate_patch",
      "patch_available": true
    }
  }
}
```

## Response Handling

### Acknowledgment Protocol
```json
{
  "message_type": "response",
  "correlation_id": "original-message-id",
  "status": "acknowledged|completed|failed",
  "data": {
    "result": {},
    "error": null,
    "execution_time_ms": 250
  }
}
```

## Conflict Resolution Messages

### File Lock Request
```json
{
  "message_type": "request",
  "from_agent": "FrontendNinja",
  "to_agent": "orchestrator",
  "subject": "File Lock Request",
  "payload": {
    "action": "acquire_lock",
    "data": {
      "file_path": "/frontend/src/components/SearchBar.tsx",
      "lock_type": "exclusive",
      "duration_ms": 300000,
      "purpose": "Implementing new search UI"
    }
  }
}
```

### Lock Negotiation
```json
{
  "message_type": "response",
  "from_agent": "orchestrator",
  "to_agent": "FrontendNinja",
  "subject": "Lock Negotiation Required",
  "payload": {
    "action": "negotiate_lock",
    "data": {
      "current_holder": "DesignMaestro",
      "expected_release": "2025-01-25T11:00:00Z",
      "alternatives": [
        "wait_for_release",
        "request_shared_access",
        "work_on_different_file"
      ]
    }
  }
}
```

## Knowledge Sharing Protocol

### Context Update Broadcast
```json
{
  "message_type": "broadcast",
  "from_agent": "BackendArchitect",
  "to_agent": "broadcast:knowledge_stream",
  "subject": "Architecture Decision Record",
  "payload": {
    "action": "share_knowledge",
    "data": {
      "decision_id": "ADR-2024-005",
      "title": "Adopt Event-Driven Architecture for OSINT Processing",
      "context": "Need for scalable, async processing",
      "decision": "Use RabbitMQ for event streaming",
      "consequences": [
        "Improved scalability",
        "Additional complexity",
        "Need for event schema management"
      ],
      "affects_agents": ["DevOpsCommander", "QAGuardian", "PerformanceOptimizer"]
    }
  }
}
```

## Error Handling

### Error Notification
```json
{
  "message_type": "notification",
  "from_agent": "QAGuardian",
  "to_agent": "BackendArchitect",
  "priority": "high",
  "subject": "Test Failure: Search API Regression",
  "payload": {
    "action": "test_failure",
    "data": {
      "test_suite": "api_integration_tests",
      "failed_tests": [
        "test_bulk_search_performance",
        "test_search_result_accuracy"
      ],
      "error_details": {
        "assertion_error": "Response time 5.2s exceeds 3s SLA",
        "stack_trace": "..."
      },
      "suggested_action": "review_recent_changes",
      "blocking_deployment": true
    }
  }
}
```

## Performance Monitoring Messages

### Metrics Report
```json
{
  "message_type": "broadcast",
  "from_agent": "PerformanceOptimizer",
  "to_agent": "broadcast:quality_assurance",
  "subject": "Performance Metrics Update",
  "payload": {
    "action": "metrics_report",
    "data": {
      "timestamp": "2025-01-25T10:00:00Z",
      "metrics": {
        "api_response_time_p50": 95,
        "api_response_time_p99": 450,
        "search_completion_avg": 2.3,
        "cache_hit_rate": 0.82,
        "concurrent_users": 450
      },
      "sla_status": {
        "meeting_targets": true,
        "warnings": ["cache_hit_rate below 85% target"]
      }
    }
  }
}
```

## Implementation Guidelines

1. **Message Queue**: Use RabbitMQ for reliable delivery
2. **Serialization**: JSON with schema validation
3. **Encryption**: TLS for transport, optional E2E for sensitive data
4. **Retry Policy**: Exponential backoff with max 3 retries
5. **Dead Letter Queue**: For failed messages after retries
6. **Monitoring**: Log all messages for audit trail

## Agent-Specific Endpoints

```yaml
agent_endpoints:
  ProductVisionary:
    inbox: "agent.product.inbox"
    outbox: "agent.product.outbox"
    subscriptions: ["system.broadcast", "feature.requests"]
    
  DesignMaestro:
    inbox: "agent.design.inbox"
    outbox: "agent.design.outbox"
    subscriptions: ["system.broadcast", "ui.updates"]
    
  FrontendNinja:
    inbox: "agent.frontend.inbox"
    outbox: "agent.frontend.outbox"
    subscriptions: ["system.broadcast", "api.contracts", "ui.updates"]
    
  # ... continue for all agents
```

## Message Priority Handling

1. **Critical**: Immediate processing, interrupts current tasks
2. **High**: Process within 5 minutes
3. **Normal**: Process within 30 minutes
4. **Low**: Process when idle

## Compliance and Audit

All messages are:
- Logged with timestamp and agent IDs
- Retained for 90 days
- Searchable by correlation ID
- Compliant with data privacy regulations