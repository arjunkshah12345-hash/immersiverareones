# Agent Communication Protocol

## Message Format

All inter-agent communication uses this standardized JSON structure:

```json
{
  "agent_id": "unique_agent_identifier",
  "task_id": "cross-reference_task_id",
  "message_type": "request|response|update",
  "payload": {
    "data": {},
    "metadata": {}
  },
  "timestamp": "2026-06-24T21:23:45Z",
  "version": "1.0",
  "priority": "low|medium|high|critical"
}
```

## Message Types

### 1. Request Messages
- `task_request`: Request work from another agent
- `data_request`: Request specific information
- `status_request`: Check progress on a task

### 2. Response Messages  
- `task_response`: Completion notice with results
- `data_response`: Return requested information
- `error_response`: Report failures or issues

### 3. Update Messages
- `progress_update`: Partial results notification
- `system_update`: Agent status changes
- `log_update`: Debugging information

## Payload Structure

```json
{
  "data": {
    "input": "original_request_data",
    "output": "processed_results",
    "attachments": ["reference_ids"]
  },
  "metadata": {
    "source": "original_requester",
    "format": "json|text|table|image",
    "constraints": {
      "timeout": "60s",
      "max_results": 100
    }
  }
}
```

## Example Workflows

### Task Delegation Workflow
```mermaid
sequenceDiagram
    Coordinator->>Specialist: task_request: {task: "analyze_dataset"}
    Specialist->>Coordinator: progress_update: {status: "25% complete"}
    Specialist->>Coordinator: task_response: {results: "analysis_report.pdf"}
    Coordinator->>Interface: data_request: {task: "format_report"}
    Interface->>Coordinator: data_response: {report: "formatted_results.txt"}
```

### Error Handling
```mermaid
sequenceDiagram
    Coordinator->>Specialist: task_request
    Specialist->>Coordinator: error_response: {code: "invalid_input", details: "malformed_data"}
    Coordinator->>Specialist: task_request: {retry: true, validation: true}
    Specialist->>Coordinator: task_response: {results: "successful_output"}
```

## Security Considerations

### Authentication
- Each message should include HMAC signature
- Use environment-specific encryption keys

### Data Handling
- Sensitive data should be reference IDs, not embedded
- Implement automatic data retention policies

### Rate Limiting
- Maximum of 10 requests/minute per agent pair
- Priority queue for critical messages

## Versioning

All messages must include version field. Protocol changes:
- Patch versions: Backward compatible changes
- Minor versions: New optional fields
- Major versions: Breaking changes require migration
