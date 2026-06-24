import sys
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import heapq
import uuid
import time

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
        """In production, this would use HMAC with environment variable key"""
        return f"signature_{uuid.uuid4().hex[:8]}"
        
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
        # Implementation would validate:
        # 1. Timestamp not in future
        # 2. Required fields present
        # 3. Signature matches
        return True

class TaskManager:
    def __init__(self):
        self.tasks = {}
        self.agent_assignments = {}
        self.priority_queue = []
        
    def submit_task(self, task_definition: dict) -> str:
        task_id = f"task_{uuid.uuid4().hex}"
        self.tasks[task_id] = {
            "definition": task_definition,
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "priority": task_definition.get('priority', 'low')
        }
        
        heapq.heappush(
            self.priority_queue, 
            (-PRIORITY_VALUES[task_definition.get('priority', 'low')], task_id)
        )
        return task_id
        
    def assign_task(self, agent_id: str):
        if not self.priority_queue:
            return None
            
        priority, task_id = heapq.heappop(self.priority_queue)
        task = self.tasks[task_id]
        
        task['status'] = 'assigned'
        task['assigned_agent'] = agent_id
        task['assigned_at'] = datetime.now(timezone.utc).isoformat()
        
        self.agent_assignments[agent_id] = task_id
        return task
        
    def receive_result(self, agent_id: str, result_data: dict):
        task_id = self.agent_assignments.get(agent_id)
        if not task_id:
            raise ValueError(f"Agent {agent_id} has no assigned task")
            
        task = self.tasks[task_id]
        task['status'] = 'completed'
        task['completed_at'] = datetime.now(timezone.utc).isoformat()
        task['result'] = result_data
        
        del self.agent_assignments[agent_id]
        return task_id

# Priority mapping for heapq
PRIORITY_VALUES = {
    'critical': 0,
    'high': 1, 
    'medium': 2,
    'low': 3
}

class CoordinatorAgent:
    def __init__(self):
        self.task_manager = TaskManager()
        self.agents = {}
        
    def register_agent(self, agent_id: str, agent_type: str, capabilities: list):
        self.agents[agent_id] = {
            'type': agent_type,
            'capabilities': capabilities,
            'status': 'idle',
            'last_heartbeat': datetime.now(timezone.utc).isoformat()
        }
        
    def submit_task(self, task_definition: dict) -> str:
        return self.task_manager.submit_task(task_definition)
        
    def assign_work(self):
        results = []
        
        for agent_id, agent_info in self.agents.items():
            if agent_info.get('status') == 'idle':
                try:
                    task = self.task_manager.assign_task(agent_id)
                    if task:
                        message = AgentMessage(
                            agent_id=agent_id,
                            task_id=task['id'],
                            message_type='task_request',
                            payload={
                                'task': task['definition'],
                                'deadline': task.get('deadline')
                            }
                        ).to_json()
                        
                        print(f"Assigned task {task['id']} to {agent_id}")
                        results.append((agent_id, task['id']))
                        
                except Exception as e:
                    print(f"Assignment failed: {str(e)}")
                    
        return results
    
    def collect_results(self):
        completed = []
        
        for agent_id in list(self.agents.keys()):
            if self.agents[agent_id]['status'] == 'working':
                pass
        return completed

def coordinator_main():
    coordinator = CoordinatorAgent()
    
    while True:
        coordinator.assign_work()
        coordinator.collect_results()
        time.sleep(5.0)

class InterfaceAgent:
    def __init__(self, coordinator_host: str):
        self.coordinator = coordinator_host
        self.active_tasks = {}
        self.agent_id = f"interface-agent_{uuid.uuid4().hex[:8]}"
        
    def handle_user_request(self, user_query: str) -> dict:
        task = {
            'type': 'text_analysis',
            'query': user_query,
            'priority': 'medium'
        }
        task_id = self.submit_task(task)
        return {'task_id': task_id, 'message': 'Task submitted successfully'}
        
    def submit_task(self, task_definition: dict) -> str:
        message = AgentMessage(
            agent_id=self.agent_id,
            task_id='',
            message_type='task_submission',
            payload={
                'task': task_definition,
                'source': 'interface_agent'
            }
        ).to_json()
        return "simulated_task_id"
        
    def format_result(self, result: dict, format: str = 'text') -> any:
        if format == 'text':
            return json.dumps(result, indent=2)
        elif format == 'json':
            return result
        elif format == 'html':
            return f"<pre>{json.dumps(result, indent=2)}</pre>"
        else:
            return result

# Base class for specialized agents
class Agent:
    def __init__(self, agent_id: str, capabilities: List[str]):
        self.agent_id = agent_id
        self.capabilities = capabilities
        self.status = 'idle'

    def handle_message(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Process incoming messages"""
        # Base implementation - specialized agents should override
        return AgentMessage(
            agent_id=self.agent_id,
            task_id=message.task_id,
            message_type="response",
            payload={
                "status": "received",
                "original_message": message.to_json()
            }
        )

    def submit_result(self, result: dict) -> AgentMessage:
        """Send result back to coordinator"""
        return AgentMessage(
            agent_id=self.agent_id,
            task_id="result_id_placeholder",  
            message_type="result",
            payload=result
        )