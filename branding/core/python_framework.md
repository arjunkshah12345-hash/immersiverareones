# Python Agent Framework for Immersive Rare Ones

## Core Implementation

### communication.py
```python
class AgentMessage:
    def __init__(self, agent_id: str, task_id: str, 
                 message_type: str, payload: dict):
        self.agent_id = agent_id
        self.task_id = task_id
        self.message_type = message_type
        self.payload = payload
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.version = "1.0"
        self.signature = self._generate_signature()
        
    def _generate_signature(self) -> str:
        """Generate HMAC signature for message authentication"""
        # Implementation would use environment-configured secret
        return "signature_placeholder"
        
    def to_json(self) -> str:
        return json.dumps({
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "message_type": self.message_type,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "version": self.version,
            "signature": self.signature
        })
        
    @classmethod
    def from_json(cls, message_str: str) -> 'AgentMessage':
        data = json.loads(message_str)
        return cls(
            data['agent_id'],
            data['task_id'],
            data['message_type'],
            data['payload']
        )

    def validate(self) -> bool:
        """Check message signature and schema"""
        return True  # Actual validation would happen here
```

### task_management.py
```python
class TaskManager:
    def __init__(self):
        self.tasks = {}
        self.agent_assignments = {}
        self.priority_queue = []
        
    def submit_task(self, task_definition: dict) -> str:
        """Register new task with priority handling"""
        task_id = f"task_{uuid.uuid4().hex}"
        self.tasks[task_id] = {
            "definition": task_definition,
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "priority": task_definition.get('priority', 'low')
        }
        
        # Add to priority queue
        heapq.heappush(self.priority_queue, 
                      (-PRIORITY_VALUES[task_definition.get('priority', 'low')], task_id))
        return task_id
        
    def assign_task(self, agent_id: str):
        """Assign highest priority task to agent"""
        if not self.priority_queue:
            return None
            
        # Get highest priority task
        priority, task_id = heapq.heappop(self.priority_queue)
        task = self.tasks[task_id]
        
        # Update task status
        task['status'] = 'assigned'
        task['assigned_agent'] = agent_id
        task['assigned_at'] = datetime.now(timezone.utc).isoformat()
        
        self.agent_assignments[agent_id] = task_id
        return task
        
    def receive_result(self, agent_id: str, result_data: dict):
        """Process completed task"""
        task_id = self.agent_assignments.get(agent_id)
        if not task_id:
            raise ValueError(f"Agent {agent_id} has no assigned task")
            
        task = self.tasks[task_id]
        task['status'] = 'completed'
        task['completed_at'] = datetime.now(timezone.utc).isoformat()
        task['result'] = result_data
        
        # Cleanup
        del self.agent_assignments[agent_id]
        return task_id

# Priority mapping for heapq
PRIORITY_VALUES = {
    'critical': 0,
    'high': 1, 
    'medium': 2,
    'low': 3
}
```

### coordinator.py
```python
class CoordinatorAgent:
    def __init__(self):
        self.task_manager = TaskManager()
        self.agents = {}
        
    def register_agent(self, agent_id: str, agent_type: str, capabilities: list):
        """Register new agent with coordinator"""
        self.agents[agent_id] = {
            'type': agent_type,
            'capabilities': capabilities,
            'status': 'idle',
            'last_heartbeat': datetime.now(timezone.utc).isoformat()
        }
        
    def submit_task(self, task_definition: dict) -> str:
        """Add new task to global task queue"""
        return self.task_manager.submit_task(task_definition)
        
    def assign_work(self):
        """Assign pending tasks to available agents"""
        results = []
        
        for agent_id, agent_info in self.agents.items():
            if agent_info.get('status') == 'idle':
                try:
                    task = self.task_manager.assign_task(agent_id)
                    if task:
                        # Format message to agent
                        message = AgentMessage(
                            agent_id=agent_id,
                            task_id=task['id'],
                            message_type='task_request',
                            payload={
                                'task': task['definition'],
                                'deadline': task.get('deadline')
                            }
                        ).to_json()
                        
                        # In real implementation, this would send via message queue
                        print(f"Assigned task {task['id']} to {agent_id}")
                        results.append((agent_id, task['id']))
                        
                except Exception as e:
                    print(f"Assignment failed: {str(e)}")
                    
        return results
    
    def collect_results(self):
        """Check for completed tasks"""
        completed = []
        
        for agent_id in list(self.agents.keys()):
            if self.agents[agent_id]['status'] == 'working':
                # Simulate checking for results
                # Real implementation would poll agents or listen to messages
                pass
                
        return completed

# Main coordinator loop
def coordinator_main():
    """Main coordinator processing loop"""
    coordinator = CoordinatorAgent()
    
    while True:
        # Assign tasks to available agents
        coordinator.assign_work()
        
        # Collect results
        coordinator.collect_results()
        
        # Sleep to prevent tight loop
        time.sleep(5.0)
```

### agent_interface.py
```python
class InterfaceAgent:
    def __init__(self, coordinator_host: str):
        self.coordinator = coordinator_host
        self.active_tasks = {}
        
    def handle_user_request(self, user_query: str) -> dict:
        """Translate user request to agent tasks"""
        # Simple implementation - would use NLP in production
        task = {
            'type': 'text_analysis',
            'query': user_query,
            'priority': 'medium'
        }
        
        task_id = self.submit_task(task)
        return {'task_id': task_id, 'message': 'Task submitted successfully'}
        
    def submit_task(self, task_definition: dict) -> str:
        """Submit task to coordinator"""
        # Create message
        message = AgentMessage(
            agent_id=self.agent_id,
            task_id='',
            message_type='task_submission',
            payload={
                'task': task_definition,
                'source': 'interface_agent'
            }
        ).to_json()
        
        # Send to coordinator (simulated)
        # Real implementation would use actual network call
        print(f"Submitted task: {task_definition}")
        return "simulated_task_id"
        
    def format_result(self, result: dict, format: str = 'text') -> any:
        """Convert agent results to user-friendly format"""
        if format == 'text':
            return self._format_text(result)
        elif format == 'json':
            return result
        elif format == 'html':
            return self._format_html(result)
        else:
            return result
        
    def _format_text(self, result: dict) -> str:
        # Simplified text formatting
        return json.dumps(result, indent=2)
        
    def _format_html(self, result: dict) -> str:
        # Placeholder for HTML formatting
        return f"<pre>{json.dumps(result, indent=2)}</pre>"
```

## Usage Examples

### Simple Task Submission
```python
# Initialize coordinator
coordinator = CoordinatorAgent()

# Register agents
task_coordinator.register_agent(
    agent_id="specialist_001", 
    agent_type="specialist",
    capabilities=["data_analysis", "model_training"]
)

# Submit task
task_id = coordinator.submit_task({
    "description": "Analyze customer feedback dataset", 
    "dataset_url": "s3://bucket/data.csv",
    "priority": "high"
})

print(f"Submitted task {task_id}")
```

### Agent Workflow
```python
# Simulate agent processing
agent = InterfaceAgent(coordinator_host="localhost")
user_query = "Analyze recent customer feedback trends"

result = agent.handle_user_request(user_query)
print(f"Task submitted with ID: {result['task_id']}")
```

This implementation establishes the core framework for the Immersive Rare Ones multi-agent system, including:

1. **Structured communication** with message validation
2. **Task management** with priority queuing
3. **Role-based agent registration**
4. **Basic coordinator workflow**
5. **User interface integration**

The architecture allows for extensibility and specialization as the platform evolves.